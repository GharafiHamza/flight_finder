from __future__ import annotations

from datetime import date
from functools import lru_cache
from typing import Any

from services.aerodatabox import fetch_flight as fetch_aerodatabox
from services.errors import FlightLookupError, ProviderRequestError
from services.normalize import normalize_aerodatabox


@lru_cache(maxsize=128)
def lookup_flight(flight_number: str, flight_date: date) -> dict[str, Any]:
    adx_raw: Any = None
    adx_error: str | None = None
    adx = None

    try:
        adx_raw = fetch_aerodatabox(flight_number, flight_date)
        adx = normalize_aerodatabox(adx_raw, flight_date=flight_date)
    except FlightLookupError as exc:
        adx_error = _format_error(exc)

    result: dict[str, Any] = {
        "aerodatabox": {
            "ok": adx is not None,
            "error": adx_error,
            "record": _record_dict(adx) if adx is not None else None,
            "raw": adx_raw,
        },
    }

    return result


def _record_dict(record: Any) -> dict[str, Any] | None:
    if record is None:
        return None
    return {
        "flight_number": record.flight_number,
        "call_sign": record.call_sign,
        "airline": record.airline,
        "airline_iata": record.airline_iata,
        "airline_icao": record.airline_icao,
        "aircraft_registration": record.aircraft_registration,
        "aircraft_mode_s": record.aircraft_mode_s,
        "aircraft_type": record.aircraft_type,
        "aircraft_image_url": record.aircraft_image_url,
        "aircraft_image_author": record.aircraft_image_author,
        "origin": record.origin,
        "destination": record.destination,
        "origin_name": record.origin_name,
        "destination_name": record.destination_name,
        "origin_city": record.origin_city,
        "destination_city": record.destination_city,
        "origin_country": record.origin_country,
        "destination_country": record.destination_country,
        "origin_timezone": record.origin_timezone,
        "destination_timezone": record.destination_timezone,
        "status": record.status,
        "flight_plan_route": record.flight_plan_route,
        "great_circle_distance_km": record.great_circle_distance_km,
        "terminal_origin": record.terminal_origin,
        "terminal_destination": record.terminal_destination,
        "gate_origin": record.gate_origin,
        "gate_destination": record.gate_destination,
        "runway_origin": record.runway_origin,
        "runway_destination": record.runway_destination,
        "baggage_belt": record.baggage_belt,
        "departure_quality": record.departure_quality,
        "arrival_quality": record.arrival_quality,
        "scheduled_departure": record.scheduled_departure,
        "scheduled_arrival": record.scheduled_arrival,
        "estimated_departure": record.estimated_departure,
        "estimated_arrival": record.estimated_arrival,
        "actual_departure": record.actual_departure,
        "actual_arrival": record.actual_arrival,
        "source": record.source,
    }


def _format_error(exc: FlightLookupError) -> str:
    if isinstance(exc, ProviderRequestError) and exc.status_code is not None:
        return f"{exc.provider} error ({exc.status_code}): {exc}"
    if isinstance(exc, ProviderRequestError):
        return f"{exc.provider} error: {exc}"
    return str(exc)
