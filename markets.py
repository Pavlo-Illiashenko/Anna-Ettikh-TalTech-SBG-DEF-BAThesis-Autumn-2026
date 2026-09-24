"""ISIN country prefix -> Yahoo Finance exchange suffix, plus region grouping.

The holdings file has no country column, but 99.9% of records carry an ISIN
whose first two characters are the ISO country of registration. That is a good
proxy for the listing venue, with one important exception: offshore
incorporations (Cayman, Bermuda, Jersey, ...) are legal domiciles, not markets,
so those fall back to ticker shape and are resolved by trying candidates.

Where a market has more than one Yahoo suffix the map returns several
candidates, tried in order; step 4 records which one resolved.
"""

SUFFIX = {
    "US": [""], "CA": [".TO", ".V", ""],
    "GB": [".L", ""], "IE": [".IR", ".L", ""], "JE": [".L"], "GG": [".L"], "IM": [".L"],
    "DE": [".DE"], "FR": [".PA"], "NL": [".AS", ".PA", ".MI", ""], "CH": [".SW"], "IT": [".MI"],
    "ES": [".MC"], "SE": [".ST"], "NO": [".OL"], "DK": [".CO"], "FI": [".HE"],
    "BE": [".BR"], "AT": [".VI"], "PT": [".LS"], "LU": [".PA", ".BR", ""],
    "PL": [".WA"], "GR": [".AT"], "HU": [".BD"], "CZ": [".PR"], "TR": [".IS"],
    "RO": [".RO"], "IS": [".IC"],
    "JP": [".T"], "HK": [".HK"], "CN": [".SS", ".SZ"], "TW": [".TW", ".TWO"],
    "KR": [".KS", ".KQ"], "IN": [".NS", ".BO"], "SG": [".SI"], "MY": [".KL"],
    "TH": [".BK"], "ID": [".JK"], "PH": [".PS"], "VN": [".VN"],
    "AU": [".AX"], "NZ": [".NZ"],
    "BR": [".SA"], "MX": [".MX"], "CL": [".SN"], "CO": [".CL"], "PE": [".LM"],
    "AR": [".BA"],
    "ZA": [".JO"], "IL": [".TA"], "SA": [".SR"], "QA": [".QA"], "AE": [".AE", ".DU"],
    "KW": [".KW"], "EG": [".CA"], "MA": [".MA"], "NG": [".LG"], "GH": [".GH"],
    "KE": [".NR"], "BH": [".BH"], "OM": [".OM"], "JO": [".AM"], "PK": [".KA"],
    "LK": [".CM"], "BD": [".DH"], "CY": [".CY"], "MT": [".MT"], "SI": [".LJ"],
    "HR": [".ZA"], "EE": [".TL"], "LV": [".RG"], "LT": [".VS"], "RS": [".BE"],
}

# Offshore registration -> not a market. Guess the venue from ticker shape.
OFFSHORE = {"KY", "BM", "VG", "PA", "LR", "MH", "CW", "AN", "GI", "BS"}

# Markets where the holdings file writes a share class as a bare trailing letter
# (INVEB, NOVOB) but Yahoo hyphenates it (INVE-B, NOVO-B). Measured against the
# full run: Sweden 59/144 and Denmark 27/42 resolved without this; Norway 46/46
# and Finland 30/31 need no such rule, so they are deliberately not listed.
SHARE_CLASS_ISO = {"SE", "DK"}

REGION_OF_ISO = {}
for _c in ["US", "CA"]:
    REGION_OF_ISO[_c] = "North America"
for _c in ["GB", "IE", "JE", "GG", "IM", "DE", "FR", "NL", "CH", "IT", "ES",
           "SE", "NO", "DK", "FI", "BE", "AT", "PT", "LU", "IS"]:
    REGION_OF_ISO[_c] = "Developed Europe"
REGION_OF_ISO["JP"] = "Japan"
for _c in ["HK", "SG", "AU", "NZ", "IL"]:
    REGION_OF_ISO[_c] = "Developed Asia-Pac"
for _c in ["CN", "TW", "KR", "IN", "MY", "TH", "ID", "PH", "VN", "BR", "MX",
           "CL", "CO", "PE", "AR", "ZA", "SA", "QA", "AE", "KW", "EG", "MA",
           "NG", "GH", "KE", "BH", "OM", "JO", "PK", "LK", "BD", "PL", "GR",
           "HU", "CZ", "TR", "RO", "CY", "MT", "SI", "HR", "EE", "LV", "LT", "RS"]:
    REGION_OF_ISO[_c] = "Emerging"


