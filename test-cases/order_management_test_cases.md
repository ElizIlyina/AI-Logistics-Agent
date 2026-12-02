
# Order Management — Manual Test Cases

## Module: Order Lifecycle Management

### F-MAN-01 — Get all orders
**Method:** GET
**Endpoint:** /api/v1/orders

Expected:
- HTTP 200
- success = true
- total = 10
- Both marketplaces are present.

### F-MAN-02 — Get order by ID
**Method:** GET
**Endpoint:** /api/v1/orders/OZ-1001?marketplace=OZON

Expected:
- HTTP 200
- Correct order ID and marketplace.
- Initial status is NEW.

### F-MAN-03 — Get unknown order
**Method:** GET
**Endpoint:** /api/v1/orders/UNKNOWN-999?marketplace=OZON

Expected:
- HTTP 404
- Error message indicates order not found.

### F-MAN-04 — Valid status transition
**Method:** PATCH
**Endpoint:** /api/v1/orders/OZ-1001/status?marketplace=OZON

Body:
{"new_status":"AWAITING_PACKAGING"}

Expected:
- HTTP 200
- Status changes to AWAITING_PACKAGING.
- updated_at is updated.

### F-MAN-05 — Reject skipped lifecycle stage
**Method:** PATCH
**Endpoint:** /api/v1/orders/WB-2001/status?marketplace=WB

Body:
{"new_status":"IN_DELIVERY"}

Expected:
- HTTP 409
- Order remains NEW.
- No history record is created.

### F-MAN-06 — Reject invalid status
**Method:** PATCH

Body:
{"new_status":"UNKNOWN_STATUS"}

Expected:
- HTTP 422
- Order status remains unchanged.

### F-MAN-07 — Cancel order successfully
**Method:** POST
**Endpoint:** /api/v1/orders/WB-2001/cancel?marketplace=WB

Body:
{"reason":"Customer requested cancellation"}

Expected:
- HTTP 200
- Status = CANCELLED.
- Cancellation reason is saved in incident.

### F-MAN-08 — Cancellation without reason
**Method:** POST

Body:
{}

Expected:
- HTTP 422
- Order remains unchanged.

### F-MAN-09 — Cancellation with short reason
**Method:** POST

Body:
{"reason":"ab"}

Expected:
- HTTP 422
- Order remains unchanged.

### F-MAN-10 — Idempotent cancellation
Repeat cancellation with the same reason.

Expected:
- HTTP 200
- No duplicate history record.

### F-MAN-11 — Cancellation with different reason
Repeat cancellation with a different reason.

Expected:
- HTTP 409
- Original cancellation reason remains unchanged.

### F-MAN-12 — Get order history
**Method:** GET
**Endpoint:** /api/v1/orders/WB-2001/history?marketplace=WB

Expected:
- HTTP 200
- Exactly one history record.
- Correct previous_status and new_status.
- Cancellation reason is present.

### F-MAN-13 — Complete order lifecycle
Execute transitions sequentially:

NEW
→ AWAITING_PACKAGING
→ AWAITING_DELIVER
→ IN_DELIVERY
→ DELIVERED

Expected:
- Every valid transition returns HTTP 200.
- Final status = DELIVERED.
- Four history records exist.
- Timestamps are timezone-aware.

### F-MAN-14 — Terminal status protection
Attempt DELIVERED → CANCELLED.

Expected:
- HTTP 409
- Status remains DELIVERED.

### F-MAN-15 — Backward compatibility
**Method:** GET
**Endpoint:** /api/v1/orders

Expected:
- HTTP 200
- Existing response structure is preserved.
- All 10 mock orders remain available.
- Both marketplaces remain available.
