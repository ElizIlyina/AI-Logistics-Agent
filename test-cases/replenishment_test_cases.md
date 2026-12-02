
# Replenishment Module — Manual Test Cases

## Scope
Verify replenishment recommendations for OZON and WB.

## Test Environment
- Backend: FastAPI
- Data source: Mock Inventory and Sales History
- Lead time: 5 days
- Review period: 7 days
- Endpoint: GET /api/v1/replenishment/overview

## F-MAN-01 — Successful replenishment response
Expected: HTTP 200. Valid JSON response.

## F-MAN-02 — Response structure
Expected: All required overview fields are present.

## F-MAN-03 — Product coverage
Expected: Six product recommendations are returned.

## F-MAN-04 — Marketplace separation
Expected: The same SKU on OZON and WB has separate recommendations.

## F-MAN-05 — Available stock calculation
Expected: Available stock equals physical quantity minus reserved quantity.

## F-MAN-06 — Replenishment calculation
Expected: Target stock and replenishment quantity match business rules.

## F-MAN-07 — Summary consistency
Expected: Product count and total replenishment quantity match individual recommendations.

## F-MAN-08 — Unknown endpoint
Request: GET /api/v1/replenishment/unknown
Expected: HTTP 404.

## F-MAN-09 — Unsupported HTTP method
Request: POST /api/v1/replenishment/overview
Expected: HTTP 405.

## Execution Status
Pending manual execution.
