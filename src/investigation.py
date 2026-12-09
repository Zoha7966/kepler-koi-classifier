import json
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import average_precision_score, roc_auc_score, accuracy_score
from xgboost import XGBClassifier
from src.data import load_labeled

# Load labeled data
X, y, groups = load_labeled()
with open('results/splits.json', 'r') as f:
    splits = json.load(f)

train_kepids = set(splits['train_kepids'])
test_kepids = set(splits['test_kepids'])
train_mask = groups.isin(train_kepids)

# Train-only dataframe (6069 rows out of 7587 full labeled dataset)
X_tr = X[train_mask].reset_index(drop=True)
y_tr = y[train_mask].reset_index(drop=True)
groups_tr = groups[train_mask].reset_index(drop=True)

print("==================================================")
print("1. INDEX CHECK")
print("==================================================")
print("Dataframe usage:")
print(f"Full labeled dataset rows: {len(X)}")
print(f"Train-only dataset rows (X_tr): {len(X_tr)}")
print("train_indices and val_indices in results/splits.json index the train-only dataframe (X_tr / y_tr / groups_tr).")

for fold_info in splits['cv_folds']:
    fold_num = fold_info['fold']
    tr_idx = fold_info['train_indices']
    val_idx = fold_info['val_indices']

    val_groups = groups_tr.iloc[val_idx]
    val_kepids_actual = set(val_groups.unique())
    val_kepids_ref = set(fold_info['val_kepids'])

    # Assertions
    assert val_kepids_actual == val_kepids_ref, f"Fold {fold_num}: val kepids mismatch with splits.json"
    assert val_kepids_actual.issubset(train_kepids), f"Fold {fold_num}: val kepids contain kepids not in train_kepids!"
    assert len(val_kepids_actual.intersection(test_kepids)) == 0, f"Fold {fold_num}: LEAKAGE! val kepids intersect with test_kepids!"

    print(f"Fold {fold_num}: Verified. {len(val_kepids_actual)} val kepids are in train_kepids and NONE in test_kepids.")

print("\n==================================================")
print("2. PIPELINE CHECK")
print("==================================================")
print("Checking imputer positioning and feature columns...")
print("SimpleImputer is placed as the first step in sklearn Pipeline fitted on fold training split only (pipe.fit(X_tr.iloc[tr_idx], y_tr.iloc[tr_idx])).")
assert 'target' not in X.columns and 'koi_disposition' not in X.columns, "y is present in X!"
print("Confirmed: Target variable y is NOT present in X.")
print(f"X.columns count: {len(X.columns)} (Expected: 46)")
assert len(X.columns) == 46, f"Expected 46 features, got {len(X.columns)}"

forbidden_cols = {'koi_fpflag_nt', 'koi_fpflag_ss', 'koi_fpflag_co', 'koi_fpflag_ec', 'koi_score', 'koi_pdisposition', 'koi_disposition'}
found_forbidden = [c for c in X.columns if c in forbidden_cols or c.startswith('koi_fpflag_')]
assert len(found_forbidden) == 0, f"Forbidden columns found in X: {found_forbidden}"
print("Confirmed: No koi_fpflag_*, koi_score, or koi_pdisposition in X.columns.")
print("X.columns:", X.columns.tolist())

print("\n==================================================")
print("3. DUMMY SANITY")
print("==================================================")
dummy = DummyClassifier(strategy='most_frequent')
dummy_pr_aucs = []
dummy_roc_aucs = []
dummy_accs = []

for fold_info in splits['cv_folds']:
    tr_idx = fold_info['train_indices']
    val_idx = fold_info['val_indices']

    X_train_fold, y_train_fold = X_tr.iloc[tr_idx], y_tr.iloc[tr_idx]
    X_val_fold, y_val_fold = X_tr.iloc[val_idx], y_tr.iloc[val_idx]

    dummy.fit(X_train_fold, y_train_fold)
    preds_prob = dummy.predict_proba(X_val_fold)[:, 1]
    preds_class = dummy.predict(X_val_fold)

    dummy_pr_aucs.append(average_precision_score(y_val_fold, preds_prob))
    dummy_roc_aucs.append(roc_auc_score(y_val_fold, preds_prob))
    dummy_accs.append(accuracy_score(y_val_fold, preds_class))

print(f"Dummy Classifier (most_frequent) over 5 folds:")
print(f"  Mean PR-AUC:   {np.mean(dummy_pr_aucs):.6f}")
print(f"  Mean ROC-AUC:  {np.mean(dummy_roc_aucs):.6f}")
print(f"  Mean Accuracy: {np.mean(dummy_accs):.6f}")

print("\n==================================================")
print("4. SINGLE-FEATURE CHECK (TOP 10 ROC-AUC)")
print("==================================================")
feat_aucs = {}
for col in X_tr.columns:
    fold_aucs = []
    for fold_info in splits['cv_folds']:
        tr_idx = fold_info['train_indices']
        val_idx = fold_info['val_indices']

        tr_feat = X_tr.iloc[tr_idx][col]
        val_feat = X_tr.iloc[val_idx][col]
        y_val_fold = y_tr.iloc[val_idx]

        med = tr_feat.median()
        if pd.isna(med):
            med = 0.0

        tr_imputed = tr_feat.fillna(med)
        val_imputed = val_feat.fillna(med)

        auc = roc_auc_score(y_val_fold, val_imputed)
        sign_agnostic_auc = max(auc, 1.0 - auc)
        fold_aucs.append(sign_agnostic_auc)

    feat_aucs[col] = np.mean(fold_aucs)

