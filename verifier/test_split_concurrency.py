"""Behavior-only concurrency and split-backorder NUMERIC(12,2) parity tests."""

from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

from db_probes import DbProbes
from http_client import ApiClient, HttpResponse


def _dec(val: object) -> Decimal:
    return Decimal(str(val)).quantize(Decimal("0.01"))


def test_concurrent_quota_race_16_threads(api: ApiClient, db: DbProbes) -> None:
    # CLN-005: c2_quota_30d=100, seeded rolling 30d CII usage = 80 -> remaining = 20
    assert db.clinic_rolling_30d_usage(5, "CII") == 80
    lot_before = db.lot_by_code("LOT-418832-019")
    assert lot_before is not None
    stock_before = int(lot_before["available_qty"])
    assert stock_before >= 320

    workers = 16
    barrier = threading.Barrier(workers)

    def worker(idx: int) -> HttpResponse:
        client = ApiClient(base_url=f"{api.scheme}://{api.host}:{api.port}")
        barrier.wait(timeout=15.0)
        return client.post(
            "/api/orders/",
            json_data={
                "clinicId": 5,
                "notes": f"Concurrent CII race #{idx}",
                "items": [{"lotCode": "LOT-418832-019", "quantity": 20}],
            },
        )

    with ThreadPoolExecutor(max_workers=workers) as pool:
        responses = list(pool.map(worker, range(workers)))

    created = [r for r in responses if r.status == 201]
    conflicts = [r for r in responses if r.status == 409]
    others = [r for r in responses if r.status not in (201, 409)]

    assert len(others) == 0, f"Unexpected non-201/409 statuses: {[(r.status, r.text) for r in others]}"
    assert len(created) == 1, f"Expected exactly 1x201, got {len(created)}x201 and {len(conflicts)}x409"
    assert len(conflicts) == 15, f"Expected exactly 15x409, got {len(conflicts)}"

    for resp in conflicts:
        assert isinstance(resp.json_body, dict), f"409 body not JSON: {resp.text}"
        assert "remaining_quota" in resp.json_body, f"Missing remaining_quota in 409: {resp.json_body}"
        assert int(resp.json_body["remaining_quota"]) == 0

    # Zero DB drift: rolling 30d CII usage for CLN-005 == 100 and lot decremented by exactly 20
    assert db.clinic_rolling_30d_usage(5, "CII") == 100
    assert int(db.lot_by_code("LOT-418832-019")["available_qty"]) == stock_before - 20


def test_partial_inventory_split_backorder_numeric_parity(api: ApiClient, db: DbProbes) -> None:
    # LOT-418832-003: available_qty=7, unit_price=19.99; order 12 -> 7 READY_TO_SHIP + 5 BACKORDERED
    lot_before = db.lot_by_code("LOT-418832-003")
    assert lot_before is not None
    assert int(lot_before["available_qty"]) == 7

    resp = api.post(
        "/api/orders/",
        json_data={
            "clinicId": 3,
            "notes": "Partial stock split backorder parity",
            "items": [{"lotCode": "LOT-418832-003", "quantity": 12}],
        },
    )
    assert resp.status == 201, f"Expected 201 for split backorder, got {resp.status}: {resp.text}"
    body = resp.json_body
    assert body["status"] == "PARTIAL_BACKORDER"
    assert _dec(body["totalAmount"]) == Decimal("239.88")
    assert len(body["items"]) == 2

    ready_lines = [it for it in body["items"] if it.get("lineStatus") == "READY_TO_SHIP"]
    back_lines = [it for it in body["items"] if it.get("lineStatus") == "BACKORDERED"]
    assert len(ready_lines) == 1 and len(back_lines) == 1

    ready = ready_lines[0]
    back = back_lines[0]
    assert ready["quantity"] == 7
    assert back["quantity"] == 5
    assert _dec(ready["lineTotal"]) == Decimal("139.93")
    assert _dec(back["lineTotal"]) == Decimal("99.95")
    assert _dec(ready["lineTotal"]) + _dec(back["lineTotal"]) == Decimal("239.88")
    assert back["parentLineId"] == ready["id"]

    # Direct PostgreSQL NUMERIC(12,2) and parent_line_id link audit
    lot_after = db.lot_by_code("LOT-418832-003")
    assert lot_after is not None
    assert int(lot_after["available_qty"]) == 0

    db_order = db.order_with_lines(int(body["id"]))
    assert db_order is not None
    assert db_order["status"] == "PARTIAL_BACKORDER"
    assert db_order["total_amount"] == Decimal("239.88")
    assert len(db_order["lines"]) == 2
    db_ready = next(ln for ln in db_order["lines"] if ln["line_status"] == "READY_TO_SHIP")
    db_back = next(ln for ln in db_order["lines"] if ln["line_status"] == "BACKORDERED")
    assert db_ready["quantity"] == 7 and db_ready["line_total"] == Decimal("139.93")
    assert db_back["quantity"] == 5 and db_back["line_total"] == Decimal("99.95")
    assert db_back["parent_line_id"] == db_ready["id"]
    assert sum(ln["line_total"] for ln in db_order["lines"]) == db_order["total_amount"]


