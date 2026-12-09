import pytest
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from src.models import get_pipeline

def test_pipeline_structure():
    # Check LR pipeline: imputer first, then scaler, then model
    lr_pipe = get_pipeline('lr', {'C': 1.0})
    assert isinstance(lr_pipe.steps[0][1], SimpleImputer), "First step of LR pipeline must be SimpleImputer"
    assert isinstance(lr_pipe.steps[1][1], StandardScaler), "Second step of LR pipeline must be StandardScaler"

    # Check RF pipeline: imputer first, NO scaler
    rf_pipe = get_pipeline('rf', {'n_estimators': 100})
    assert isinstance(rf_pipe.steps[0][1], SimpleImputer), "First step of RF pipeline must be SimpleImputer"
    scaler_in_rf = any(isinstance(step[1], StandardScaler) for step in rf_pipe.steps)
    assert not scaler_in_rf, "RF pipeline must NOT contain a StandardScaler"

    # Check XGB pipeline: imputer first, NO scaler
    xgb_pipe = get_pipeline('xgb', {'n_estimators': 100})
    assert isinstance(xgb_pipe.steps[0][1], SimpleImputer), "First step of XGB pipeline must be SimpleImputer"
    scaler_in_xgb = any(isinstance(step[1], StandardScaler) for step in xgb_pipe.steps)
    assert not scaler_in_xgb, "XGB pipeline must NOT contain a StandardScaler"
