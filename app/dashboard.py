"""Read-only results viewer. Reads only files in results/. No retraining, no hardcoded numbers."""
import os

import pandas as pd

RESULTS = "results"
# The single list of every results file this dashboard reads.
EXPECTED_FILES = [
    "data_audit.md", "leakage_audit.md", "cv_summary.csv", "test_results.csv",
    "pr_curve_test.png", "experiment_A_leakage.csv", "experiment_A_naive_overlap.csv",
    "experiment_B_ablation.csv", "experiment_C_permutation.csv", "error_analysis.md",
    "errors_test.csv",
]
PAGES = ["Overview", "Data and leakage audit", "Model comparison", "Test set detail",
         "Leakage experiment", "Ablations and importance", "Error analysis", "Limitations",
         "Try the model (demo)"]


def path(name):
    return os.path.join(RESULTS, name)


def missing(name):
    return not os.path.exists(path(name))


def read_csv(st, name):
    if missing(name):
        st.warning(f"Missing results file: {name}")
        return None
    return pd.read_csv(path(name))


def read_md(st, name):
    if missing(name):
        st.warning(f"Missing results file: {name}")
        return ""
    with open(path(name), encoding="utf-8") as f:
        return f.read()


def main():
    import streamlit as st
    st.set_page_config(page_title="KOI classifier results", layout="wide")
    page = st.sidebar.radio("Page", PAGES)
    st.sidebar.caption("Read-only viewer of files in results/.")

    if page == "Overview":
        st.title("Kepler KOI: CONFIRMED vs FALSE POSITIVE")
        st.write("Classical-ML study with a leakage audit, star-grouped splits, ablations and honest limitations. "
                 "This is a careful application of standard methods, not a discovery or novel method. "
                 "Labels are NASA's own vetting outcomes. Source: NASA Exoplanet Archive, KOI cumulative table.")
        st.markdown(read_md(st, "data_audit.md"))
    elif page == "Data and leakage audit":
        st.markdown(read_md(st, "leakage_audit.md"))
    elif page == "Model comparison":
        cv = read_csv(st, "cv_summary.csv"); te = read_csv(st, "test_results.csv")
        if cv is not None:
            st.subheader("Cross-validation (mean and std over 5 star-grouped folds, ddof=1)")
            st.dataframe(cv)
            best = cv.sort_values("pr_auc_mean", ascending=False).iloc[0]["model"]
            st.info(f"Best model by CV PR-AUC: {best} (chosen on CV, not on test).")
            st.bar_chart(cv.set_index("model")["pr_auc_mean"])
        if te is not None:
            st.subheader("Held-out test set (evaluated once)")
            st.dataframe(te)
    elif page == "Test set detail":
        te = read_csv(st, "test_results.csv")
        if te is not None:
            model = st.selectbox("Model", te["model"].tolist())
            r = te[te.model == model].iloc[0]
            n_pos, n_neg = int(r.tp + r.fn), int(r.fp + r.tn)
            st.table(pd.DataFrame(
                {"predicted CONFIRMED": [f"{int(r.tp)}/{n_pos}", f"{int(r.fp)}/{n_neg}"],
                 "predicted FALSE POSITIVE": [f"{int(r.fn)}/{n_pos}", f"{int(r.tn)}/{n_neg}"]},
                index=["actual CONFIRMED (k/n)", "actual FALSE POSITIVE (k/n)"]))
        if missing("pr_curve_test.png"):
            st.warning("Missing results file: pr_curve_test.png")
        else:
            st.image(path("pr_curve_test.png"))
    elif page == "Leakage experiment":
        st.write("Shown exactly as measured.")
        a = read_csv(st, "experiment_A_leakage.csv")
        if a is not None:
            st.dataframe(a)
        o = read_csv(st, "experiment_A_naive_overlap.csv")
        if o is not None:
            st.caption("Naive folds: validation rows whose star also appears in that fold's training rows (k/n).")
            o = o.assign(**{"k/n": o.k.astype(str) + "/" + o.n.astype(str)})
            st.dataframe(o[["fold", "k/n"]])
    elif page == "Ablations and importance":
        b = read_csv(st, "experiment_B_ablation.csv")
        if b is not None:
            st.caption("'diagnostics only' and 'without diagnostics' were added after seeing the 0.99 score.")
            st.dataframe(b)
            st.bar_chart(b.set_index("variant")["mean_pr"])
        c = read_csv(st, "experiment_C_permutation.csv")
        if c is not None:
            st.caption("Permutation importance on the test set (top 10). Correlated features share importance.")
            st.dataframe(c.head(10))
    elif page == "Error analysis":
        st.markdown(read_md(st, "error_analysis.md"))
        e = read_csv(st, "errors_test.csv")
        if e is not None:
            st.caption(f"{len(e)} test errors")
            st.dataframe(e[["kepoi_name", "error_type", "prob"]])
    elif page == "Limitations":
        st.markdown("\n".join(["- Labels come from NASA's own vetting process.",
                               "- Kepler data only; small dataset; no light-curve modelling.",
                               "- One test split.",
                               "- Scores are high partly because features are close to NASA's vetting.",
                               "- Hyperparameters were chosen on the reported CV folds (CV slightly optimistic)."]))
    elif page == "Try the model (demo)":
        demo_page(st)


