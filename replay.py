"""Regenerate the S1 File dataset of PMC12755771 from np.random.default_rng(2024).

Paper: "Interpersonal climate and moral conduct in competitive sport: A dual-route model with
serial mediation", PLOS One 2025, 20(12): e0339778. https://doi.org/10.1371/journal.pone.0339778

The supplementary file (pone.0339778.s001.csv, copied here as s1_file.csv) has 1,239 rows and 12
columns. This script regenerates 11 of them, 1,239 x 11 = 13,629 cells, from ONE stream:

    rng = np.random.default_rng(2024)
    scores        = rng.multivariate_normal(MEAN, COV, 1239)        # 7 columns, Table 1 values
    rng.bit_generator.advance(3765)                                  # 3,765 words not identified
    gender        = rng.choice([1, 0], 1239, p=[0.661, 0.339])
    age           = round(rng.normal(20.1, 2.54, 1239), 1)
    years_train   = round(rng.normal(5.93, 2.65, 1239), 1)
    qualification = rng.choice([1, 2, 3], 1239, p=[0.56, 0.37, 0.07])

MEAN, SD and CORR are the means, SDs and correlations printed in the paper's Table 1 (COV =
CORR * outer(SD, SD)). The `id` column is 1..1239 and takes no draws.

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 1239

# --- Table 1 of the paper: means, SDs and the correlation matrix, in the order DL AL EO TO MD PB AB
SCORES = ["democratic", "autocratic", "ego", "task", "disengage", "prosocial", "antisocial"]
MEAN = np.array([3.94, 1.87, 1.77, 3.10, 3.17, 3.93, 1.56])
SD = np.array([0.95, 0.84, 0.80, 0.75, 1.10, 0.85, 0.67])
CORR = np.array([
    [1.00, -0.38, -0.21, 0.53, -0.19, 0.52, -0.31],
    [-0.38, 1.00, 0.27, -0.22, 0.38, -0.29, 0.51],
    [-0.21, 0.27, 1.00, -0.15, 0.34, -0.24, 0.28],
    [0.53, -0.22, -0.15, 1.00, -0.13, 0.58, -0.26],
    [-0.19, 0.38, 0.34, -0.13, 1.00, -0.21, 0.44],
    [0.52, -0.29, -0.24, 0.58, -0.21, 1.00, -0.25],
    [-0.31, 0.51, 0.28, -0.26, 0.44, -0.25, 1.00],
])
COV = CORR * np.outer(SD, SD)
GAP_WORDS = 3765          # 64-bit words between the end of the score block and the gender block

# --- the generating recipe -------------------------------------------------------------------
rng = np.random.default_rng(2024)
scores = rng.multivariate_normal(MEAN, COV, N)           # 1239 x 7
rng.bit_generator.advance(GAP_WORDS)                     # draws not identified (see README)
gen = {
    "gender": rng.choice([1, 0], N, p=[0.661, 0.339]),
    "age": rng.normal(20.1, 2.54, N),
    "years_train": rng.normal(5.93, 2.65, N),
    "qualification": rng.choice([1, 2, 3], N, p=[0.56, 0.37, 0.07]),
}
for j, name in enumerate(SCORES):
    gen[name] = scores[:, j]

# --- compare with the published file ---------------------------------------------------------
COLUMNS = ["gender", "age", "years_train", "qualification"] + SCORES   # file order after id
TEXT = {"gender", "qualification"}          # categorical codes: compared as text
ONE_DECIMAL = {"age", "years_train"}        # printed with 1 decimal: compared as rounded text
FLOAT_TOL = 1e-9                            # scores are printed with ~16 digits; LAPACK rounding ~1e-14

rows = list(csv.DictReader(open(HERE / "s1_file.csv", encoding="utf-8")))
assert len(rows) == N
out, ok, bad = [], {c: 0 for c in COLUMNS}, {c: 0 for c in COLUMNS}
exact = {c: 0 for c in SCORES}
maxdiff = {c: 0.0 for c in SCORES}
for i, r in enumerate(rows):
    rec = {"id": r["id"]}
    for c in COLUMNS:
        pub, g = r[c], gen[c][i]
        if c in TEXT:
            good = pub == str(int(g))
            rec[f"{c}_published"], rec[f"{c}_generated"], rec[f"{c}_diff"] = pub, str(int(g)), ""
        else:
            d = float(pub) - float(g)
            good = (pub == f"{float(g):.1f}") if c in ONE_DECIMAL else abs(d) <= FLOAT_TOL
            if c in maxdiff:
                maxdiff[c] = max(maxdiff[c], abs(d))
                exact[c] += d == 0
            rec[f"{c}_published"], rec[f"{c}_generated"] = pub, repr(float(g))
            rec[f"{c}_diff"] = "0" if d == 0 else f"{d:.2e}"
        ok[c] += good
        bad[c] += not good
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for c in COLUMNS:
    extra = ""
    if c in maxdiff:
        extra = f"  (bit-identical in {exact[c]}; largest |diff| {maxdiff[c]:.1e})"
    print(f"{c}: {ok[c]} of {N} cells reproduced{extra}")
total_ok, total = sum(ok.values()), N * len(COLUMNS)
print(f"\n{total_ok} of {total} cells reproduced.")
sys.exit(0 if total_ok == total else 1)
