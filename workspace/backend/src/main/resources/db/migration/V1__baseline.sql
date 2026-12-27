-- V1 baseline schema for Pharma Wholesale Portal (OTC ordering baseline)

CREATE TABLE clinics (
    id BIGSERIAL PRIMARY KEY,
    clinic_code VARCHAR(32) NOT NULL UNIQUE,
    name VARCHAR(120) NOT NULL,
    region VARCHAR(32) NOT NULL,
    license_tier VARCHAR(24) NOT NULL,
    c2_quota_30d INT NOT NULL CHECK (c2_quota_30d >= 0),
    c3_quota_30d INT NOT NULL CHECK (c3_quota_30d >= 0),
    c4_quota_30d INT NOT NULL CHECK (c4_quota_30d >= 0),
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE sku_lots (
    id BIGSERIAL PRIMARY KEY,
    lot_code VARCHAR(40) NOT NULL UNIQUE,
    sku_code VARCHAR(32) NOT NULL,
    drug_name VARCHAR(120) NOT NULL,
    schedule_class VARCHAR(16) NOT NULL CHECK (schedule_class IN ('OTC', 'CII', 'CIII', 'CIV')),
    available_qty INT NOT NULL CHECK (available_qty >= 0),
    unit_price NUMERIC(12, 2) NOT NULL CHECK (unit_price > 0),
    expires_on DATE NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE orders (
    id BIGSERIAL PRIMARY KEY,
    order_number VARCHAR(40) NOT NULL UNIQUE,
    clinic_id BIGINT NOT NULL REFERENCES clinics(id),
    status VARCHAR(32) NOT NULL,
    total_amount NUMERIC(12, 2) NOT NULL CHECK (total_amount >= 0),
    notes VARCHAR(255),
    placed_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE order_lines (
    id BIGSERIAL PRIMARY KEY,
    order_id BIGINT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    lot_id BIGINT NOT NULL REFERENCES sku_lots(id),
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(12, 2) NOT NULL CHECK (unit_price > 0),
    line_total NUMERIC(12, 2) NOT NULL CHECK (line_total >= 0)
);

CREATE INDEX idx_orders_clinic_id ON orders(clinic_id);
CREATE INDEX idx_order_lines_order_id ON order_lines(order_id);
