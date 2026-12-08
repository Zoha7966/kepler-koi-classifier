import os
import json
import pandas as pd
import pytest
from src.data import load_labeled

def test_kepid_overlap_train_test():
    with open('results/splits.json', 'r') as f:
        splits = json.load(f)
    train_kepids = set(splits['train_kepids'])
    test_kepids = set(splits['test_kepids'])
    overlap = train_kepids.intersection(test_kepids)
    assert len(overlap) == 0, f"Found {len(overlap)} overlapping kepids between train and test"

def test_kepid_overlap_folds():
    with open('results/splits.json', 'r') as f:
        splits = json.load(f)
    for fold_data in splits['cv_folds']:
        fold = fold_data['fold']
        tr_k = set(fold_data['train_kepids'])
        val_k = set(fold_data['val_kepids'])
        overlap = tr_k.intersection(val_k)
        assert len(overlap) == 0, f"Found {len(overlap)} overlapping kepids in fold {fold}"

def test_class_counts_and_filtering():
    X, y, groups = load_labeled()
    # Filtered dataset (CONFIRMED vs FALSE POSITIVE) must equal total rows in X
    df_raw = pd.read_csv('data/raw/koi_cumulative.csv', comment='#')
    filtered_raw = df_raw[df_raw['koi_disposition'].isin(['CONFIRMED', 'FALSE POSITIVE'])]
    assert len(X) == len(filtered_raw) == 7587

    # Check class counts
    n_confirmed = (y == 1).sum()
    n_fp = (y == 0).sum()
    assert n_confirmed + n_fp == len(X) == 7587
    assert n_confirmed == 2748
    assert n_fp == 4839

def test_main_features_no_dropped_cols():
    with open('results/feature_lists.json', 'r') as f:
        fl = json.load(f)
    main_features = fl['main_features']

    forbidden_exact = {'ra', 'dec', 'kepid', 'kepoi_name', 'kepler_name', 'koi_score', 'koi_pdisposition', 'koi_disposition', 'koi_time0', 'koi_time0bk'}
    for col in main_features:
        assert '_err' not in col, f"Feature {col} contains '_err'"
        assert col not in forbidden_exact, f"Feature {col} is forbidden"
        assert not col.startswith('koi_fpflag'), f"Feature {col} starts with 'koi_fpflag'"