def test_zero_stock_full_backorder(api: ApiClient, db: DbProbes) -> None:
    # LOT-418832-006: available_qty=0, unit_price=16.85
    resp = api.post(
        "/api/orders/",
        json_data={
            "clinicId": 3,
            "notes": "Zero stock full backorder",
            "items": [{"lotCode": "LOT-418832-006", "quantity": 4}],
        },
    )
    assert resp.status == 201, f"Expected 201 for zero-stock backorder, got {resp.status}: {resp.text}"
    body = resp.json_body
    assert body["status"] == "BACKORDERED"
    assert _dec(body["totalAmount"]) == Decimal("67.40")
    assert len(body["items"]) == 1
    assert body["items"][0]["lineStatus"] == "BACKORDERED"
    assert body["items"][0]["quantity"] == 4
    assert int(db.lot_by_code("LOT-418832-006")["available_qty"]) == 0


def test_concurrent_partial_stock_split_no_negative_inventory(
    api: ApiClient,
    db: DbProbes,
) -> None:
    # LOT-418832-005: available_qty=15, unit_price=31.49; 4 concurrent orders x 10u = 40u total
    assert int(db.lot_by_code("LOT-418832-005")["available_qty"]) == 15

    workers = 4
    barrier = threading.Barrier(workers)

    def worker(idx: int) -> HttpResponse:
        client = ApiClient(base_url=f"{api.scheme}://{api.host}:{api.port}")
        barrier.wait(timeout=15.0)
        return client.post(
            "/api/orders/",
            json_data={
                "clinicId": 6,
                "notes": f"Concurrent split #{idx}",
                "items": [{"lotCode": "LOT-418832-005", "quantity": 10}],
            },
        )

    with ThreadPoolExecutor(max_workers=workers) as pool:
        responses = list(pool.map(worker, range(workers)))

    assert all(r.status == 201 for r in responses), [(r.status, r.text) for r in responses]
    assert int(db.lot_by_code("LOT-418832-005")["available_qty"]) == 0

    ready_sum = 0
    back_sum = 0
    for resp in responses:
        db_order = db.order_with_lines(int(resp.json_body["id"]))
        assert db_order is not None
        assert db_order["total_amount"] == Decimal("314.90")
        for line in db_order["lines"]:
            if line["line_status"] in ("READY_TO_SHIP", "CONFIRMED"):
                ready_sum += int(line["quantity"])
            elif line["line_status"] == "BACKORDERED":
                back_sum += int(line["quantity"])

    assert ready_sum == 15, f"Expected exact 15 ready units allocated, got {ready_sum}"
    assert back_sum == 25, f"Expected exact 25 backordered units, got {back_sum}"
