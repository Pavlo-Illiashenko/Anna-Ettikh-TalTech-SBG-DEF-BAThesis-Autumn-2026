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
    "US": [""], "CA": [".TO", ".V"],
    "GB": [".L"], "IE": [".IR", ".L"], "JE": [".L"], "GG": [".L"], "IM": [".L"],
    "DE": [".DE"], "FR": [".PA"], "NL": [".AS"], "CH": [".SW"], "IT": [".MI"],
    "ES": [".MC"], "SE": [".ST"], "NO": [".OL"], "DK": [".CO"], "FI": [".HE"],
    "BE": [".BR"], "AT": [".VI"], "PT": [".LS"], "LU": [".PA", ".BR", ""],
    "PL": [".WA"], "GR": [".AT"], "HU": [".BD"], "CZ": [".PR"], "TR": [".IS"],
    "RO": [".RO"], "IS": [".IC"],
    "JP": [".T"], "HK": [".HK"], "CN": [".SS", ".SZ"], "TW": [".TW"],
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


def candidates(ticker, isin):
    """Yahoo symbol candidates, best guess first."""
    t = str(ticker or "").strip().upper().replace(" ", "-").replace("/", "-")
    if not t or t in {"NAN", "NONE", "--", "-"}:
        return []
    iso = iso_of(isin)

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
    return [t + s for s in sufs]


def region_of(isin):
    return REGION_OF_ISO.get(iso_of(isin), "Other/Unmapped")


# Yahoo returns a country NAME; used for the authoritative region after
# resolution, since an ISIN gives legal domicile rather than where a firm operates.
_NAME_TO_ISO = {
    "United States": "US", "Canada": "CA", "United Kingdom": "GB", "Ireland": "IE",
    "Germany": "DE", "France": "FR", "Netherlands": "NL", "Switzerland": "CH",
    "Italy": "IT", "Spain": "ES", "Sweden": "SE", "Norway": "NO", "Denmark": "DK",
    "Finland": "FI", "Belgium": "BE", "Austria": "AT", "Portugal": "PT",
    "Luxembourg": "LU", "Poland": "PL", "Greece": "GR", "Hungary": "HU",
    "Czech Republic": "CZ", "Czechia": "CZ", "Turkey": "TR", "Romania": "RO",
    "Japan": "JP", "Hong Kong": "HK", "China": "CN", "Taiwan": "TW",
    "South Korea": "KR", "Korea": "KR", "India": "IN", "Singapore": "SG",
    "Malaysia": "MY", "Thailand": "TH", "Indonesia": "ID", "Philippines": "PH",
    "Vietnam": "VN", "Australia": "AU", "New Zealand": "NZ",
    "Brazil": "BR", "Mexico": "MX", "Chile": "CL", "Colombia": "CO",
    "Peru": "PE", "Argentina": "AR", "South Africa": "ZA", "Israel": "IL",
    "Saudi Arabia": "SA", "Qatar": "QA", "United Arab Emirates": "AE",
    "Kuwait": "KW", "Egypt": "EG", "Pakistan": "PK", "Sri Lanka": "LK",
    "Bangladesh": "BD", "Cyprus": "CY", "Malta": "MT", "Slovenia": "SI",
    "Estonia": "EE", "Latvia": "LV", "Lithuania": "LT",
}


def region_of_country_name(name):
    iso = _NAME_TO_ISO.get(str(name).strip())
    return REGION_OF_ISO.get(iso, "Other/Unmapped") if iso else "Other/Unmapped"
