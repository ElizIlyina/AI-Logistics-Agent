

\# API Health Check — Test Cases



\## TC-001: Successful Health Check



\*\*Type:\*\* Positive  

\*\*Priority:\*\* High



\*\*Preconditions:\*\*

\- Backend application is available.



\*\*Steps:\*\*

1\. Send GET request to /api/v1/health.

2\. Check HTTP status code.

3\. Inspect JSON response.



\*\*Expected result:\*\*

\- HTTP 200 OK.

\- success = true.

\- status = healthy.

\- service = AI Logistics Agent.



\## TC-002: Unknown Endpoint



\*\*Type:\*\* Negative  

\*\*Priority:\*\* Medium



\*\*Steps:\*\*

1\. Send GET request to /api/v1/heath.



\*\*Expected result:\*\*

\- HTTP 404 Not Found.



\## TC-003: Unsupported HTTP Method



\*\*Type:\*\* Negative  

\*\*Priority:\*\* Medium



\*\*Steps:\*\*

1\. Send POST request to /api/v1/health.



\*\*Expected result:\*\*

\- HTTP 405 Method Not Allowed.



\## TC-004: Timestamp Validation



\*\*Type:\*\* Positive  

\*\*Priority:\*\* High



\*\*Steps:\*\*

1\. Send GET request to /api/v1/health.

2\. Extract timestamp.

3\. Validate ISO 8601 format.

4\. Check timezone information.



\*\*Expected result:\*\*

\- Timestamp is valid.

\- Timezone information is present.



