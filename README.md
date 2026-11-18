# Reproducing data in "Interpersonal climate and moral conduct in competitive sport: A dual-route model with serial mediation" with a random number generator

**Summary**

- All **13,629 cells** of 11 of the 12 columns of the paper's S1 File (1,239 athletes) are reproduced by one NumPy stream, `np.random.default_rng(2024)`. The twelfth column, `id`, is 1 to 1,239.
- The seven questionnaire scores are one `multivariate_normal` draw whose means, SDs and correlations are the values printed in the paper's **Table 1**. Gender, age, years of training and qualification follow in the same stream.
- The paper presents the file as the "raw dataset used for all statistical analyses" from a survey of 1,239 athletes. It does not mention simulation.
- The file's own statistics do not match Table 1 or the Methods' sample description, which equal the generator's inputs. 916 scores in 535 rows lie outside their questionnaire's response range.

## Paper

Wang Z., Liu T., Hong S., Wang W., Wang F. "Interpersonal climate and moral conduct in competitive sport: A dual-route model with serial mediation." *PLOS One* 2025; 20(12): e0339778, published 31 December 2025. [doi:10.1371/journal.pone.0339778](https://doi.org/10.1371/journal.pone.0339778) · [Europe PMC](https://europepmc.org/article/PMC/PMC12755771).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

**S1 File** (`pone.0339778.s001.csv`, copied here as `s1_file.csv`): "Raw dataset used for all statistical analyses. This file contains participant-level data including demographic variables (gender, age, years of training), coach leadership style scores (democratic, autocratic), psychological mediators (task orientation, ego orientation, moral disengagement), and outcome variables (prosocial and antisocial behaviors). All variables are anonymized and scaled." The Data Availability statement says "All relevant data are within the manuscript and its Supporting information files."

Section 3.1 (Research participants): "A total of 1,382 questionnaires were distributed, and 1,239 valid responses were obtained". Section 3.4: "Data collection was conducted from April 2024 to January 2025." The Abstract says "A cross-sectional survey was conducted among 1,239 competitive athletes from multiple sports". The scores are questionnaire scale scores (Section 3.2). Nothing in the article says the data were simulated.

## Finding

```python
import numpy as np
rng = np.random.default_rng(2024)
scores = rng.multivariate_normal(MEAN, CORR * np.outer(SD, SD), 1239)   # Table 1 values, 7 columns
rng.bit_generator.advance(3765)                                          # 3,765 draws not identified
gender        = rng.choice([1, 0], 1239, p=[0.661, 0.339])
age           = np.round(rng.normal(20.1, 2.54, 1239), 1)
years_train   = np.round(rng.normal(5.93, 2.65, 1239), 1)
qualification = rng.choice([1, 2, 3], 1239, p=[0.56, 0.37, 0.07])
```

- **Scores: 8,673 of 8,673 cells.** `democratic`, `autocratic`, `ego`, `task`, `disengage`, `prosocial`, `antisocial` are the seven columns of one multivariate normal draw, stored at about 16 digits.
  - MEAN, SD and CORR are Table 1's printed means, SDs and correlation matrix. For example, democratic leadership 3.94 (SD 0.95) correlates -0.38 with autocratic leadership.
  - Generated and published values agree to at most 7e-15 (rounding in the matrix decomposition); 2,142 of the 8,673 are bit-identical.
  - No score is clipped to its scale range, so the file contains negative scores and scores above the maximum (observation 3).
- **Age and years of training: 2,478 of 2,478 cells**, normal draws printed to 1 decimal. The parameters are the Methods' "average age was 20.10 years (SD = 2.54)" and "5.93 years (SD = 2.65)". They are not clipped: 13 years-of-training values are negative.
- **Gender: 1,239 of 1,239.** Male (1) is `uniform < 0.661`, the 66.1% printed in Section 3.1.
- **Qualification: 1,239 of 1,239.** Codes 1, 2, 3 come from cut-points 0.56 and 0.93, close to the printed 55.9%, 37.1%, 6.9%.
- **Layout.** The scores use draws from the start of the stream. The gender block starts 3,765 draws later; age, years of training and qualification follow with no gap.
- The paper does not say that the data were simulated or generated.

Run `python replay.py` (NumPy only). It regenerates every cell, writes `compare.csv` and exits non-zero on any mismatch:

    gender: 1239 of 1239 cells reproduced
    age: 1239 of 1239 cells reproduced
    years_train: 1239 of 1239 cells reproduced
    qualification: 1239 of 1239 cells reproduced
    democratic ... antisocial: 1239 of 1239 cells reproduced (each)

    13629 of 13629 cells reproduced.

## Published vs generated values

First three and last athletes. Scores are shown to 6 decimals; `compare.csv` has the exact values for all 1,239 rows.

<table>
<tr><th rowspan="2">id</th><th colspan="2">gender</th><th colspan="2">age</th><th colspan="2">years_train</th><th colspan="2">qualification</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>1</td><td>1</td><td>18.3</td><td>18.3</td><td>5.1</td><td>5.1</td><td>2</td><td>2</td></tr>
<tr><td>2</td><td>1</td><td>1</td><td>21.6</td><td>21.6</td><td>9.4</td><td>9.4</td><td>2</td><td>2</td></tr>
<tr><td>3</td><td>0</td><td>0</td><td>21.7</td><td>21.7</td><td>8.6</td><td>8.6</td><td>2</td><td>2</td></tr>
<tr><td>1239</td><td>1</td><td>1</td><td>20.1</td><td>20.1</td><td>7.0</td><td>7.0</td><td>2</td><td>2</td></tr>
</table>

<table>
<tr><th rowspan="2">id</th><th colspan="2">democratic</th><th colspan="2">autocratic</th><th colspan="2">ego</th><th colspan="2">task</th><th colspan="2">disengage</th><th colspan="2">prosocial</th><th colspan="2">antisocial</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>2.070047</td><td>2.070047</td><td>1.622898</td><td>1.622898</td><td>2.856192</td><td>2.856192</td><td>1.882421</td><td>1.882421</td><td>2.950142</td><td>2.950142</td><td>3.006242</td><td>3.006242</td><td>1.119198</td><td>1.119198</td></tr>
<tr><td>2</td><td>2.581199</td><td>2.581199</td><td>1.489772</td><td>1.489772</td><td>1.516214</td><td>1.516214</td><td>1.349093</td><td>1.349093</td><td>2.698851</td><td>2.698851</td><td>3.471586</td><td>3.471586</td><td>1.214939</td><td>1.214939</td></tr>
<tr><td>3</td><td>2.922357</td><td>2.922357</td><td>2.388865</td><td>2.388865</td><td>1.845827</td><td>1.845827</td><td>2.722586</td><td>2.722586</td><td>2.305651</td><td>2.305651</td><td>4.696388</td><td>4.696388</td><td>1.613083</td><td>1.613083</td></tr>
<tr><td>1239</td><td>4.231422</td><td>4.231422</td><td>2.434368</td><td>2.434368</td><td>2.279583</td><td>2.279583</td><td>3.342591</td><td>3.342591</td><td>4.675459</td><td>4.675459</td><td>4.076927</td><td>4.076927</td><td>1.528229</td><td>1.528229</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Table 1 equals the generator's inputs, not the file's statistics.** From the file, 3 of 7 means, 2 of 7 SDs and 4 of 21 correlations round to Table 1's values. The generator's inputs match all of them. Example: the file's democratic-leadership mean is 3.947 against 3.94 printed. The largest correlation difference is 0.04.
2. **The Methods' sample description equals the generator's inputs, not the file.**
   - Age: text 20.10 (SD 2.54), file 20.16 (SD 2.54). Years of training: text 5.93 (SD 2.65), file 5.89 (SD 2.67).
   - Gender: text 819 male and 420 female; file 843 and 396.
   - Qualification (Level II, Level I, National Master Athlete): text 693 / 460 / 86; file 673 / 493 / 73.
3. **Scores outside the instruments' response ranges.** 916 scores in 535 of 1,239 rows. Democratic leadership (1 to 5) is above 5 in 162 rows (maximum 7.00), autocratic leadership falls below 1 in 178 rows (minimum -1.16), and antisocial behaviour (1 to 5) falls below 1 in 247 rows. Ego orientation (0 to 4), task orientation (0 to 4), moral disengagement (1 to 7) and prosocial behaviour (1 to 5) also leave their ranges.
4. **No score is a multiple of 1/k.** The scales are means of 5 to 8 items (Section 3.2), so scores should be multiples of 1/5, 1/6, 1/7 or 1/8. None of the 6,195 values of the five scales checked is.
5. **Age and years of training.** Ages run from 11.8 to 28.4, with 253 athletes under 18 and 10 under 14. Section 3.1 says athletes hold "official qualification at Level II or above". 13 values of years of training are negative (minimum -2.5).
6. **The regression tables do not follow from the file.** Recomputed from the file with the four control variables (OLS), none of the 20 models' F statistics match except one (Table 4, ego orientation on democratic leadership: F 12.29, R2 0.05, beta -0.21; its t is -7.49 against -7.70 printed). Examples: Table 2, prosocial behaviour on democratic leadership: beta 0.52, R2 0.28 and F 94.88 printed, 0.48, 0.24 and 75.91 recomputed. Standardised betas match to 2 decimals in 8 of 40 cases.
7. **Tables 6 and 7 list the same models with different coefficients.** Both give ego orientation, moral disengagement, prosocial and antisocial behaviour on autocratic leadership, with ego orientation on autocratic leadership at beta -0.22 (Table 6) and +0.27 (Table 7). Table 1's correlation is +0.27.

## Not explained

- **The 3,765 draws before gender.** They lie between the scores and the gender column. They are consistent with other columns not in the file (3,765 is 3 x 1,239 plus 48), but this has not been tested. `replay.py` skips them with `advance(3765)`.
- **`id`.** It runs 1 to 1,239 and takes no draws.
- **Cut-points.** Gender's cut-point is only known to lie between 0.66016 and 0.66201, and the qualification cut-points between 0.5599 and 0.5601 and between 0.9298 and 0.9310. The rounder values 0.661, 0.56 and 0.93 are used.
- **Draws after qualification.** Whether the stream continues is not known.
- **The caption's "anonymized and scaled".** A linear rescaling of survey scores would not produce rows that equal a multivariate normal draw in order, so it does not account for the match. Other transformations have not been excluded.
- **Table 8 and the SEM.** The bootstrap indirect effects and the SEM fit indices were not recomputed, since the file has no item-level responses.

## Open checks

- Ask whether the original survey responses exist, and whether S1 is the file used in the analyses.
- Confirm on another machine that `numpy` reproduces the scores: the draw depends on the SVD in the installed LAPACK.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## Technical notes

- `Generator.multivariate_normal` draws a 1,239 x 7 block of standard normals row by row, then multiplies by `sqrt(s) * Vh` of the SVD of the covariance. The two `rng.normal` calls use the same ziggurat sampler, so each takes about 1.02 words per value. `choice(p=...)` takes one word per value and picks by the cumulative probabilities.
- In `numpy_pcg64:normal` stream positions, as the screen reports them, age starts at draw 13,588 and years of training at 14,827 of `default_rng(2024).standard_normal`. In words after the scores, gender starts at 3,765, age at 5,004 and qualification at 7,539.
- The screen's index holds the first 16,000 normal draws, so it listed only age (1,239 values) and years of training (1,173 of 1,239). The scores, gender and qualification were found by searching the stream beyond that.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column 'age' | `rng = np.random.default_rng(2024)`, then `rng.normal(20.1, 2.54, 14827)` | — | 13588–14826 | 1239 of 1239 |
| F1B2 | , column 'years_train' | `rng = np.random.default_rng(2024)`, then `rng.normal(5.93, 2.65, 16000)` | — | 14827–15999 | 1173 of 1173 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `s1_file.csv` | the paper's S1 File, as published |
| `replay.py` | regenerates 13,629 cells with NumPy only, compares them, writes `compare.csv` |
| `compare.csv` | published, generated and diff for every reproduced cell |
| `checks.py` | the supporting observations above |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) received no specific funding for this work."
