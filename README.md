# Oklahoma Operator Data Quality

Cleaning, tagging and checking 13,334 oil and gas operator records, then linking them to
457,843 wells. The data is public and comes from the Oklahoma Corporation Commission (OCC).

## Results

| Measure | Result |
|---|---|
| Phone numbers standardized to 10 digits | 13,229 of 13,331 (102 unusable) |
| Street lines parsed | 10,176 of 10,279 (99.0%) |
| Entity tagging accuracy, simple rules | 194 of 200 (97.0%) |
| Entity tagging accuracy, improved rules | 200 of 200 (95% interval: 98.1% to 100%) |
| Possible duplicate operators flagged | 139 rows in 68 groups |
| Wells with a placeholder instead of an operator | 202,787 of 457,843 (44.3%) |
| Named wells whose operator is not in the operator list | 16,380 of 255,056 (6.4%) |

Accuracy was measured on 200 random records labeled after the rules were frozen.
See [Limits](#limits) before relying on it.

The full findings and recommendations are in the
[data quality report](reports/data_quality_report.md).

## 1. Cleaning

Each function handles one value, so it can be tested alone. This one rejects placeholders
and incomplete phone numbers:

```python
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
```

| Input | Output |
|---|---|
| `(405) 555-1234` | `4055551234` |
| `(918) 000-0000` | blank (placeholder) |
| `5551234` | blank (no area code) |

Every step records how many rows it changed. From [cleaning_log.csv](reports/cleaning_log.csv):

| Column | Rows changed | Rows blanked |
|---|---:|---:|
| Company_Name | 111 | 0 |
| Office_Zip | 5,579 | 27 |
| Operator_Phone | 13,229 | 102 |
| POBox | 3,042 | 101 |

The blanked ZIPs are Canadian postal codes. The blanked PO boxes held something else, such as
a suite number.

## 2. Parsing

```python
parse_street("6402-B N EXAMPLE AVE STE 200")
```

```text
{'address_type': 'street',
 'street_number': '6402-B',
 'street_direction': 'N',
 'street_name': 'EXAMPLE AVE',
 'unit': 'STE 200'}
```

People's names are stored last name first, so they are split into last, first, middle and
suffix. As a check, the parsed last name appears in the separate contact name field for
1,429 of 1,532 people (93.3%).

## 3. Tagging

Rules run in order, and the first match wins. Order matters: a name ending in `INC` is a
company even if it contains `TRUST`. Shortened from [src/cleaning.py](src/cleaning.py):

```python
if re.search(GOVERNMENT_PATTERN, key):
    return "government", "government words"
if re.search(rf"\b({LEGAL_WORDS})$", key):
    return "company", "legal suffix"
if re.search(r"\bBANK\b", key):
    return "company", "bank"
if re.search(r"\b(TRUST|TRUSTS|TRUSTEES?|TST)\b", key):
    return "trust", "trust words"
if re.search(r"(?<!REAL )\bESTATE\b|\bRECEIVER(SHIP)?\b", key):
    return "estate", "estate words"
```

![Operators by entity type](reports/entity_types.png)

| Method | Holdout accuracy |
|---|---:|
| Simple keyword rules | 97.0% |
| TF-IDF and logistic regression, trained on 200 labels | 98.5% |
| Improved rules | 100.0% |

## 4. SQL checks

The wells file has no operator number, so wells are linked by a simplified name. Some names
belong to several operator numbers, and a direct join would add 7,975 extra rows. The query
therefore uses each name once:

```sql
WITH names AS (SELECT DISTINCT name_key FROM operators)
SELECT CASE
           WHEN wells.OPERATOR = 'OTC/OCC NOT ASSIGNED' THEN 'placeholder: not assigned'
           WHEN wells.OPERATOR = 'STATE FUND PLUGGING' THEN 'placeholder: state fund plugging'
           WHEN names.name_key IS NULL THEN 'operator not in operator list'
           ELSE 'operator found'
       END AS link_status,
       COUNT(*) AS wells,
       SUM(wells.WELLSTATUS = 'AC') AS active_wells
FROM wells
LEFT JOIN names ON names.name_key = wells.name_key
GROUP BY link_status
ORDER BY wells DESC;
```

| Link status | Wells | Active wells |
|---|---:|---:|
| operator found | 238,676 | 124,228 |
| placeholder: not assigned | 198,638 | 4,761 |
| operator not in operator list | 16,380 | 89 |
| placeholder: state fund plugging | 4,149 | 29 |

Most unlinked wells are not active, so the 4,879 active ones are the place to start.
Another 375 active wells belong to operators with no open record. All queries are in
[sql/queries.sql](sql/queries.sql).

![Top 10 counties by active wells](reports/top_counties.png)

## 5. Missing values

![Missing values after cleaning](reports/missing_values.png)

A missing street is often fine, because many operators use a PO box. Only 8 operators have
no street or PO box at all. Of the 5,030 missing contact names, 32 belong to operators with
an open status.

## How to run

```bash
git clone https://github.com/Ljaycaro/ok-operator-data-quality.git
cd ok-operator-data-quality
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./download_data.sh
python -m unittest
jupyter lab
```

Run the notebooks in order, 01 to 06. The label file is not published, so the accuracy cells
in notebook 04 need your own `data/labels/entity_labels.csv` with the columns `Operator_No`,
`sample` (`development` or `holdout`) and `label`. To continue without it, skip those cells
and run the last code cell, which saves the tagged file.

| Path | Contents |
|---|---|
| `notebooks/` | The six stages: explore, clean, parse, tag, SQL, report |
| `src/` | Settings, cleaning functions and a practice spreadsheet script |
| `tests/` | Unit tests for the cleaning functions |
| `sql/` | Named SQL queries |
| `reports/` | Data quality report, logs and charts |

Tools: Python, pandas, scikit-learn, matplotlib, SQLite, Jupyter.

## Limits

- **AI assistance.** This project was built with Claude Code. The assistant wrote the code and
  also assigned the 400 accuracy labels, so the labels are not an independent human check.
- **Tagging is not perfect.** `BAKER HUGHES`, for example, is wrongly tagged as an individual.
- **Rare types are barely tested.** The holdout has one trust, one estate and no government record.
- **Name matching is approximate.** Different operators can share a name.
- **The data is a snapshot** downloaded on 2026-12-25. New downloads will give different numbers.

## Data and privacy

Source: [OCC oil and gas data files](https://oklahoma.gov/occ/divisions/oil-gas/oil-gas-data).
Some operators are individuals, so no data files are published here. The notebooks show only
counts and company records.
