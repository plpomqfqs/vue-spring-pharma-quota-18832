-- Deterministic synthetic pharma wholesale dataset (seed=418832)
-- 24 clinics, 40 SKU lots, 150 historical orders + 150 order lines

INSERT INTO clinics (clinic_code, name, region, license_tier, c2_quota_30d, c3_quota_30d, c4_quota_30d, active, created_at) VALUES
('CLN-001', 'Northbridge Community Clinic',      'NORTH',   'STANDARD',  120, 300, 500, TRUE, '2026-01-10T08:00:00Z'),
('CLN-002', 'Harborview Specialty Pharmacy',     'EAST',    'SPECIALTY', 180, 450, 700, TRUE, '2026-01-10T08:05:00Z'),
('CLN-003', 'Crestline Regional Hospital',       'WEST',    'HOSPITAL',  250, 600, 900, TRUE, '2026-01-10T08:10:00Z'),
('CLN-004', 'Pinecrest Outpatient Center',       'SOUTH',   'STANDARD',  120, 300, 500, TRUE, '2026-01-10T08:15:00Z'),
('CLN-005', 'Valley Medical Supply',             'CENTRAL', 'STANDARD',  100, 280, 450, TRUE, '2026-01-10T08:20:00Z'),
('CLN-006', 'Riverbend Health Partners',         'METRO',   'SPECIALTY', 180, 450, 700, TRUE, '2026-01-10T08:25:00Z'),
('CLN-007', 'Oakridge Urgent Care',              'NORTH',   'STANDARD',  120, 300, 500, TRUE, '2026-01-10T08:30:00Z'),
('CLN-008', 'Bayside Care Dispensary',           'EAST',    'STANDARD',  140, 320, 520, TRUE, '2026-01-10T08:35:00Z'),
('CLN-009', 'Summit Oncology Pharmacy',          'WEST',    'HOSPITAL',  260, 620, 920, TRUE, '2026-01-10T08:40:00Z'),
('CLN-010', 'Cedar Grove Family Health',         'SOUTH',   'STANDARD',  130, 310, 510, TRUE, '2026-01-10T08:45:00Z'),
('CLN-011', 'Midtown Acute Surgical Center',     'CENTRAL', 'HOSPITAL',  240, 580, 880, TRUE, '2026-01-10T08:50:00Z'),
('CLN-012', 'Lakeshore Infusion Clinic',         'METRO',   'SPECIALTY', 190, 460, 720, TRUE, '2026-01-10T08:55:00Z'),
('CLN-013', 'Redwood Ambulatory Care',           'NORTH',   'STANDARD',  125, 305, 505, TRUE, '2026-01-10T09:00:00Z'),
('CLN-014', 'Seaport Palliative Dispensary',     'EAST',    'SPECIALTY', 175, 440, 690, TRUE, '2026-01-10T09:05:00Z'),
('CLN-015', 'Highland Memorial Pharmacy',        'WEST',    'HOSPITAL',  255, 610, 910, TRUE, '2026-01-10T09:10:00Z'),
('CLN-016', 'Sunbelt Community Pharmacy',        'SOUTH',   'STANDARD',  115, 295, 490, TRUE, '2026-01-10T09:15:00Z'),
('CLN-017', 'Prairie Orthopedic Clinic',         'CENTRAL', 'SPECIALTY', 185, 455, 710, TRUE, '2026-01-10T09:20:00Z'),
('CLN-018', 'Metro General Inpatient Supply',    'METRO',   'HOSPITAL',  270, 640, 950, TRUE, '2026-01-10T09:25:00Z'),
('CLN-019', 'Clearwater Primary Clinic',         'NORTH',   'STANDARD',  120, 300, 500, TRUE, '2026-01-10T09:30:00Z'),
('CLN-020', 'Atlantic Diagnostic Center',        'EAST',    'SPECIALTY', 180, 450, 700, TRUE, '2026-01-10T09:35:00Z'),
('CLN-021', 'Cascade Trauma Pharmacy',           'WEST',    'HOSPITAL',  260, 620, 930, TRUE, '2026-01-10T09:40:00Z'),
('CLN-022', 'Magnolia Wellness Clinic',          'SOUTH',   'STANDARD',  110, 290, 480, TRUE, '2026-01-10T09:45:00Z'),
('CLN-023', 'Heartland Pain Management',         'CENTRAL', 'SPECIALTY', 195, 470, 730, TRUE, '2026-01-10T09:50:00Z'),
('CLN-024', 'Civic Center Health Hub',           'METRO',   'STANDARD',  130, 315, 515, TRUE, '2026-01-10T09:55:00Z');

