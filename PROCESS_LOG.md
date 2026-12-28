# Process log

This project was built with Claude Code, an AI coding assistant, on 2026-12-28.
The source files were downloaded from the OCC on 2026-12-25.

| Stage | What was done | Problem found | How it was handled |
|---|---|---|---|
| Explore | Profiled columns, formats and missing values | Values looked fine until formats were compared | Replaced digits and letters with placeholders to see each format |
| Clean | Standardized text, states, ZIPs, phones and PO boxes | Canadian postal codes failed the ZIP check | Kept the province and left the US ZIP blank |
| Clean | Validated PO boxes | About 100 held a suite, street or city | Blanked in the clean file; the raw file is unchanged |
| Parse | Split street lines with a regex | Unit letters such as `6402-B` failed at first | Extended the house number pattern |
| Tag | Wrote keyword rules, then improved them | Companies without a legal suffix were tagged as people | Added business words and made rule order explicit |
| Tag | Measured accuracy | A score on the tuning sample is not fair | Labeled a second sample after freezing the rules |
| SQL | Joined wells to operators by name | Shared names added 7,975 extra rows | Reduced operators to one row per name first |
| Report | Built checks, charts and a written report | Hand-typed numbers can go out of date | The notebook writes the report from its results |

## Not done

- The Google Sheets step. `python -m src.make_spreadsheet` creates a workbook with the
  formulas, but it has not been opened in Google Sheets.
- A human check of the 400 labels.
