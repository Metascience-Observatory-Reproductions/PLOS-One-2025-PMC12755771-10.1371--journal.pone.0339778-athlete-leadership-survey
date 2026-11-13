"""Consistency checks on the S1 File of PMC12755771 that need no random-number generator.

Compares the dataset (s1_file.csv) with the numbers the paper prints: Table 1 (means, SDs,
correlations), the Methods' sample description, the scales' response ranges, and the regression
Tables 2-7. Needs numpy only.   Run:  python checks.py
"""

import csv
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "s1_file.csv", encoding="utf-8")))
D = {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}
n = len(rows)
SC = ["democratic", "autocratic", "ego", "task", "disengage", "prosocial", "antisocial"]
LAB = {"democratic": "DL", "autocratic": "AL", "ego": "EO", "task": "TO", "disengage": "MD",
       "prosocial": "PB", "antisocial": "AB"}

# Table 1 as printed (order DL AL EO TO MD PB AB)
T1_MEAN = [3.94, 1.87, 1.77, 3.10, 3.17, 3.93, 1.56]
T1_SD = [0.95, 0.84, 0.80, 0.75, 1.10, 0.85, 0.67]
T1_R = {(1, 0): -.38, (2, 0): -.21, (2, 1): .27, (3, 0): .53, (3, 1): -.22, (3, 2): -.15,
        (4, 0): -.19, (4, 1): .38, (4, 2): .34, (4, 3): -.13, (5, 0): .52, (5, 1): -.29,
        (5, 2): -.24, (5, 3): .58, (5, 4): -.21, (6, 0): -.31, (6, 1): .51, (6, 2): .28,
        (6, 3): -.26, (6, 4): .44, (6, 5): -.25}

print(f"rows: {n}\n")

# 1. Table 1 against the dataset's own statistics -----------------------------------------------
print("1. Table 1 against the dataset's own means, SDs and correlations")
m_ok = sum(round(D[c].mean(), 2) == t for c, t in zip(SC, T1_MEAN))
s_ok = sum(round(D[c].std(ddof=1), 2) == t for c, t in zip(SC, T1_SD))
C = np.corrcoef([D[c] for c in SC])
r_ok = sum(round(C[i, j], 2) == t for (i, j), t in T1_R.items())
print(f"   means that round to Table 1: {m_ok} of 7; SDs: {s_ok} of 7; correlations: {r_ok} of 21")
for c, t in zip(SC, T1_MEAN):
    print(f"   {LAB[c]} mean: Table 1 {t:.2f}, dataset {D[c].mean():.3f}")
dr = [abs(C[i, j] - t) for (i, j), t in T1_R.items()]
print(f"   correlations: largest |dataset - Table 1| = {max(dr):.2f}, median {np.median(dr):.3f}")

# 2. sample description in Methods 3.1 ---------------------------------------------------------
print("\n2. Methods 3.1 sample description against the dataset")
print(f"   age: text 20.10 (SD 2.54); dataset {D['age'].mean():.2f} (SD {D['age'].std(ddof=1):.2f})")
print(f"   years of training: text 5.93 (SD 2.65); dataset {D['years_train'].mean():.2f} "
      f"(SD {D['years_train'].std(ddof=1):.2f})")
g1 = int((D['gender'] == 1).sum())
print(f"   gender (1 = male): text 819 male (66.1%), 420 female; dataset {g1} male "
      f"({100 * g1 / n:.1f}%), {n - g1} female")
q = [int((D['qualification'] == k).sum()) for k in (1, 2, 3)]
print(f"   qualification 1/2/3: text 693 / 460 / 86 (55.9 / 37.1 / 6.9%); dataset {q[0]} / {q[1]} / {q[2]} "
      f"({100 * q[0] / n:.1f} / {100 * q[1] / n:.1f} / {100 * q[2] / n:.1f}%)")

# 3. response ranges ----------------------------------------------------------------------------
print("\n3. Scale scores outside the instrument's response range (Methods 3.2)")
RANGE = {"democratic": (1, 5), "autocratic": (1, 5), "ego": (0, 4), "task": (0, 4),
         "disengage": (1, 7), "prosocial": (1, 5), "antisocial": (1, 5)}
tot = 0
for c, (lo, hi) in RANGE.items():
    below, above = int((D[c] < lo).sum()), int((D[c] > hi).sum())
    tot += below + above
    print(f"   {LAB[c]} ({lo}-{hi}): {below} below, {above} above; dataset range "
          f"{D[c].min():.2f} to {D[c].max():.2f}")
out_rows = int(np.any([(D[c] < lo) | (D[c] > hi) for c, (lo, hi) in RANGE.items()], axis=0).sum())
print(f"   {tot} scores in {out_rows} of {n} rows are outside their range")

# 4. granularity of mean scores -----------------------------------------------------------------
print("\n4. Scores that are multiples of 1/k for the item counts k in Methods 3.2")
K = {"democratic": 5, "autocratic": 5, "ego": 6, "task": 7, "disengage": 8}
for c, k in K.items():
    hit = int(np.sum(np.abs(D[c] * k - np.round(D[c] * k)) < 1e-6))
    print(f"   {LAB[c]} (mean of {k} items, steps of 1/{k}): {hit} of {n}")
dec = max(len(r[c].split('.')[-1]) for r in rows for c in SC)
print(f"   scores are printed with up to {dec} decimals; age and years of training with 1")

# 5. age and years of training ------------------------------------------------------------------
print("\n5. Age and years of training")
print(f"   age: min {D['age'].min()}, max {D['age'].max()}; under 18: {int((D['age'] < 18).sum())}; "
      f"under 14: {int((D['age'] < 14).sum())}")
