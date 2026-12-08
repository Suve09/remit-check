# Remit Check: Handoff Guide

For ChiEAC staff and future maintainers. Version 1.0 release candidate, December 2026.

Remit Check is a free, bilingual (English and Spanish) tool that shows what a money transfer really costs, plus a privacy-protected Community Corridor Price Index by Chicago community area. It covers three corridors: United States to Mexico (MXN), India (INR), and the Philippines (PHP).

## 1. Where everything lives

| Piece | Where | Notes |
|---|---|---|
| Code | https://github.com/Suve09/remit-check | Public, MIT license |
| Live app | Streamlit Community Cloud (see the link in the README) | Redeploys automatically when `app/streamlit_app.py` or other repo files change |
| Public dashboard | Tableau Public: https://public.tableau.com/app/profile/suvekshya.neupane/viz/Book1_17640007747120/RemitCheckCommunityCorridorPriceIndex | Currently built on the labeled synthetic dataset |
| Methodology | `docs/methodology.md` | Linked from the app's About page |
| Data dictionary | `docs/data_dictionary.md` | Survey fields, CSV columns, computed fields |
| Survey | KoboToolbox form (bilingual, anonymous) | Form definition: `remit_check_survey_xlsform.xlsx` |

**Accounts.** The GitHub repo, the Streamlit app, the Tableau Public profile, and the Kobo project were all created under the fellow's personal logins. To hand them over:

- **GitHub:** Settings, then Collaborators, to add a ChiEAC account as an admin. Or Settings, Danger Zone, Transfer ownership to a ChiEAC organization account.
- **Streamlit Community Cloud:** apps are tied to the GitHub account that deployed them. After the repo moves, sign in with the ChiEAC GitHub account at share.streamlit.io and deploy the repo again, using main file path `app/streamlit_app.py`.
- **Tableau Public:** open the workbook, choose Save to Tableau Public As, and save it under the ChiEAC profile. The link will change, so update the README and the app's About page.
- **KoboToolbox:** use Share Project to give a ChiEAC account full access, or move the project to a ChiEAC-controlled account. Survey exports contain responses and must stay out of the public repository.

## 2. Folder map

```
remitcheck/   cost.py (true cost), rates.py (exchange rates), benchmark.py (World Bank)
app/          streamlit_app.py (the web app)
etl/          build_index.py (builds the index), make_synthetic.py (demo data)
data/         template.csv, rpw_from_2016.csv, demo and index CSV files
docs/         methodology, data dictionary, this guide
tests/        automated tests (run with pytest)
```

## 3. Run it on your own computer

Requires Python 3.10 or newer (Anaconda works).

```
cd remit-check
python -m pip install -r requirements.txt pytest openpyxl
python -m pytest -q
python -m streamlit run app/streamlit_app.py
```

The tests should all pass. The app opens at http://localhost:8501.

## 4. Build the index

1. Put the survey data in a CSV that follows `data/template.csv` (14 columns, listed in `docs/data_dictionary.md`).
2. Run:
   ```
   python etl\build_index.py data\your_survey_file.csv
   ```
3. Outputs, in the `data` folder: `index_v1.csv`, `provider_v1.csv`, and `index_v1_metadata.json`. If the input file is all synthetic, the outputs are named `*_demo_synthetic.*` instead, so synthetic results can never replace the real index.
4. The metadata file records how many rows were rejected (and why) and how many groups were hidden.

What the script does: keeps only the 14 known columns, rejects bad rows (negative fee, amount over $10,000, unknown payment method, exchange rate far from the mid-market rate), computes each row's true cost, takes medians by corridor, community area, and quarter, hides every group with fewer than 5 entries, and joins the World Bank benchmark. First run needs internet: it saves exchange rates to `data/rates_cache.csv`.

**Known gap.** A raw KoboToolbox export has different column names from `template.csv`. A loader that converts the Kobo export into the template format has not been written yet. Until then, rename the columns by hand to match the template before running the builder. Never commit a real survey export to the public repository.

## 5. Refresh the World Bank data each quarter

1. Download the latest Remittance Prices Worldwide dataset (Excel) from the World Bank (remittanceprices.worldbank.org).
2. Run this once to make the small CSV the code reads:
   ```python
   import pandas as pd
   df = pd.read_excel("rpw_dataset.xlsx", sheet_name="Dataset (from Q2 2016)")
   keep = ["period", "source_name", "destination_name", "firm", "firm_type", "payment instrument",
           "pickup method", "cc1 lcu fee", "cc1 fx margin", "cc1 total cost %", "cc2 total cost %", "transparent"]
   df[df["source_name"] == "United States"][keep].to_csv("data/rpw_from_2016.csv", index=False)
   ```
3. The benchmark code automatically uses the newest quarter in the file. Rebuild the index and check that `rpw_period` in the metadata shows the new quarter.
4. If the sheet name or column names change, update `remitcheck/benchmark.py`.

## 6. Add a corridor

A corridor needs a currency that the free exchange-rate service (Frankfurter, European Central Bank rates) publishes. Check the currency list at frankfurter.dev first. Not every currency is available (for example, the Guatemalan quetzal may not be).

Then update, with the same currency code and country name:

1. `remitcheck/rates.py`: `CURRENCIES`
2. `remitcheck/benchmark.py`: `CORRIDORS`
3. `etl/build_index.py`: `CORRIDOR_CURRENCY`
4. `app/streamlit_app.py`: `CURRENCY` and `COUNTRY_ES`
5. `etl/make_synthetic.py`: `CORRIDORS` (for demo data)
6. The survey form's country list
7. Add tests in `tests/`, then run `python -m pytest -q`

## 7. Rules that must not change

- No names, phone numbers, emails, addresses, account numbers, receipt images, or immigration status are ever collected.
- Groups with fewer than 5 entries are never published (`MIN_N = 5` in `etl/build_index.py`).
- Only aggregates are published, never row-level data.
- Every provider is measured the same way. Wording is neutral, and the app gives information, not financial advice.
- Synthetic data is always labeled as synthetic.

## 8. Assumptions to review

- "A few times a year" counts as 4 transfers per year (the brief does not define it).
- The World Bank benchmark is per corridor and for a $200 transfer. It is not matched by payment method.
- "Far from the mid-market rate" means more than 5% better or more than 25% worse.
- The sponsor-neutrality wording in `docs/methodology.md` is a draft for ChiEAC to confirm.

## 9. Known limitations and next steps

- The real index needs more survey responses. The dashboard uses the labeled synthetic dataset until each published group has at least 5 entries.
- The app has two pages (Check One Transfer, and About and methodology). The planned My Year and Compare Providers pages are not built.
- The Spanish text needs review by a fluent speaker.
- The app is on a `*.streamlit.app` address. A stable ChiEAC domain needs a decision on the subdomain, who manages DNS, and hosting. A host that supports custom domains, such as Render, can run the same app from this repo.
- Free Streamlit apps go to sleep when idle, so the first visit after a quiet period can take about a minute.

## 10. Maintenance checklist

- **Each quarter:** refresh the World Bank data (section 5), rebuild the index, update the dashboard, and check the data date shown in its footer.
- **Each month:** open the live app and run a test transfer to confirm exchange rates still load.
- **Before any change:** run `python -m pytest -q`. All tests must pass.
- **Release:** on GitHub, open Releases, then Create a new release, and tag it `v1.0-rc` (or `v1.0` when final).
