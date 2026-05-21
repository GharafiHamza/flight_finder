from services.normalize import normalize_aerodatabox


def test_normalize_aerodatabox_registration_and_route():
    payload = {
        "number": "at501",
        "callSign": "RAM501",
        "aircraft": {"reg": "CN-ABC", "modeS": "7C1234", "model": "Boeing 737-800"},
        "airline": {"name": "Royal Air Maroc", "iata": "AT", "icao": "RAM"},
        "departure": {
            "airport": {
                "iata": "cmn",
                "icao": "GMMN",
                "name": "Mohammed V",
                "municipalityName": "Casablanca",
                "countryCode": "MA",
                "timeZone": "Africa/Casablanca",
            },
            "scheduledTime": {"utc": "2026-05-21T10:00:00Z"},
            "gate": "A12",
            "runway": "35L",
            "quality": ["Live"],
        },
        "arrival": {
            "airport": {
                "iata": "cdg",
                "icao": "LFPG",
                "name": "Charles de Gaulle",
                "municipalityName": "Paris",
                "countryCode": "FR",
                "timeZone": "Europe/Paris",
            },
            "scheduledTime": {"utc": "2026-05-21T13:00:00Z"},
            "baggageBelt": "3",
            "gate": "C21",
            "runway": "27R",
            "quality": ["Basic"],
        },
        "flightPlan": {"route": "DCT BDC DCT"},
        "greatCircleDistance": {"km": 2288.4},
        "status": "scheduled",
    }

    record = normalize_aerodatabox(payload)

    assert record.flight_number == "AT501"
    assert record.call_sign == "RAM501"
    assert record.aircraft_registration == "CN-ABC"
    assert record.aircraft_mode_s == "7C1234"
    assert record.aircraft_type == "Boeing 737-800"
    assert record.origin == "CMN"
    assert record.destination == "CDG"
    assert record.flight_plan_route == "DCT BDC DCT"
    assert record.great_circle_distance_km == 2288.4
    assert record.origin_city == "Casablanca"
    assert record.destination_country == "FR"
    assert record.terminal_origin is None or record.terminal_origin == "A12"
    assert record.gate_origin == "A12"
    assert record.gate_destination == "C21"
    assert record.baggage_belt == "3"
    assert record.departure_quality == ["Live"]
    assert record.arrival_quality == ["Basic"]
