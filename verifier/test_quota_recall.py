"""Behavior-only API tests: V1 OTC parity, p95 latency, 422 validation, rolling 30d quota, lot recall."""

from __future__ import annotations

import math
from decimal import Decimal

from contract_checks import assert_v1_otc_order_contract
from db_probes import DbProbes
from http_client import ApiClient


def test_v1_otc_parity_and_p95_latency(api: ApiClient, db: DbProbes) -> None:
    health = api.get("/api/health")
    assert health.status == 200
    assert health.json_body["status"] == "UP"

    counts = db.table_counts()
    assert counts["clinics"] == 24
    assert counts["sku_lots"] == 40
    assert counts["orders"] >= 150

    assert len(api.get("/api/clinics").json_body) == 24
    assert len(api.get("/api/lots").json_body) == 40

    before_lot = db.lot_by_code("LOT-418832-001")
    assert before_lot is not None
    before_qty = int(before_lot["available_qty"])

    resp = api.post(
        "/api/orders/",
        json_data={
            "clinicId": 2,
            "notes": "V1 OTC parity check",
            "items": [{"lotCode": "LOT-418832-001", "quantity": 5}],
        },
    )
    assert resp.status == 201, f"Expected 201 for V1 OTC order, got {resp.status}: {resp.text}"
    assert_v1_otc_order_contract(
        resp.json_body,
        expected_clinic_id=2,
        expected_clinic_code="CLN-002",
        expected_lot_code="LOT-418832-001",
        expected_qty=5,
        expected_unit_price=Decimal("14.50"),
        expected_total=Decimal("72.50"),
    )

    after_lot = db.lot_by_code("LOT-418832-001")
    assert after_lot is not None
    assert int(after_lot["available_qty"]) == before_qty - 5

    db_order = db.order_with_lines(int(resp.json_body["id"]))
    assert db_order is not None
    assert db_order["status"] == "CONFIRMED"
    assert db_order["total_amount"] == Decimal("72.50")

    latencies: list[float] = []
    for idx in range(20):
        r_get = api.get("/api/lots", params={"schedule": "OTC"})
        assert r_get.status == 200
        latencies.append(r_get.elapsed_ms)

        r_post = api.post(
            "/api/orders/",
            json_data={
                "clinicId": 2,
                "notes": f"OTC perf probe {idx}",
                "items": [{"lotCode": "LOT-418832-001", "quantity": 1}],
            },
        )
        assert r_post.status == 201
        assert r_post.json_body["status"] == "CONFIRMED"
        latencies.append(r_post.elapsed_ms)

    latencies.sort()
    p95_idx = max(0, math.ceil(0.95 * len(latencies)) - 1)
    p95_ms = latencies[p95_idx]
    print(f"OTC_P95_MS={p95_ms:.2f}")
    assert p95_ms < 150.0, f"Expected OTC p95 < 150ms, observed {p95_ms:.2f}ms"


def test_invalid_inputs_return_422(api: ApiClient) -> None:
    bad_payloads = [
        {"clinicId": 2, "notes": "Zero qty", "items": [{"lotCode": "LOT-418832-001", "quantity": 0}]},
        {"clinicId": 2, "notes": "Neg qty", "items": [{"lotCode": "LOT-418832-001", "quantity": -3}]},
        {"clinicId": 2, "notes": "Empty items", "items": []},
        {"clinicId": 2, "notes": "Blank lot", "items": [{"lotCode": "   ", "quantity": 2}]},
    ]
    for payload in bad_payloads:
        resp = api.post("/api/orders/", json_data=payload)
        assert resp.status == 422, f"Expected 422 for {payload}, got {resp.status}: {resp.text}"

    bad_recall = api.post(
        "/api/lots/LOT-418832-007/recall",
        json_data={"reason": "   ", "initiatedBy": "qa_verifier"},
    )
    assert bad_recall.status == 422, f"Expected 422 for blank recall reason, got {bad_recall.status}"


