import os
import pandas as pd
import pytest

def test_feature_groups_sum():
    import json
    with open('results/feature_groups.json', 'r') as f:
        groups = json.load(f)
    total = sum(len(v) for v in groups.values())
    assert total == 46, f"Expected 46 features, got {total}"

def test_phase7_csvs_exist():
    for path in [
        'results/experiment_A_leakage.csv',
        'results/experiment_B_ablation.csv',
        'results/experiment_C_permutation.csv',
        'results/experiment_B_per_fold.csv',
        'results/experiment_A_naive_overlap.csv'
    ]:
        assert os.path.exists(path), f"{path} does not exist"
        df = pd.read_csv(path)
        assert len(df) > 0, f"{path} is empty"

def test_experiment_a_naive_overlap_columns():
    df = pd.read_csv('results/experiment_A_naive_overlap.csv')
    assert list(df.columns) == ['fold', 'k', 'n']
    assert len(df) == 5

def test_experiment_b_baseline_matches_a():
    df_a = pd.read_csv('results/experiment_A_leakage.csv')
    df_b = pd.read_csv('results/experiment_B_ablation.csv')
    leak_free = df_a[df_a['variant'] == 'leak-free'].iloc[0]
    b_base = df_b[df_b['variant'] == 'baseline'].iloc[0]
    for col in ['mean_pr', 'std_pr', 'mean_roc', 'std_roc']:
        assert abs(b_base[col] - leak_free[col]) < 1e-9
