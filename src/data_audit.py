import os
import sys
import pandas as pd
import json

def run_data_audit():
    csv_path = "data/raw/koi_cumulative.csv"
    if not os.path.exists(csv_path):
        print(f"ERROR: File not found at {csv_path}")
        sys.exit(1)

    df = pd.read_csv(csv_path, comment='#')

    n_rows, n_cols = df.shape
    total_missing = int(df.isnull().sum().sum())
    n_duplicates = int(df.duplicated().sum())
    n_unique_kepid = int(df['kepid'].nunique())

    kepid_counts = df.groupby('kepid').size()
    min_per_star = int(kepid_counts.min())
    mean_per_star = float(kepid_counts.mean())
    max_per_star = int(kepid_counts.max())

    disp_counts = df['koi_disposition'].value_counts()

    # Filtered dataset (CONFIRMED vs FALSE POSITIVE)
    df_binary = df[df['koi_disposition'].isin(['CONFIRMED', 'FALSE POSITIVE'])].copy()
    n_binary = len(df_binary)
    n_binary_unique_stars = df_binary['kepid'].nunique()
    bin_disp = df_binary['koi_disposition'].value_counts()

    # Load main features from results/feature_lists.json
    feature_lists_path = "results/feature_lists.json"
    if os.path.exists(feature_lists_path):
        with open(feature_lists_path, "r") as f:
            fl = json.load(f)
            main_features = fl.get("main_features", [])
    else:
        main_features = []

    # Missing values per MAIN feature
    missing_per_main = {}
    for col in main_features:
        if col in df.columns:
            missing_per_main[col] = int(df[col].isnull().sum())
        else:
            missing_per_main[col] = 0

    # Generate data_audit.md
    os.makedirs("results", exist_ok=True)
    audit_md_content = f"""# Data Audit Report

## Dataset Overview
- **Source**: NASA Exoplanet Archive - Kepler Objects of Interest (KOI) Cumulative Table
- **Total Rows**: {n_rows}
- **Total Columns**: {n_cols}
- **Total Missing Cell Values**: {total_missing}
- **Duplicate Rows**: {n_duplicates}
- **Unique Stars (`kepid`)**: {n_unique_kepid}
- **Rows per Star**: Min = {min_per_star}, Mean = {mean_per_star:.2f}, Max = {max_per_star}
- **Filtered set: {n_binary} rows, {n_binary_unique_stars} unique stars**

## Target Variable Breakdown (`koi_disposition`)

### Full Dataset ({n_rows} rows)
| Disposition | Count (k/n) | Percentage |
| :--- | :--- | :--- |
| **FALSE POSITIVE** | {disp_counts.get('FALSE POSITIVE', 0)}/{n_rows} | {(disp_counts.get('FALSE POSITIVE', 0)/n_rows)*100:.2f}% |
| **CONFIRMED** | {disp_counts.get('CONFIRMED', 0)}/{n_rows} | {(disp_counts.get('CONFIRMED', 0)/n_rows)*100:.2f}% |
| **CANDIDATE** | {disp_counts.get('CANDIDATE', 0)}/{n_rows} | {(disp_counts.get('CANDIDATE', 0)/n_rows)*100:.2f}% |

### Filtered Dataset ({n_binary} rows: CONFIRMED vs FALSE POSITIVE)
| Disposition | Count (k/n) | Percentage |
| :--- | :--- | :--- |
| **FALSE POSITIVE** | {bin_disp.get('FALSE POSITIVE', 0)}/{n_binary} | {(bin_disp.get('FALSE POSITIVE', 0)/n_binary)*100:.2f}% |
| **CONFIRMED** | {bin_disp.get('CONFIRMED', 0)}/{n_binary} | {(bin_disp.get('CONFIRMED', 0)/n_binary)*100:.2f}% |

## Missing Values per MAIN Feature ({len(main_features)} features)
| Feature | Missing Count | Missing Percentage |
| :--- | :--- | :--- |
"""
    for col, m_count in missing_per_main.items():
        m_pct = (m_count / n_rows) * 100
        audit_md_content += f"| {col} | {m_count} | {m_pct:.2f}% |\n"

    audit_md_content += f"""
## Column Inventory ({n_cols} columns)
```
{', '.join(df.columns.tolist())}
```
"""
    with open("results/data_audit.md", "w", encoding="utf-8") as f:
        f.write(audit_md_content)

    print(f"Filtered set: {n_binary} rows, {n_binary_unique_stars} unique stars")
    print("Saved report to results/data_audit.md")

if __name__ == "__main__":
    run_data_audit()
