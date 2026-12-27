"""PostgreSQL direct verification probes backed by pure-Python pg8000 (BSD-3-Clause)."""

from __future__ import annotations

import hashlib
import json
import os
from decimal import Decimal
from typing import Any

import pg8000.native


class DbProbes:
    """Executes read-only verification queries against PostgreSQL 16."""

    def __init__(self) -> None:
        self.host = os.environ.get("POSTGRES_HOST", "db")
        self.port = int(os.environ.get("POSTGRES_PORT", "5432"))
        self.database = os.environ.get("POSTGRES_DB", "pharma")
        self.user = os.environ.get("POSTGRES_USER", "pharma")
        self.password = os.environ.get("POSTGRES_PASSWORD", "pharma")

    def _connect(self) -> pg8000.native.Connection:
        return pg8000.native.Connection(
            user=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
            database=self.database,
            timeout=15.0,
        )

    def query_scalar(self, sql: str, **params: Any) -> Any:
        conn = self._connect()
        try:
            rows = conn.run(sql, **params)
            return rows[0][0] if rows else None
        finally:
            conn.close()

    def query_dicts(self, sql: str, **params: Any) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.run(sql, **params)
            cols = [c["name"] for c in conn.columns]
            return [dict(zip(cols, row, strict=True)) for row in rows]
        finally:
            conn.close()

    def has_column(self, table_name: str, column_name: str) -> bool:
        count = self.query_scalar(
            "SELECT COUNT(*) FROM information_schema.columns "
            "WHERE table_schema = 'public' AND table_name = :tbl AND column_name = :col",
            tbl=table_name,
            col=column_name,
        )
        return int(count or 0) > 0

    def table_counts(self) -> dict[str, int]:
        rows = self.query_dicts(
            "SELECT "
            "(SELECT COUNT(*) FROM clinics) AS clinics, "
            "(SELECT COUNT(*) FROM sku_lots) AS sku_lots, "
            "(SELECT COUNT(*) FROM orders) AS orders, "
            "(SELECT COUNT(*) FROM order_lines) AS order_lines"
        )
        return {k: int(v) for k, v in rows[0].items()}

    def lot_by_code(self, lot_code: str) -> dict[str, Any] | None:
        has_recall = self.has_column("sku_lots", "recalled")
        recall_cols = ", recalled, recall_reason" if has_recall else ", FALSE AS recalled, NULL AS recall_reason"
        rows = self.query_dicts(
            f"SELECT id, lot_code, sku_code, drug_name, schedule_class, "
            f"available_qty, unit_price{recall_cols} "
            "FROM sku_lots WHERE lot_code = :code",
            code=lot_code,
        )
        return rows[0] if rows else None

    def clinic_rolling_30d_usage(self, clinic_id: int, schedule_class: str) -> int:
        total = self.query_scalar(
            "SELECT COALESCE(SUM(ol.quantity), 0) "
            "FROM order_lines ol "
            "JOIN orders o ON o.id = ol.order_id "
            "JOIN sku_lots l ON l.id = ol.lot_id "
            "WHERE o.clinic_id = :cid "
            "  AND l.schedule_class = :sched "
            "  AND o.status <> 'CANCELLED' "
            "  AND o.placed_at >= NOW() - INTERVAL '30 days'",
            cid=clinic_id,
            sched=schedule_class,
        )
        return int(total or 0)

    def order_with_lines(self, order_id: int) -> dict[str, Any] | None:
        orders = self.query_dicts(
            "SELECT id, order_number, clinic_id, status, total_amount, notes "
            "FROM orders WHERE id = :oid",
            oid=order_id,
        )
        if not orders:
            return None
        has_split = self.has_column("order_lines", "line_status") and self.has_column(
            "order_lines", "parent_line_id"
        )
        extra_cols = ", ol.line_status, ol.parent_line_id" if has_split else ", NULL AS line_status, NULL AS parent_line_id"
        lines = self.query_dicts(
            f"SELECT ol.id, ol.order_id, ol.lot_id, l.lot_code, l.schedule_class, "
            f"ol.quantity, ol.unit_price, ol.line_total{extra_cols} "
            "FROM order_lines ol JOIN sku_lots l ON l.id = ol.lot_id "
            "WHERE ol.order_id = :oid ORDER BY ol.id ASC",
            oid=order_id,
        )
        order = dict(orders[0])
        order["total_amount"] = Decimal(str(order["total_amount"]))
        for line in lines:
            line["unit_price"] = Decimal(str(line["unit_price"]))
            line["line_total"] = Decimal(str(line["line_total"]))
        order["lines"] = lines
        return order

    def orders_bound_to_lot(self, lot_code: str) -> list[dict[str, Any]]:
        return self.query_dicts(
            "SELECT DISTINCT o.id, o.order_number, o.clinic_id, o.status, o.total_amount "
            "FROM orders o "
            "JOIN order_lines ol ON ol.order_id = o.id "
            "JOIN sku_lots l ON l.id = ol.lot_id "
            "WHERE l.lot_code = :code "
            "ORDER BY o.id ASC",
            code=lot_code,
        )

    def order_count_for_clinic(self, clinic_id: int) -> int:
        val = self.query_scalar(
            "SELECT COUNT(*) FROM orders WHERE clinic_id = :cid",
            cid=clinic_id,
        )
        return int(val or 0)

    def seed_snapshot_sha256(self) -> str:
        """Compute deterministic SHA-256 over seeded 24 clinics, 40 lots, 150 orders."""
        payload = self.query_scalar(
            "SELECT json_build_object("
            "'clinics', (SELECT json_agg(c ORDER BY c.id) FROM ("
            "  SELECT id, clinic_code, name, region, license_tier, "
            "  c2_quota_30d, c3_quota_30d, c4_quota_30d, active, "
            "  to_char(created_at AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"') AS created_at "
            "  FROM clinics WHERE id <= 24) c), "
            "'sku_lots', (SELECT json_agg(l ORDER BY l.id) FROM ("
            "  SELECT id, lot_code, sku_code, drug_name, schedule_class, "
            "  available_qty, unit_price::text, to_char(expires_on, 'YYYY-MM-DD') AS expires_on, "
            "  to_char(created_at AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"') AS created_at "
            "  FROM sku_lots WHERE id <= 40) l), "
            "'orders', (SELECT json_agg(o ORDER BY o.id) FROM ("
            "  SELECT id, order_number, clinic_id, status, total_amount::text, notes, "
            "  (CURRENT_DATE - (placed_at AT TIME ZONE 'UTC')::date) AS age_days, "
            "  to_char(placed_at AT TIME ZONE 'UTC', 'HH24:MI:SS') AS placed_tod "
            "  FROM orders WHERE id <= 150) o), "
            "'order_lines', (SELECT json_agg(ol ORDER BY ol.id) FROM ("
            "  SELECT id, order_id, lot_id, quantity, unit_price::text, line_total::text "
            "  FROM order_lines WHERE id <= 150) ol)"
            ")::text"
        )
        canonical = json.dumps(json.loads(payload), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
