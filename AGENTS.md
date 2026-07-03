# AGENTS.md

## Cursor Cloud specific instructions

### What this project is
A single-product, standalone **Python desktop application** ("Advanced Sales Forecasting System" / "PricingAnalyzer"). It loads sales/inventory data from Excel files, runs forecasting/pricing/ABC analysis, and presents results through **Tkinter GUIs**. There are **no backend/web/database servers** — persistence is embedded SQLite (local file) and Excel/JSON files. See `README.md` for the public API and feature overview.

### Services
There is only one runnable "service": the desktop GUI. Standard run/test commands live in `README.md`:
- Enhanced GUI (primary app): `python enhanced_gui.py`
- Basic GUI: `python forecast_gui.py`
- Headless comprehensive tests: `python test_complete_system.py`
- Headless demo: `python demo_system.py`

### Running GUIs headlessly (non-obvious)
- The VM already has a VNC desktop on `DISPLAY=:1`; GUI apps launched with that display are visible to computer-use. If no display is present, wrap with `xvfb-run -a python enhanced_gui.py`.
- `test_complete_system.py` instantiates real Tk windows, so it also needs a display (`xvfb-run -a python test_complete_system.py`) — it is not a pure headless suite.

### Data / startup gotchas
- On launch the enhanced GUI tries to reload the last file recorded in `app_state.json` (`E:/Grid Files/Gridv95.xlsm`, a Windows path that does not exist here). The app tolerates the missing file — just use the **Browse → Load Data** buttons to load a real `.xlsx`/`.xlsm` instead.
- Expected Excel structure: sheets `SalesReceiptLine` (+ optional `InvoiceLine`) and `InventoryItem`. Key sales columns: `SalesReceiptLineItemRefFullName`, `SalesReceiptLineQuantity`, `SalesReceiptLineAmount`, `TxnDate`, `PrefVendorRefFullName`. Inventory sheet uses `Name`/`FullName`/`PrefVendorRefFullName`/`QuantityOnHand`/`PurchaseCost`/`AverageCost`/`IsActive`, etc. Sales `...ItemRefFullName` must match inventory `FullName` for active-item filtering to keep rows.
- `DataManager` caches loaded Excel data as `.pkl` files under `cache/`. If you change an input file with the same name, clear the matching `cache/*.pkl` (or use the GUI's **Force Refresh**) or the stale cache is returned.

### Forecast method caveat (non-obvious)
- In `AdvancedForecastEngine.generate_forecast(...)` (used by the enhanced GUI), the per-item dispatch only handles concrete methods (`weighted_average`, `linear`, `seasonal`, `moving_average`, `exponential`, `exponential_smoothing`, `random_forest`). Passing `ForecastMethod.ALL` logs "Unknown forecast method" and yields **0 results**. Pick a concrete method (the GUI default is `weighted_average`).

### Dependency note
- `requirements.txt` pins `pandas<2.2` and `numpy<2.0`. This is intentional: the code uses `pandas.date_range(freq='M')` (in `demo_system.py` and tests), which raises in pandas ≥ 3.0. Do not loosen these pins without also updating the `freq='M'` usages to `'ME'`.
