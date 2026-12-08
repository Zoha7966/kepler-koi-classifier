import os
import pandas as pd
import json

def run_leakage_audit():
    csv_path = "data/raw/koi_cumulative.csv"
    df = pd.read_csv(csv_path, comment='#')

    # Pre-processing for the check
    df_binary = df[df['koi_disposition'].isin(['CONFIRMED', 'FALSE POSITIVE'])].copy()
    confirmed = df_binary[df_binary['koi_disposition'] == 'CONFIRMED']
    fp = df_binary[df_binary['koi_disposition'] == 'FALSE POSITIVE']

    col_classifications = {}
    main_features = []
    dropped_cols = {'identifier': [], 'label-related': [], 'fpflag': [], 'error': [], 'vetting_provenance': [], 'unclear': []}

    for col in df.columns:
        # Check missing fraction difference
        missing_confirmed = confirmed[col].isnull().mean()
        missing_fp = fp[col].isnull().mean()
        diff = abs(missing_confirmed - missing_fp)

        # Categorization
        if col in ['kepid', 'kepoi_name', 'kepler_name']:
            g, r = 'identifier', 'Unique ID.'
        elif col in ['koi_disposition', 'koi_pdisposition', 'koi_score']:
            g, r = 'label-related', 'Target/Score.'
        elif col.startswith('koi_fpflag_'):
            g, r = 'fpflag', 'False positive flag.'
        elif col.endswith('_err1') or col.endswith('_err2'):
            g, r = 'error', 'Measurement error.'
        elif col in ['koi_vet_stat', 'koi_vet_date', 'koi_disp_prov', 'koi_comment', 'koi_tce_delivname', 'koi_tce_plnt_num', 'koi_parm_prov', 'koi_datalink_dvs', 'koi_datalink_dvr', 'koi_fittype', 'koi_sparprov', 'ra_str', 'dec_str', 'koi_quarters', 'koi_delivname']:
            g, r = 'vetting_provenance', 'Metadata/Provenance.'
        elif df[col].nunique() <= 1 or df[col].isnull().all():
            g, r = 'unclear', 'Constant or all-NaN.'
        else:
            g, r = 'feature', 'Physical parameter.'

        # Drop if diff > 0.5 (50 percentage points)
        if diff > 0.5 and g == 'feature':
            g = 'unclear'
            r += f' (Dropped: missing fraction diff {diff:.2f} > 0.5)'

        col_classifications[col] = (g, r)

        if g == 'feature':
            main_features.append(col)
        else:
            dropped_cols.setdefault(g, []).append(col)

    # Save to MD
    os.makedirs("results", exist_ok=True)
    with open("results/leakage_audit.md", "w", encoding="utf-8") as f:
        f.write("# Leakage Audit Report\n\n")
        f.write("## Documented Decision: Uncertainty Columns\n")
        f.write("- **Decision**: DROP all `*_err1` and `*_err2` columns.\n")
        f.write("- **Reason**: To avoid overfit to redundant error magnitudes.\n\n")

        f.write("## Unclear Columns (Must be dropped unless specified otherwise)\n")
        f.write("| Column | Reason | Status |\n|---|---|---|\n")
        for col, (g, r) in col_classifications.items():
            if g == 'unclear':
                f.write(f"| {col} | {r} | Dropped |\n")
        f.write("\n")

        f.write("## Detailed Classification\n")
        f.write("| Column | Group | Reason |\n|---|---|---|\n")
        for col, (g, r) in col_classifications.items():
            f.write(f"| {col} | {g} | {r} |\n")

    # Save features
    with open("results/feature_lists.json", "w", encoding="utf-8") as f:
        json.dump({"main_features": main_features, "leaky_features": main_features + dropped_cols['fpflag']}, f, indent=2)

    print("Audit complete.")

if __name__ == "__main__":
    run_leakage_audit()
