
# Delivery & SLA — Test Cases

## Module
Delivery & SLA

## Scope
- Delivery SLA status classification
- Delivery time calculation
- Delay calculation
- Marketplace filtering
- Delivery performance metrics
- API response validation
- Invalid request handling

---

## 1. SLA Status Classification

| ID | Test scenario | Expected result |
|---|---|---|
| D-SLA-01 | Delivered order before deadline | ON_TIME |
| D-SLA-02 | Delivered order exactly at deadline | ON_TIME |
| D-SLA-03 | Delivered order after deadline | LATE |
| D-SLA-04 | Active order with expired deadline | OVERDUE |
| D-SLA-05 | Active order with deadline within 24 hours | AT_RISK |
| D-SLA-06 | Active order with deadline more than 24 hours away | ON_TRACK |
| D-SLA-07 | Cancelled order | EXCLUDED |
| D-SLA-08 | Order without delivery deadline | MISSING_DEADLINE |

## 2. Delivery Calculations

| ID | Test scenario | Expected result |
|---|---|---|
| D-SLA-09 | Calculate delivery duration | Difference between created_at and delivered_at |
| D-SLA-10 | Calculate late delivery delay | Difference between deadline and delivered_at |
| D-SLA-11 | Calculate overdue delay | Difference between deadline and current time |
| D-SLA-12 | Delivery duration cannot be negative | Result is 0 |
| D-SLA-13 | Compare timestamps with different timezone offsets | Correct comparison |
| D-SLA-14 | Current time without timezone | ValueError |

## 3. Overview Metrics

| ID | Test scenario | Expected result |
|---|---|---|
| D-SLA-15 | Calculate total orders | Correct number of orders |
| D-SLA-16 | Calculate delivered orders | Only DELIVERED orders counted |
| D-SLA-17 | Calculate on-time delivery rate | ON_TIME / (ON_TIME + LATE) * 100 |
| D-SLA-18 | Calculate average delivery time | Average of completed delivery durations |
| D-SLA-19 | Empty order collection | All counters are 0 |
| D-SLA-20 | Separate marketplace statistics | OZON and WB metrics calculated independently |

## 4. API Tests

| ID | Method | Endpoint | Expected result |
|---|---|---|---|
| D-API-01 | GET | /api/v1/delivery/overview | 200 OK |
| D-API-02 | GET | /api/v1/delivery/overview?marketplace=OZON | 200 OK, OZON only |
| D-API-03 | GET | /api/v1/delivery/overview?marketplace=WB | 200 OK, WB only |
| D-API-04 | GET | /api/v1/delivery/orders | 200 OK, all orders |
| D-API-05 | GET | /api/v1/delivery/orders?marketplace=WB | 200 OK, WB only |
| D-API-06 | GET | /api/v1/delivery/marketplaces | 200 OK, marketplace statistics |
| D-API-07 | GET | /api/v1/delivery/overview?marketplace=INVALID | 422 |
| D-API-08 | GET | /api/v1/delivery/orders?marketplace=INVALID | 422 |

## 5. Manual Postman Verification

| ID | Check | Result |
|---|---|---|
| D-MAN-01 | Overall delivery overview | PASSED |
| D-MAN-02 | OZON overview filter | PASSED |
| D-MAN-03 | WB overview filter | PASSED |
| D-MAN-04 | All delivery orders | PASSED |
| D-MAN-05 | WB orders filter | PASSED |
| D-MAN-06 | Marketplace comparison | PASSED |
| D-MAN-07 | Invalid marketplace in overview | PASSED |
| D-MAN-08 | Invalid marketplace in orders | PASSED |

## 6. Automation Test Results

- Delivery SLA service tests: 19 passed
- Delivery API tests: 8 passed
- Manual Postman checks: 8 passed

## 7. Module Status

Delivery & SLA: COMPLETED

All implemented service, API and manual verification scenarios passed.
