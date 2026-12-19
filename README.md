# Task 01 - Select Licensed Dataset (Data Provenance)

Simulated gene expression project

**Writed by Ariel Raka Anasara**



## Inside

|Path|Purpose|
|-|-|
|`data\_provenance.md`|Required deliverable: source, licence status, fields, profile, workflow|
|`input/`|Original `practice-data.csv` and `data-dictionary.csv` (unchanged)|
|`work/practice-data\_working.csv`|Working output: original columns + `cpm` + `qc\_flag`|
|`work/qc\_report.txt`|Hash, counts and ranges|
|`validation-results.csv`|Completed validation template (T01-T05, expected / observed / evidence)|
|`logs/validation\_log.txt`|Console log of the test run|
|`tests/SYNTHETIC\_\*.csv`|Labelled synthetic inputs for the negative tests|
|`validate.py`|The script that runs everything|

## How to reproduce

1. Python 3 with pandas installed (`pip install pandas`).
2. From this folder run `python3 validate.py`.
3. Expect 5 PASS lines and exit code 0. Results are rewritten into `validation-results.csv`, `logs/` and `work/`.

## Tools and steps

Python 3 + pandas. Steps: save a working copy -> record the SHA-256 -> check schema, blanks, duplicates, allowed conditions and numeric ranges -> add `cpm` and `qc\_flag` in the working copy -> run five tests -> write the evidence.

## Validation summary

|ID|Case|Result|
|-|-|-|
|T01|Normal original file|PASS|
|T02|Empty file, header-only file, blank cell|PASS|
|T03|Negative raw\_count|PASS|
|T04|Duplicate sample\_id|PASS|
|T05|Hash unchanged, CPM hand-check, row count|PASS|

## Assumptions

* raw\_count must be a whole number >= 0; library\_size > 0; raw\_count <= library\_size.
* condition is one of `control` or `comparison` (the values seen in the file).
* sample\_id is unique per row; ids are text.
* Missing values are flagged, never filled.

## Limitations

* Synthetic data: no biological meaning; results must not be read as experimental or clinical evidence.
* Each sample\_id appears once, paired with a single gene, so this is a long table and not a gene-by-sample matrix. Per-sample normalisation across genes and differential expression are not valid on it.
* CPM is a simple scaling for illustration; it is not DESeq2/edgeR normalisation.
* The supplied files give no formal licence name; see `data\_provenance.md` section 2.
* Tests T02-T04 use small synthetic edits made for this task; they are not part of the supplied data.

## Safety and hygiene

No passwords, keys, real records or confidential files. Local run only.

