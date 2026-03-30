CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    oauth_provider VARCHAR(40) NOT NULL DEFAULT 'github',
    oauth_sub VARCHAR(150) NOT NULL UNIQUE,
    email VARCHAR(150) NOT NULL UNIQUE,
    full_name VARCHAR(150),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS vendors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL UNIQUE,
    contact VARCHAR(120) NOT NULL,
    rating NUMERIC(3,2) NOT NULL CHECK (rating >= 0 AND rating <= 5),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    sku VARCHAR(80) NOT NULL UNIQUE,
    category VARCHAR(80) NOT NULL DEFAULT 'General',
    unit_price NUMERIC(12,2) NOT NULL CHECK (unit_price > 0),
    stock_level INTEGER NOT NULL DEFAULT 0 CHECK (stock_level >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS purchase_orders (
    id SERIAL PRIMARY KEY,
    reference_no VARCHAR(80) NOT NULL UNIQUE,
    vendor_id INTEGER NOT NULL REFERENCES vendors(id) ON DELETE RESTRICT,
    subtotal_amount NUMERIC(12,2) NOT NULL DEFAULT 0,
    tax_amount NUMERIC(12,2) NOT NULL DEFAULT 0,
    total_amount NUMERIC(12,2) NOT NULL DEFAULT 0,
    status VARCHAR(40) NOT NULL DEFAULT 'Draft',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS purchase_order_items (
    id SERIAL PRIMARY KEY,
    purchase_order_id INTEGER NOT NULL REFERENCES purchase_orders(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(12,2) NOT NULL,
    line_total NUMERIC(12,2) NOT NULL
);

INSERT INTO vendors(name, contact, rating) VALUES
('Alpha Supplies', 'alpha@example.com', 4.5),
('Greenline Traders', 'greenline@example.com', 4.2),
('BluePeak Distributors', 'bluepeak@example.com', 4.6),
('IronBridge Components', 'ironbridge@example.com', 4.3),
('Nova Industrial Hub', 'nova@example.com', 4.7)
ON CONFLICT (name) DO NOTHING;

INSERT INTO products(name, sku, category, unit_price, stock_level) VALUES
('Industrial Gloves', 'SKU-GL-001', 'Safety', 50.00, 250),
('Steel Bolts Pack', 'SKU-BT-002', 'Hardware', 120.00, 180),
('Hydraulic Pump', 'SKU-HP-003', 'Machinery', 1500.00, 30),
('Safety Helmet', 'SKU-SH-004', 'Safety', 85.00, 120),
('Copper Wiring Roll', 'SKU-CW-005', 'Electrical', 320.00, 75),
('Lubricant Oil 20L', 'SKU-LO-006', 'Maintenance', 210.00, 95),
('Pneumatic Drill', 'SKU-PD-007', 'Tools', 980.00, 28),
('Conveyor Belt Segment', 'SKU-CB-008', 'Machinery', 670.00, 40)
ON CONFLICT (sku) DO NOTHING;
