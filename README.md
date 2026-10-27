# SafeBoda API QA Automation

## 1. Overview

This project demonstrates API test automation for the SafeBoda QA case study using Python, pytest, and Requests. It focuses on validating the rider and driver trip lifecycle, API responses, and key business behaviors.

## 2. What I Tested

The automated trip lifecycle covers:

- Fare estimation and trip booking by a rider.
- Driver accepting, arriving at, starting, and completing a trip.
- Rider rating a completed trip.
- Sandbox data reset using the candidate key header.
- Response status codes, required fields, and key response values.

The tests are intended to validate the documented API contract and identify discrepancies between expected and observed behavior.

## 3. What I Skipped and Why

Due to time constraints, the current suite does not provide comprehensive coverage of all API behaviors.

- **Negative and boundary testing:** Invalid inputs, unauthorized requests, invalid trip state transitions, and rating validation require additional tests.
- **Broader API coverage:** Wallet, cancellation, and other API workflows are outside the scope of the trip lifecycle suite.
- **Data-integrity validation:** Pickup/drop-off accuracy, fare calculation correctness, and complete status-transition history need dedicated assertions and tests.

- **High-volume load testing:** I did not send more than 600 requests per minute to the staging platform, to avoid overloading the shared environment or affecting its availability for other users. Higher-volume performance and stress testing would require an agreed test window, authorization, and appropriate monitoring.

These are identified gaps and planned improvements, not confirmed passing tests.

## 4. Technology Stack

- Python
- pytest
- Requests
- GitHub Actions for continuous integration

## 5. Prerequisites

- Python 3.10 or later
- pip
- Valid sandbox credentials
- Access to the designated QA sandbox

## 6. Setup and Execution

Create and activate a virtual environment in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root:

```dotenv
API_BASE_URL=https://staging-twende-backend.safeboda.com/api/qa-sandbox
CANDIDATE_KEY=your_candidate_key
RIDER_TOKEN=your_rider_token
DRIVER_TOKEN=your_driver_token
```

Replace the placeholder credentials with valid sandbox values. Do not commit `.env` or expose credentials in logs or documentation.

Run the trip lifecycle test:

```powershell
python -m pytest -v tests/test_trip_lifecycle.py
```

Run all tests:

```powershell
python -m pytest -v
```

Run the suite and generate a JUnit XML report:

```powershell
python -m pytest -v --junitxml=test-results.xml
```

Use reset operations only against the designated QA sandbox.

## 7. Test Results and CI

Record the actual results of the latest completed test run:

- Total tests: 15
- Passed: 15
- Failed: 0
- Errors or skipped tests: 0

The workflow runs the automated tests and uploads the JUnit XML report as an artifact. The report can be downloaded from the relevant workflow run in the repository's Actions tab.

Test results should be interpreted alongside failure details. A failed assertion may indicate a product defect, an incorrect test assumption, or an environment/configuration problem.


## 8. Future Improvements

With additional time, I would prioritize:

- Positive, negative, boundary, and authorization tests for individual endpoints.
- Dedicated trip state-transition and fare-calculation tests.
- Wallet balance, transaction-history, and idempotency validation.
- Reliable test-data setup and cleanup using pytest fixtures.
- Response schema validation and clearer diagnostic logging.
- Broader CI reporting and regression coverage.

## 9. AI Tool Usage

AI tools assisted with structuring pytest tests, suggesting API assertions, troubleshooting implementation issues, and drafting documentation.

Suggestions were reviewed against the API documentation and observed responses. Some recommendations contained assumptions that required verification, including the expected fare-estimation status code and trip status values.

Potential inconsistencies in sample responses were treated as investigation items rather than accepted as correct behavior. AI-generated suggestions were not considered proof that an assertion or API behavior was correct.

## 10. Security

- Credentials are supplied through environment variables or GitHub Secrets.
- Secret values must not be committed to the repository.
- Sandbox reset operations must only target the designated test environment.
- Test logs and reports should not expose authentication tokens or other sensitive values.