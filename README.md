# remit-check

A free, bilingual (English/Spanish) tool that shows the real cost of sending money home, plus a community price index for Chicago neighborhoods.

Providers often hide most of the cost in the exchange rate, not the listed fee. Starting in 2026, cash-funded transfers also carry a 1% federal remittance excise tax. remit-check puts these together so a sender can see the full cost of a transfer.

Built for the [Chicago Education Advocacy Cooperative (ChiEAC)](https://www.chieac.org) during the Oct–Dec 2026 fellowship.

**Status:** Working prototype (v1.0 release candidate). The index and dashboard currently use clearly labeled **synthetic demo data**. Real community survey data will replace it as responses reach the privacy threshold.

## Try it

- **Live app:** https://remit-check-fycdumy9azn7e7ftbjs2sx.streamlit.app/
- **Dashboard (synthetic demo data):** https://public.tableau.com/app/profile/suvekshya.neupane/viz/Book1_17640007747120/RemitCheckCommunityCorridorPriceIndex
- **How the numbers are calculated:** [docs/methodology.md](docs/methodology.md)

## What it does

- **Transfer cost calculator (EN/ES):** enter a transfer from a receipt and get the total cost (fee + exchange-rate loss + tax), the cost as a percent, and the yearly cost.
- **World Bank benchmark:** compares your cost with the World Bank Remittance Prices Worldwide median for the same corridor.
- **Community Corridor Price Index:** anonymized community submissions by corridor, neighborhood, and quarter. Groups with fewer than 5 entries are hidden.
- **Provider table:** median cost by provider and corridor (same privacy rule).
- **About page:** plain-language explanation of the method, in English and Spanish.
- **Dashboard:** a public Tableau view of the index.

## Corridors

United States to Mexico (MXN), India (INR), and the Philippines (PHP).

## Data sources

- [World Bank Remittance Prices Worldwide](https://remittanceprices.worldbank.org) (quarterly provider price data)
- [Frankfurter API](https://frankfurter.dev) (ECB reference exchange rates)
- Federal Reserve H.10 (used to cross-check exchange rates)

## Privacy

No names, addresses, or account numbers are collected. There is no free-text field. Uploaded files are not stored. Survey responses are anonymized, and any group with fewer than 5 responses is suppressed before publishing.

## Run it yourself

```
pip install -r requirements.txt
streamlit run app/streamlit_app.py
pytest
```

Build the index from survey data:

```
python etl/load_kobo.py <kobo_export> data/survey_clean.csv
python etl/build_index.py data/survey_clean.csv
```

To try it without real data, run `python etl/make_synthetic.py` first. Its outputs are named `*_demo_synthetic.*`.

## Repository structure

```
remitcheck/   calculation engine (cost, exchange rates, World Bank benchmark)
app/          Streamlit web app
etl/          survey loader (Kobo), synthetic data, index builder
data/         datasets (rate cache is not committed)
docs/         methodology, data dictionary, charter, handoff guide
tests/        automated tests (pytest)
```

## Refreshing the benchmark data

1. Download the latest RPW dataset from the World Bank.
2. Load the sheet `Dataset (from Q2 2016)`.
3. Filter to the latest `period` and to the three corridors.

## Documentation

- [Methodology](docs/methodology.md): how cost, exchange rates, tax, and the index are calculated, plus limitations
- [Data dictionary](docs/data_dictionary.md): survey fields, CSV columns, computed fields
- [Project charter](docs/project_charter.md): scope, users, success metrics, schedule
- [Handoff guide](docs/HANDOFF.md): how ChiEAC staff run, update, and host the project

## License

MIT. See [LICENSE](LICENSE).