INSERT INTO sku_lots (lot_code, sku_code, drug_name, schedule_class, available_qty, unit_price, expires_on, created_at) VALUES
('LOT-418832-001', 'SKU-OTC-01', 'Acetaminophen 500mg Box',        'OTC',  1200,  14.50, '2028-06-30', '2026-01-15T10:00:00Z'),
('LOT-418832-002', 'SKU-OTC-02', 'Ibuprofen 200mg Pack',           'OTC',   850,  11.75, '2028-07-15', '2026-01-15T10:01:00Z'),
('LOT-418832-003', 'SKU-OTC-03', 'Cetirizine 10mg Carton',         'OTC',     7,  19.99, '2028-05-20', '2026-01-15T10:02:00Z'),
('LOT-418832-004', 'SKU-OTC-04', 'Loratadine 10mg Blister',        'OTC',     6,  23.37, '2028-05-28', '2026-01-15T10:03:00Z'),
('LOT-418832-005', 'SKU-OTC-05', 'Omeprazole 20mg Tray',           'OTC',    15,  31.49, '2028-08-10', '2026-01-15T10:04:00Z'),
('LOT-418832-006', 'SKU-OTC-06', 'Naproxen 220mg Pack',            'OTC',     0,  16.85, '2028-09-01', '2026-01-15T10:05:00Z'),
('LOT-418832-007', 'SKU-OTC-07', 'Famotidine 20mg Box',            'OTC',   420,  18.25, '2028-07-30', '2026-01-15T10:06:00Z'),
('LOT-418832-008', 'SKU-OTC-08', 'Diphenhydramine 25mg Pack',      'OTC',   610,   9.45, '2028-08-15', '2026-01-15T10:07:00Z'),
('LOT-418832-009', 'SKU-OTC-09', 'Guaifenesin 400mg Carton',       'OTC',   390,  21.60, '2028-09-12', '2026-01-15T10:08:00Z'),
('LOT-418832-010', 'SKU-OTC-10', 'Dextromethorphan 15mg Tray',     'OTC',   510,  15.30, '2028-09-25', '2026-01-15T10:09:00Z'),
('LOT-418832-011', 'SKU-OTC-11', 'Loperamide 2mg Blister',         'OTC',   740,  12.40, '2028-10-05', '2026-01-15T10:10:00Z'),
('LOT-418832-012', 'SKU-OTC-12', 'Aspirin 81mg Bottle Case',       'OTC',   920,   8.95, '2028-10-18', '2026-01-15T10:11:00Z'),
('LOT-418832-013', 'SKU-OTC-13', 'Meclizine 25mg Box',             'OTC',   330,  17.10, '2028-11-01', '2026-01-15T10:12:00Z'),
('LOT-418832-014', 'SKU-OTC-14', 'Bismuth Subsalicylate Case',     'OTC',   280,  24.80, '2028-11-15', '2026-01-15T10:13:00Z'),
('LOT-418832-015', 'SKU-OTC-15', 'Hydrocortisone 1pct Tube Pack',  'OTC',   460,  13.65, '2028-11-30', '2026-01-15T10:14:00Z'),
('LOT-418832-016', 'SKU-OTC-16', 'Saline Nasal Spray Tray',        'OTC',   680,  10.90, '2028-12-10', '2026-01-15T10:15:00Z'),
('LOT-418832-017', 'SKU-OTC-17', 'Electrolyte Rehydration Box',    'OTC',   540,  22.15, '2028-12-20', '2026-01-15T10:16:00Z'),
('LOT-418832-018', 'SKU-OTC-18', 'Vitamin D3 2000IU Case',         'OTC',   810,  16.20, '2028-12-31', '2026-01-15T10:17:00Z'),
('LOT-418832-019', 'SKU-C2-01',  'Hydromorphone 2mg Vial',         'CII',   500,  84.50, '2028-04-30', '2026-01-15T10:18:00Z'),
('LOT-418832-020', 'SKU-C2-02',  'Oxycodone 5mg Blister',          'CII',   400,  72.35, '2028-05-15', '2026-01-15T10:19:00Z'),
('LOT-418832-021', 'SKU-C2-03',  'Morphine 15mg Tablet Box',       'CII',   240,  91.20, '2028-06-10', '2026-01-15T10:20:00Z'),
('LOT-418832-022', 'SKU-C2-04',  'Fentanyl 25mcg Patch Kit',       'CII',   180, 147.83, '2028-06-25', '2026-01-15T10:21:00Z'),
('LOT-418832-023', 'SKU-C2-05',  'Methylphenidate 10mg Pack',      'CII',   310,  68.40, '2028-07-05', '2026-01-15T10:22:00Z'),
('LOT-418832-024', 'SKU-C2-06',  'Amphetamine Salts 20mg Box',     'CII',   290,  79.90, '2028-07-20', '2026-01-15T10:23:00Z'),
('LOT-418832-025', 'SKU-C2-07',  'Methadone 10mg Carton',          'CII',   220,  63.15, '2028-08-05', '2026-01-15T10:24:00Z'),
('LOT-418832-026', 'SKU-C2-08',  'Meperidine 50mg Ampoule',        'CII',   195,  96.70, '2028-08-20', '2026-01-15T10:25:00Z'),
('LOT-418832-027', 'SKU-C3-01',  'Buprenorphine 4mg Film',         'CIII',  320,  64.90, '2028-06-15', '2026-01-15T10:26:00Z'),
('LOT-418832-028', 'SKU-C3-02',  'Ketamine 50mg Ampoule',          'CIII',    9,  53.75, '2028-06-28', '2026-01-15T10:27:00Z'),
('LOT-418832-029', 'SKU-C3-03',  'Codeine Combo 30mg Box',         'CIII',  410,  42.30, '2028-07-12', '2026-01-15T10:28:00Z'),
('LOT-418832-030', 'SKU-C3-04',  'Testosterone Cypionate Vial',    'CIII',  275,  58.60, '2028-07-28', '2026-01-15T10:29:00Z'),
('LOT-418832-031', 'SKU-C3-05',  'Butalbital Compound Pack',       'CIII',  350,  37.85, '2028-08-12', '2026-01-15T10:30:00Z'),
('LOT-418832-032', 'SKU-C3-06',  'Dronabinol 5mg Capsule Box',     'CIII',  205,  88.45, '2028-08-28', '2026-01-15T10:31:00Z'),
('LOT-418832-033', 'SKU-C3-07',  'Buprenorphine 8mg Sublingual',   'CIII',  295,  74.20, '2028-09-10', '2026-01-15T10:32:00Z'),
('LOT-418832-034', 'SKU-C3-08',  'Ketamine 100mg Multi-Dose',      'CIII',  185,  92.10, '2028-09-25', '2026-01-15T10:33:00Z'),
('LOT-418832-035', 'SKU-C4-01',  'Alprazolam 0.5mg Pack',          'CIV',   480,  34.25, '2028-07-01', '2026-01-15T10:34:00Z'),
('LOT-418832-036', 'SKU-C4-02',  'Lorazepam 1mg Vial Tray',        'CIV',   430,  39.80, '2028-07-18', '2026-01-15T10:35:00Z'),
('LOT-418832-037', 'SKU-C4-03',  'Zolpidem 10mg Blister Box',      'CIV',   520,  29.60, '2028-08-02', '2026-01-15T10:36:00Z'),
('LOT-418832-038', 'SKU-C4-04',  'Tramadol 50mg Carton',           'CIV',   600,  26.40, '2028-08-19', '2026-01-15T10:37:00Z'),
('LOT-418832-039', 'SKU-C4-05',  'Clonazepam 1mg Pack',            'CIV',   450,  31.95, '2028-09-05', '2026-01-15T10:38:00Z'),
('LOT-418832-040', 'SKU-C4-06',  'Diazepam 5mg Ampoule Case',      'CIV',   390,  44.15, '2028-09-22', '2026-01-15T10:39:00Z');

