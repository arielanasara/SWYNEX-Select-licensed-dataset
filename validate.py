#!/usr/bin/env python3
"""Task 01 - provenance + validation for the synthetic gene-expression practice file.
Usage: python3 validate.py        (run from this folder; needs pandas)
Reads input/practice-data.csv (never modified), writes work/, tests/, logs/ and validation-results.csv.
All data here is SYNTHETIC practice data."""
import hashlib, io, sys, pandas as pd
from pathlib import Path
for _f in ("input", "tests", "work", "logs"):
    Path(_f).mkdir(exist_ok=True)

COLS = ["sample_id", "gene_id", "condition", "raw_count", "library_size"]
CONDITIONS = {"control", "comparison"}
SRC = Path("input/practice-data.csv")
log = []

def say(msg):
    print(msg); log.append(msg)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def check(path):
    """Return (dataframe or None, list of problems). Never fills or drops values silently."""
    p = Path(path)
    if not p.exists() or p.stat().st_size == 0:
        return None, ["EMPTY_FILE: no content"]
    df = pd.read_csv(p, dtype=str, keep_default_na=False)
    if list(df.columns) != COLS:
        return None, [f"BAD_HEADER: {list(df.columns)}"]
    if len(df) == 0:
        return None, ["NO_ROWS: header only"]
    errs = []
    for c in COLS:
        n = int((df[c].str.strip() == "").sum())
        if n: errs.append(f"MISSING_VALUE: {n} empty in {c}")
    if df.sample_id.duplicated().any():
        errs.append(f"DUPLICATE_SAMPLE_ID: {df.sample_id[df.sample_id.duplicated()].tolist()}")
    bad = sorted(set(df.condition) - CONDITIONS)
    if bad: errs.append(f"BAD_CONDITION: {bad}")
    for c in ("raw_count", "library_size"):
        num = pd.to_numeric(df[c], errors="coerce")
        df[c] = num
        if num.isna().any() and not any(e.startswith("MISSING_VALUE") and c in e for e in errs):
            errs.append(f"NON_NUMERIC: {c}")
    if df.raw_count.notna().all() and df.library_size.notna().all():
        if (df.raw_count < 0).any(): errs.append(f"NEGATIVE_COUNT: {int((df.raw_count<0).sum())} row(s)")
        if (df.library_size <= 0).any(): errs.append(f"NONPOSITIVE_LIBRARY: {int((df.library_size<=0).sum())} row(s)")
        if (df.raw_count > df.library_size).any(): errs.append(f"COUNT_GT_LIBRARY: {int((df.raw_count>df.library_size).sum())} row(s)")
    return df, errs

# ---------- build synthetic negative-test inputs (labelled SYNTHETIC) ----------
Path("tests").mkdir(exist_ok=True)
Path("tests/SYNTHETIC_empty.csv").write_text("")
Path("tests/SYNTHETIC_header_only.csv").write_text(",".join(COLS) + "\n")
src = pd.read_csv(SRC, dtype=str)
v = src.copy(); v.loc[0, "raw_count"] = "-5"; v.to_csv("tests/SYNTHETIC_negative_count.csv", index=False)
v = src.copy(); v.loc[1, "library_size"] = ""; v.to_csv("tests/SYNTHETIC_missing_library.csv", index=False)
v = src.copy(); v.loc[2, "sample_id"] = v.loc[0, "sample_id"]; v.to_csv("tests/SYNTHETIC_duplicate_id.csv", index=False)

results = []
def record(tid, case, expected, observed, ok, evidence):
    results.append(dict(test_id=tid, test_case=case, expected=expected, observed=observed,
                        pass_fail="PASS" if ok else "FAIL", evidence=evidence))
    say(f"[{'PASS' if ok else 'FAIL'}] {tid} {case}\n   expected: {expected}\n   observed: {observed}\n   evidence: {evidence}")

