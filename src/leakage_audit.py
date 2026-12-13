"""Leakage audit: assign every column of the KOI cumulative table to one group,
apply the documented drop decisions, run the missing-fraction check, and write
results/leakage_audit.md and results/feature_lists.json (MAIN and LEAKY lists)."""
import json
import os

import pandas as pd

CSV_PATH = "data/raw/koi_cumulative.csv"
IDENTIFIERS = ["kepid", "kepoi_name", "kepler_name", "ra", "dec", "ra_str", "dec_str"]
EPOCHS = ["koi_time0bk", "koi_time0"]
LABEL_RELATED = ["koi_disposition", "koi_pdisposition", "koi_score"]
PROVENANCE = ["koi_vet_stat", "koi_vet_date", "koi_disp_prov", "koi_comment",
              "koi_tce_delivname", "koi_tce_plnt_num", "koi_parm_prov",
              "koi_datalink_dvs", "koi_datalink_dvr", "koi_fittype", "koi_sparprov",
              "koi_quarters", "koi_delivname"]
GRAY_ZONE_NOTE = {
    "koi_count": "Number of KOIs in the system (catalog property).",
    "koi_num_transits": "Number of observed transits.",
    "koi_max_sngle_ev": "Vetting diagnostic: strongest single event.",
    "koi_max_mult_ev": "Vetting diagnostic: multiple event statistic.",
    "koi_bin_oedp_sig": "Odd-even depth significance.",
    "koi_fwm_stat_sig": "Centroid offset significance.",
}
GRAY_PREFIXES = ("koi_fwm_", "koi_dicco_", "koi_dikco_")
THRESHOLD = 0.5


def classify(col, series):
    if col in IDENTIFIERS:
        return "identifier", "Identifier or coordinate."
    if col in EPOCHS:
        return "epoch", "Epoch of first transit: no physical meaning for the label."
    if col in LABEL_RELATED:
        return "label-related", "NASA pipeline label output."
    if col.startswith("koi_fpflag_"):
        return "fpflag", "Vetting flag derived from the decision that sets the label."
    if "_err" in col:
        return "error", "Measurement uncertainty (dropped, see decision)."
    if col in PROVENANCE:
        return "vetting_provenance", "Vetting or provenance metadata."
    if series.isnull().all() or series.nunique() <= 1:
        return "unclear", "Constant or all-NaN in the full table."
    return "feature", "Measurement."


def run_leakage_audit(csv_path=CSV_PATH):
    df = pd.read_csv(csv_path, comment="#")
    lab = df[df["koi_disposition"].isin(["CONFIRMED", "FALSE POSITIVE"])]
    conf, fp = lab[lab.koi_disposition == "CONFIRMED"], lab[lab.koi_disposition == "FALSE POSITIVE"]

    rows, main, fpflags, checks = [], [], [], []
    for col in df.columns:
        g, r = classify(col, df[col])
        if g == "feature":
            mc, mf = conf[col].isnull().sum(), fp[col].isnull().sum()
            diff = abs(mc / len(conf) - mf / len(fp))
            checks.append((col, mc, mf, diff))
            if diff > THRESHOLD:
                g, r = "unclear", f"Dropped: missing-fraction difference {diff:.2f} > {THRESHOLD}."
        if g == "feature":
            main.append(col)
        if g == "fpflag":
            fpflags.append(col)
        rows.append((col, g, r))

    checks.sort(key=lambda t: -t[3])
    os.makedirs("results", exist_ok=True)
    with open("results/leakage_audit.md", "w", encoding="utf-8") as f:
        f.write("# Leakage Audit Report\n\n")
        f.write("## Documented decision: uncertainty columns\n")
        f.write("- **Decision**: DROP every column whose name contains `_err`.\n")
        f.write("- **Reason**: they are measurement uncertainties of other columns, not separate signals; dropping keeps the feature set simple and avoids columns that are often missing.\n\n")
        f.write("## Documented decision: coordinates and epochs\n")
        f.write("- **Decision**: DROP `ra`, `dec`, `koi_time0bk`, `koi_time0`.\n")
        f.write("- **Reason**: positions and the epoch of the first transit identify a target; they carry no physical meaning for the label.\n\n")
        f.write("## Gray zone: centroid and vetting diagnostics (kept in MAIN)\n")
        f.write("These are measurements, not label outputs, but they are close to NASA's own vetting. They are reported as their own ablation group.\n\n")
        f.write("| Column or prefix | Note |\n|---|---|\n")
        for c, n in GRAY_ZONE_NOTE.items():
            f.write(f"| {c} | {n} |\n")
        for p in GRAY_PREFIXES:
            f.write(f"| {p}* | Centroid offset diagnostics. |\n")
        f.write("\n## Group counts\n| Group | Columns |\n|---|---|\n")
        for g in sorted({g for _, g, _ in rows}):
            f.write(f"| {g} | {sum(1 for _, x, _ in rows if x == g)} |\n")
        f.write(f"\nTotal columns: {len(rows)}\n\n")
        f.write("## Missing-fraction check (MAIN candidates, CONFIRMED vs FALSE POSITIVE)\n")
        f.write(f"Threshold for dropping: difference > {THRESHOLD*100:.0f} percentage points. Top 10 differences:\n\n")
        f.write("| Feature | CONFIRMED missing (k/n) | FALSE POSITIVE missing (k/n) | Diff (pp) |\n|---|---|---|---|\n")
        for col, mc, mf, d in checks[:10]:
            f.write(f"| {col} | {mc}/{len(conf)} | {mf}/{len(fp)} | {d*100:.2f} |\n")
        f.write(f"\n**Result**: largest difference {checks[0][3]*100:.2f} pp ({checks[0][0]}); columns above threshold: {sum(1 for c in checks if c[3] > THRESHOLD)}.\n\n")
        f.write("## Every column and its group\n| Column | Group | Reason |\n|---|---|---|\n")
        for col, g, r in rows:
            f.write(f"| {col} | {g} | {r} |\n")
        f.write(f"\n## Final feature lists\n- MAIN: {len(main)}\n- LEAKY (MAIN + fpflags): {len(main) + len(fpflags)}\n")

    with open("results/feature_lists.json", "w", encoding="utf-8") as f:
        json.dump({"main_features": main, "leaky_features": main + fpflags}, f, indent=2)
    print(f"MAIN {len(main)}, LEAKY {len(main) + len(fpflags)}")


if __name__ == "__main__":
    run_leakage_audit()
