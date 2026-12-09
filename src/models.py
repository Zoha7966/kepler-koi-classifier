import json
import os
import sys
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_auc_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.dummy import DummyClassifier
from src.data import load_labeled

try:
    from xgboost import XGBClassifier
    xgb_imported = True
except ImportError:
    XGBClassifier = HistGradientBoostingClassifier
    xgb_imported = False

def get_pipeline(model_name, params=None):
    if params is None:
        params = {}
    steps = [('imputer', SimpleImputer(strategy='median'))]
    if model_name == 'lr':
        steps.append(('scaler', StandardScaler()))
        steps.append(('model', LogisticRegression(class_weight='balanced', max_iter=2000, random_state=42, **params)))
    elif model_name == 'rf':
        steps.append(('model', RandomForestClassifier(random_state=42, n_jobs=-1, **params)))
    elif model_name == 'xgb':
        if xgb_imported:
            steps.append(('model', XGBClassifier(random_state=42, eval_metric='logloss', **params)))
        else:
            steps.append(('model', HistGradientBoostingClassifier(random_state=42, **params)))
    return Pipeline(steps)
