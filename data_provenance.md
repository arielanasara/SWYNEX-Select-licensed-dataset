# Data Provenance (required deliverable)

**Task 01 - Select licensed dataset | Bioinformatics Internship (simulated gene expression project)
All data is SYNTHETIC / fictional practice data. Not real experimental or clinical evidence.**

## 1\. Selected dataset

|Item|Value|
|-|-|
|File|`practice-data.csv` (copy kept untouched in `input/`)|
|Supplied by|Swynex curriculum V2, Task 01 project files (task brief, learning guide, checklist)|
|Nature|Fictional synthetic counts for a simulated project; not a real client engagement|
|Records / fields|160 rows, 5 fields: sample\_id, gene\_id, condition, raw\_count, library\_size|
|SHA-256|9d2e5ee3c655d258f3e030ef04359aa374d06d8130924bfdba613a755d16c9b8|
|Companion file|`data-dictionary.csv` (field meanings)|

## 2\. Licence and permitted use

* The supplied materials do **not** name a formal open licence (e.g. CC0, CC-BY) for the file.
* What they do state: the inputs are synthetic practice data, and the brief requires "synthetic or licensed inputs only".
* Basis for use: provided by the programme as educational practice input. I treated it as **synthetic, educational use only** and did not add any outside data. No licence text was invented.
* Open item: if a reviewer needs a formal licence statement, ask the programme (support@swynex.com) to confirm the terms.

## 3\. Field-level provenance (from data-dictionary.csv)

|Field|Example|Meaning / unit|Handling|
|-|-|-|-|
|sample\_id|SAMPLE-0001|Synthetic identifier|Kept as text, unique per row|
|gene\_id|GENE-001|Synthetic identifier|Kept as text, 8 distinct genes|
|condition|comparison|Fictional condition|Only `control` / `comparison` allowed|
|raw\_count|3707|Raw count, fictional|Integer, >= 0|
|library\_size|396066|Library size, fictional|Integer, > 0|

## 4.input (observed)

* 160 rows, 0 missing cells, 0 duplicate rows, 160 unique sample\_id (SAMPLE-0001 to SAMPLE-0160).
* 8 genes x 20 rows each. Conditions: control 85, comparison 75.
* raw\_count: min 45, median 2456.5, max 4928. library\_size: min 101,710, median 322,076.5, max 496,988.
* No row has raw\_count above library\_size.

## 5\. Original-to-output workflow


input/practice-data.csv (original, never edited, hash recorded)
        |  validate.py  : schema, missing, duplicate, range and condition checks
        v
work/practice-data\_working.csv  = original 5 columns unchanged + cpm + qc\_flag
work/qc\_report.txt              = hash, row counts, ranges
validation-results.csv + logs/validation\_log.txt = tests T01-T05
tests/SYNTHETIC\_\*.csv           = labelled synthetic negative-test inputs


Changes made to the data: **none to existing values.** Two derived columns were added in the working copy only:
`cpm = raw\_count / library\_size x 1,000,000` (rounded to 2 decimals) and `qc\_flag` (all OK). Nothing was dropped, filled or replaced.

