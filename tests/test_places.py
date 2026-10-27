def test_get_places_returns_expected_data(api):
    response = api.request("GET", "/v1/places")

    # 1. Validate HTTP status
    assert response.status_code == 200, (
        f"Expected status 200, got {response.status_code}. "
        f"Response: {response.text}"
    )

    # 2. Validate response is JSON
    data = response.json()

    # 3. Validate top-level structure
    assert "data" in data
    assert isinstance(data["data"], list)

    # 4. Validate that the expected place exists
    places = data["data"]

    ntinda = next(
        (
            place for place in places
            if place.get("id") == "plc_ntinda"
        ),
        None
    )

    assert ntinda is not None, (
        "Ntinda Shopping Complex was not found in the response"
    )

    # 5. Validate place details
    assert ntinda["name"] == "Ntinda Shopping Complex"
    assert ntinda["area"] == "Ntinda"
    assert isinstance(ntinda["lat"], (int, float))
    assert isinstance(ntinda["lng"], (int, float))



def test_get_places_without_candidate_key_is_rejected(api):
    response = api.request(
        "GET",
        "/v1/places",
        headers={"X-Candidate-Key": ""}
    )

    assert response.status_code == 401, (
        f"Expected an authentication rejection, "
        f"got {response.status_code}: {response.text}"
    )