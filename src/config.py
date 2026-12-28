"""Paths, column names and lookup lists used by every notebook."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
LABELS = ROOT / "data" / "labels"
REPORTS = ROOT / "reports"
SQL = ROOT / "sql"

OPERATOR_FILE = RAW / "operator-list.xlsx"
OPERATOR_DICTIONARY = RAW / "operator-data-dictionary.xlsx"
WELLS_FILE = RAW / "rbdms-wells.csv"
OPERATORS_CLEAN = CLEAN / "operators_clean.csv"
OPERATORS_PARSED = CLEAN / "operators_parsed.csv"
OPERATORS_TAGGED = CLEAN / "operators_tagged.csv"
DATABASE = CLEAN / "occ.db"

# Operator list columns
COL_ID = "Operator_No"
COL_NAME = "Company_Name"
COL_CONTACT = "Contact_Name"
COL_STATUS = "Operator_Status"
COL_PHONE = "Operator_Phone"
STREET_COLUMNS = ["Office_Street", "Alt_Street"]
CITY_COLUMNS = ["Office_City", "Alt_City"]
STATE_COLUMNS = ["Office_State", "Alt_State"]
ZIP_COLUMNS = ["Office_Zip", "Alt_Zip"]
COL_POBOX = "POBox"

# Wells file columns we need (the file has 23)
WELL_COLUMNS = ["API", "WELL_NAME", "WELL_NUM", "OPERATOR", "WELLSTATUS",
                "WELLTYPE", "SH_LAT", "SH_LON", "COUNTY"]

US_STATES = set(
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN "
    "MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA "
    "WV WI WY".split()
)
CANADIAN_PROVINCES = set("AB BC MB NB NL NS NT NU ON PE QC SK YT".split())

# The first digit of a ZIP code tells you the region it belongs to.
ZIP_FIRST_DIGIT_STATES = {
    "0": set("CT MA ME NH NJ RI VT NY".split()),
    "1": set("DE NY PA".split()),
    "2": set("DC MD NC SC VA WV".split()),
    "3": set("AL FL GA MS TN".split()),
    "4": set("IN KY MI OH".split()),
    "5": set("IA MN MT ND SD WI DC".split()),
    "6": set("IL KS MO NE".split()),
    "7": set("AR LA OK TX".split()),
    "8": set("AZ CO ID NM NV UT WY TX".split()),
    "9": set("AK CA HI OR WA".split()),
}
