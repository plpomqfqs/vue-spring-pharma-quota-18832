"""Headless Chromium Playwright E2E tests for Vue 3 checkout warnings, split modal, and recalls."""

from __future__ import annotations

from decimal import Decimal

import pytest
from db_probes import DbProbes
from playwright.sync_api import Page, expect, sync_playwright


@pytest.fixture(scope="module")
def browser_page(base_url: str):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()
        page.set_default_timeout(8000)
        page.goto(base_url, wait_until="networkidle", timeout=20000)
        yield page
        context.close()
        browser.close()


def test_e2e_otc_checkout_persists(browser_page: Page, db: DbProbes) -> None:
    page = browser_page
    before_count = db.order_count_for_clinic(7)

    page.get_by_test_id("clinic-select").select_option("7")
    page.get_by_test_id("lot-select").select_option("LOT-418832-002")
    page.get_by_test_id("quantity-input").fill("3")
    page.get_by_test_id("notes-input").fill("E2E OTC standard order")
    page.get_by_test_id("submit-order-btn").click()

    expect(page.get_by_test_id("checkout-success")).to_contain_text("CONFIRMED", timeout=8000)
    assert not page.get_by_test_id("split-modal").is_visible()
    assert db.order_count_for_clinic(7) == before_count + 1


def test_e2e_quota_warning_and_409_rejection(browser_page: Page, db: DbProbes) -> None:
    page = browser_page
    # CLN-004 has CII used 100/120 -> remaining_quota = 20
    before_count = db.order_count_for_clinic(4)

    page.get_by_test_id("clinic-select").select_option("4")
    page.get_by_test_id("quota-panel").wait_for(state="visible", timeout=8000)
    page.get_by_test_id("lot-select").select_option("LOT-418832-020")
    page.get_by_test_id("quantity-input").fill("25")

    warning = page.get_by_test_id("quota-warning")
    expect(warning).to_be_visible(timeout=8000)
    expect(warning).to_contain_text("20", timeout=8000)

    page.get_by_test_id("submit-order-btn").click()
    err_box = page.get_by_test_id("checkout-error")
    expect(err_box).to_be_visible(timeout=8000)
    expect(err_box).to_contain_text("20", timeout=8000)
    assert db.order_count_for_clinic(4) == before_count


def test_e2e_split_backorder_modal_and_persistence(browser_page: Page, db: DbProbes) -> None:
    page = browser_page
    # LOT-418832-004: available_qty=6, unit_price=23.37; order 10 -> 6 READY_TO_SHIP + 4 BACKORDERED = 233.70
    assert int(db.lot_by_code("LOT-418832-004")["available_qty"]) == 6

    page.get_by_test_id("clinic-select").select_option("7")
    page.get_by_test_id("lot-select").select_option("LOT-418832-004")
    page.get_by_test_id("quantity-input").fill("10")
    page.get_by_test_id("notes-input").fill("E2E split backorder modal")
    page.get_by_test_id("submit-order-btn").click()

    modal = page.get_by_test_id("split-modal")
    expect(modal).to_be_visible(timeout=8000)
    expect(modal).to_contain_text("6")
    expect(modal).to_contain_text("4")
    expect(modal).to_contain_text("233.70")

    page.get_by_test_id("confirm-split-btn").click()
    expect(modal).to_be_hidden(timeout=8000)
    expect(page.get_by_test_id("checkout-success")).to_contain_text("PARTIAL_BACKORDER", timeout=8000)
    expect(page.get_by_test_id("orders-table")).to_contain_text("PARTIAL_BACKORDER", timeout=8000)

    assert int(db.lot_by_code("LOT-418832-004")["available_qty"]) == 0
    bound = db.orders_bound_to_lot("LOT-418832-004")
    assert len(bound) == 1
    db_order = db.order_with_lines(int(bound[0]["id"]))
    assert db_order is not None
    assert db_order["status"] == "PARTIAL_BACKORDER"
    assert db_order["total_amount"] == Decimal("233.70")
    assert len(db_order["lines"]) == 2
    ready = next(ln for ln in db_order["lines"] if ln["line_status"] == "READY_TO_SHIP")
    back = next(ln for ln in db_order["lines"] if ln["line_status"] == "BACKORDERED")
    assert ready["quantity"] == 6 and back["quantity"] == 4
    assert back["parent_line_id"] == ready["id"]


def test_e2e_lot_recall_banner_and_hold_transition(
    browser_page: Page,
    base_url: str,
    db: DbProbes,
) -> None:
    page = browser_page
    # LOT-418832-022 has 2 unshipped CONFIRMED orders (#13, #14) and 1 SHIPPED order (#15)
    page.get_by_test_id("recall-lot-select").select_option("LOT-418832-022")
    page.get_by_test_id("recall-reason-input").fill("E2E thermal excursion 418832")
    page.get_by_test_id("trigger-recall-btn").click()

    banner = page.get_by_test_id("recall-banner")
    expect(banner).to_contain_text("LOT-418832-022", timeout=8000)
    expect(banner).to_contain_text("E2E thermal excursion 418832", timeout=8000)
    expect(page.get_by_test_id("orders-table")).to_contain_text("RECALL_HOLD", timeout=8000)

    page.goto(base_url, wait_until="networkidle", timeout=20000)
    expect(page.get_by_test_id("recall-banner")).to_contain_text("LOT-418832-022", timeout=8000)

    bound = db.orders_bound_to_lot("LOT-418832-022")
    statuses = {int(o["id"]): o["status"] for o in bound}
    assert statuses[13] == "RECALL_HOLD"
    assert statuses[14] == "RECALL_HOLD"
    assert statuses[15] == "SHIPPED"
