# Data quality report: Oklahoma oil and gas operators

Source: Oklahoma Corporation Commission public files, downloaded 2026-12-25.
Scope: 13,334 operators and 457,843 well records.

## Summary

Operator numbers are unique, and every state code given is valid. The main gaps are missing
contact names and wells that have no assigned operator.

| Table | Check | Failed | Checked | Failed % |
|---|---|---:|---:|---:|
| operators | Contact name missing | 5,030 | 13,334 | 37.72% |
| operators | Office street missing | 3,055 | 13,334 | 22.91% |
| operators | No street or PO box at all | 8 | 13,334 | 0.06% |
| operators | Phone given but unusable | 102 | 13,331 | 0.77% |
| operators | PO box field holds something else | 101 | 4,588 | 2.20% |
| operators | Street line does not parse | 103 | 10,279 | 1.00% |
| operators | Possible duplicate (same name and ZIP) | 139 | 13,334 | 1.04% |
| operators | ZIP does not fit state | 2 | 13,334 | 0.01% |
| wells | No assigned operator (placeholder) | 202,787 | 457,843 | 44.29% |
| wells | Named operator not in operator list | 16,380 | 255,056 | 6.42% |
| wells | Coordinates missing | 15,307 | 457,843 | 3.34% |
| wells | Coordinates outside Oklahoma | 22 | 442,536 | <0.01% |
| wells | County missing | 1,432 | 457,843 | 0.31% |
| wells | API number repeated | 1 | 457,843 | <0.01% |

## Issues found

- **Contact names:** missing for 5,030 of 13,334 (37.72%) operators.
- **Phones:** 102 of 13,331 (0.77%) are placeholders or incomplete numbers.
- **PO box field:** 101 of 4,588 (2.20%) hold a suite, street or city.
- **Duplicates:** 139 of 13,334 (1.04%) operators share a name and ZIP
  with another record. They were flagged for review, not merged.
- **Wells without an operator:** 202,787 of 457,843 (44.29%) carry a placeholder name.
- **Broken links:** 16,380 of 255,056 (6.42%) wells with a named operator
  do not match the operator list.
- **Coordinates:** 15,307 of 457,843 (3.34%) are missing, and
  22 of 442,536 (<0.01%) fall outside Oklahoma.

## Recurring problems

1. Free-text fields accept anything, so placeholders and misplaced values get in.
2. The wells file identifies operators by name only, so a link depends on spelling.
3. People and companies share one name column with no field to tell them apart.

## Recommendations

1. Require 10 digits for phone numbers and reject placeholders. Leave unknown values blank.
2. Give suite numbers their own field, and accept only box numbers in the PO box field.
3. Store the operator number on every well record, and link on it instead of the name.
4. Add an entity type field that is chosen when an operator registers.
5. Search for the same name and ZIP before creating a new operator.
6. Check that coordinates fall inside Oklahoma when they are entered.

## Limits

- Entity types come from rules based on the name alone. See `notebooks/04_tag.ipynb` for accuracy.
- "Outside Oklahoma" uses a simple rectangle around the state, so some errors near the border are missed.
- The files are a snapshot. The OCC may have corrected records since.
