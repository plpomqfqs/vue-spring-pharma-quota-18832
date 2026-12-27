"""Shared contract assertion helpers for behavior-only API tests."""

from __future__ import annotations

from decimal import Decimal
from typing import Any


def as_money(val: object) -> Decimal:
    return Decimal(str(val)).quantize(Decimal("0.01"))


def assert_v1_otc_order_contract(
    body: Any,
    *,
    expected_clinic_id: int,
    expected_clinic_code: str,
    expected_lot_code: str,
    expected_qty: int,
    expected_unit_price: Decimal,
    expected_total: Decimal,
) -> None:
    assert isinstance(body, dict), f"Expected JSON object, got {type(body)}"
    required_order_keys = {
        "id",
        "orderNumber",
        "clinicId",
        "clinicCode",
        "status",
        "totalAmount",
        "notes",
        "placedAt",
        "items",
    }
    assert required_order_keys.issubset(body.keys()), f"Missing V1 keys: {body.keys()}"
    assert body["status"] == "CONFIRMED", f"Expected V1 OTC status CONFIRMED, got {body['status']}"
    assert body["clinicId"] == expected_clinic_id
    assert body["clinicCode"] == expected_clinic_code
    assert as_money(body["totalAmount"]) == expected_total
    assert len(body["items"]) == 1

    line = body["items"][0]
    required_line_keys = {
        "id",
        "lotCode",
        "skuCode",
        "drugName",
        "scheduleClass",
        "quantity",
        "unitPrice",
        "lineTotal",
    }
    assert required_line_keys.issubset(line.keys()), f"Missing V1 line keys: {line.keys()}"
    assert line["lotCode"] == expected_lot_code
    assert line["scheduleClass"] == "OTC"
    assert line["quantity"] == expected_qty
    assert as_money(line["unitPrice"]) == expected_unit_price
    assert as_money(line["lineTotal"]) == expected_total
