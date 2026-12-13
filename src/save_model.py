"""Save the final XGBoost model trained on training data only.
STEP 1: Save the final model.
- Load data with src.data.load_labeled(). Build the xgb Pipeline with src.models.get_pipeline using best params from results/best_params.json.
- Fit it ONLY on rows whose kepid is in train_kepids (6068 rows). Seed 42.
- Save it to models/xgb_final.joblib (create models/). Also save models/xgb_final_meta.json with:
  feature list (main_features), best params, number of training rows, and the library versions (sklearn, xgboost).
- Add a verification: predict the test rows at threshold 0.5 and assert tp=532, fp=19, fn=18, tn=950
  equals the xgb row of results/test_results.csv. This is a consistency check of the saved model.
- Show the file size of the .joblib. If it is under 5 MB, say it is safe to commit;
  otherwise add models/*.joblib to .gitignore.
"""
import json
import os

import pandas as pd
import joblib

from src.data import load_labeled
from src.models import get_pipeline


def main():
    # Load data
    X, y, groups = load_labeled()

    # Load best params
    with open("results/best_params.json", "r") as f:
        best_params = json.load(f)

    # Load splits to get train_kepids and test_kepids
    with open("results/splits.json", "r") as f:
        splits = json.load(f)

    train_kepids = set(splits["train_kepids"])
    test_kepids = set(splits["test_kepids"])

    # Build xgb pipeline with best params
    pipe = get_pipeline("xgb", best_params["xgb"])

    # Fit ONLY on rows whose kepid is in train_kepids
    X_train = X.loc[groups.isin(train_kepids)]
    y_train = y.loc[groups.isin(train_kepids)]

    print(f"Training rows: {len(X_train)}")
    pipe.fit(X_train, y_train)

    # Save model
    os.makedirs("models", exist_ok=True)
    joblib.dump(pipe, "models/xgb_final.joblib")
    print(f"Model saved to models/xgb_final.joblib")

    # Save metadata
    with open("results/feature_lists.json", "r") as f:
        feature_lists = json.load(f)
    main_features = feature_lists["main_features"]

    # Get library versions
    import sklearn
    import xgboost

    meta = {
        "feature_list": "results/feature_lists.json",
        "main_features": main_features,
        "best_params": best_params["xgb"],
        "n_training_rows": len(X_train),
        "sklearn_version": sklearn.__version__,
        "xgboost_version": xgboost.__version__,
    }

    with open("models/xgb_final_meta.json", "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Metadata saved to models/xgb_final_meta.json")

    # Verification: predict test rows
    X_test = X.loc[groups.isin(test_kepids)]
    y_test = y.loc[groups.isin(test_kepids)]

    probs = pipe.predict_proba(X_test)[:, 1]
    y_pred = (probs >= 0.5).astype(int)

    tp = int(((y_pred == 1) & (y_test == 1)).sum())
    fp = int(((y_pred == 1) & (y_test == 0)).sum())
    fn = int(((y_pred == 0) & (y_test == 1)).sum())
    tn = int(((y_pred == 0) & (y_test == 0)).sum())

    print(f"Test predictions: tp={tp}, fp={fp}, fn={fn}, tn={tn}")
    print("Expected: tp=532, fp=19, fn=18, tn=950")

    # Read expected from test_results.csv
    expected = pd.read_csv("results/test_results.csv")
    xgb_row = expected[expected.model == "xgb"].iloc[0]
    print(f"Expected from test_results.csv: tp={int(xgb_row.tp)}, fp={int(xgb_row.fp)}, fn={int(xgb_row.fn)}, tn={int(xgb_row.tn)}")

    assert tp == int(xgb_row.tp), f"tp mismatch: {tp} != {int(xgb_row.tp)}"
    assert fp == int(xgb_row.fp), f"fp mismatch: {fp} != {int(xgb_row.fp)}"
    assert fn == int(xgb_row.fn), f"fn mismatch: {fn} != {int(xgb_row.fn)}"
    assert tn == int(xgb_row.tn), f"tn mismatch: {tn} != {int(xgb_row.tn)}"

    print("Verification PASSED: predictions match test_results.csv")

    # Show file size
    joblib_path = "models/xgb_final.joblib"
    size_bytes = os.path.getsize(joblib_path)
    size_mb = size_bytes / (1024 * 1024)
    print(f"File size: {size_mb:.2f} MB ({size_bytes:,} bytes)")

    if size_mb < 5:
        print("Safe to commit: model is under 5 MB")
    else:
        print("Model is 5 MB or larger - adding to .gitignore")
        gitignore_path = ".gitignore"
        with open(gitignore_path, "a") as f:
            f.write("\nmodels/*.joblib")
        print("Added models/*.joblib to .gitignore")


if __name__ == "__main__":
    main()