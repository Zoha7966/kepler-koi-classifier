import os
import json
import pandas as pd

def load_labeled(csv_path="data/raw/koi_cumulative.csv", feature_lists_path="results/feature_lists.json"):
    """
    Loads dataset filtered to CONFIRMED and FALSE POSITIVE rows only.

    Returns:
        X (pd.DataFrame): Features defined in feature_lists.json ('main_features').
        y (pd.Series): Binary target (1 for CONFIRMED, 0 for FALSE POSITIVE).
        groups (pd.Series): Star identifiers ('kepid') for grouping.
    """
    df = pd.read_csv(csv_path, comment='#')

    # Filter to CONFIRMED and FALSE POSITIVE
    df_filtered = df[df['koi_disposition'].isin(['CONFIRMED', 'FALSE POSITIVE'])].copy()

    # Target encoding: CONFIRMED -> 1, FALSE POSITIVE -> 0
    y = (df_filtered['koi_disposition'] == 'CONFIRMED').astype(int)
    y.name = 'target'

    # Star groups
    groups = df_filtered['kepid'].copy()
    groups.name = 'kepid'

    # Load main features
    with open(feature_lists_path, 'r') as f:
        feature_lists = json.load(f)
    main_features = feature_lists['main_features']

    X = df_filtered[main_features].copy()

    return X, y, groups
