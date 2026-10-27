
import uuid


TOPUP_PATH = "/v1/wallet/top-ups"


def topup_payload(amount=10_000, provider="mtn_momo", phone="+256700100487"):
    return {
        "amount": amount,
        "provider": provider,
        "phone": phone,
    }


def test_wallet_topup_success(api, rider_token):
    idempotency_key = str(uuid.uuid4())

    response = api.request(
        "POST",
        TOPUP_PATH,
        token=rider_token,
        headers={"Idempotency-Key": idempotency_key},
        json=topup_payload(),
    )

    assert response.status_code == 201, (
        f"Expected 201, got {response.status_code}: {response.text}"
    )

    data = response.json()

    assert isinstance(data.get("id"), str)
    assert data["amount"] == 10000
    assert data["currency"] == "UGX"
    assert data["provider"] == "mtn_momo"
    assert data["phone"] == "+256700100487"
    assert data["status"] == "successful"
    assert isinstance(data.get("provider_reference"), str)
    assert data["provider_reference"]
    assert isinstance(data.get("wallet_balance_after"), (int, float))
    assert isinstance(data.get("created_at"), str)


def test_wallet_topup_replay_does_not_duplicate_credit(
    api, rider_token
):
    idempotency_key = str(uuid.uuid4())
    headers = {"Idempotency-Key": idempotency_key}
    payload = topup_payload()

    first = api.request(
        "POST",
        TOPUP_PATH,
        token=rider_token,
        headers=headers,
        json=payload,
    )

    assert first.status_code == 201, first.text
    first_data = first.json()

    # Repeat the identical request using the same key.
    replay = api.request(
        "POST",
        TOPUP_PATH,
        token=rider_token,
        headers=headers,
        json=payload,
    )

    assert replay.status_code == 200, (
        f"Expected replay status 200, got {replay.status_code}: "
        f"{replay.text}"
    )

    replay_data = replay.json()

    # Replay must refer to the original top-up.
    assert replay_data["id"] == first_data["id"]
    assert replay_data["amount"] == first_data["amount"]
    assert replay_data["provider_reference"] == (
        first_data["provider_reference"]
    )
    assert replay_data["wallet_balance_after"] == (
        first_data["wallet_balance_after"]
    )


def test_wallet_topup_missing_idempotency_key(api, rider_token):
    response = api.request(
        "POST",
        TOPUP_PATH,
        token=rider_token,
        json=topup_payload(),
    )

    assert response.status_code == 400, (
        f"Expected 400, got {response.status_code}: {response.text}"
    )


def test_wallet_topup_invalid_amount(api, rider_token):
    payload = topup_payload()
    payload["amount"] = -10000

    response = api.request(
        "POST",
        TOPUP_PATH,
        token=rider_token,
        headers={"Idempotency-Key": str(uuid.uuid4())},
        json=payload,
    )

    assert response.status_code == 422, (
        f"Expected 422, got {response.status_code}: {response.text}"
    )


def test_wallet_topup_reused_key_with_different_payload(
    api, rider_token
):
    idempotency_key = str(uuid.uuid4())

    first_payload = topup_payload()

    first = api.request(
        "POST",
        TOPUP_PATH,
        token=rider_token,
        headers={"Idempotency-Key": idempotency_key},
        json=first_payload,
    )

    assert first.status_code == 201, first.text

    # Reuse the key, but change the amount.
    changed_payload = topup_payload()
    changed_payload["amount"] = 20000

    replay = api.request(
        "POST",
        TOPUP_PATH,
        token=rider_token,
        headers={"Idempotency-Key": idempotency_key},
        json=changed_payload,
    )

    assert replay.status_code == 422, (
        f"Expected 422 for a reused key with a different payload, "
        f"got {replay.status_code}: {replay.text}"
    )

    error = replay.json().get("error", {})
    assert error.get("code") == "IDEMPOTENCY_KEY_REUSED"


def test_wallet_topup_without_token_returns_401(api):
    response = api.request(
        "POST",
        TOPUP_PATH,
        headers={"Idempotency-Key": str(uuid.uuid4())},
        json=topup_payload(),
    )

    assert response.status_code == 401, (
        f"Expected 401, got {response.status_code}: {response.text}"
    )
