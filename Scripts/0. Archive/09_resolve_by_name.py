"""Step 9 - resolve remaining holdings by company-name search.

Some markets write tickers that no rule can turn into a Yahoo symbol: the file
carries Bloomberg abbreviations (HDFCB for HDFCBANK, RJHI for 1120.SR) or local
codes that share nothing with the ticker (DBS -> D05.SI). For those, search
Yahoo by the company name from the holdings file.

Two guards, because a name search is not a lookup:

1. VENUE. A search for "HDFC Bank Ltd" returns the NSE line, a NYSE ADR, a Sao
   Paulo DR and a Stuttgart DR. Only symbols on the exchange the ISIN implies
   are eligible - a DR has different currency and market-cap semantics and would
   silently corrupt the cross-section.
2. NAME. The surviving candidate must still look like the company we asked for.
   Scored with difflib on normalised names; anything below ACCEPT is written out
   for review rather than used.

Searches are cached, so reruns cost nothing.
"""
import json
import re
import sys
import time
from difflib import SequenceMatcher

import pandas as pd
import yfinance as yf

import config
from markets import SUFFIX, OFFSHORE, iso_of

SEARCH_CACHE = config.SEARCH_CACHE_DIR
SEARCH_CACHE.mkdir(exist_ok=True)

ACCEPT = 0.72          # auto-accept at or above this name score
REVIEW = 0.50          # below this, not even worth a human look

# Legal-form noise that differs between the holdings file and Yahoo.
_NOISE = re.compile(
    r"\b(LTD|LIMITED|PLC|INC|CORP|CORPORATION|CO|COMPANY|GROUP|HOLDINGS?|BHD|"
    r"BERHAD|PJSC|PSC|SAB|DE|CV|SA|SAE|AG|NV|SE|AS|ASA|AB|OYJ|PCL|TBK|"
    r"THE|AND|SAOG|QPSC|JSC|PT)\b", re.I)
# NB: "PUBLIC" is deliberately NOT noise - it strips "Public Bank Bhd" to "Bank".


def norm(s):
    s = str(s or "").upper()
    s = s.replace("&", " AND ").replace("-", " ").replace(".", " ").replace(",", " ")
    s = _NOISE.sub(" ", s)
    return re.sub(r"[^A-Z0-9 ]", " ", s).split()


def _tokens_match(x, y, strict=False):
    """BANK == BANKING: a short morphological tail, not an arbitrary prefix.

    The length cap is what stops BIRLA matching BIRLASOFT (Birla Corp and
    Birlasoft are different listed companies). `strict` disables prefix matching
    entirely, used when a name reduces to a single token and there is nothing
    else left to disambiguate on.
    """
    if x == y:
        return True
    if strict:
        return False
    lo, hi = sorted((x, y), key=len)
    return len(lo) >= 4 and hi.startswith(lo) and len(hi) - len(lo) <= 3


def score(a, b):
    """Overlap as a share of the LONGER name.

    Deliberately not a subset test. A short name is always a subset of a longer
    one, so subset-scoring matched "Sunway Bhd" to Sunway REIT, "IOI Corp" to IOI
    Properties and "Indian Bank" to South Indian Bank - all different listed
    companies. Dividing by the longer token set makes the extra distinguishing
    words count against the match, which is the whole point.
    """
    ta, tb = norm(a), norm(b)
    if not ta or not tb:
        return 0.0
    sa, sb = set(ta), set(tb)
    strict = len(sa) == 1 or len(sb) == 1
    inter = sum(1 for x in sa if any(_tokens_match(x, y, strict) for y in sb))
    return inter / max(len(sa), len(sb))


# Secondary listings. These carry the same company name but are depositary
# receipts or foreign-share lines: different currency, different market-cap
# semantics. Accepting one would silently corrupt the cross-section.
DENY_EXCHANGES = {
    "OTC Markets", "Other OTC", "OTC BB", "Pink Sheets",
    "Frankfurt", "Stuttgart", "Berlin", "Munich", "Dusseldorf", "Hamburg",
    "Hanover", "Bremen", "Gettex", "Tradegate", "Quotrix",
}


