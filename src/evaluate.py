import os
import json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    precision_recall_curve
)
from sklearn.dummy import DummyClassifier
from src.data import load_labeled
from src.models import get_pipeline

def main():
    # 1. Load data & splits
    X, y, groups = load_labeled()
    with open('results/splits.json', 'r') as f:
        splits = json.load(f)

    train_kepids = set(splits['train_kepids'])
    test_kepids = set(splits['test_kepids'])

    train_mask = groups.isin(train_kepids)
    test_mask = groups.isin(test_kepids)

    X_train = X[train_mask].reset_index(drop=True)
    y_train = y[train_mask].reset_index(drop=True)

    X_test = X[test_mask].reset_index(drop=True)
    y_test = y[test_mask].reset_index(drop=True)

    assert len(X_train) == 6068, f"Expected 6068 train rows, got {len(X_train)}"
    assert len(X_test) == 1519, f"Expected 1519 test rows, got {len(X_test)}"
    assert y_test.sum() == 550, f"Expected 550 positive test rows, got {y_test.sum()}"

    # 2. Identify final model by CV mean PR-AUC
    cv_summary_path = 'results/cv_summary.csv'
    if os.path.exists(cv_summary_path):
        cv_summary_df = pd.read_csv(cv_summary_path)
        best_cv_model = cv_summary_df.loc[cv_summary_df['pr_auc_mean'].idxmax()]['model']
    else:
        best_cv_model = 'xgb'

    print(f"Final model selected by CV mean PR-AUC: {best_cv_model}")

    # 3. Load best hyperparameters
    with open('results/best_params.json', 'r') as f:
        best_params = json.load(f)

    # 4. Define models
    models = {
        'dummy': DummyClassifier(strategy='most_frequent'),
        'lr': get_pipeline('lr', best_params.get('lr', {})),
        'rf': get_pipeline('rf', best_params.get('rf', {})),
        'xgb': get_pipeline('xgb', best_params.get('xgb', {}))
    }

    test_results_rows = []
    pr_curve_data = {}

    plt.figure(figsize=(8, 6))

    for name, model in models.items():
        # Fit on ALL training rows
        model.fit(X_train, y_train)

        # Predict on test set
        y_prob = model.predict_proba(X_test)[:, 1]
        y_pred = (y_prob >= 0.5).astype(int)

        # Compute metrics
        pr_auc = float(average_precision_score(y_test, y_prob))
        roc_auc = float(roc_auc_score(y_test, y_prob))
        precision = float(precision_score(y_test, y_pred, zero_division=0))
        recall = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))
        tn, fp, fn, tp = confusion_matrix(y_test, y_pred, labels=[0, 1]).ravel()

        assert (tp + fp + fn + tn) == 1519, f"Total count mismatch for {name}: {tp+fp+fn+tn} != 1519"
        assert (tp + fn) == 550, f"Positive count mismatch for {name}: {tp+fn} != 550"

        test_results_rows.append({
            'model': name,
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

        # Precision-Recall curve
        prec_curve, rec_curve, _ = precision_recall_curve(y_test, y_prob)
        plt.plot(rec_curve, prec_curve, label=f"{name.upper()} (PR-AUC = {pr_auc:.4f})")

    # Add base rate line
    base_rate = y_test.mean()  # 550 / 1519 = 0.3621
    plt.axhline(y=base_rate, color='gray', linestyle='--', label=f"Base Rate (CONFIRMED = {base_rate:.4f})")

    plt.xlabel('Recall')
    plt.ylabel('Precision')
    plt.title('Precision-Recall Curve on Held-Out Test Set (Star-Grouped Split)')
    plt.legend(loc='lower left')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    os.makedirs('results', exist_ok=True)
    plt.savefig('results/pr_curve_test.png', dpi=150)
    plt.close()

    # Save results/test_results.csv
    test_results_df = pd.DataFrame(test_results_rows)
    test_results_df.to_csv('results/test_results.csv', index=False)

    print("Test evaluation completed successfully.")

if __name__ == '__main__':
    main()