def iso_of(isin):
    isin = str(isin or "").strip().upper()
    return isin[:2] if len(isin) >= 2 and isin[:2].isalpha() else ""


def _strip_bloomberg_tail(t):
    """The file is a Bloomberg export: RR/ is Rolls-Royce, WALMEX* is Wal-Mart de
    Mexico. Neither trailing marker belongs to the Yahoo symbol."""
    return t[:-1] if t and t[-1] in "/*" else t


def _stem_variants(t, iso):
    """Extra stems tried after the plain one. Never replaces it."""
    out = []
    if iso in SHARE_CLASS_ISO:
        v = _share_class_variant(t)
        if v:
            out.append(v)
    if iso == "CA" and t.endswith("-U"):
        out.append(t + "N")   # DIR-U -> DIR-UN, Yahoo's form for REIT units
    return out


def _share_class_variant(t):
    """INVEB -> INVE-B, NOVOB -> NOVO-B. None if there is no class letter to split.

    Always an *extra* candidate, never a replacement: ALFA and SAND are real
    Swedish symbols that end in a class-like letter and resolve unchanged.
    """
    if len(t) >= 4 and t[-1] in "ABCD" and "-" not in t and t[-2].isalnum():
        return t[:-1] + "-" + t[-1]
    return None


def candidates(ticker, isin):
    """Yahoo symbol candidates, best guess first."""
    raw = str(ticker or "").strip().upper()
    iso = iso_of(isin)

    # Thai foreign-board tag: the file writes DELTA/F, Yahoo lists DELTA.BK.
    # The NVDR form (SCC-R) is a genuine Yahoo symbol and is left alone.
    if iso == "TH" and raw.endswith("/F"):
        raw = raw[:-2]

    raw = _strip_bloomberg_tail(raw)
    t = raw.replace(" ", "-").replace("/", "-")
    if not t or t in {"NAN", "NONE", "--", "-"}:
        return []

    if iso in OFFSHORE:
        # Legal domicile only. Numeric tickers are Hong Kong; otherwise assume a
        # US or London listing. All are tried, so a wrong guess costs one call.
        if t.isdigit():
            return [t.zfill(4) + ".HK", t + ".HK"]
        return [t, t + ".L", t + ".HK"]

    sufs = SUFFIX.get(iso)
    if not sufs:
        return []
    if iso == "HK" and t.isdigit():
        return [t.zfill(4) + ".HK"]
    if iso == "CN" and t.isdigit() and len(t) <= 5:
        # H-share: a CN ISIN with a short numeric code is a Hong Kong listing.
        # Mainland codes are six digits - all 1,847 CN codes that resolved on
        # .SS/.SZ are 6-digit, and every short code failed there.
        return [t.zfill(4) + ".HK"]

    stems = [t] + _stem_variants(t, iso)
    # Suffix-major: exhaust both stems on the likeliest venue before trying the
    # next one. The plain stem always comes first, so nothing that already
    # resolved can be displaced by the variant.
    return [stem + suf for suf in sufs for stem in stems]


def region_of(isin):
    return REGION_OF_ISO.get(iso_of(isin), "Other/Unmapped")


# Yahoo returns a country NAME; used for the authoritative region after
# resolution, since an ISIN gives legal domicile rather than where a firm operates.
#
# The map lives in mapping/country_key.csv, not here, because the same map keys
# the country-level merge and is therefore part of the sample definition. It was
# previously duplicated as a literal in this module, which is exactly the kind of
# drift that produced the Cayman-domicile bug - one source of truth only.
def _load_name_to_iso():
    import csv
    import config
    with open(config.MAPPING_DIR / "country_key.csv", newline="") as fh:
        return {r["yahoo_country"]: r["iso2"] for r in csv.DictReader(fh)
                if r.get("iso2")}


_NAME_TO_ISO = _load_name_to_iso()


def region_of_country_name(name):
    iso = _NAME_TO_ISO.get(str(name).strip())
    return REGION_OF_ISO.get(iso, "Other/Unmapped") if iso else "Other/Unmapped"
