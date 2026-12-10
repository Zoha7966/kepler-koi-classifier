import json
import pandas as pd
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import average_precision_score, roc_auc_score
from src.data import load_labeled
from src.models import get_pipeline

def main():
    # Setup
    X, y, groups = load_labeled()
    with open('results/splits.json', 'r') as f:
        splits = json.load(f)
    with open('results/feature_groups.json', 'r') as f:
        feature_groups = json.load(f)
    with open('results/best_params.json', 'r') as f:
        best_params = json.load(f)

    xgb_params = best_params['xgb']
    train_kepids = set(splits['train_kepids'])

    df_all = pd.read_csv("data/raw/koi_cumulative.csv", comment='#')
    df_filtered = df_all[df_all['koi_disposition'].isin(['CONFIRMED', 'FALSE POSITIVE'])].copy()
    train_mask = df_filtered['kepid'].isin(train_kepids).values

    X_tr = X[train_mask].reset_index(drop=True)
    y_tr = y[train_mask].reset_index(drop=True)
    groups_tr = groups[train_mask].reset_index(drop=True)

    cv_folds = splits['cv_folds']

    # Helper for model eval
    def eval_folds(X_subset, y_subset, splits_fold_info, model_name, params):
        pr_aucs = []
        roc_aucs = []
        for fold in splits_fold_info:
            tr_idx, val_idx = fold['train_indices'], fold['val_indices']
            X_tr_f, y_tr_f = X_subset.iloc[tr_idx], y_subset.iloc[tr_idx]
            X_val_f, y_val_f = X_subset.iloc[val_idx], y_subset.iloc[val_idx]
            pipe = get_pipeline(model_name, params)
            pipe.fit(X_tr_f, y_tr_f)
            preds = pipe.predict_proba(X_val_f)[:, 1]
            pr_aucs.append(average_precision_score(y_val_f, preds))
            roc_aucs.append(roc_auc_score(y_val_f, preds))
        return {
            'mean_pr': np.mean(pr_aucs),
            'std_pr': np.std(pr_aucs, ddof=1),
            'mean_roc': np.mean(roc_aucs),
            'std_roc': np.std(roc_aucs, ddof=1),
            'pr_aucs': pr_aucs,
            'roc_aucs': roc_aucs
        }

    # --- A. Three-way comparison & overlap ---
    # Read A's leak-free row
    df_a = pd.read_csv('results/experiment_A_leakage.csv')
    leak_free_row = df_a[df_a['variant'] == 'leak-free'].iloc[0]

    # Naive overlap fix
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    overlap_data = []
    for i, (tr, val) in enumerate(skf.split(X_tr, y_tr)):
        tr_kepids = set(groups_tr.iloc[tr])
        val_kepids_list = groups_tr.iloc[val].tolist()
        k = sum(1 for kepid in val_kepids_list if kepid in tr_kepids)
        n = len(val_kepids_list)
        overlap_data.append({'fold': i, 'k': k, 'n': n})
    pd.DataFrame(overlap_data).to_csv('results/experiment_A_naive_overlap.csv', index=False)

    # --- B. Ablation ---
    print("Running Experiment B...")
    res_b_summary = []
    res_b_per_fold = []

    variants = []
    variants.append(('baseline', X_tr.columns.tolist()))
    for group_name in ['star_properties', 'transit_shape', 'signal_strength', 'centroid_vetting_diagnostics']:
        cols_to_drop = feature_groups[group_name]
        subset_cols = [c for c in X_tr.columns if c not in cols_to_drop]
        variants.append((f'drop_{group_name}', subset_cols))

    diagnostics = feature_groups['centroid_vetting_diagnostics']
    variants.append(('diagnostics only', diagnostics))

    without_diag = [c for c in X_tr.columns if c not in diagnostics]
    variants.append(('without diagnostics', without_diag))

    for name, cols in variants:
        stats = eval_folds(X_tr[cols], y_tr, cv_folds, 'xgb', xgb_params)

        if name == 'baseline':
            for col in ['mean_pr', 'std_pr', 'mean_roc', 'std_roc']:
                diff = abs(stats[col] - leak_free_row[col])
                assert diff < 1e-9, f"Baseline mismatch on {col}: {stats[col]} vs {leak_free_row[col]} (diff={diff})"

        res_b_summary.append({
            'variant': name,
            'mean_pr': stats['mean_pr'],
            'std_pr': stats['std_pr'],
            'mean_roc': stats['mean_roc'],
            'std_roc': stats['std_roc']
        })

        for fold_idx, (pr, roc) in enumerate(zip(stats['pr_aucs'], stats['roc_aucs'])):
            res_b_per_fold.append({
                'variant': name,
                'fold': fold_idx,
                'pr_auc': pr,
                'roc_auc': roc
            })

    pd.DataFrame(res_b_summary).to_csv('results/experiment_B_ablation.csv', index=False)
    pd.DataFrame(res_b_per_fold).to_csv('results/experiment_B_per_fold.csv', index=False)
    print("Experiment B finished successfully.")

if __name__ == '__main__':
    main()
