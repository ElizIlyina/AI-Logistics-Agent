
# Demand Forecasting — Manual Test Cases

Module: Demand Forecasting
Endpoint: GET /api/v1/forecast/overview

## Positive test cases

| ID | Test | Expected result |
|---|---|---|
| F-MAN-01 | Get forecast overview | HTTP 200 |
| F-MAN-02 | Check total products | 6 products |
| F-MAN-03 | Check historical period | 28 days |
| F-MAN-04 | Check OZON SKU-105 | Forecast exists |
| F-MAN-05 | Check WB SKU-105 | Separate forecast exists |
| F-MAN-06 | Check forecast horizons | 7, 14 and 30 days |
| F-MAN-07 | Check response structure | All required fields exist |

## Negative test cases

| ID | Test | Expected result |
|---|---|---|
| F-MAN-08 | Request unknown endpoint | HTTP 404 |
| F-MAN-09 | Send POST to GET endpoint | HTTP 405 |

## Data integrity checks

- No duplicate marketplace + SKU pairs.
- No negative sales quantities.
- Forecast values are non-negative.
- Forecast for 14 days is not less than forecast for 7 days.
- Forecast for 30 days is not less than forecast for 14 days.
- Same source data produces consistent results.

## Execution status

Pending manual execution in Postman.
