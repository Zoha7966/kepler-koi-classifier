import json
import pandas as pd
import numpy as np
import sys
import os

# Add root to path
sys.path.append('C:/ZOHA/VS_Code/exoplanet_classifier')

from src.data import load_labeled
from src.models import get_pipeline

# 1. Load data & splits
X, y, groups = load_labeled()
with open('results/splits.json', 'r') as f:
    splits = json.load(f)

train_kepids = set(splits['train_kepids'])
test_kepids = set(splits['test_kepids'])

train_mask = groups.isin(train_kepids)
test_mask = groups.isin(test_kepids)

X_train = X[train_mask].reset_index(drop=True)
y_train = y[train_mask].reset_index(drop=True)

X_test = X[test_mask].reset_index(drop=True)
y_test = y[test_mask].reset_index(drop=True)

# Load best params
with open('results/best_params.json', 'r') as f:
    best_params = json.load(f)

# Fit XGB
model = get_pipeline('xgb', best_params.get('xgb', {}))
model.fit(X_train, y_train)

# Predict
y_prob = model.predict_proba(X_test)[:, 1]
y_pred = (y_prob >= 0.5).astype(int)

# Metrics
from sklearn.metrics import confusion_matrix
tn, fp, fn, tp = confusion_matrix(y_test, y_pred, labels=[0, 1]).ravel()
print(f"tp {tp}, fp {fp}, fn {fn}, tn {tn}")

# 2. Compute medians/counts
cols = ['koi_model_snr', 'koi_prad', 'koi_depth', 'koi_period', 'koi_max_mult_ev', 'koi_dikco_msky', 'koi_count']
test_df = X_test.copy()
test_df['target'] = y_test
test_df['pred'] = y_pred

# Error types
test_df['error_type'] = 'Correct'
test_df.loc[(test_df['target'] == 0) & (test_df['pred'] == 1), 'error_type'] = 'FP'
test_df.loc[(test_df['target'] == 1) & (test_df['pred'] == 0), 'error_type'] = 'FN'
test_df.loc[(test_df['target'] == 0) & (test_df['pred'] == 0), 'error_type'] = 'Correct_TN'
test_df.loc[(test_df['target'] == 1) & (test_df['pred'] == 1), 'error_type'] = 'Correct_TP'

res = []
for et in ['FP', 'FN', 'Correct_TN', 'Correct_TP']:
    sdf = test_df[test_df['error_type'] == et]
    row = {'error_type': et}
    for col in cols:
        vals = sdf[col].dropna()
        row[f'{col}_median'] = vals.median()
        row[f'{col}_count'] = f"{len(vals)}/{len(sdf)}"
    res.append(row)

group_medians_df = pd.DataFrame(res)
group_medians_df.to_csv('results/group_medians_test.csv', index=False)
print("Saved group_medians_test.csv")

# 3. Read results/errors_test.csv, compute FN and FP medians per feature, assert they equal results/group_medians_test.csv within 1e-9
errors_df = pd.read_csv('results/errors_test.csv')
computed_group_df = group_medians_df.set_index('error_type')

for et in ['FN', 'FP']:
    err_sub = errors_df[errors_df['error_type'] == et]
    for col in cols:
        vals = err_sub[col].dropna()
        err_median = vals.median()
        grp_median = computed_group_df.loc[et, f'{col}_median']
        assert abs(err_median - grp_median) < 1e-9, f"Mismatch for {et} {col}: {err_median} vs {grp_median}"

print("Assertions passed (computed from errors_test.csv vs group_medians_test.csv within 1e-9).")

# 4. Regenerate results/error_analysis.md from code
# Load test_results.csv
test_res_df = pd.read_csv('results/test_results.csv')
xgb_res = test_res_df[test_res_df['model'] == 'xgb'].iloc[0]
n_fp = int(xgb_res['fp'])
n_fn = int(xgb_res['fn'])
n_tn = int(xgb_res['tn'])
n_tp = int(xgb_res['tp'])
tot_neg = n_fp + n_tn # 19 + 950 = 969
tot_pos = n_fn + n_tp # 18 + 532 = 550

# Probability summary from errors_test.csv
fn_probs = errors_df[errors_df['error_type'] == 'FN']['prob'].astype(float)
fp_probs = errors_df[errors_df['error_type'] == 'FP']['prob'].astype(float)
fn_median_p = fn_probs.median()
fn_min_p, fn_max_p = fn_probs.min(), fn_probs.max()
fp_median_p = fp_probs.median()
fp_min_p, fp_max_p = fp_probs.min(), fp_probs.max()

borderline_count = ((errors_df['prob'].astype(float) >= 0.3) & (errors_df['prob'].astype(float) <= 0.7)).sum()
tot_errors = len(errors_df)

# Preserve existing Observations text if present in current error_analysis.md
existing_obs = ""
if os.path.exists('results/error_analysis.md'):
    with open('results/error_analysis.md', 'r') as f:
        content = f.read()
    if '## My observations (Zoha)' in content:
        obs_part = content.split('## My observations (Zoha)')[1].split('## Limitations')[0].strip()
        existing_obs = obs_part

# Medians table with FOUR columns FN, FP, correct_tp, correct_tn read from results/group_medians_test.csv, each cell with its non-missing count k/n
g_df = pd.read_csv('results/group_medians_test.csv').set_index('error_type')

table_lines = [
    "Feature | FN | FP | Correct TP | Correct TN",
    "--- | --- | --- | --- | ---"
]

for col in cols:
    fn_val = f"{g_df.loc['FN', f'{col}_median']:.4f} ({g_df.loc['FN', f'{col}_count']})"
    fp_val = f"{g_df.loc['FP', f'{col}_median']:.4f} ({g_df.loc['FP', f'{col}_count']})"
    tp_val = f"{g_df.loc['Correct_TP', f'{col}_median']:.4f} ({g_df.loc['Correct_TP', f'{col}_count']})"
    tn_val = f"{g_df.loc['Correct_TN', f'{col}_median']:.4f} ({g_df.loc['Correct_TN', f'{col}_count']})"
    table_lines.append(f"{col} | {fn_val} | {fp_val} | {tp_val} | {tn_val}")

table_str = "\n".join(table_lines)

md_content = f"""counts as k/n (FP {n_fp}/{tot_neg}, FN {n_fn}/{tot_pos})

### Probability summary
- **FN**: Median {fn_median_p:.6f}, Range {fn_min_p:.6f} - {fn_max_p:.6f}
- **FP**: Median {fp_median_p:.6f}, Range {fp_min_p:.6f} - {fp_max_p:.6f}
- **Errors with prob 0.3-0.7**: {borderline_count}/{tot_errors}

### Group Medians
{table_str}

## My observations (Zoha)
{existing_obs}

## Limitations
Descriptive only, from the 37 test errors (19 FP, 18 FN). Not tested causes.
- 6/18 false negatives have koi_prad >= 10.
- 18/18 false positives with a koi_dikco_msky value have it below 1 (one FP has it missing).
- Errors are not limited to low signal: 7/19 FP have koi_model_snr > 100 and 6/19 have it < 20; FN split 6/18 above 100 and 7/18 below 10.
- 3/18 FN have koi_max_mult_ev and koi_dikco_msky missing.
"""

with open('results/error_analysis.md', 'w') as f:
    f.write(md_content)

print("Regenerated results/error_analysis.md successfully.")