DO $$
DECLARE
    anchor_orders CONSTANT JSONB := '[
        {"cid": 1,  "lid": 20, "qty": 60,  "st": "SHIPPED",   "age": 45, "min": 10, "note": "Historical CII outside 30d window"},
        {"cid": 1,  "lid": 20, "qty": 50,  "st": "SHIPPED",   "age": 12, "min": 15, "note": "Rolling 30d CII shipment"},
        {"cid": 1,  "lid": 23, "qty": 40,  "st": "CONFIRMED", "age": 5,  "min": 20, "note": "Rolling 30d CII active allocation"},
        {"cid": 4,  "lid": 20, "qty": 70,  "st": "SHIPPED",   "age": 50, "min": 25, "note": "Prior period CII outside window"},
        {"cid": 4,  "lid": 20, "qty": 100, "st": "CONFIRMED", "age": 8,  "min": 30, "note": "High utilization CII order"},
        {"cid": 5,  "lid": 19, "qty": 55,  "st": "SHIPPED",   "age": 42, "min": 35, "note": "Prior period CII race clinic"},
        {"cid": 5,  "lid": 19, "qty": 80,  "st": "CONFIRMED", "age": 6,  "min": 40, "note": "Active CII order leaving 20u quota"},
        {"cid": 8,  "lid": 21, "qty": 12,  "st": "CONFIRMED", "age": 4,  "min": 45, "note": "Bound unshipped recall target 1"},
        {"cid": 9,  "lid": 21, "qty": 10,  "st": "CONFIRMED", "age": 3,  "min": 50, "note": "Bound unshipped recall target 2"},
        {"cid": 10, "lid": 21, "qty": 8,   "st": "CONFIRMED", "age": 2,  "min": 55, "note": "Bound unshipped recall target 3"},
        {"cid": 11, "lid": 21, "qty": 15,  "st": "SHIPPED",   "age": 15, "min": 12, "note": "Already shipped lot 021 order 1"},
        {"cid": 12, "lid": 21, "qty": 14,  "st": "SHIPPED",   "age": 18, "min": 18, "note": "Already shipped lot 021 order 2"},
        {"cid": 13, "lid": 22, "qty": 6,   "st": "CONFIRMED", "age": 1,  "min": 50, "note": "UI recall unshipped target 1"},
        {"cid": 14, "lid": 22, "qty": 5,   "st": "CONFIRMED", "age": 1,  "min": 55, "note": "UI recall unshipped target 2"},
        {"cid": 15, "lid": 22, "qty": 9,   "st": "SHIPPED",   "age": 14, "min": 22, "note": "UI recall already shipped order"}
    ]'::JSONB;
    bg_lots INT[] := ARRAY[1,2,7,8,9,10,11,12,13,14,15,16,17,18,23,24,25,26,27,29,30,31,32,33,34,35,36,37,38,39,40];
    rec JSONB;
    v_oid BIGINT;
    v_price NUMERIC(12, 2);
    v_total NUMERIC(12, 2);
    v_placed TIMESTAMPTZ;
    v_state BIGINT := 418832;
    v_cid INT;
    v_lid INT;
    v_qty INT;
    v_age INT;
    v_min INT;
    v_status VARCHAR(32);
    i INT;
