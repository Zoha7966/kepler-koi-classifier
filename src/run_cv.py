import os
import json
import itertools
import pandas as pd
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.dummy import DummyClassifier
from src.data import load_labeled
from src.models import get_pipeline

def run_cv():
    X, y, groups = load_labeled()
    with open('results/splits.json', 'r') as f:
        splits = json.load(f)

    train_kepids = set(splits['train_kepids'])
    train_mask = groups.isin(train_kepids)
    X_tr = X[train_mask].reset_index(drop=True)
    y_tr = y[train_mask].reset_index(drop=True)

    models_grid = {
        'lr': {
            'C': [0.01, 0.1, 1.0, 10.0]
        },
        'rf': {
            'n_estimators': [200, 400],
            'max_depth': [None, 10, 20],
            'min_samples_leaf': [1, 3]
        },
        'xgb': {
            'n_estimators': [200, 400],
            'max_depth': [3, 5],
            'learning_rate': [0.05, 0.1]
        }
    }

    cv_search_rows = []

    for name, p_grid in models_grid.items():
        keys, values = zip(*p_grid.items())
        for v in itertools.product(*values):
            p = dict(zip(keys, v))
            fold_pr_aucs = []
            fold_roc_aucs = []

            for fold_data in splits['cv_folds']:
                tr_idx = fold_data['train_indices']
                val_idx = fold_data['val_indices']

                X_tr_fold, y_tr_fold = X_tr.iloc[tr_idx], y_tr.iloc[tr_idx]
                X_val_fold, y_val_fold = X_tr.iloc[val_idx], y_tr.iloc[val_idx]

                pipe = get_pipeline(name, p)
                pipe.fit(X_tr_fold, y_tr_fold)

                preds = pipe.predict_proba(X_val_fold)[:, 1]
                pr_auc = average_precision_score(y_val_fold, preds)
                roc_auc = roc_auc_score(y_val_fold, preds)

                fold_pr_aucs.append(pr_auc)
                fold_roc_aucs.append(roc_auc)

            mean_pr = float(np.mean(fold_pr_aucs))
            std_pr = float(np.std(fold_pr_aucs))
            mean_roc = float(np.mean(fold_roc_aucs))
            std_roc = float(np.std(fold_roc_aucs))

            res_entry = {
                'model': name,
                'mean_pr_auc': mean_pr,
                'std_pr_auc': std_pr,
                'mean_roc_auc': mean_roc,
                'std_roc_auc': std_roc
            }
            for pk, pv in p.items():
                res_entry[pk] = pv if pv is not None else 'None'
            cv_search_rows.append(res_entry)

    df_search = pd.DataFrame(cv_search_rows)
    os.makedirs('results', exist_ok=True)
    df_search.to_csv('results/cv_search_results.csv', index=False)

    best_params = {}
    for name in models_grid:
        df_m = df_search[df_search['model'] == name]
        best_row = df_m.loc[df_m['mean_pr_auc'].idxmax()]
        param_keys = list(models_grid[name].keys())
        best_p = {}
        for k in param_keys:
            val = best_row[k]
            if val == 'None' or pd.isna(val):
                best_p[k] = None
            elif k in ['n_estimators', 'max_depth', 'min_samples_leaf']:
                best_p[k] = int(val)
            elif k in ['C', 'learning_rate']:
                best_p[k] = float(val)
            else:
                best_p[k] = val
        best_params[name] = best_p

    with open('results/best_params.json', 'w') as f:
        json.dump(best_params, f, indent=2)

    # Evaluate all models per fold (including Dummy) + Save cv_results.csv
    cv_results_rows = []

    # 1. Dummy Baseline
    dummy = DummyClassifier(strategy='most_frequent')
    for fold_data in splits['cv_folds']:
        fold_idx = fold_data['fold']
        tr_idx = fold_data['train_indices']
        val_idx = fold_data['val_indices']

        X_tr_fold, y_tr_fold = X_tr.iloc[tr_idx], y_tr.iloc[tr_idx]
        X_val_fold, y_val_fold = X_tr.iloc[val_idx], y_tr.iloc[val_idx]

        dummy.fit(X_tr_fold, y_tr_fold)
        y_prob = dummy.predict_proba(X_val_fold)[:, 1]
        y_pred = dummy.predict(X_val_fold)

        pr_auc = float(average_precision_score(y_val_fold, y_prob))
        roc_auc = float(roc_auc_score(y_val_fold, y_prob))
        precision = float(precision_score(y_val_fold, y_pred, zero_division=0))
        recall = float(recall_score(y_val_fold, y_pred, zero_division=0))
        f1 = float(f1_score(y_val_fold, y_pred, zero_division=0))
        tn, fp, fn, tp = confusion_matrix(y_val_fold, y_pred, labels=[0, 1]).ravel()

        cv_results_rows.append({
            'model': 'dummy',
            'fold': fold_idx,
            'pr_auc': pr_auc,
            'roc_auc': roc_auc,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'tp': int(tp),
            'fp': int(fp),
            'fn': int(fn),
            'tn': int(tn)
        })

    # 2. Main Models (LR, RF, XGB)
    for name, p in best_params.items():
        for fold_data in splits['cv_folds']:
            fold_idx = fold_data['fold']
            tr_idx = fold_data['train_indices']
            val_idx = fold_data['val_indices']

            X_tr_fold, y_tr_fold = X_tr.iloc[tr_idx], y_tr.iloc[tr_idx]
            X_val_fold, y_val_fold = X_tr.iloc[val_idx], y_tr.iloc[val_idx]

            pipe = get_pipeline(name, p)
            pipe.fit(X_tr_fold, y_tr_fold)

            y_prob = pipe.predict_proba(X_val_fold)[:, 1]
            y_pred = pipe.predict(X_val_fold)

            pr_auc = float(average_precision_score(y_val_fold, y_prob))
            roc_auc = float(roc_auc_score(y_val_fold, y_prob))
            precision = float(precision_score(y_val_fold, y_pred, zero_division=0))
            recall = float(recall_score(y_val_fold, y_pred, zero_division=0))
            f1 = float(f1_score(y_val_fold, y_pred, zero_division=0))
            tn, fp, fn, tp = confusion_matrix(y_val_fold, y_pred, labels=[0, 1]).ravel()

            if pr_auc >= 0.99 or roc_auc >= 0.99:
                print(f"WARNING: Model {name} fold {fold_idx} PR-AUC ({pr_auc:.4f}) or ROC-AUC ({roc_auc:.4f}) >= 0.99.")

            cv_results_rows.append({
                'model': name,
                'fold': fold_idx,
                'pr_auc': pr_auc,
                'roc_auc': roc_auc,
                'precision': precision,
                'recall': recall,
                'f1': f1,
                'tp': int(tp),
                'fp': int(fp),
                'fn': int(fn),
                'tn': int(tn)
            })

    cv_results_df = pd.DataFrame(cv_results_rows)
    cv_results_df.to_csv('results/cv_results.csv', index=False)

    # Save results/cv_summary.csv
    summary_df = cv_results_df.groupby('model')[['pr_auc', 'roc_auc', 'precision', 'recall', 'f1']].agg(['mean', 'std'])

    # Flatten MultiIndex columns for clean CSV format
    summary_csv_df = summary_df.copy()
    summary_csv_df.columns = [f"{col}_{stat}" for col, stat in summary_csv_df.columns]
    summary_csv_df.reset_index().to_csv('results/cv_summary.csv', index=False)

    print("=== BEST PARAMS ===")
    with open('results/best_params.json', 'r') as f:
        print(f.read())

    print("\n=== CV RESULTS MEAN AND STD TABLE ===")
    print(summary_df.to_string())

if __name__ == '__main__':
    run_cv()
