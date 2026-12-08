import os
import json
import pandas as pd
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold, train_test_split
from src.data import load_labeled

def generate_splits(output_path="results/splits.json"):
    X, y, groups = load_labeled()

    # 1. 20% Star-Grouped Test Set
    sgkf_outer = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    # Get 1 fold for test, 4 for train
    train_idx_outer, test_idx_outer = next(sgkf_outer.split(X, y, groups))

    X_train, y_train, groups_train = X.iloc[train_idx_outer], y.iloc[train_idx_outer], groups.iloc[train_idx_outer]
    X_test, y_test, groups_test = X.iloc[test_idx_outer], y.iloc[test_idx_outer], groups.iloc[test_idx_outer]

    # 2. 5-Fold StratifiedGroupKFold on remaining train set
    cv_folds = []
    sgkf_inner = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    for fold, (tr_val_idx, val_idx) in enumerate(sgkf_inner.split(X_train, y_train, groups_train)):
        cv_folds.append({
            "fold": int(fold),
            "train_indices": [int(i) for i in tr_val_idx],
            "val_indices": [int(i) for i in val_idx],
            "train_kepids": [int(k) for k in groups_train.iloc[tr_val_idx].unique()],
            "val_kepids": [int(k) for k in groups_train.iloc[val_idx].unique()]
        })

    # 3. Naive Random Split (row level)
    naive_train_idx, naive_test_idx = train_test_split(np.arange(len(X)), test_size=0.20, stratify=y, random_state=42)

    # Save splits
    splits_data = {
        "train_kepids": [int(k) for k in groups_train.unique()],
        "test_kepids": [int(k) for k in groups_test.unique()],
        "cv_folds": cv_folds,
        "naive_random_split": {
            "description": "Naive row-level random split ignoring star grouping (comparison-only)",
            "train_indices": [int(i) for i in naive_train_idx],
            "test_indices": [int(i) for i in naive_test_idx]
        }
    }

    os.makedirs("results", exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(splits_data, f, indent=2)
    print(f"Splits saved to {output_path}")

if __name__ == "__main__":
    generate_splits()
