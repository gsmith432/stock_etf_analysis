# AGENTS.md

## Cursor Cloud specific instructions

This is a single-product Python project: the **Asset Performance Matrix** Streamlit dashboard. Setup and run commands live in `README.md` and `start_app.sh`; only the non-obvious caveats are captured here.

### Services

| Service | Command | Port | Notes |
| --- | --- | --- | --- |
| Streamlit dashboard (`app/streamlit_app.py`) | `python3 -m streamlit run app/streamlit_app.py --server.port 8501 --server.headless true` | 8501 | The product UI. Reads the committed cache `data_files/asset_data_cache.json`, so it runs fully offline with no API keys. |

### Run/build/test caveats

- **Run via `python3 -m streamlit ...`**, not the bare `streamlit` command. Deps install to `~/.local/bin` (not on `PATH`), so the bare `streamlit` binary is not found. The module form is PATH-independent.
- **Do not use `./start_app.sh` as-is in this environment.** It runs `pip install` (needs `--break-system-packages` on this Ubuntu/PEP-668 image) and `python code/data_prefetcher.py` (live network fetch). Dependencies are already installed by the update script; just run the Streamlit command above.
- **`jinja2>=3.1.5` is required** for the pandas `DataFrame.style` heatmap; it is NOT listed in `requirements.txt` and the base image ships an older jinja2. Without it the dashboard crashes with `AttributeError: The 'style' accessor requires Jinja2`. The update script installs it explicitly.
- **No test suite and no linter config** exist in this repo (no pytest/ruff/flake8/pyproject). "Testing" means running the dashboard and exercising the sidebar filters.
- `code/example_usage.py` is a fully offline demo (`python3 code/example_usage.py`) useful for a quick smoke check of the analysis logic without network.

### Optional / network-dependent pieces (not needed to run the dashboard)

- `python code/data_prefetcher.py` refreshes `asset_data_cache.json` from live APIs (Twelve Data + Coinbase). Optional `TWELVE_DATA_API_KEY` env var; a demo key is hardcoded as fallback.
- `scripts/update_watchlist.py` is a separate one-shot Cursor-Canvas generator needing `yfinance` (not in `requirements.txt`). The bundled `vendor/` deps are macOS binaries and will not import on Linux.
