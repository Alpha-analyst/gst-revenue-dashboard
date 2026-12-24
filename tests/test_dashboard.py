"""Opens the built page in Chrome and compares what a reader sees with the model tables."""
import csv
import pathlib

import pytest

sync_api = pytest.importorskip("playwright.sync_api")
ROOT = pathlib.Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        yield b
        b.close()


@pytest.fixture
def page(browser):
    pg = browser.new_page(viewport={"width": 1280, "height": 900}, accept_downloads=True)
    pg.errors = []
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    pg.goto((ROOT / "docs/index.html").as_uri())
    yield pg
    assert pg.errors == []
    pg.close()


def test_headline_numbers(page):
    kpis = page.inner_text("#kpis")
    for text in ("14,51,413", "+15.9%", "12,36,133", "+14.2%", "2,15,280", "+27.1%"):
        assert text in kpis


def test_month_filter_by_menu_and_by_chart(page):
    page.select_option("#month", "2026-11")
    assert "2,16,548" in page.inner_text("#kpis") and "+113.6%" in page.inner_text("#kpis")
    page.click("#reset")
    page.click('#trend [data-m="2026-08"]')
    assert "1,99,853" in page.inner_text("#kpis")


def test_state_drill_down(page):
    page.click('#rank [data-s="Tamil Nadu"]')
    assert page.inner_text("#stT") == "Tamil Nadu"
    assert "73,343" in page.inner_text("#stF") and "−1.7%" in page.inner_text("#stF")


def test_region_filter_changes_state_and_review_list(page):
    page.select_option("#region", "North East")
    assert page.inner_text("#stT") == "Assam"
    assert "Gujarat" not in page.inner_text("#review") and "Sikkim" in page.inner_text("#review")


def test_download_matches_model(page, tmp_path):
    with page.expect_download() as d:
        page.click("#csv")
    f = tmp_path / "v.csv"
    d.value.save_as(f)
    got = {r["state"]: int(r["2026_crore"]) for r in csv.DictReader(open(f))}
    exp = {r["item"][7:]: int(r["this_year"]) for r in csv.DictReader(open(ROOT / "data/model/expected_results.csv"))
           if r["item"].startswith("State: ")}
    assert got == exp


@pytest.mark.parametrize("width", [360, 768, 1280])
def test_no_sideways_scroll(page, width):
    page.set_viewport_size({"width": width, "height": 800})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
