
# AI Logistics Director — Test Cases

**Module:** AI Logistics Director  
**Endpoint:** `/api/v1/ai-director/overview`  
**Method:** GET  
**Environment:** Mock data  
**Decision mode:** HUMAN_APPROVAL

## 1. API availability and response

| ID | Test case | Expected result |
|---|---|---|
| AI-API-01 | Send GET request to `/api/v1/ai-director/overview` | HTTP 200 OK |
| AI-API-02 | Validate response structure | Response matches AIDirectorOverview schema |
| AI-API-03 | Validate generated_at | Valid datetime value |
| AI-API-04 | Validate overall_status | HEALTHY, WARNING or CRITICAL |
| AI-API-05 | Validate executive_summary | Non-empty string |

## 2. Logistics metrics

| ID | Test case | Expected result |
|---|---|---|
| AI-MET-01 | Validate required metrics | All required fields are present |
| AI-MET-02 | Validate metric values | No negative values |
| AI-MET-03 | Validate on_time_delivery_rate | Value is between 0 and 100 |
| AI-MET-04 | Validate marketplace metrics | OZON and WB are represented |
| AI-MET-05 | Validate marketplace identifiers | Only OZON and WB are accepted |

## 3. AI recommendations

| ID | Test case | Expected result |
|---|---|---|
| AI-REC-01 | Validate recommendation structure | All required fields are present |
| AI-REC-02 | Validate recommendation category | INVENTORY, DELIVERY, ORDERS, WAREHOUSE, REPLENISHMENT or RISK |
| AI-REC-03 | Validate recommendation priority | HIGH, MEDIUM or LOW |
| AI-REC-04 | Validate recommendation counts | Total and priority counters match the recommendation list |
| AI-REC-05 | Validate recommendation content | Title, description, suggested_action and rationale are not empty |
| AI-REC-06 | Validate human approval requirement | Every recommendation requires approval |
| AI-REC-07 | Validate decision mode | HUMAN_APPROVAL |

## 4. Manual Swagger tests

| ID | Test case | Expected result |
|---|---|---|
| AI-MAN-01 | Open Swagger UI | Swagger UI is available |
| AI-MAN-02 | Find AI Logistics Director endpoint | GET `/api/v1/ai-director/overview` is displayed |
| AI-MAN-03 | Execute request without parameters | HTTP 200 OK |
| AI-MAN-04 | Inspect overall status and summary | Valid status and non-empty summary |
| AI-MAN-05 | Inspect metrics | Logistics metrics are returned |
| AI-MAN-06 | Inspect marketplaces | OZON and WB metrics are returned |
| AI-MAN-07 | Inspect recommendations | Recommendations contain valid categories and priorities |
| AI-MAN-08 | Inspect decision mode | HUMAN_APPROVAL |

## 5. Manual Postman tests

| ID | Test case | Expected result |
|---|---|---|
| AI-PM-01 | Send GET request to the endpoint | HTTP 200 OK |
| AI-PM-02 | Validate response status | Status code is 200 |
| AI-PM-03 | Validate response time | Request completes successfully |
| AI-PM-04 | Validate JSON response | Valid JSON |
| AI-PM-05 | Validate marketplace data | OZON and WB are present |
| AI-PM-06 | Validate recommendation approval | requires_approval is true |
| AI-PM-07 | Validate decision mode | HUMAN_APPROVAL |
| AI-PM-08 | Validate priority counters | Counters match the returned recommendations |

## 6. Automation

Automated API tests:
`backend/tests/test_ai_director_api.py`

Run:
```bash
python -m pytest backend/tests/test_ai_director_api.py -v
```

Run full backend regression:
```bash
python -m pytest backend/tests/ -v
```

## 7. Module status

**Status:** COMPLETED

Automated API contract and business response checks are implemented.

Manual Swagger and Postman cases are documented and ready for execution.