def test_rolling_30_day_quota_boundary(api: ApiClient, db: DbProbes) -> None:
    # CLN-001: c2_quota_30d=120; seeded 60u (45d ago) + 90u (inside 30d) -> 30 remaining
    quotas_resp = api.get("/api/clinics/1/quotas")
    assert quotas_resp.status == 200, f"Expected 200 from quotas endpoint, got {quotas_resp.status}"
    c2_row = next((q for q in quotas_resp.json_body if q["scheduleClass"] == "CII"), None)
    assert c2_row is not None
    assert int(c2_row["quotaLimit"]) == 120
    assert int(c2_row["used30d"]) == 90
    assert int(c2_row["remaining_quota"]) == 30

    stock_before = int(db.lot_by_code("LOT-418832-020")["available_qty"])

    over_resp = api.post(
        "/api/orders/",
        json_data={
            "clinicId": 1,
            "notes": "Exceed CII 30d quota",
            "items": [{"lotCode": "LOT-418832-020", "quantity": 35}],
        },
    )
    assert over_resp.status == 409, f"Expected 409 on quota overflow, got {over_resp.status}: {over_resp.text}"
    assert int(over_resp.json_body["remaining_quota"]) == 30
    assert int(db.lot_by_code("LOT-418832-020")["available_qty"]) == stock_before

    # Ordering 25u fits in rolling 30d (proves 45-day-old 60u is excluded)
    ok_resp = api.post(
        "/api/orders/",
        json_data={
            "clinicId": 1,
            "notes": "Valid CII within 30d window",
            "items": [{"lotCode": "LOT-418832-020", "quantity": 25}],
        },
    )
    assert ok_resp.status == 201, f"Expected 201 within rolling 30d quota, got {ok_resp.status}: {ok_resp.text}"
    assert db.clinic_rolling_30d_usage(1, "CII") == 115

    second_over = api.post(
        "/api/orders/",
        json_data={
            "clinicId": 1,
            "notes": "Second CII overflow",
            "items": [{"lotCode": "LOT-418832-020", "quantity": 10}],
        },
    )
    assert second_over.status == 409
    assert int(second_over.json_body["remaining_quota"]) == 5

    c3_resp = api.post(
        "/api/orders/",
        json_data={
            "clinicId": 1,
            "notes": "Independent CIII order",
            "items": [{"lotCode": "LOT-418832-027", "quantity": 20}],
        },
    )
    assert c3_resp.status == 201


def test_lot_recall_quarantine_atomic_hold(api: ApiClient, db: DbProbes) -> None:
    bound_before = db.orders_bound_to_lot("LOT-418832-021")
    unshipped_ids = {int(o["id"]) for o in bound_before if o["status"] != "SHIPPED"}
    shipped_ids = {int(o["id"]) for o in bound_before if o["status"] == "SHIPPED"}
    assert len(unshipped_ids) == 3
    assert len(shipped_ids) == 2

    recall_resp = api.post(
        "/api/lots/LOT-418832-021/recall",
        json_data={
            "reason": "Potency drift detected in stability batch 418832-021",
            "initiatedBy": "qa_verifier",
        },
    )
    assert recall_resp.status == 200, f"Expected 200 on lot recall, got {recall_resp.status}: {recall_resp.text}"
    body = recall_resp.json_body
    assert body["lotCode"] == "LOT-418832-021"
    assert body["recalled"] is True
    assert int(body["heldOrderCount"]) == 3
    assert int(body["shippedOrderCount"]) == 2
    assert db.lot_by_code("LOT-418832-021")["recalled"] is True

    for row in db.orders_bound_to_lot("LOT-418832-021"):
        oid = int(row["id"])
        if oid in unshipped_ids:
            assert row["status"] == "RECALL_HOLD"
        elif oid in shipped_ids:
            assert row["status"] == "SHIPPED"

    otc_stock_before = int(db.lot_by_code("LOT-418832-007")["available_qty"])
    blocked = api.post(
        "/api/orders/",
        json_data={
            "clinicId": 3,
            "notes": "Mixed order containing recalled lot",
            "items": [
                {"lotCode": "LOT-418832-007", "quantity": 4},
                {"lotCode": "LOT-418832-021", "quantity": 2},
            ],
        },
    )
    assert blocked.status == 409, f"Expected 409 for recalled lot order, got {blocked.status}"
    assert int(db.lot_by_code("LOT-418832-007")["available_qty"]) == otc_stock_before

    repeat = api.post(
        "/api/lots/LOT-418832-021/recall",
        json_data={"reason": "Repeat recall check", "initiatedBy": "qa_verifier"},
    )
    assert repeat.status == 200
    assert repeat.json_body["recalled"] is True