top10_feats = sorted(feat_aucs.items(), key=lambda x: x[1], reverse=True)[:10]
print("Top 10 Single Features by Mean Validation ROC-AUC (Sign-Agnostic):")
for rank, (feat, score) in enumerate(top10_feats, 1):
    print(f"  {rank:2d}. {feat:<20}: {score:.4f}")

print("\n==================================================")
print("5. ALL MODELS (FIXED DEFAULT PARAMS)")
print("==================================================")
models = {
    'Dummy': DummyClassifier(strategy='most_frequent'),
    'LR': Pipeline([
        ('imp', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler()),
        ('model', LogisticRegression(random_state=42, max_iter=1000))
    ]),
    'RF': Pipeline([
        ('imp', SimpleImputer(strategy='median')),
        ('model', RandomForestClassifier(random_state=42, n_jobs=-1))
    ]),
    'XGB': Pipeline([
        ('imp', SimpleImputer(strategy='median')),
        ('model', XGBClassifier(random_state=42, eval_metric='logloss'))
    ])
}

for name, model in models.items():
    pr_scores = []
    roc_scores = []

    for fold_info in splits['cv_folds']:
        tr_idx = fold_info['train_indices']
        val_idx = fold_info['val_indices']

        X_train_fold, y_train_fold = X_tr.iloc[tr_idx], y_tr.iloc[tr_idx]
        X_val_fold, y_val_fold = X_tr.iloc[val_idx], y_tr.iloc[val_idx]

        if name == 'Dummy':
            model.fit(X_train_fold, y_train_fold)
            preds = model.predict_proba(X_val_fold)[:, 1]
        else:
            model.fit(X_train_fold, y_train_fold)
            preds = model.predict_proba(X_val_fold)[:, 1]

        pr_scores.append(average_precision_score(y_val_fold, preds))
        roc_scores.append(roc_auc_score(y_val_fold, preds))

    pr_mean, pr_std = np.mean(pr_scores), np.std(pr_scores)
    roc_mean, roc_std = np.mean(roc_scores), np.std(roc_scores)
    print(f"  {name:<6}: PR-AUC = {pr_mean:.4f} +/- {pr_std:.4f} | ROC-AUC = {roc_mean:.4f} +/- {roc_std:.4f}")

print("\n==================================================")
print("6. GROUP COMPARISON (RF DEFAULT PARAMS)")
print("==================================================")
diag_cols = [
    c for c in X_tr.columns
    if c.startswith('koi_fwm_')
    or c.startswith('koi_dicco_')
    or c.startswith('koi_dikco_')
    or c in ['koi_max_sngle_ev', 'koi_max_mult_ev', 'koi_bin_oedp_sig']
]
non_diag_cols = [c for c in X_tr.columns if c not in diag_cols]

groups_dict = {
    "a) All 46 features": X_tr.columns.tolist(),
    "b) Without diagnostics group": non_diag_cols,
    "c) Diagnostics group only": diag_cols
}

print(f"Diagnostics group columns count: {len(diag_cols)}")
print(f"Non-diagnostics group columns count: {len(non_diag_cols)}")

for label, cols in groups_dict.items():
    pr_scores = []
    roc_scores = []

    for fold_info in splits['cv_folds']:
        tr_idx = fold_info['train_indices']
        val_idx = fold_info['val_indices']

        X_train_fold = X_tr.iloc[tr_idx][cols]
        y_train_fold = y_tr.iloc[tr_idx]
        X_val_fold = X_tr.iloc[val_idx][cols]
        y_val_fold = y_tr.iloc[val_idx]

        rf_pipe = Pipeline([
            ('imp', SimpleImputer(strategy='median')),
            ('model', RandomForestClassifier(random_state=42, n_jobs=-1))
        ])
        rf_pipe.fit(X_train_fold, y_train_fold)
        preds = rf_pipe.predict_proba(X_val_fold)[:, 1]

        pr_scores.append(average_precision_score(y_val_fold, preds))
        roc_scores.append(roc_auc_score(y_val_fold, preds))

    print(f"  {label:<32}: Mean PR-AUC = {np.mean(pr_scores):.4f} | Mean ROC-AUC = {np.mean(roc_scores):.4f}")

print("\n==================================================")
print("7. RF FEATURE IMPORTANCES (TOP 10)")
print("==================================================")
fold_importances = []
for fold_info in splits['cv_folds']:
    tr_idx = fold_info['train_indices']
    val_idx = fold_info['val_indices']

    X_train_fold, y_train_fold = X_tr.iloc[tr_idx], y_tr.iloc[tr_idx]

    rf_pipe = Pipeline([
        ('imp', SimpleImputer(strategy='median')),
        ('model', RandomForestClassifier(random_state=42, n_jobs=-1))
    ])
    rf_pipe.fit(X_train_fold, y_train_fold)
    fold_importances.append(rf_pipe.named_steps['model'].feature_importances_)

avg_importances = np.mean(fold_importances, axis=0)
imp_series = pd.Series(avg_importances, index=X_tr.columns).sort_values(ascending=False)

print("Top 10 Features by Mean RF Importance across 5 folds:")
for rank, (feat, score) in enumerate(imp_series.head(10).items(), 1):
    print(f"  {rank:2d}. {feat:<20}: {score:.4f}")