BEGIN
    i := 0;
    FOR rec IN SELECT * FROM jsonb_array_elements(anchor_orders)
    LOOP
        i := i + 1;
        SELECT unit_price INTO v_price FROM sku_lots WHERE id = (rec->>'lid')::BIGINT;
        v_qty := (rec->>'qty')::INT;
        v_total := ROUND(v_price * v_qty, 2);
        v_placed := ((CURRENT_DATE::TIMESTAMP + INTERVAL '12 hours') AT TIME ZONE 'UTC')
                    - ((rec->>'age')::INT * INTERVAL '1 day')
                    + ((rec->>'min')::INT * INTERVAL '1 minute');

        INSERT INTO orders (order_number, clinic_id, status, total_amount, notes, placed_at)
        VALUES (
            'ORD-418832-' || LPAD(i::TEXT, 4, '0'),
            (rec->>'cid')::BIGINT,
            rec->>'st',
            v_total,
            rec->>'note',
            v_placed
        ) RETURNING id INTO v_oid;

        INSERT INTO order_lines (order_id, lot_id, quantity, unit_price, line_total)
        VALUES (v_oid, (rec->>'lid')::BIGINT, v_qty, v_price, v_total);
    END LOOP;

    FOR i IN 16..150 LOOP
        v_state := (v_state * 1103515245 + 12345) % 2147483648;
        v_cid := 8 + (v_state % 17)::INT;

        v_state := (v_state * 1103515245 + 12345) % 2147483648;
        v_lid := bg_lots[1 + (v_state % array_length(bg_lots, 1))::INT];

        v_state := (v_state * 1103515245 + 12345) % 2147483648;
        v_qty := 2 + (v_state % 11)::INT;

        v_state := (v_state * 1103515245 + 12345) % 2147483648;
        v_age := 3 + (v_state % 72)::INT;

        v_state := (v_state * 1103515245 + 12345) % 2147483648;
        v_min := (v_state % 360)::INT;

        v_status := CASE WHEN v_age > 10 THEN 'SHIPPED' ELSE 'CONFIRMED' END;

        SELECT unit_price INTO v_price FROM sku_lots WHERE id = v_lid;
        v_total := ROUND(v_price * v_qty, 2);
        v_placed := ((CURRENT_DATE::TIMESTAMP + INTERVAL '12 hours') AT TIME ZONE 'UTC')
                    - (v_age * INTERVAL '1 day')
                    + (v_min * INTERVAL '1 minute');

        INSERT INTO orders (order_number, clinic_id, status, total_amount, notes, placed_at)
        VALUES (
            'ORD-418832-' || LPAD(i::TEXT, 4, '0'),
            v_cid,
            v_status,
            v_total,
            'Seeded wholesale replenishment #' || i,
            v_placed
        ) RETURNING id INTO v_oid;

        INSERT INTO order_lines (order_id, lot_id, quantity, unit_price, line_total)
        VALUES (v_oid, v_lid, v_qty, v_price, v_total);
    END LOOP;
END $$;
