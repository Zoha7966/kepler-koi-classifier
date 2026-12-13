import importlib
import os


def test_dashboard_imports_and_expected_files_exist():
    dash = importlib.import_module("app.dashboard")  # streamlit is imported lazily inside main()
    assert len(dash.EXPECTED_FILES) == len(set(dash.EXPECTED_FILES))
    absent = [f for f in dash.EXPECTED_FILES if not os.path.exists(os.path.join("results", f))]
    assert not absent, f"dashboard expects missing files: {absent}"
    assert "Try the model (demo)" in dash.PAGES, "Expected 'Try the model (demo)' in dash.PAGES"
