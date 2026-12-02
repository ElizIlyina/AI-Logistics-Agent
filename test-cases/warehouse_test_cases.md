
# Warehouse Management — Manual Test Cases

## Module information

- Module: Warehouse Management
- API: GET /api/v1/warehouses/overview
- Test type: Manual API Testing
- Tools: Swagger UI, Postman
- Data source: Mock inventory
- Marketplaces: OZON, WB

## Test data

| Marketplace | Warehouse | SKU | Quantity | Reserved | Available | Safety Stock |
|---|---|---|---:|---:|---:|---:|
| OZON | MOSCOW-01 | SKU-105 | 100 | 25 | 75 | 15 |
| OZON | MOSCOW-01 | SKU-106 | 12 | 2 | 10 | 10 |
| OZON | SAINT-PETERSBURG-01 | SKU-107 | 250 | 50 | 200 | 30 |
| WB | KOLOEDINO-01 | SKU-105 | 80 | 20 | 60 | 15 |
| WB | KOLOEDINO-01 | SKU-106 | 5 | 1 | 4 | 8 |
| WB | KAZAN-01 | SKU-108 | 150 | 30 | 120 | 20 |

## Business rules

1. Warehouses are identified by the combination of marketplace and warehouse_id.
2. Products are counted as warehouse-SKU inventory records.
3. Available stock = physical quantity - reserved quantity.
4. Low stock is identified when available stock is strictly below safety stock.
5. Stock equal to safety stock is considered normal.
6. Warehouse summary values must match the sum of their inventory records.
7. Global summary values must match the sum of all warehouse summaries.

## F-MAN-01 — Get Warehouse Overview

**Priority:** High  
**Type:** Positive

**Preconditions:**
- Backend server is running.
- Mock inventory data is available.

**Steps:**
1. Open Swagger UI.
2. Find GET /api/v1/warehouses/overview.
3. Click Try it out.
4. Click Execute.

**Expected result:**
- HTTP status code is 200.
- Response contains warehouse summary.
- Response contains warehouses array.
- Response follows the expected API contract.

## F-MAN-02 — Verify Global Warehouse Aggregates

**Priority:** High  
**Type:** Positive

**Steps:**
1. Send GET /api/v1/warehouses/overview.
2. Inspect the response summary.

**Expected result:**

| Field | Expected |
|---|---:|
| total_warehouses | 4 |
| total_products | 6 |
| physical_stock | 597 |
| reserved_stock | 128 |
| available_stock | 469 |
| low_stock_products | 1 |

## F-MAN-03 — Verify Marketplace Separation

**Priority:** High  
**Type:** Positive

**Steps:**
1. Send GET /api/v1/warehouses/overview.
2. Inspect the warehouses array.
3. Compare marketplace and warehouse_id combinations.

**Expected result:**
- Four unique marketplace/warehouse combinations are returned.
- Warehouse records from OZON and WB are counted separately.
- No duplicate marketplace/warehouse combinations exist.

## F-MAN-04 — Verify Low Stock Calculation

**Priority:** High  
**Type:** Boundary

**Steps:**
1. Send GET /api/v1/warehouses/overview.
2. Inspect low_stock_products.
3. Inspect warehouse-level low_stock_products.

**Expected result:**
- Only WB SKU-106 in KOLOEDINO-01 is classified as low stock.
- Available stock is 4.
- Safety stock is 8.
- OZON SKU-106 is not classified as low stock because available stock equals safety stock (10).

## F-MAN-05 — Verify Warehouse-Level Aggregates

**Priority:** High  
**Type:** Positive

**Steps:**
1. Send GET /api/v1/warehouses/overview.
2. Inspect each warehouse record.
3. Compare physical, reserved and available stock.

**Expected result:**
- OZON MOSCOW-01: 2 products, physical 112, reserved 27, available 85.
- OZON SAINT-PETERSBURG-01: 1 product, physical 250, reserved 50, available 200.
- WB KOLOEDINO-01: 2 products, physical 85, reserved 21, available 64.
- WB KAZAN-01: 1 product, physical 150, reserved 30, available 120.

## F-MAN-06 — Verify Available Stock Calculation

**Priority:** High  
**Type:** Data validation

**Steps:**
1. Send GET /api/v1/warehouses/overview.
2. Inspect physical_stock, reserved_stock and available_stock.
3. Repeat the calculation for each warehouse.

**Expected result:**
- Available stock equals physical stock minus reserved stock.
- Global available stock is 469.
- All warehouse-level calculations are correct.

## F-MAN-07 — Verify Response Consistency

**Priority:** Medium  
**Type:** Reliability

**Steps:**
1. Send GET /api/v1/warehouses/overview.
2. Save the response.
3. Send the same request again.
4. Compare both responses.

**Expected result:**
- Both requests return HTTP 200.
- Responses are identical when source data has not changed.
- No duplicate or missing warehouse records appear.

## F-MAN-08 — Verify Unknown Endpoint

**Priority:** Medium  
**Type:** Negative

**Steps:**
1. Send GET /api/v1/warehouses/unknown.

**Expected result:**
- HTTP status code is 404 Not Found.
- Unknown endpoint is not accessible.

## F-MAN-09 — Verify Unsupported HTTP Method

**Priority:** Medium  
**Type:** Negative

**Steps:**
1. Send POST /api/v1/warehouses/overview.

**Expected result:**
- HTTP status code is 405 Method Not Allowed.
- Endpoint does not accept POST requests.

## Test Execution Summary

| Test category | Result |
|---|---|
| Positive scenarios | Passed |
| Negative scenarios | Passed |
| Boundary scenarios | Passed |
| Data consistency | Passed |
| Swagger verification | Passed |
| Postman verification | Passed |

**Overall status: PASSED**