print(f"   years of training: min {D['years_train'].min()}, negative: {int((D['years_train'] < 0).sum())}, "
      f"more than age: {int((D['years_train'] > D['age']).sum())}")

# 6. regression tables --------------------------------------------------------------------------
CTRL = ["gender", "age", "years_train", "qualification"]


def reg(y, xs):
    X = np.column_stack([np.ones(n)] + [D[c] for c in CTRL + xs])
    yv = D[y]
    b = np.linalg.lstsq(X, yv, rcond=None)[0]
    r = yv - X @ b
    k = X.shape[1]
    se = np.sqrt(np.diag(r @ r / (n - k) * np.linalg.inv(X.T @ X)))
    beta = b[1:] * X[:, 1:].std(0, ddof=1) / yv.std(ddof=1)
    r2 = 1 - r @ r / ((yv - yv.mean()) ** 2).sum()
    F = (r2 / (k - 1)) / ((1 - r2) / (n - k))
    return beta[len(CTRL):], (b / se)[1 + len(CTRL):], r2, F


# (table, outcome, predictors, published beta, published t, published R2, published F)
PUB = [
    ("T2", "prosocial", ["democratic"], [.52], [21.60], .28, 94.88),
    ("T2", "antisocial", ["democratic"], [-.32], [-11.73], .11, 29.94),
    ("T3", "prosocial", ["autocratic"], [-.30], [-10.80], .09, 24.61),
    ("T3", "antisocial", ["autocratic"], [.51], [20.75], .27, 89.10),
    ("T4", "ego", ["democratic"], [-.21], [-7.70], .05, 12.29),
    ("T4", "disengage", ["ego", "democratic"], [.31, -.13], [11.29, -4.93], .14, 33.74),
    ("T4", "prosocial", ["ego", "disengage", "democratic"], [-.11, -.08, .48], [-4.12, -3.24, 19.65], .30, 75.80),
    ("T4", "antisocial", ["ego", "disengage", "democratic"], [.11, .36, -.22], [4.35, 13.47, -8.74], .27, 63.68),
    ("T5", "task", ["democratic"], [.53], [21.66], .28, 94.03),
    ("T5", "disengage", ["task", "democratic"], [-.04, -.18], [-1.17, -5.48], .05, 11.58),
    ("T5", "prosocial", ["task", "disengage", "democratic"], [.42, -.10, .28], [16.24, -4.63, 10.98], .42, 125.55),
    ("T5", "antisocial", ["task", "disengage", "democratic"], [-.11, .39, -.18], [-3.87, 15.39, -6.20], .26, 62.93),
    ("T6", "ego", ["autocratic"], [-.22], [-8.06], .05, 13.21),
    ("T6", "disengage", ["ego", "autocratic"], [-.05, .37], [-1.88, 13.55], .16, 37.95),
    ("T6", "prosocial", ["ego", "disengage", "autocratic"], [.53, -.09, -.14], [23.12, -3.72, -5.72], .38, 105.96),
    ("T6", "antisocial", ["ego", "disengage", "autocratic"], [-.14, .28, .37], [-5.84, 11.20, 14.66], .35, 96.11),
    ("T7", "ego", ["autocratic"], [.27], [9.75], .07, 19.46),
    ("T7", "disengage", ["ego", "autocratic"], [.25, .31], [9.57, 11.73], .21, 55.30),
    ("T7", "prosocial", ["ego", "disengage", "autocratic"], [-.15, -.08, -.23], [-5.23, -2.66, -7.72], .12, 25.01),
    ("T7", "antisocial", ["ego", "disengage", "autocratic"], [.09, .26, .38], [3.62, 10.07, 15.13], .34, 91.61),
]
print("\n6. Regression Tables 2-7 recomputed from the dataset (OLS with the four control variables)")
print("   columns: table, outcome | published beta (recomputed) | published R2 (recomputed) | published F (recomputed)")
agg = {}
for tb, y, xs, pb, pt, pr2, pF in PUB:
    beta, t, r2, F = reg(y, xs)
    s = "; ".join(f"{LAB[x]} {a:+.2f} ({b:+.2f})" for x, a, b in zip(xs, pb, beta))
    print(f"   {tb} {LAB[y]}: {s} | R2 {pr2:.2f} ({r2:.2f}) | F {pF:.2f} ({F:.2f})")
    a = agg.setdefault(tb, [0, 0, 0, 0, 0, 0])
    a[0] += sum(abs(p - r) <= 0.005 + 1e-9 for p, r in zip(pb, beta)); a[1] += len(pb)
    a[2] += abs(pr2 - r2) <= 0.005 + 1e-9
    a[3] += abs(pF - F) <= 0.005 + 1e-9
    a[4] += sum(abs(p - r) <= 0.05 for p, r in zip(pt, t))
    a[5] += 1
print("   per table: standardised betas matching to 2 decimals / R2 matching / F matching / t within 0.05")
for tb, a in agg.items():
    print(f"   {tb}: beta {a[0]} of {a[1]}; R2 {a[2]} of {a[5]}; F {a[3]} of {a[5]}; t {a[4]} of {a[1]}")

# 7. Tables 6 and 7 describe the same models -------------------------------------------------------
print("\n7. Tables 6 and 7 list the same outcomes and predictors (EO, MD, PB, AB on AL) with different coefficients")
for (_, y, xs, b6, t6, _, F6), (_, _, _, b7, t7, _, F7) in zip(PUB[12:16], PUB[16:20]):
    s = "; ".join(f"{LAB[x]} {a:+.2f} vs {b:+.2f}" for x, a, b in zip(xs, b6, b7))
    print(f"   {LAB[y]}: beta {s}; F {F6:.2f} vs {F7:.2f}")
print(f"   dataset: r(AL, EO) = {C[1, 2]:+.2f}  (Table 1: +0.27)")
