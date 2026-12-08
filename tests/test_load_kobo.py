import pandas as pd
import pytest

from etl.load_kobo import TEMPLATE_COLUMNS, kobo_to_template, read_export


def raw_rows(**changes):
    base = {"destination_country": "Mexico", "provider": "Ria", "provider_other": "", "transfer_date": "2026-11-05",
            "amount_usd": "300", "fee_usd": "4.99", "offered_rate": "17.2", "received_local": "5160",
            "funding_method": "cash", "payout_method": "cash_pickup", "tax_line_shown": "no", "tax_usd": "",
            "send_frequency": "monthly", "community_area": "South Lawndale",
            "_id": "1", "_submission_time": "2026-11-05T10:00:00", "_submitted_by": "someone"}
    base.update(changes)
    return base


def test_output_has_exactly_the_template_columns_and_no_kobo_extras():
    clean, report = kobo_to_template(pd.DataFrame([raw_rows()]))
    assert list(clean.columns) == TEMPLATE_COLUMNS
    assert report["rows_written"] == 1
    assert clean.loc[0, "destination_currency"] == "MXN"
    assert clean.loc[0, "amount_usd"] == 300.0


def test_free_text_provider_other_is_never_copied():
    clean, _ = kobo_to_template(pd.DataFrame([raw_rows(provider="other", provider_other="Maria's cousin 555-1234")]))
    assert clean.loc[0, "provider"] == "Other"
    assert "555" not in clean.to_csv()


def test_other_country_and_not_approved_rows_are_dropped_and_counted():
    raw = pd.DataFrame([raw_rows(), raw_rows(destination_country="other"),
                        raw_rows(_validation_status="validation_status_not_approved")])
    clean, report = kobo_to_template(raw)
    assert len(clean) == 1
    assert report["dropped_other_country"] == 1
    assert report["dropped_not_approved"] == 1


def test_prefer_not_to_say_becomes_blank():
    clean, _ = kobo_to_template(pd.DataFrame([raw_rows(community_area="prefer_not_to_say")]))
    assert clean.loc[0, "community_area"] == ""


def test_wrong_headers_give_a_helpful_error():
    labels = pd.DataFrame([{"Which country did you send money to?": "Mexico"}])
    with pytest.raises(ValueError, match="XML values and headers"):
        kobo_to_template(labels)


def test_semicolon_csv_is_read(tmp_path):
    f = tmp_path / "export.csv"
    pd.DataFrame([raw_rows()]).to_csv(f, sep=";", index=False)
    clean, _ = kobo_to_template(read_export(f))
    assert len(clean) == 1


def test_clean_file_feeds_the_index_builder(tmp_path):
    from etl.build_index import KEEP, validate_and_cost
    clean, _ = kobo_to_template(pd.DataFrame([raw_rows(), raw_rows(fee_usd="-1")]))
    good, rejected = validate_and_cost(clean[KEEP], lambda cur, day: 17.85)
    assert len(good) == 1 and rejected == {"negative fee": 1}