def demo_page(st):
    import json
    import numpy as np

    st.subheader("Try the model (demo)")

    te = read_csv(st, "test_results.csv")
    if te is not None and "xgb" in te["model"].values:
        pr_auc = te[te.model == "xgb"].iloc[0]["pr_auc"]
        st.write(f"Model: XGBoost (Test PR-AUC: {pr_auc:.4f})")
    else:
        st.write("Model: XGBoost")

    st.write("Enter feature values below (leave blank to use training set median):")

    demo_fields = [
        ("koi_period", "days"),
        ("koi_duration", "hours"),
        ("koi_depth", "ppm"),
        ("koi_prad", "Earth radii"),
        ("koi_impact", "dimensionless"),
        ("koi_model_snr", "dimensionless"),
        ("koi_steff", "K"),
        ("koi_srad", "solar radii"),
        ("koi_dikco_msky", "centroid offset, arcsec"),
        ("koi_dicco_msky", "centroid offset, arcsec"),
        ("koi_max_mult_ev", "dimensionless"),
        ("koi_count", "count"),
    ]

    input_data = {}
    has_error = False

    cols = st.columns(2)
    for idx, (feat, unit) in enumerate(demo_fields):
        col = cols[idx % 2]
        with col:
            val_str = st.text_input(feat, value="", key=feat)
            st.caption(f"Unit: {unit}")
            val_str = val_str.strip()
            if val_str:
                try:
                    val_float = float(val_str)
                    input_data[feat] = val_float
                except ValueError:
                    st.error(f"Invalid non-numeric input for {feat}: '{val_str}'")
                    has_error = True

    st.caption("The strongest signals in this model are centroid and vetting diagnostics. Scores from only a few inputs can be far from the full model's score, because missing values are filled with training medians.")

    model_path = os.path.join("models", "xgb_final.joblib")
    meta_path = os.path.join("models", "xgb_final_meta.json")

    if not os.path.exists(model_path):
        st.warning(f"Missing model file: {model_path}")
        return

    if not os.path.exists(meta_path):
        st.warning(f"Missing metadata file: {meta_path}")
        return

    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)
    all_features = meta.get("main_features", [])

    n_filled = len(input_data)
    st.write(f"Filled features: {n_filled}/{len(all_features)}")

    if n_filled < 8:
        st.warning("most features are missing and filled with training medians; the score is unreliable")

    if has_error:
        return

    # Banner ALWAYS above the result
    st.warning("Model score only. NOT a discovery and NOT a validated planet. The model was trained on NASA's labels and the demo uses only a few of its 46 features.")

    # Build 1-row DataFrame with all 46 features in order
    row_dict = {col: [input_data.get(col, np.nan)] for col in all_features}
    df_input = pd.DataFrame(row_dict)

    import joblib
    try:
        model = joblib.load(model_path)
        prob = model.predict_proba(df_input)[0, 1]
        st.subheader(f"Model score for CONFIRMED: {prob:.2f}")
    except Exception as err:
        st.error(f"Failed to load or predict with model: {err}")


if __name__ == "__main__":
    main()
