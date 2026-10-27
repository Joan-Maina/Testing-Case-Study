
def test_get_rider_profile_returns_expected_fields(api, rider_token):
    response = api.request(
        "GET",
        "/v1/me", 
        token=rider_token,
    )

    assert response.status_code == 200, (
        f"Expected 200, got {response.status_code}: {response.text}"
    )

    data = response.json()

    # Validate rider profile fields
    assert isinstance(data, dict)
    assert isinstance(data.get("id"), str)
    assert data.get("id", "").startswith("rdr_")

    assert isinstance(data.get("name"), str)
    assert data["name"].strip() != ""

    assert isinstance(data.get("phone"), str)
    assert data["phone"].startswith("+")

    # Validate wallet structure
    wallet = data.get("wallet")
    assert isinstance(wallet, dict)

    assert "balance" in wallet
    assert isinstance(wallet["balance"], (int, float))
    assert wallet["balance"] >= 0

    assert wallet.get("currency") == "UGX"


def test_get_rider_profile_without_token_returns_401(api):
    response = api.request("GET", "/v1/me")

    assert response.status_code == 401, (
        f"Expected 401, got {response.status_code}: {response.text}"
    )


def test_get_rider_profile_with_invalid_token_returns_401(api):
    response = api.request(
        "GET",
        "/v1/me",
        token="invalid-token",
    )

    assert response.status_code == 401, (
        f"Expected 401, got {response.status_code}: {response.text}"
    )
