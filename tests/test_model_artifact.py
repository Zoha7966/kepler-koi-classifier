import json
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer


def test_model_artifact_exists_and_predicts():
    # 1. models/xgb_final.joblib exists
    model_path = os.path.join("models", "xgb_final.joblib")
    assert os.path.exists(model_path), f"Missing model file: {model_path}"

    # 2. Loaded pipeline's first step is an imputer
    pipeline = joblib.load(model_path)
    first_step_name, first_step_obj = pipeline.steps[0]
    assert isinstance(first_step_obj, SimpleImputer), f"First step must be SimpleImputer, got {type(first_step_obj)}"

    # 3. models/xgb_final_meta.json has 46 features matching results/feature_lists.json
    meta_path = os.path.join("models", "xgb_final_meta.json")
    assert os.path.exists(meta_path), f"Missing metadata file: {meta_path}"

    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)

    main_features = meta.get("main_features", [])
    assert len(main_features) == 46, f"Expected 46 main_features in meta, got {len(main_features)}"

    with open(os.path.join("results", "feature_lists.json"), "r", encoding="utf-8") as f:
        feature_lists = json.load(f)
    assert main_features == feature_lists["main_features"], "main_features in meta does not match results/feature_lists.json"

    # 4. Accepts a 1-row DataFrame with all-NaN features and returns a probability between 0 and 1
    nan_df = pd.DataFrame([{col: np.nan for col in main_features}])
    probs = pipeline.predict_proba(nan_df)
    assert probs.shape == (1, 2), f"Expected predict_proba shape (1, 2), got {probs.shape}"
    prob_pos = probs[0, 1]
    assert 0.0 <= prob_pos <= 1.0, f"Probability for CONFIRMED out of range [0, 1]: {prob_pos}"