def allowed_suffixes(iso):
    """Venues a holding with this ISIN may legitimately be listed on."""
    if iso in OFFSHORE:
        return None                      # domicile says nothing; name must carry it
    return SUFFIX.get(iso) or []


def eligible(sym, iso, exch=None):
    if exch and exch in DENY_EXCHANGES:
        return False
    dot = "." + sym.rsplit(".", 1)[1] if "." in sym else ""
    sufs = allowed_suffixes(iso)
    if sufs is None:
        # Offshore domicile (Cayman, Bermuda, Luxembourg): the ISIN names no
        # venue, so require an actual exchange suffix. A bare symbol here is a
        # US ADR or OTC line - that is how Aegon Ltd matched NYSE "AEG" and
        # Polaris Group matched Polaris Inc.
        return bool(dot)
    return dot in sufs


def queries(name):
    """Query forms, best first. Yahoo's search chokes on legal-form tokens:
    'Malayan Banking Bhd' returns nothing, 'Malayan Banking' returns 1155.KL."""
    cleaned = " ".join(norm(name))
    forms = [cleaned, str(name)]
    if len(cleaned.split()) > 3:                 # long names: try the head
        forms.insert(1, " ".join(cleaned.split()[:3]))
    seen, out = set(), []
    for f in forms:
        f = f.strip()
        if f and f.lower() not in seen:
            seen.add(f.lower())
            out.append(f)
    return out


def search(name):
    key = re.sub(r"[^A-Za-z0-9]+", "_", str(name))[:120] or "_"
    p = SEARCH_CACHE / f"{key}.json"
    if p.exists():
        try:
            return json.loads(p.read_text())
        except Exception:
            pass
    try:
        q = yf.Search(str(name), max_results=10).quotes or []
    except Exception as e:
        q = [{"_error": f"{type(e).__name__}: {e}"}]
    p.write_text(json.dumps(q))
    time.sleep(config.REQUEST_PAUSE)
    return q


def resolve_one(name, iso):
    best = None
    for form in queries(name):
        for q in search(form):
            sym, qt = q.get("symbol"), q.get("quoteType")
            if not sym or qt != "EQUITY" or not eligible(sym, iso, q.get("exchDisp")):
                continue
            cand = q.get("longname") or q.get("shortname") or ""
            sc = score(name, cand)
            if best is None or sc > best[2]:
                best = (sym, cand, sc)
        if best and best[2] >= ACCEPT:
            break
    return best or (None, None, 0.0)


def main():
    df = pd.read_csv(config.OUTPUT_DIR / "full_raw.csv")
    un = df[~df.resolved].copy()
    print(f"unresolved holdings: {len(un):,}\n")

    rows = []
    for i, r in enumerate(un.itertuples(), 1):
        sym, matched, sc = resolve_one(r.name_file, r.iso)
        rows.append({"ticker": r.ticker, "isin": r.isin, "iso": r.iso,
                     "name_file": r.name_file, "symbol": sym,
                     "matched_name": matched, "score": round(sc, 3),
                     "status": "accept" if sym and sc >= ACCEPT
                               else "review" if sym and sc >= REVIEW
                               else "none"})
        if i % 50 == 0:
            print(f"  {i}/{len(un)} ...", flush=True)

    out = pd.DataFrame(rows)
    out.to_csv(config.OUTPUT_DIR / "name_resolved.csv", index=False)
    print("\n" + out.status.value_counts().to_string())
    print("\naccepted by market:")
    acc = out[out.status == "accept"]
    print(acc.iso.value_counts().head(15).to_string())
    print(f"\nwrote {config.OUTPUT_DIR/'name_resolved.csv'}")
    return out


if __name__ == "__main__":
    main()
