"""Make a practice workbook for Google Sheets from 300 company records.

Run from the project root:  python -m src.make_spreadsheet
The output goes to data/clean/, which git ignores.
"""

import pandas as pd
from openpyxl import Workbook

from src.config import CLEAN, OPERATORS_TAGGED, OPERATOR_FILE

HEADERS = ["Operator_No", "Company_Name", "Office_City", "Office_State", "Office_Zip",
           "Name trimmed", "City proper case", "ZIP5", "State name", "Times name appears"]
STATE_NAMES = {"OK": "Oklahoma", "TX": "Texas", "CO": "Colorado", "KS": "Kansas",
               "CA": "California", "AR": "Arkansas", "LA": "Louisiana", "MO": "Missouri"}


def main():
    raw = pd.read_excel(OPERATOR_FILE, dtype=str)
    tagged = pd.read_csv(OPERATORS_TAGGED, dtype=str)
    company_ids = tagged.loc[tagged["entity_type"] == "company", "Operator_No"]
    companies = raw[raw["Operator_No"].isin(company_ids)]
    sample = companies.sample(300, random_state=7)[HEADERS[:5]].fillna("")

    book = Workbook()
    sheet = book.active
    sheet.title = "Operators"
    sheet.append(HEADERS)
    for row, record in enumerate(sample.values.tolist(), start=2):
        formulas = [
            f"=TRIM(B{row})",
            f"=PROPER(TRIM(C{row}))",
            f"=LEFT(E{row},5)",
            f'=_xlfn.XLOOKUP(D{row},States!$A$2:$A$9,States!$B$2:$B$9,"Other")',
            f"=COUNTIF($F$2:$F$301,F{row})",
        ]
        sheet.append(record + formulas)
    sheet.freeze_panes = "A2"

    states = book.create_sheet("States")
    states.append(["Code", "Name"])
    for code, name in STATE_NAMES.items():
        states.append([code, name])

    path = CLEAN / "google_sheets_practice.xlsx"
    book.save(path)
    print(f"Saved {path.name}: {len(sample)} company records")


if __name__ == "__main__":
    main()
