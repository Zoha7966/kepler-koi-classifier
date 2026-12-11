import os
import pandas as pd
import pytest

def test_errors_test_csv():
    path = 'results/errors_test.csv'
    assert os.path.exists(path), f"{path} does not exist"
    df = pd.read_csv(path)
    assert len(df) == 37, f"Expected 37 errors, got {len(df)}"
    assert (df['error_type'] == 'FP').sum() == 19
    assert (df['error_type'] == 'FN').sum() == 18
