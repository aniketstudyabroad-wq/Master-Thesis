# Codex instructions

- Use Python only
- Do not invent business rules
- Preserve CSV values exactly
- Treat missing links as explicit errors
- Do not modify source CSVs
- Build the model in small steps
- Write tests for every logic layer
- Current scope is VAT screening only
- Do not implement post-VAT judgment unless explicitly requested

## Cursor Cloud specific instructions

- **Runtime:** Python 3.12 (stdlib only, no external packages).
- **Tests:** `python3 -m unittest discover -v` — runs 12 tests across `tests/test_csv_sheet_summary.py` and `tests/test_csv_upload_app.py`.
- **Dev server:** `python3 csv_upload_app.py` — starts CSV upload UI on `http://127.0.0.1:8000`.
- **No lint tool is configured** in this repo; there is no `pyproject.toml`, `setup.cfg`, or linter config file. If linting is needed, run `python3 -m py_compile csv_sheet_summary.py csv_upload_app.py` as a basic syntax check.
- **No build step** is required; all code runs directly via the Python interpreter.
