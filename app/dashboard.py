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
         "Leakage experiment", "Ablations and importance", "Error analysis", "Limitations"]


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
    else:
        st.markdown("\n".join(["- Labels come from NASA's own vetting process.",
                               "- Kepler data only; small dataset; no light-curve modelling.",
                               "- One test split.",
                               "- Scores are high partly because features are close to NASA's vetting.",
                               "- Hyperparameters were chosen on the reported CV folds (CV slightly optimistic)."]))


if __name__ == "__main__":
    main()
