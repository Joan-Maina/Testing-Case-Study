
FARE_ESTIMATE_PATH = "/v1/fare-estimates"
BOOK_TRIP_PATH = "/v1/trips"
DRIVER_ACCEPT_PATH = "/v1/driver/trips/{trip_id}/accept"
DRIVER_ARRIVE_PATH = "/v1/driver/trips/{trip_id}/arrive"
DRIVER_START_PATH = "/v1/driver/trips/{trip_id}/start"
DRIVER_COMPLETE_PATH = "/v1/driver/trips/{trip_id}/complete"
RATING_PATH = "/v1/trips/{trip_id}/rating"
RESET_PATH = "/v1/_reset"

def book_trip(api, rider_token):
    """Get a fare estimate and book a trip."""

    # Step 1: Get fare estimate
    estimate_payload = {
        "pickup": {
            "lat": 0.33495,
            "lng": 32.59352,
            "label": "Acacia Mall",
        },
        "dropoff": {
            "lat": 0.35402,
            "lng": 32.61498,
            "label": "Ntinda Shopping Complex",
        },
        "service_type": "boda",
    }

    estimate_response = api.request(
        "POST",
        FARE_ESTIMATE_PATH,
        token=rider_token,
        json=estimate_payload,
    )

    assert estimate_response.status_code == 201, (
        f"Fare estimate failed: {estimate_response.status_code} "
        f"{estimate_response.text}"
    )

    estimate = estimate_response.json()
    estimate_id = estimate["id"]

    # Step 2: Book trip using the estimate ID
    booking_payload = {
        "estimate_id": estimate_id,
        "payment_method": "cash",
        "scheduled_for": "2026-10-28T07:30:00+03:00",
        "notes": "Meet me at the main gate",
    }

    booking_response = api.request(
        "POST",
        BOOK_TRIP_PATH,
        token=rider_token,
        json=booking_payload,
    )

    assert booking_response.status_code in (200, 201), (
        f"Booking failed: {booking_response.status_code} "
        f"{booking_response.text}"
    )

    trip = booking_response.json()

    assert isinstance(trip.get("id"), str) and trip["id"]
    assert trip.get("status") == "requested"
    assert trip.get("service_type") == "boda"
    assert trip.get("payment_method") == "cash"

    return trip


def test_trip_lifecycle_book_accept_and_arrive(
    api, rider_token, driver_token
):
    # Step 1: Rider gets an estimate and books a trip
    trip = book_trip(api, rider_token)
    trip_id = trip["id"]

    # Step 2: Driver accepts the trip
    accept_response = api.request(
        "POST",
        DRIVER_ACCEPT_PATH.format(trip_id=trip_id),
        token=driver_token,
    )

    assert accept_response.status_code == 200, (
        f"Driver acceptance failed: {accept_response.status_code} "
        f"{accept_response.text}"
    )

    accepted_trip = accept_response.json()

    assert accepted_trip["id"] == trip_id
    assert accepted_trip.get("status") == "accepted"

    # Step 3: Driver arrives at the pickup location
    arrive_response = api.request(
        "POST",
        DRIVER_ARRIVE_PATH.format(trip_id=trip_id),
        token=driver_token,
    )

    assert arrive_response.status_code == 200, (
        f"Driver arrival failed: {arrive_response.status_code} "
        f"{arrive_response.text}"
    )

    arrived_trip = arrive_response.json()

    assert arrived_trip["id"] == trip_id
    assert isinstance(arrived_trip.get("status"), str)
    assert isinstance(arrived_trip.get("status_history"), list)

    
    # Step 4: Driver starts the trip
    start_response = api.request(
        "POST",
        DRIVER_START_PATH.format(trip_id=trip_id),
        token=driver_token,
    )

    assert start_response.status_code == 200, (
        f"Trip start failed: {start_response.status_code} "
        f"{start_response.text}"
    )

    started_trip = start_response.json()

    # Verify the same trip was returned
    assert started_trip.get("id") == trip_id

    # Verify the response contains a status
    assert isinstance(started_trip.get("status"), str)

    # Verify driver information
    assert isinstance(started_trip.get("driver"), dict)

    # Verify status history
    assert isinstance(started_trip.get("status_history"), list)

    assert started_trip["status"] == "in_progress"

        # Step 5: Driver completes the trip
    complete_response = api.request(
        "POST",
        DRIVER_COMPLETE_PATH.format(trip_id=trip_id),
        token=driver_token,
    )

    assert complete_response.status_code == 200, (
        f"Complete trip failed: {complete_response.status_code} "
        f"- {complete_response.text}"
    )

    completed_trip = complete_response.json()

    # Validate the response structure
    assert completed_trip["id"] == trip_id
    assert completed_trip["service_type"] == "boda"
    assert completed_trip["payment_method"] == "cash"

    assert isinstance(completed_trip.get("pickup"), dict)
    assert isinstance(completed_trip.get("dropoff"), dict)
    assert isinstance(completed_trip.get("fare"), dict)
    assert isinstance(completed_trip.get("driver"), dict)
    assert isinstance(completed_trip.get("status_history"), list)

    assert completed_trip["fare"]["amount"] > 0
    assert completed_trip["fare"]["currency"] == "UGX"

    assert completed_trip["status"] == "completed"

        # Step 6: Rider rates the completed trip
    rating_payload = {
        "stars": 5,
        "comment": "Safe ride, had a helmet ready",
    }

    rating_response = api.request(
        "POST",
        RATING_PATH.format(trip_id=trip_id),
        token=rider_token,
        json=rating_payload,
    )

    assert rating_response.status_code == 201, (
        f"Rate trip failed: {rating_response.status_code} "
        f"- {rating_response.text}"
    )

    rating = rating_response.json()

    # Validate the rating response
    assert rating["trip_id"] == trip_id
    assert rating["stars"] == 5
    assert rating["comment"] == rating_payload["comment"]
    assert isinstance(rating.get("created_at"), str)
    assert rating["created_at"]

        # Step 7: Reset test data
    reset_response = api.request(
        "POST",
        RESET_PATH,
    )

    assert reset_response.status_code == 200, (
        f"Reset failed: {reset_response.status_code} "
        f"- {reset_response.text}"
    )

    reset_data = reset_response.json()
    assert reset_data == {"status": "reset"}