
TRANSACTIONS_PATH = "/v1/wallet/transactions"


def test_get_wallet_transactions_returns_expected_structure(api, rider_token):
    response = api.request(
        "GET",
        TRANSACTIONS_PATH,
        token=rider_token,
    )

    assert response.status_code == 200, (
        f"Expected 200, got {response.status_code}: {response.text}"
    )

    data = response.json()

    # Validate response structure
    assert isinstance(data.get("opening_balance"), (int, float))
    assert isinstance(data.get("balance"), (int, float))
    assert isinstance(data.get("data"), list)

    # Validate each transaction
    for transaction in data["data"]:
        assert isinstance(transaction.get("id"), str)
        assert isinstance(transaction.get("type"), str)
        assert isinstance(transaction.get("amount"), (int, float))
        assert isinstance(transaction.get("reference"), str)
        assert isinstance(transaction.get("balance_after"), (int, float))
        assert isinstance(transaction.get("created_at"), str)


def test_wallet_transaction_history_reflects_topup(api, rider_token):
    """Verify that a successful top-up appears in transaction history."""
    import uuid

    from tests.test_wallet_topup import TOPUP_PATH, topup_payload

    # Get the initial wallet balance and transaction IDs
    before_response = api.request(
        "GET",
        TRANSACTIONS_PATH,
        token=rider_token,
    )

    assert before_response.status_code == 200, before_response.text

    before = before_response.json()
    starting_balance = before["balance"]
    existing_ids = {
        transaction["id"]
        for transaction in before["data"]
        if transaction.get("id")
    }

    # Perform a top-up with a unique idempotency key
    amount = 10_000

    topup_response = api.request(
        "POST",
        TOPUP_PATH,
        token=rider_token,
        headers={"Idempotency-Key": str(uuid.uuid4())},
        json=topup_payload(amount=amount),
    )

    assert topup_response.status_code == 201, topup_response.text

    # Fetch transaction history again
    after_response = api.request(
        "GET",
        TRANSACTIONS_PATH,
        token=rider_token,
    )

    assert after_response.status_code == 200, after_response.text

    after = after_response.json()

    # Verify the wallet balance increased by the top-up amount
    assert after["balance"] == starting_balance + amount

    # Verify a new top-up transaction was recorded
    new_transactions = [
        transaction
        for transaction in after["data"]
        if transaction.get("id") not in existing_ids
    ]

    matching_transactions = [
        transaction
        for transaction in new_transactions
        if transaction.get("type") == "top_up"
        and transaction.get("amount") == amount
    ]

    assert matching_transactions, (
        "Expected a new top_up transaction for the top-up amount."
    )

    transaction = matching_transactions[0]

    assert transaction["balance_after"] == after["balance"]


def test_get_wallet_transactions_without_token_returns_401(api):
    response = api.request(
        "GET",
        TRANSACTIONS_PATH,
    )

    assert response.status_code == 401, (
        f"Expected 401, got {response.status_code}: {response.text}"
    )
