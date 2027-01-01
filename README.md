# Project 03 — E-commerce Sales Analysis

## Steamlit Live Application

https://sanketh-ecommerce-analysis.streamlit.app/

**Phase 21 · Beginner · Python, SQL, SQLite, Pandas, EDA, visualization**

## Real-world problem
An online retailer wants a reliable transaction-level sales briefing to identify when purchase value peaks, which countries and stock codes contribute most, how identified customers purchase repeatedly, and how cancellations affect signed transaction value. This project develops a reproducible SQLite database, eight SQL reports and independent Pandas reconciliations.

## Original dataset
UCI Online Retail: real historical transactions from a UK-based online retailer, 1 December 2010 to 9 December 2011. It contains 541,909 line records and eight original fields, including identifiers. Many customers may be wholesalers. The complete original publisher ZIP (containing the unchanged Excel workbook) is included.

- Source: https://archive.ics.uci.edu/dataset/352/online+retail
- Citation: Chen, D. (2015). Online Retail [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33
- License: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
- Archive provenance and SHA-256: `data/source_manifest.json`

This project uses original data, not synthetic transactions. The processed CSV and database are adaptations. Include attribution if redistributing the dataset and do not attempt to link customer IDs to real people.

## Research questions
1. What is the gross positive purchase value and invoice count?
2. How much recorded cancellation and other signed adjustment value is present?
3. Which complete months have the greatest purchase value?
4. Which markets outside the UK contribute the most?
5. Which recorded stock codes contribute the most gross purchase value?
6. What proportion of identified purchasing customers have two or more invoices?
7. How do purchase invoice counts vary by weekday and invoice value band?
8. Do SQL and Pandas provide the same KPI totals?

## Run on Windows (PowerShell, VS Code)
Extract the ZIP, open the project folder containing `run.py` and run:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Python 3.10+ recommended. First rebuild can take a minute or several minutes because it parses the complete Excel workbook and creates a database and CSV. The pre-generated data and reports are also included. SQLite uses Python's built-in sqlite3; no database server or API key is needed.

For the notebook (avoids Windows PATH problems):

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
.\.venv\Scripts\python.exe -m jupyterlab
```

Open `notebooks/ecommerce_sales_analysis.ipynb` and choose **Run → Run All Cells**. The notebook uses the existing processed database, and demonstrates independent SQL/Pandas analysis. Run the pipeline first if the database/CSV is absent. Replace the Windows interpreter path with `.venv/bin/python` on macOS/Linux.

## Structure
- `data/original/online_retail.zip`: complete original UCI workbook archive.
- `data/source_manifest.json`: source and checksum.
- `data/processed/transactions.csv`: all normalized original lines plus derived fields.
- `data/processed/retail.sqlite`: populated SQLite database.
- `data/DICTIONARY.md`: full field and metric definitions.
- `sql/schema.sql`: database table, indexes and derived classification view.
- `sql/01_kpis.sql` through `08_invoice_value_bands.sql`: eight executable SQLite analyses.
- `sql/example_join.sql`: supplementary JOIN and CTE practice for monthly market share.
- `src/analysis.py`: ingestion, validation, DB creation, SQL execution, Pandas reconciliation and chart generation.
- `run.py`: automated pipeline.
- `download_data.py`: restore original pinned source.
- `notebooks/ecommerce_sales_analysis.ipynb`: practical notebook.
- `reports/`: eight SQL output CSVs, eight charts, quality/metrics JSON, findings and validation logs.
- `tests/`: automated tests.
- `LEARNING_PLAN.md`: practice tasks.

## Data policy and business definitions
The workbook has real transaction **lines**, not one row per order. Each source row is assigned a local line ID. It is not a source unique line-item identifier.

- **Purchase:** a non-C invoice, positive quantity and positive unit price. This includes any recorded eligible stock code (e.g. postage/administrative entries), not exclusively merchandise.
- **Cancellation:** an invoice starting with C (case-insensitive), negative quantity and positive price; reported as positive cancellation value. Do not assume every cancellation is linked to a purchase in this dataset.
- **Other adjustments:** all remaining positive-price nonzero-quantity lines that are not purchases/cancellations.
- **Excluded from analytical monetary KPIs:** price <= 0 or quantity == 0, but all rows remain in the normalized table and the quality report. Some excluded negative-price records may be accounting adjustments, so we do not claim to reconstruct audited net revenue.
- **Gross purchase value:** sum quantity × unit price for eligible purchases.
- **Signed eligible transaction value:** gross purchase value minus cancellation value plus signed other adjustments.
- **Average gross invoice value:** gross divided by distinct purchase invoice IDs. Not the same as mean line value.
- **Cancellation-value/gross ratio:** value ratio over the same observed period, not a true return rate or linked-order cancellation probability.
- **Repeat customer:** identified customer with two or more distinct positive-purchase invoices observed in the period. Unknown customer IDs excluded from customer counts but included in purchase value and invoice count; not a lifetime retention metric.
- **Duplicates:** retain all source rows because there is no original unique line ID; count exact duplicated original rows after first and show gross value if they were removed as a sensitivity check.
- **Money:** store in integer units equal to 0.0001 GBP and convert to GBP in report tables. No rounding until display; valid recorded precision is checked.
- **Dates:** use recorded invoice date/time without inferring timezone. December 2011 is incomplete (through 9 December); comparisons of complete months exclude it. Only one observed year-like period, not a robust seasonal forecast.
- **Stock codes:** preserve original codes and choose most frequent observed purchase description as a label; not silently removing service charges or merging variants.
- **Countries:** use source country labels; no geographic or currency conversion assumptions.

## SQL usage
A SQLite-compatible client can open `data/processed/retail.sqlite`. Alternatively, run:

```python
import sqlite3, pandas as pd
with sqlite3.connect("data/processed/retail.sqlite") as con:
    print(pd.read_sql_query("SELECT line_class, COUNT(*) AS lines FROM transaction_lines GROUP BY line_class", con))
```

The `transaction_lines` view computes month, exact line value and class. Read query files independently; report CSVs include both precise scaled integers and GBP conversions. Pandas independently calculates KPI totals, monthly/country/stock groups and validates equality against SQLite.

## Limits
Historical data from one retailer, not today's e-commerce market. Prices and quantities alone do not expose cost, margin, shipping, tax, advertising attribution or payment settlement; gross purchase and signed eligible values are transaction-value proxies, not audited revenue or profit. Missing customer IDs limit customer analysis. The final month is partial, duplication is ambiguous, and invoicing/cancellation records do not establish causation or individual behavior outside the observed period.
