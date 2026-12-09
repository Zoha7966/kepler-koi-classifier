import os
import pandas as pd
import pytest

def test_test_results_csv_exists_and_counts():
    csv_path = "results/test_results.csv"
    assert os.path.exists(csv_path), f"{csv_path} does not exist"
    df = pd.read_csv(csv_path)
    assert len(df) == 4, f"Expected 4 models in test_results.csv, got {len(df)}"
    for _, row in df.iterrows():
        total = row['tp'] + row['fp'] + row['fn'] + row['tn']
        assert total == 1519, f"Row counts {total} != 1519 for model {row['model']}"
        assert row['tp'] + row['fn'] == 550, f"Positive count {row['tp'] + row['fn']} != 550 for model {row['model']}"