# ---------- T01 normal ----------
df, errs = check(SRC)
h = sha(SRC)
ok = df is not None and not errs and len(df) == 160 and df.gene_id.nunique() == 8
record("T01", "Normal input (original supplied file)",
       "160 rows, 5 columns, 0 problems, 160 unique sample_id, 8 genes",
       f"{len(df)} rows, {df.shape[1]} columns, problems={errs}, unique ids={df.sample_id.nunique()}, genes={df.gene_id.nunique()}",
       ok, f"SHA-256 {h}; work/qc_report.txt")

# working output: original columns untouched + derived columns (CPM) ; original file is never edited
w = df.copy()
w["cpm"] = (w.raw_count / w.library_size * 1e6).round(2)
w["qc_flag"] = "OK"
w.to_csv("work/practice-data_working.csv", index=False)
Path("work/qc_report.txt").write_text(
    f"source: {SRC}\nsha256: {h}\nrows: {len(df)}\nconditions: {df.condition.value_counts().to_dict()}\n"
    f"raw_count min/median/max: {int(df.raw_count.min())}/{df.raw_count.median()}/{int(df.raw_count.max())}\n"
    f"library_size min/median/max: {int(df.library_size.min())}/{df.library_size.median()}/{int(df.library_size.max())}\n"
    f"missing cells: {int(df[COLS].isna().sum().sum())}\nduplicates: {int(df.duplicated().sum())}\n")

# ---------- T02 missing / empty input ----------
d1, e1 = check("tests/SYNTHETIC_empty.csv")
d2, e2 = check("tests/SYNTHETIC_header_only.csv")
d3, e3 = check("tests/SYNTHETIC_missing_library.csv")
ok = (d1 is None and e1[0].startswith("EMPTY")) and (d2 is None and e2[0].startswith("NO_ROWS")) and any(e.startswith("MISSING_VALUE") for e in e3)
record("T02", "Missing or empty input",
       "Empty file and header-only file rejected with a clear message; blank library_size flagged, not filled",
       f"empty -> {e1}; header-only -> {e2}; blank cell -> {e3}", ok,
       "tests/SYNTHETIC_empty.csv, SYNTHETIC_header_only.csv, SYNTHETIC_missing_library.csv")

# ---------- T03 constraint violation ----------
_, e = check("tests/SYNTHETIC_negative_count.csv")
ok = any(x.startswith("NEGATIVE_COUNT") for x in e)
record("T03", "Constraint violation: negative raw_count",
       "Flagged NEGATIVE_COUNT (raw_count must be >= 0)", f"{e}", ok, "tests/SYNTHETIC_negative_count.csv")

# ---------- T04 duplicate id ----------
_, e = check("tests/SYNTHETIC_duplicate_id.csv")
ok = any(x.startswith("DUPLICATE_SAMPLE_ID") for x in e)
record("T04", "Constraint violation: duplicate sample_id",
       "Flagged DUPLICATE_SAMPLE_ID (ids must be unique)", f"{e}", ok, "tests/SYNTHETIC_duplicate_id.csv")

# ---------- T05 provenance integrity + CPM spot check ----------
r = w.iloc[0]
manual = round(3707 / 396066 * 1e6, 2)
EXPECTED_SHA = "9d2e5ee3c655d258f3e030ef04359aa374d06d8130924bfdba613a755d16c9b8"  # hash of the supplied file
same = sha(SRC) == h == EXPECTED_SHA
ok = same and r.cpm == manual and len(w) == len(df)
record("T05", "Provenance integrity and CPM spot check",
       f"Input hash unchanged after run; SAMPLE-0001 CPM = 3707/396066*1e6 = {manual}; working rows = input rows",
       f"hash unchanged={same}; working CPM={r.cpm}; rows {len(w)}/{len(df)}", ok, "work/practice-data_working.csv row 1")

pd.DataFrame(results).to_csv("validation-results.csv", index=False)
Path("logs/validation_log.txt").write_text("\n".join(log) + "\n")
sys.exit(0 if all(r["pass_fail"] == "PASS" for r in results) else 1)
