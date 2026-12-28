"""Cleaning, parsing and tagging functions.

Every function takes one value and returns one value (or a small dictionary),
so each can be tested alone and used with Series.apply().
Missing values come in as NaN and go out as None.
"""

import re

import pandas as pd

from src.config import CANADIAN_PROVINCES, US_STATES, ZIP_FIRST_DIGIT_STATES


# ---------- Stage 2: cleaning ----------

def clean_text(value):
    """Trim the ends, collapse repeated spaces and use upper case."""
    if pd.isna(value):
        return None
    text = " ".join(str(value).split()).upper()
    return text if text else None


def clean_state(value):
    """Return a valid US state or Canadian province code, otherwise None."""
    text = clean_text(value)
    if text in US_STATES or text in CANADIAN_PROVINCES:
        return text
    return None


def clean_zip(value, state):
    """Return a 5-digit ZIP, or None if it is not a usable US ZIP code."""
    text = clean_text(value)
    if text is None or state in CANADIAN_PROVINCES:
        return None
    match = re.match(r"^(\d{5})(-?\d{4})?(\D|$)", text)
    if match:
        return match.group(1)
    # A 4-digit ZIP in the Northeast has lost its leading zero.
    if re.match(r"^\d{4}$", text) and state in ZIP_FIRST_DIGIT_STATES["0"]:
        return "0" + text
    return None


def zip_matches_state(zip5, state):
    """Check the ZIP's first digit against its state. None if we cannot tell."""
    if pd.isna(zip5) or pd.isna(state) or state not in US_STATES:
        return None
    return state in ZIP_FIRST_DIGIT_STATES[zip5[0]]


def clean_phone(value):
    """Return 10 digits, or None if the number is incomplete or a placeholder."""
    if pd.isna(value):
        return None
    main_number = re.split(r"ext|x", str(value).lower())[0]
    digits = re.sub(r"\D", "", main_number)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return None
    if digits.endswith("0000000") or digits[0] in "01":
        return None
    return digits


def clean_pobox(value):
    """Turn 'P.O. Box 123', 'PO BOX 123' and similar into 'PO BOX 123'.

    Returns None when the text is not a PO box (some rows hold a suite or street).
    """
    text = clean_text(value)
    if text is None:
        return None
    match = re.match(r"^P\.?\s*O\.?\s*BOX\s*#?\s*(.+)$", text)
    if match:
        return "PO BOX " + match.group(1)
    return None


SUFFIX_SPELLINGS = {
    "COMPANY": "CO",
    "CORPORATION": "CORP",
    "INCORPORATED": "INC",
    "LIMITED": "LTD",
}


def make_name_key(value):
    """Build a simplified name so different spellings of one name match."""
    text = clean_text(value)
    if text is None:
        return None
    text = text.replace("&", " AND ")
    text = re.sub(r"[.']", "", text)           # L.L.C. -> LLC, NAT'L -> NATL
    text = re.sub(r"[^A-Z0-9 ]", " ", text)    # other punctuation -> space
    text = " ".join(text.split())
    text = re.sub(r"\bL L C\b", "LLC", text)
    text = re.sub(r"\bL P$", "LP", text)
    words = [SUFFIX_SPELLINGS.get(word, word) for word in text.split()]
    return " ".join(words)


# ---------- Stage 3: parsing ----------

STREET_PATTERN = re.compile(
    r"^(?P<number>\d+(?:-?[A-Z])?(?:[ -]1/2)?)(?:\s+|-(?=\d))"
    r"(?:(?P<direction>N|S|E|W|NE|NW|SE|SW|NORTH|SOUTH|EAST|WEST)\s+)?"
    r"(?P<street>.+?)"
    r"(?:,?\s+(?P<unit>(?:STE|SUITE|APT|UNIT|RM|ROOM|FL|FLOOR|BLDG|LOT)\b\.?\s*\S.*|#\s*\S+.*))?$"
)
RURAL_PATTERN = re.compile(r"^(STAR |RURAL )?(RR|R R|RT|ROUTE|HC|HCR) ?\d*\b")
BOX_PATTERN = re.compile(r"^(P\.?\s*O\.?\s*)?(BOX|DRAWER)\b")


def parse_street(value):
    """Split a street line into parts and say what kind of address it is."""
    result = {"address_type": "missing", "street_number": None,
              "street_direction": None, "street_name": None, "unit": None}
    text = clean_text(value)
    if text is None:
        return result
    if RURAL_PATTERN.match(text):
        result["address_type"] = "rural route"
        return result
    if BOX_PATTERN.match(text):
        result["address_type"] = "po box in street"
        return result
    match = STREET_PATTERN.match(text)
    if match is None:
        result["address_type"] = "unparsed"
        return result
    result["address_type"] = "street"
    result["street_number"] = match.group("number")
    result["street_direction"] = match.group("direction")
    result["street_name"] = match.group("street")
    result["unit"] = match.group("unit")
    return result


NAME_SUFFIXES = {"JR", "SR", "II", "III", "IV"}
SURNAME_PREFIXES = {"VAN", "VON", "DE", "DEL", "LA", "LE", "ST", "MC"}


