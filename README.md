# SafeBoda API QA Automation

## 1. What I Tested

Automated the end-to-end trip lifecycle using Python, pytest, and Requests:

- Fare estimation and trip booking by a rider.
- Driver accepting, arriving, starting, and completing a trip.
- Rider rating a completed trip.
- Sandbox data reset using the candidate key header.
- Response status codes, required fields, and key response values.

## 2. What I Skipped and Why

- **Negative and boundary tests:** Invalid inputs, unauthorized requests, invalid trip state transitions, and rating validation were not included in the current end-to-end flow due to time constraints.
- **Broader API coverage:** Wallet, cancellation, and other API workflows were not covered in this test suite.
- **Extensive data-integrity checks:** Pickup/drop-off accuracy, fare calculations, and complete status-history transitions need additional dedicated tests.

These are planned improvements, not confirmed passing tests.

## 3. How to Run

Prerequisites: Python 3.10+, pip, and valid sandbox credentials.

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

Run the trip lifecycle test:

```powershell
pytest -v tests/test_trip_lifecycle.py
```

Run all tests:

```powershell
pytest -v
```

Ensure `.env` is excluded from version control. Run reset operations only against the designated sandbox.

## 4. What I Would Add With More Time

- Positive, negative, boundary, and authorization tests for individual endpoints.
- Dedicated tests for trip status transitions, fare calculations, and response data integrity.
- Pytest fixtures for reliable test-data setup and cleanup, including cleanup after failures.
- Improved reporting, logging, and reusable test data.
- CI integration to run the suite automatically on code changes.

## AI Tool Usage

AI tools were used to help structure pytest tests, suggest API assertions, troubleshoot implementation issues, and draft documentation.

AI suggestions were reviewed against the API documentation and actual responses. Some suggestions made assumptions that needed verification, including the expected HTTP status code for fare estimation and trip status values returned during lifecycle transitions. Example responses also contained potentially inconsistent pickup/drop-off values and a zero distance. These were treated as items to investigate rather than accepted as correct behavior.

The API specification and observed staging behavior should be used to identify and report discrepancies; AI-generated suggestions are not treated as proof that a test or API behavior is correct.
