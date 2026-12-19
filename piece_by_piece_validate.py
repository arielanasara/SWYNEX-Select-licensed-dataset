import pandas as pd

COLS = ["sample_id", "gene_id", "condition", "raw_count", "library_size"]
CONDITIONS = {"control", "comparison"}

df = pd.read_csv("input/practice-data.csv", dtype=str, keep_default_na=False)
print(df.shape)   # expect (160, 5)

def check(df):
    errs = []
    if list(df.columns) != COLS:
        return ["BAD_HEADER"]
    if len(df) == 0:
        return ["NO_ROWS"]
    if df.sample_id.duplicated().any():
        errs.append("DUPLICATE_SAMPLE_ID")
    if not set(df.condition) <= CONDITIONS:
        errs.append("BAD_CONDITION")
    raw = pd.to_numeric(df.raw_count, errors="coerce")
    lib = pd.to_numeric(df.library_size, errors="coerce")
    if raw.isna().any() or lib.isna().any():
        errs.append("MISSING_OR_NON_NUMERIC")
    elif (raw < 0).any():
        errs.append("NEGATIVE_COUNT")
    return errs

print(check(df))   # expect []

import hashlib
h = hashlib.sha256(open("input/practice-data.csv", "rb").read()).hexdigest()
print(h)

bad = df.copy()
bad.loc[0, "raw_count"] = "-5"
bad.to_csv("tests/SYNTHETIC_negative_count.csv", index=False)
print(check(bad))   # expect ['NEGATIVE_COUNT']

results = []
results.append({"test_id": "T03", "test_case": "Negative raw_count",
                "expected": "Flagged NEGATIVE_COUNT",
                "observed": str(check(bad)),
                "pass_fail": "PASS" if "NEGATIVE_COUNT" in check(bad) else "FAIL",
                "evidence": "tests/SYNTHETIC_negative_count.csv"})
pd.DataFrame(results).to_csv("validation-results.csv", index=False)

mkdir