def split_person_name(value):
    """Split 'LAST FIRST MIDDLE' into parts.

    For joint names ('SMITH JOHN & MARY') only the first person is returned
    and is_joint is True.
    """
    result = {"last_name": None, "first_name": None, "middle_name": None,
              "name_suffix": None, "is_joint": False}
    text = clean_text(value)
    if text is None:
        return result
    text = re.split(r"\bDBA\b", text)[0]
    people = re.split(r"\s*(?:&|/|\bAND\b|\bOR\b|\bET\s?AL\b|\bET\s?UX\b)\s*", text)
    result["is_joint"] = len(people) > 1
    words = re.sub(r"[.,()\"]", " ", people[0]).split()

    remaining = []
    for word in words:
        if word in NAME_SUFFIXES:
            result["name_suffix"] = word
        else:
            remaining.append(word)

    last_name_length = 1
    if len(remaining) >= 3 and remaining[0] in SURNAME_PREFIXES:
        last_name_length = 2
    result["last_name"] = " ".join(remaining[:last_name_length]) or None
    if len(remaining) > last_name_length:
        result["first_name"] = remaining[last_name_length]
    if len(remaining) > last_name_length + 1:
        result["middle_name"] = " ".join(remaining[last_name_length + 1:])
    return result


# ---------- Stage 4: tagging ----------

def tag_entity_v1(name):
    """First attempt: look for a few keywords anywhere in the text."""
    text = clean_text(name)
    if "TRUST" in text:
        return "trust"
    if "ESTATE" in text:
        return "estate"
    for word in ["CITY", "COUNTY", "STATE", "SCHOOL", "UNIVERSITY", "FEDERAL"]:
        if word in text:
            return "government"
    for word in ["INC", "LLC", "CORP", "COMPANY", " CO", "LTD", " LP"]:
        if word in text:
            return "company"
    return "individual"


LEGAL_WORDS = "INC|LLC|CORP|CO|LTD|LP|LLP|LLLP|PLLC|PC|GP|LC"

BUSINESS_WORDS = (
    "OIL|GAS|ENERGY|PETROLEUM|PETRO|PRODUCTION|PRODUCTIONS|PRODUCING|PRODUCERS|"
    "PRODUCTS|PROD|RESOURCES|RESOURCE|EXPLORATION|EXPL|DRILLING|OPERATING|OPERATION|"
    "OPERATIONS|OPERATORS|OPERATOR|SERVICE|SERVICES|DISPOSAL|SWD|SALTWATER|WELL|"
    "PROPERTIES|PROPERTY|INVESTMENTS|INVESTMENT|INVESTORS|ENTERPRISES|ENTERPRISE|"
    "ASSOCIATES|ASSOC|ASSOCIATION|PARTNERS|PARTNERSHIP|VENTURE|VENTURES|GROUP|"
    "HOLDINGS|MANAGEMENT|DEVELOPMENT|ENGINEERING|CONSTRUCTION|CONSULTING|"
    "CONSULTANTS|SUPPLY|EQUIPMENT|TANK|TRUCKING|TRUCK|OILFIELD|PIPELINE|PIPE|"
    "GATHERING|SYSTEMS|INDUSTRIES|INTERNATIONAL|MINERALS|MINERAL|MINING|ROYALTY|"
    "ROYALTIES|LEASING|LEASE|LEASES|RANCH|FARM|FARMS|CATTLE|LAND|BANK|FUND|"
    "PROGRAM|BROTHERS|BROS|SONS|SON|PLUGGING|SALVAGE|WATERFLOOD|REFINING|CHURCH|"
    "CLUB|CAPITAL|FINANCIAL|TECHNOLOGIES|TECHNOLOGY|SOLUTIONS|ACQUISITION|JOINT|"
    "SAVINGS|LOAN|STORES|TOOLS|HOLDING|INSPECTION|CRUDE|ROUSTABOUT|WELDING|RENTAL|RENTALS|MIDSTREAM|HYDROCARBONS|INTERESTS"
)

GOVERNMENT_PATTERN = (
    r"^(CITY|TOWN|COUNTY|STATE) OF\b|\bPUBLIC (WORKS|SCHOOLS?)\b|\bUNIVERSITY\b|"
    r"\bCOMMISSION\b|\bDEPT\b|\bDEPARTMENT\b|\bBUREAU\b|\bFEDERAL DEPOSIT\b|"
    r"\bGEOLOGICAL SURVEY\b|\bMUNICIPAL AUTHORITY\b|\bSCHOOL DISTRICT\b|\bSTATE FUND\b"
)


def tag_entity(name):
    """Return (tag, rule). Rules run in order and the first match wins."""
    key = make_name_key(name)
    if key is None:
        return None, "missing name"
    key = re.sub(r" THE$", "", key)

    # "SMITH JOHN DBA SMITH OIL" is still John Smith, so judge the part before DBA.
    if " DBA " in key:
        tag, rule = tag_entity(key.split(" DBA ")[0])
        return tag, "dba, " + rule

    if re.search(GOVERNMENT_PATTERN, key):
        return "government", "government words"
    # Ends with a legal suffix: "C D H TRUST INC" is a company, not a trust.
    if re.search(rf"\b({LEGAL_WORDS})$", key):
        return "company", "legal suffix"
    if re.search(r"\bBANK\b", key):
        return "company", "bank"
    if re.search(r"\b(TRUST|TRUSTS|TRUSTEES?|TST)\b", key):
        return "trust", "trust words"
    if re.search(r"(?<!REAL )\bESTATE\b|\bRECEIVER(SHIP)?\b", key):
        return "estate", "estate words"
    if re.search(rf"\b({LEGAL_WORDS})\b", key):
        return "company", "legal word inside"
    if re.search(rf"\b({BUSINESS_WORDS})\b", key):
        return "company", "business word"
    # "LANDERS AND MUSGROVE": two surnames only, so a partnership.
    if re.search(r"^\w+ AND \w+$", key):
        return "company", "two surnames"
    if " " not in key or re.search(r"\d", key):
        return "company", "single word or number"
    # "P M C": initials only.
    if re.search(r"^\w( \w)+$", key):
        return "company", "initials only"
    return "individual", "no company words"
