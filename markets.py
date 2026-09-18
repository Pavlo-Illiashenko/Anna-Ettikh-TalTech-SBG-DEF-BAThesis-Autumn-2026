"""Country -> Yahoo Finance exchange suffix, and country -> region.

Several markets are ambiguous (mainland China SS/SZ, Korea KS/KQ, India NS/BO,
Canada TO/V), so the map returns a LIST of candidate suffixes tried in order.
Which candidate resolved is recorded, so the memo can report it honestly rather
than hiding the guesswork.
"""

SUFFIX = {
    "United States": [""], "Canada": [".TO", ".V"],
    "United Kingdom": [".L"], "Ireland": [".IR"],
    "Germany": [".DE"], "France": [".PA"], "Netherlands": [".AS"],
    "Switzerland": [".SW"], "Italy": [".MI"], "Spain": [".MC"],
    "Sweden": [".ST"], "Norway": [".OL"], "Denmark": [".CO"],
    "Finland": [".HE"], "Belgium": [".BR"], "Portugal": [".LS"],
    "Austria": [".VI"], "Poland": [".WA"], "Greece": [".AT"],
    "Hungary": [".BD"], "Czech Republic": [".PR"], "Turkey": [".IS"],
    "Japan": [".T"], "Hong Kong": [".HK"], "China": [".SS", ".SZ"],
    "Taiwan": [".TW"], "South Korea": [".KS", ".KQ"], "Korea": [".KS", ".KQ"],
    "India": [".NS", ".BO"], "Singapore": [".SI"], "Malaysia": [".KL"],
    "Thailand": [".BK"], "Indonesia": [".JK"], "Philippines": [".PS"],
    "Australia": [".AX"], "New Zealand": [".NZ"],
    "Brazil": [".SA"], "Mexico": [".MX"], "Chile": [".SN"],
    "Colombia": [".CL"], "Peru": [".LM"], "Argentina": [".BA"],
    "South Africa": [".JO"], "Israel": [".TA"], "Saudi Arabia": [".SR"],
    "Qatar": [".QA"], "United Arab Emirates": [".AE"], "Egypt": [".CA"],
}

REGION = {}
for _c in ["United States", "Canada"]:
    REGION[_c] = "North America"
for _c in ["United Kingdom", "Ireland", "Germany", "France", "Netherlands",
           "Switzerland", "Italy", "Spain", "Sweden", "Norway", "Denmark",
           "Finland", "Belgium", "Portugal", "Austria"]:
    REGION[_c] = "Developed Europe"
for _c in ["Japan"]:
    REGION[_c] = "Japan"
for _c in ["Hong Kong", "Singapore", "Australia", "New Zealand", "Israel"]:
    REGION[_c] = "Developed Asia-Pac"
for _c in ["China", "Taiwan", "South Korea", "Korea", "India", "Malaysia",
           "Thailand", "Indonesia", "Philippines", "Brazil", "Mexico", "Chile",
           "Colombia", "Peru", "Argentina", "South Africa", "Saudi Arabia",
           "Qatar", "United Arab Emirates", "Egypt", "Poland", "Greece",
           "Hungary", "Czech Republic", "Turkey"]:
    REGION[_c] = "Emerging"


def candidates(ticker: str, country: str):
    """Yahoo symbol candidates for a holdings-file ticker, best guess first."""
    t = str(ticker).strip().upper().replace(" ", "-")
    if not t or t in {"NAN", "--", "-"}:
        return []
    sufs = SUFFIX.get(str(country).strip())
    if sufs is None:
        return []                      # unmapped market - reported, not guessed
    return [t + s for s in sufs]


def region_of(country: str) -> str:
    return REGION.get(str(country).strip(), "Other/Unmapped")
