# Kepler KOI Classifier: CONFIRMED vs FALSE POSITIVE
> Educational project: a careful application of standard methods to a public dataset. Not a discovery and not a novel method.
A careful, reproducible application of standard classical-ML methods to a public dataset. This is **not** a discovery, **not** a novel method, and **not** deep learning. The value of the project is the methodology: a leakage audit, star-grouped splits, correct metrics, ablations, and honest limitations.

## Problem

Given a Kepler Object of Interest (KOI) from NASA's public table, predict whether NASA's own vetting labelled it CONFIRMED (positive class) or FALSE POSITIVE (negative class). The labels are NASA's labels, not an independent ground truth.

## Data

- Source: NASA Exoplanet Archive, Kepler Objects of Interest, "cumulative" table.
- Download date: 7 December 2026
- Archive page: NASA Exoplanet Archive (https://exoplanetarchive.ipac.caltech.edu/), Kepler Objects of Interest, "cumulative" table. The exact page URL was not recorded at download time.
- Raw file: 9564 rows, 153 columns, 8214 stars (`results/data_audit.md`). The raw CSV is not committed (`data/raw/` is gitignored).
- CANDIDATE rows (1977/9564) are unlabelled and excluded.
- Labelled set used: **7587 rows from 6641 stars**. CONFIRMED 2748/7587, FALSE POSITIVE 4839/7587 (`results/data_audit.md`).

## Method in brief

1. **Leakage audit**: 153 columns reduced to 46 MAIN features. Identifiers, coordinates, epochs, NASA label outputs, `koi_fpflag_*`, vetting/provenance columns and all `*_err*` columns were dropped (`results/leakage_audit.md`, `results/feature_lists.json`).
2. **Splits**: 20% of stars held out as a test set (1335 stars, 1519 rows, CONFIRMED 550/1519). The remaining 5306 stars (6068 rows, CONFIRMED 2198/6068) use 5-fold StratifiedGroupKFold grouped by `kepid` (`results/splits.json`).
3. **Models**: Dummy, Logistic Regression, Random Forest, XGBoost. Median imputation sits inside the sklearn Pipeline; scaling is used for Logistic Regression only. Small hyperparameter search on the training folds only (`results/best_params.json`). Seed 42.
4. **Final model** is chosen by CV mean PR-AUC, not by test score. The test set is used once for model comparison and once for permutation importance.

## Results

Positive class = CONFIRMED, threshold 0.5. CV values are mean ± std over 5 star-grouped folds (**std uses ddof=1**) (`results/cv_summary.csv`). Test values are from one evaluation on 1519 held-out rows (`results/test_results.csv`).

| Model | CV PR-AUC | CV ROC-AUC | Test PR-AUC | Test ROC-AUC | Test precision | Test recall | Test F1 |
|---|---|---|---|---|---|---|---|
| Dummy | 0.3622 ± 0.0004 | 0.5000 ± 0.0000 | 0.3621 | 0.5000 | 0 (undefined) | 0.0000 | 0.0000 |
| Logistic Regression | 0.9552 ± 0.0098 | 0.9785 ± 0.0033 | 0.9454 | 0.9756 | 0.8502 | 0.9491 | 0.8969 |
| Random Forest | 0.9906 ± 0.0040 | 0.9946 ± 0.0020 | 0.9929 | 0.9957 | 0.9795 | 0.9545 | 0.9669 |
| **XGBoost** | **0.9934 ± 0.0019** | **0.9962 ± 0.0011** | **0.9949** | **0.9971** | 0.9655 | 0.9673 | 0.9664 |

Dummy precision is undefined (it never predicts the positive class) and is shown as 0.

XGBoost test confusion matrix: TP 532, FP 19, FN 18, TN 950 (total 1519; positives 550) (`results/test_results.csv`).

### Leakage experiment (XGBoost, 5 star-grouped folds unless noted)

| Variant | PR-AUC | ROC-AUC |
|---|---|---|
| Leak-free (46 features) | 0.9934 ± 0.0019 | 0.9962 ± 0.0011 |
| LEAKY (+4 `koi_fpflag_*`, 50 features) | 0.9991 ± 0.0009 | 0.9991 ± 0.0010 |
| Naive random split (ignores stars) | 0.9935 ± 0.0017 | 0.9964 ± 0.0006 |

(`results/experiment_A_leakage.csv`.) The leaky variant scored higher. The naive random split was **not** higher than the star-grouped split here. In the naive folds, 1118/6068 validation rows had a star that also appeared in that fold's training rows (`results/experiment_A_naive_overlap.csv`). This is reported as a measurement only.

### Why scores are near 0.99

The MAIN set includes centroid and vetting diagnostics that are close to NASA's own vetting process. No single feature alone exceeds ROC-AUC 0.7516 (`results/leakage_investigation.md`), so this is not a single-column leak, but the task is easy for these features.

## Ablations

Feature-group ablation, XGBoost, same 5 folds (`results/experiment_B_ablation.csv`). Groups overlap in information, so drops should not be added together.

| Variant | PR-AUC | Drop vs baseline |
|---|---|---|
| Baseline (46) | 0.9934 | 0 |
| Drop star properties (16) | 0.9921 | 0.0013 |
| Drop transit shape (11) | 0.9858 | 0.0077 |
| Drop signal strength (3) | 0.9926 | 0.0008 |
| Drop centroid/vetting diagnostics (16) | 0.9687 | 0.0248 |
| Diagnostics only (*added after seeing the 0.99 score*) | 0.9379 | 0.0556 |
| Without diagnostics (*added after seeing the 0.99 score*) | 0.9687 | 0.0248 |

Permutation importance on the test set, top 5 (`results/experiment_C_permutation.csv`): `koi_prad` 0.0260, `koi_dikco_msky` 0.0120, `koi_max_mult_ev` 0.0072, `koi_count` 0.0054, `koi_model_snr` 0.0027. Correlated features share importance, so no single feature should be called "the most important".

## Error analysis

On the test set, FP 19/969 and FN 18/550 (`results/error_analysis.md`). Observations are descriptive only; see `results/error_analysis.md` and `report.md`.

## Limitations

- Labels come from NASA's own vetting process.
- Kepler data only; small dataset; no light-curve (raw signal) modelling.
- One test split.
- Best hyperparameters were at the edge of the search grid.
- Hyperparameters were chosen on the same CV folds that are reported, so CV is slightly optimistic.
- Scores are high partly because the features are close to NASA's vetting.
- An earlier exploratory error print was discarded; all reported medians are recomputed from `results/`.

## How to run

Use the project virtual environment for every command (Windows PowerShell). Run from the project root, and use `-m` so that the `src` package imports work.

```
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Place the downloaded CSV at `data/raw/koi_cumulative.csv`, then:

```
.\.venv\Scripts\python.exe -m src.leakage_audit   # results/leakage_audit.md, results/feature_lists.json
.\.venv\Scripts\python.exe -m src.data_audit      # results/data_audit.md (reads feature_lists.json)
.\.venv\Scripts\python.exe -m src.splits          # results/splits.json
.\.venv\Scripts\python.exe -m src.run_cv          # search + CV: best_params.json, cv_*.csv
.\.venv\Scripts\python.exe -m src.evaluate        # touches the test set: run ONCE
.\.venv\Scripts\python.exe -m src.save_model      # trains and saves final XGBoost model
.\.venv\Scripts\python.exe -m src.phase7_exp      # experiment B and naive-overlap files
.\.venv\Scripts\python.exe -m src.phase8_exp      # group medians and error_analysis.md
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m src.check_readme    # every number in README/report must be found in results/
```

Std convention everywhere: ddof=1.

### Reproducibility note

The committed files in `results/` are the measured outputs. Some of them were produced by earlier versions of the scripts during development, and **no script in `src/` currently regenerates**: `experiment_A_leakage.csv`, `experiment_C_permutation.csv`, `errors_test.csv`, `leakage_investigation.md`, `feature_groups.json` and `preprocessing_notes.md`. Their numbers were cross-checked against fold-level files (for example, the leak-free row of experiment A equals the XGBoost row of `cv_summary.csv`, and the baseline row of experiment B equals it too). `phase7_exp.py` and `phase8_exp.py` read these files rather than recreating them. Re-running `src.leakage_audit` rewrites `leakage_audit.md` with the full per-column table; `feature_lists.json` should be unchanged (46 MAIN, 50 LEAKY).

## Dashboard

A read-only viewer of `results/` (no retraining, no hardcoded numbers):

```
.\.venv\Scripts\python.exe -m streamlit run app/dashboard.py
```

### Demo

The "Try the model (demo)" page allows users to enter values for 8 key features (period, duration, depth, radius, impact, SNR, temperature, and stellar radius) to get a prediction from the final model. It displays a mandatory banner stating that the score is NOT a discovery or validated planet. If fewer than 4 features are filled, it warns that the result is unreliable.

The model used in the demo is created by:
```
.\.venv\Scripts\python.exe -m src.save_model
```
## Notes

- Tests that read the raw table (for example `tests/test_splits.py`) need `data/raw/koi_cumulative.csv`, which is not committed. The dashboard and the other tests do not need it.
- `models/xgb_final.joblib` was created with xgboost 3.2.0 and scikit-learn 1.9.1 (see `requirements.txt`). Only load model files you created yourself.