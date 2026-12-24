import csv
import pathlib
import re

import pytest

from gstbi.build import load_raw, prior
from gstbi.checks import check_month
from gstbi.states import STATES

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = ROOT / "data/model"


def table(name):
    with open(MODEL / f"{name}.csv", newline="") as f:
        return list(csv.DictReader(f))


def failed(rows, total, nat):
    return {c["check"] for c in check_month("2026-11", rows, total, nat) if c["result"] == "FAIL"}


@pytest.fixture
def november():
    rows, total, nat = load_raw()["2026-11"]
    return dict(rows), total, dict(nat)


def test_real_data_passes_every_check():
    for m, (s, t, n) in load_raw().items():
        assert all(c["result"] == "PASS" for c in check_month(m, s, t, n))


def test_mistyped_state_is_caught(november):
    rows, total, nat = november
    rows["Gujarat"] = (10281, 14517, 38)          # digits swapped
    assert "States add to published total, this year" in failed(rows, total, nat)


def test_two_errors_that_cancel_are_still_caught(november):
    rows, total, nat = november
    rows["Goa"] = (516, 686, 14)
    rows["Bihar"] = (1409, 1634, 23)
    assert failed(rows, total, nat) == {"Published growth rates recompute"}


def test_missing_state_is_caught(november):
    rows, total, nat = november
    del rows["Lakshadweep"]
    assert "All 38 rows present" in failed(rows, total, nat)


def test_wrong_refund_is_caught(november):
    rows, total, nat = november
    nat["Total refunds"] = (18196, 38685)
    assert failed(rows, total, nat) == {"Gross - refunds = net"}


def test_model_keys_are_unique_and_match():
    fact = table("fact_state_gst")
    assert len({(r["date"], r["state_code"]) for r in fact}) == len(fact) == 38 * 14
    assert {r["state_code"] for r in fact} == {r["state_code"] for r in table("dim_state")}
    assert {r["date"] for r in fact} <= {r["date"] for r in table("dim_date")}
    assert len({v[0] for v in STATES.values()}) == 38


def test_date_table_is_continuous_for_power_bi_time_intelligence():
    d = table("dim_date")
    assert len(d) == 730 and d[0]["date"] == "2025-04-01" and d[-1]["date"] == "2027-03-31"
    assert d[0]["fiscal_year"] == "FY 2025-26" and d[0]["fiscal_month_no"] == "1" and d[-1]["fiscal_quarter"] == "Q4"


def test_sql_totals_match_raw_files():
    raw = load_raw()
    exp = {r["item"]: r for r in table("expected_results")}
    for s in STATES:
        assert int(exp[f"State: {s}"]["this_year"]) == sum(v[0][s][1] for v in raw.values())
        assert int(exp[f"State: {s}"]["last_year"]) == sum(v[0][s][0] for v in raw.values())


def test_review_list_follows_its_rule():
    got = {(r["month"], r["state"]) for r in table("review_list")}
    want = {(m, s) for m, (rows, _, _) in load_raw().items() for s, (p, c, _) in rows.items()
            if STATES[s][2] != "Other" and p >= 200 and round(abs(100 * (c - p) / p), 1) >= 30}
    assert got == want


def test_prior_month():
    assert prior("2026-05") == "2025-05"


def test_dax_only_uses_columns_and_measures_that_exist():
    dax = (ROOT / "powerbi/measures.dax").read_text()
    dax = "\n".join(line for line in dax.splitlines() if not line.startswith("//"))
    for t, col in re.findall(r"(\w+)\[([^\]]+)\]", dax):
        assert col in table(t)[0], f"{t}[{col}]"
    names = set(re.findall(r"^([A-Z][^=\n]*?) =", dax, re.M))
    assert set(re.findall(r"(?<!\w)\[([^\]]+)\]", dax)) <= names
    assert dax.count("(") == dax.count(")")
