# Leakage & Score Investigation Report

## 1. Index Check
- **Dataframe Usage**: `train_indices` and `val_indices` from `results/splits.json` index the 80% train-only DataFrame (`X_tr` / `y_tr` / `groups_tr`, 6068 rows), **not** the full 7587 rows.
- **Star Grouping Verification**:
  - Fold 0: Verified. 1059 val kepids are in `train_kepids` and NONE in `test_kepids`.
  - Fold 1: Verified. 1064 val kepids are in `train_kepids` and NONE in `test_kepids`.
  - Fold 2: Verified. 1064 val kepids are in `train_kepids` and NONE in `test_kepids`.
  - Fold 3: Verified. 1057 val kepids are in `train_kepids` and NONE in `test_kepids`.
  - Fold 4: Verified. 1062 val kepids are in `train_kepids` and NONE in `test_kepids`.
- **Assertion Result**: Every validation row's `kepid` is strictly inside that fold's `val_kepids` and inside `train_kepids`, with zero overlap with `test_kepids`.

## 2. Pipeline Check
- **Imputer Placement**: `SimpleImputer` is fitted inside each fold on training rows only (`pipe.fit(X_tr.iloc[tr_idx], y_tr.iloc[tr_idx])`).
- **Target Exclusion**: `y` is not in `X` (neither `target` nor `koi_disposition` are present).
- **Feature Count**: `len(X.columns) = 46`.
- **Forbidden Column Check**: Confirmed no `koi_fpflag_*`, `koi_score`, or `koi_pdisposition` exist in `X.columns`.
- **Features List**: `['koi_gmag', 'koi_rmag', 'koi_imag', 'koi_zmag', 'koi_jmag', 'koi_hmag', 'koi_kmag', 'koi_kepmag', 'koi_count', 'koi_num_transits', 'koi_max_sngle_ev', 'koi_max_mult_ev', 'koi_bin_oedp_sig', 'koi_ldm_coeff2', 'koi_ldm_coeff1', 'koi_model_snr', 'koi_prad', 'koi_sma', 'koi_impact', 'koi_duration', 'koi_depth', 'koi_period', 'koi_ror', 'koi_dor', 'koi_incl', 'koi_teq', 'koi_steff', 'koi_slogg', 'koi_smet', 'koi_srad', 'koi_smass', 'koi_fwm_stat_sig', 'koi_fwm_sra', 'koi_fwm_sdec', 'koi_fwm_srao', 'koi_fwm_sdeco', 'koi_fwm_prao', 'koi_fwm_pdeco', 'koi_dicco_mra', 'koi_dicco_mdec', 'koi_dicco_msky', 'koi_dikco_mra', 'koi_dikco_mdec', 'koi_dikco_msky', 'koi_insol', 'koi_srho']`

## 3. Dummy Sanity
- **Strategy**: `most_frequent` over 5 folds
- **Mean PR-AUC**: `0.362228`
- **Mean ROC-AUC**: `0.500000`
- **Mean Accuracy**: `0.637772`

## 4. Single-Feature Check (Top 10 Validation ROC-AUC)
Sign-agnostic (`max(auc, 1 - auc)`), missing values filled with fold training median:
1. `koi_fwm_stat_sig`: 0.7516
2. `koi_count`: 0.7347
3. `koi_smet`: 0.7164
4. `koi_dicco_msky`: 0.7039
5. `koi_dikco_msky`: 0.6961
6. `koi_incl`: 0.6911
7. `koi_prad`: 0.6725
8. `koi_impact`: 0.6671
9. `koi_dor`: 0.6570
10. `koi_ldm_coeff1`: 0.6537

## 5. All Models (Fixed Default Parameters)
Evaluated across 5 star-grouped training folds:
- **Dummy**: PR-AUC = 0.3622 +/- 0.0003 | ROC-AUC = 0.5000 +/- 0.0000
- **LR**: PR-AUC = 0.9524 +/- 0.0103 | ROC-AUC = 0.9767 +/- 0.0040
- **RF**: PR-AUC = 0.9903 +/- 0.0038 | ROC-AUC = 0.9944 +/- 0.0018
- **XGB**: PR-AUC = 0.9926 +/- 0.0019 | ROC-AUC = 0.9959 +/- 0.0010

## 6. Group Comparison (RF Default Parameters)
- **Diagnostics group (16 features)**: `koi_fwm_*`, `koi_dicco_*`, `koi_dikco_*`, `koi_max_sngle_ev`, `koi_max_mult_ev`, `koi_bin_oedp_sig`, `koi_fwm_stat_sig`
- **Non-diagnostics group (30 features)**: All remaining features

Performance across feature subsets:
- **a) All 46 features**: Mean PR-AUC = 0.9903 | Mean ROC-AUC = 0.9944
- **b) Without diagnostics group**: Mean PR-AUC = 0.9608 | Mean ROC-AUC = 0.9786
- **c) Diagnostics group only**: Mean PR-AUC = 0.9329 | Mean ROC-AUC = 0.9670

## 7. RF Feature Importances (Top 10 Averaged over 5 Folds)
1. `koi_dikco_msky`: 0.0934
2. `koi_dicco_msky`: 0.0842
3. `koi_count`: 0.0725
4. `koi_prad`: 0.0715
5. `koi_ror`: 0.0598
6. `koi_fwm_stat_sig`: 0.0579
7. `koi_model_snr`: 0.0500
8. `koi_max_mult_ev`: 0.0499
9. `koi_dor`: 0.0428
10. `koi_period`: 0.0331
