"""Turn a KoboToolbox export into the survey CSV that build_index.py reads (the 14 template columns).

How to export from Kobo: Data -> Downloads -> type CSV (or XLS) -> choose
"XML values and headers" -> Export. Save the file OUTSIDE the public repo.

Run from the project folder:
    python etl/load_kobo.py path/to/kobo_export.csv data/survey_clean.csv
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Column order the rest of the project expects (same as data/template.csv).
TEMPLATE_COLUMNS = ["transfer_date", "destination_country", "destination_currency", "provider",
                    "amount_usd", "fee_usd", "offered_rate", "received_local", "funding_method",
                    "payout_method", "tax_line_shown", "tax_usd", "send_frequency", "community_area"]

# Question names in the Kobo form (remit_check_survey_xlsform.xlsx). Anything else in an export
# (ids, timestamps, who submitted, notes, the free-text provider_other box) is thrown away.
REQUIRED = ["destination_country", "provider", "transfer_date", "amount_usd", "fee_usd", "offered_rate",
            "funding_method", "payout_method", "tax_line_shown", "send_frequency"]
OPTIONAL = ["received_local", "tax_usd", "community_area"]

CURRENCY = {"Mexico": "MXN", "India": "INR", "Philippines": "PHP"}
NOT_APPROVED = "validation_status_not_approved"


def read_export(path):
    """Read a Kobo export. CSV files may use ; or , between columns, so the separator is detected."""
    if str(path).lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(path, dtype=str)
    return pd.read_csv(path, sep=None, engine="python", dtype=str, encoding="utf-8-sig")


def kobo_to_template(raw):
    """Return (clean_dataframe, report_dict). Raises ValueError if the export has the wrong headers."""
    missing = [c for c in REQUIRED if c not in raw.columns]
    if missing:
        raise ValueError(
            f"This export is missing columns {missing}. In Kobo, export again and choose "
            "'XML values and headers' (not 'labels').")

    report = {"rows_read": int(len(raw)), "dropped_not_approved": 0, "dropped_other_country": 0}
    df = raw.copy()

    # Respect a reviewer's decision in Kobo, if the column exists.
    if "_validation_status" in df.columns:
        bad = df["_validation_status"].astype(str).str.strip() == NOT_APPROVED
        report["dropped_not_approved"] = int(bad.sum())
        df = df[~bad]

    # Only the three launch corridors can be costed.
    df["destination_country"] = df["destination_country"].astype(str).str.strip()
    other = ~df["destination_country"].isin(CURRENCY)
    report["dropped_other_country"] = int(other.sum())
    df = df[~other].copy()

    for col in OPTIONAL:
        if col not in df.columns:
            df[col] = ""

    out = pd.DataFrame(index=df.index)
    out["transfer_date"] = pd.to_datetime(df["transfer_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    out["destination_country"] = df["destination_country"]
    out["destination_currency"] = df["destination_country"].map(CURRENCY)
    # Privacy: the free-text 'provider_other' box is never read. 'other' just becomes "Other".
    out["provider"] = df["provider"].astype(str).str.strip().replace({"other": "Other"})
    for col in ("amount_usd", "fee_usd", "offered_rate", "received_local", "tax_usd"):
        out[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ("funding_method", "payout_method", "tax_line_shown", "send_frequency"):
        out[col] = df[col].astype(str).str.strip()
    area = df["community_area"].fillna("").astype(str).str.strip()
    out["community_area"] = area.replace({"prefer_not_to_say": ""})

    out = out[TEMPLATE_COLUMNS].reset_index(drop=True)
    report["rows_written"] = int(len(out))
    return out, report


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return
    src = argv[1]
    dest = argv[2] if len(argv) > 2 else "data/survey_clean.csv"
    clean, report = kobo_to_template(read_export(src))
    clean.to_csv(dest, index=False)
    print(f"Wrote {dest}")
    for k, v in report.items():
        print(f"  {k}: {v}")
    print("Keep this file out of the public repository. Next: python etl/build_index.py " + dest)


if __name__ == "__main__":
    main(sys.argv)
