# Leakage-Aware Classification of Kepler Objects of Interest

*A careful application of standard classical-ML methods to a public dataset. Not a discovery and not a novel method. Every number below comes from a file in `results/` (file name in brackets).*

## 1. Introduction

The goal is to classify Kepler Objects of Interest (KOIs) as CONFIRMED or FALSE POSITIVE using NASA's public KOI table. The focus is methodology: auditing leakage, splitting by star, using appropriate metrics, running ablations, and stating limitations. The labels are NASA's own vetting outcomes, not an independent ground truth.

## 2. Data

The cumulative KOI table has 9564 rows, 153 columns and 8214 unique stars [data_audit.md]. CANDIDATE rows (1977/9564) are unlabelled and excluded. The labelled set is 7587 rows from 6641 stars: CONFIRMED 2748/7587 (positive class) and FALSE POSITIVE 4839/7587 [data_audit.md]. Download date: 7 December 2026. Archive page: NASA Exoplanet Archive (https://exoplanetarchive.ipac.caltech.edu/), Kepler Objects of Interest, "cumulative" table. The exact page URL was not recorded at download time.

## 3. Leakage audit

Every column was assigned a group [leakage_audit.md]. Dropped: identifiers and coordinates, epoch columns, NASA label outputs (`koi_disposition`, `koi_pdisposition`, `koi_score`), `kepler_name`, vetting/provenance columns, all `*_err*` columns (decision: drop for simplicity, since they are measurement uncertainties rather than separate signals), and the four `koi_fpflag_*` columns. The fpflags are kept only in the deliberate LEAKY experiment. This leaves **46 MAIN features** (50 in the LEAKY variant) [feature_lists.json].

A missing-fraction check compared CONFIRMED and FALSE POSITIVE for each MAIN feature. The largest difference was 17.84 percentage points (`koi_bin_oedp_sig`: missing in 17/2748 CONFIRMED vs 893/4839 FALSE POSITIVE rows), so no column exceeded the 50-point threshold [leakage_audit.md]. Missingness is nevertheless associated with the label: for example `koi_num_transits` is missing in 669/4839 FALSE POSITIVE rows vs 12/2748 CONFIRMED rows [leakage_audit.md]. Median imputation hides this, and it is noted as a limitation.

A group of 16 centroid and vetting diagnostics (e.g. `koi_dikco_msky`, `koi_max_mult_ev`) is kept in MAIN as a documented gray zone. These are measurements close to NASA's vetting, not label outputs.

## 4. Methods

**Splits.** 20% of stars form the test set: 1335 stars, 1519 rows, CONFIRMED 550/1519. The remaining 5306 stars (6068 rows, CONFIRMED 2198/6068) use 5-fold StratifiedGroupKFold grouped by `kepid`. Tests check zero star overlap between train and test and in every fold [splits.json, tests].

**Models and preprocessing.** Dummy (most frequent), Logistic Regression (`class_weight="balanced"`), Random Forest and XGBoost. Median imputation is fitted inside the Pipeline on training rows only; scaling is applied only for Logistic Regression. A small search used the 5 training folds only, selecting by mean PR-AUC [best_params.json, cv_search_results.csv]. Seed 42. Positive class = CONFIRMED, threshold 0.5. Std uses ddof=1 throughout.

## 5. Results

| Model | CV PR-AUC | CV ROC-AUC | Test PR-AUC | Test ROC-AUC |
|---|---|---|---|---|
| Dummy | 0.3622 ± 0.0004 | 0.5000 | 0.3621 | 0.5000 |
| Logistic Regression | 0.9552 ± 0.0098 | 0.9785 ± 0.0033 | 0.9454 | 0.9756 |
| Random Forest | 0.9906 ± 0.0040 | 0.9946 ± 0.0020 | 0.9929 | 0.9957 |
| XGBoost | 0.9934 ± 0.0019 | 0.9962 ± 0.0011 | 0.9949 | 0.9971 |

[cv_summary.csv, test_results.csv]. XGBoost was chosen as the final model by CV PR-AUC. On the test set it gave TP 532, FP 19, FN 18, TN 950 (precision 0.9655, recall 0.9673, F1 0.9664) [test_results.csv]. Dummy precision is undefined and shown as 0. CV and test PR-AUC differ by at most 0.0098 (Logistic Regression), and the tree models score slightly higher on test than in CV; with one test split this difference is not interpreted.

**Why scores are near 0.99.** The MAIN set includes diagnostics close to NASA's own vetting. No single feature alone exceeds ROC-AUC 0.7516 [leakage_investigation.md]. With default settings, Random Forest scored PR-AUC 0.9903 on all 46 features, 0.9608 without the diagnostics group and 0.9329 with diagnostics only [leakage_investigation.md]. A bug was ruled out by index, pipeline and dummy checks [leakage_investigation.md].

**Leakage experiment** (XGBoost) [experiment_A_leakage.csv]:

| Variant | PR-AUC | ROC-AUC |
|---|---|---|
| Leak-free | 0.9934 | 0.9962 |
| LEAKY (+4 fpflags) | 0.9991 | 0.9991 |
| Naive random split | 0.9935 | 0.9964 |

The leaky variant scored higher. The naive random split was not higher than the star-grouped split here (0.9935 vs 0.9934, std about 0.002). In the naive folds, 1118/6068 validation rows had a star also present in training [experiment_A_naive_overlap.csv]. No reason is claimed for this.

## 6. Ablations

Drop-one-group results (XGBoost, 5 star-grouped folds, baseline PR-AUC 0.9934) [experiment_B_ablation.csv]: star properties (16 features) 0.9921; transit shape (11) 0.9858; signal strength (3) 0.9926; centroid/vetting diagnostics (16) 0.9687. Two variants were *added after seeing the 0.99 score*: diagnostics only 0.9379, and without diagnostics 0.9687 (identical to dropping that group). Groups carry overlapping information, so the drops are not additive.

Permutation importance on the test set (PR-AUC scoring, 10 repeats) [experiment_C_permutation.csv]: `koi_prad` 0.0260, `koi_dikco_msky` 0.0120, `koi_max_mult_ev` 0.0072, `koi_count` 0.0054, `koi_model_snr` 0.0027. Correlated features share importance, so no single feature is claimed to be the most important, and these are not physical claims.

## 7. Error analysis

On the test set the XGBoost model made 37 errors: FP 19/969 and FN 18/550 [error_analysis.md]. FN probabilities had median 0.095 (range 0.003 to 0.454); FP probabilities had median 0.924 (range 0.587 to 0.997). 6/37 errors had probability between 0.3 and 0.7.

Observations (descriptive only, not tested causes; copied from `error_analysis.md`):
- 6/18 FN have koi_prad >= 10, but the FN median (1.985) is close to correctly classified planets (2.175).
- 18/18 FP with a koi_dikco_msky value have it below 1 (one FP has it missing). FP median 0.2375 vs 0.33 (correct planets) and 1.72 (correct false alarms).
- FP median koi_model_snr is 59.5 vs 28.7 (correct planets) and 32.6 (correct false alarms). 7/19 FP have snr > 100 and 6/19 have it < 20; FN split 6/18 above 100 and 7/18 below 10. Errors are not limited to low signal.
- FN medians for depth (367.3), period (9.67) and koi_max_mult_ev (22.48) are close to correct planets (458.55, 10.67, 25.28). 3/18 FN have koi_max_mult_ev and koi_dikco_msky missing.

37 errors is a small sample, so these are observations in 37 errors only. An earlier exploratory print was discarded; all medians were recomputed from saved files [group_medians_test.csv].

## 8. Limitations

- Labels come from NASA's own vetting process, and many features are close to that process.
- Kepler data only; small dataset; no light-curve (raw signal) modelling.
- One test split, used once for model comparison and once for permutation importance.
- Best hyperparameters lay at the edge of the search grid for all three tuned models [best_params.json].
- Hyperparameters were chosen on the same CV folds that are reported, so CV is slightly optimistic.
- The "without diagnostics" and "diagnostics only" variants were added after seeing the high score.
- Missingness is associated with the label and is hidden by median imputation.
