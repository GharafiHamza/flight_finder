from __future__ import annotations

from datetime import date
from typing import Any

from services.errors import ProviderConfigError
from services.http import env, get_json


BASE_URL = env("AERO_DATABOX_BASE_URL", "https://aerodatabox.p.rapidapi.com")


def fetch_flight(flight_number: str, flight_date: date) -> dict[str, Any]:
    api_key = env("AERO_DATABOX_API_KEY")
    api_host = env("AERO_DATABOX_API_HOST", "aerodatabox.p.rapidapi.com")
    if not api_key:
        raise ProviderConfigError("AERO_DATABOX_API_KEY is not set.")

    url = f"{BASE_URL}/flights/number/{flight_number}/{flight_date.isoformat()}"
    headers = {
        "X-RapidAPI-Key": api_key,
        "X-RapidAPI-Host": api_host or "aerodatabox.p.rapidapi.com",
    }
    return get_json(url, provider="AeroDataBox", headers=headers)
