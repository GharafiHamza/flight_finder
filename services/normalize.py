from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any

from services.models import CanonicalFlight


def _upper(value: Any) -> str | None:
    if value in (None, ""):
        return None
    return str(value).strip().upper()


def _pick(mapping: dict[str, Any], *paths: tuple[str, ...]) -> Any:
    for path in paths:
        current: Any = mapping
        for key in path:
            if not isinstance(current, dict) or key not in current:
                current = None
                break
            current = current[key]
        if current not in (None, ""):
            return current
    return None


def _parse_dt(value: Any) -> datetime | None:
    if not value:
        return None
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc) if value.tzinfo else value.replace(tzinfo=timezone.utc)
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(timezone.utc) if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _extract_candidates(payload: Any, *, list_key: str | None = None) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if isinstance(payload, dict) and list_key and isinstance(payload.get(list_key), list):
        return [item for item in payload[list_key] if isinstance(item, dict)]
    if isinstance(payload, dict):
        return [payload]
    return []


def _score_candidate(record: CanonicalFlight, flight_date: date | None) -> tuple[int, datetime | None]:
    reference = record.scheduled_departure or record.actual_departure or record.estimated_departure
    if flight_date is None:
        return (0 if reference is not None else 1, reference)
    if reference is None:
        return (1, None)
    return (0 if reference.date() == flight_date else 1, reference)


def _pick_best_record(records: list[CanonicalFlight], flight_date: date | None) -> CanonicalFlight:
    if not records:
        raise ValueError("No flight records were provided.")
    return sorted(records, key=lambda record: _score_candidate(record, flight_date))[0]


def _record_kwargs(item: dict[str, Any], *, source: str) -> dict[str, Any]:
    flight = item.get("flight", {}) if isinstance(item, dict) else {}
    aircraft = item.get("aircraft", {}) if isinstance(item, dict) else {}
    departure = item.get("departure", {}) if isinstance(item, dict) else {}
    arrival = item.get("arrival", {}) if isinstance(item, dict) else {}
    origin = item.get("origin", {}) if isinstance(item, dict) else {}
    destination = item.get("destination", {}) if isinstance(item, dict) else {}
    departure_airport = departure.get("airport", {}) if isinstance(departure, dict) else {}
    arrival_airport = arrival.get("airport", {}) if isinstance(arrival, dict) else {}
    image = aircraft.get("image", {}) if isinstance(aircraft, dict) else {}
    flight_plan = item.get("flightPlan", {}) if isinstance(item, dict) else {}
    great_circle_distance = item.get("greatCircleDistance", {}) if isinstance(item, dict) else {}

    def _quality_values(movement: dict[str, Any]) -> list[str]:
        quality = movement.get("quality", []) if isinstance(movement, dict) else []
        return [str(value) for value in quality if value not in (None, "")]

    return {
        "flight_number": _upper(_pick(item, ("number",), ("flight", "number"), ("ident",), ("flight_number",))),
        "call_sign": _pick(item, ("callSign",), ("callsign",)),
        "airline": _pick(item, ("airline", "name"), ("carrier", "name"), ("operator", "name")),
        "airline_iata": _pick(item, ("airline", "iata")),
        "airline_icao": _pick(item, ("airline", "icao")),
        "aircraft_registration": _pick(aircraft, ("reg",), ("registration",), ("tail_number",)),
        "aircraft_mode_s": _pick(aircraft, ("modeS",), ("mode_s",)),
        "aircraft_type": _pick(aircraft, ("model",), ("type", "name"), ("type",)),
        "aircraft_image_url": _pick(image, ("url",), ("medium",), ("href",)),
        "aircraft_image_author": _pick(image, ("author",), ("license",), ("attribution",)),
        "origin": _upper(
            _pick(
                origin,
                ("code",),
                ("iata",),
                ("icao",),
                ("airport", "iata"),
                ("airport", "icao"),
            )
            or _pick(departure, ("airport", "iata"), ("airport", "icao"), ("code",), ("iata",), ("icao",))
        ),
        "destination": _upper(
            _pick(
                destination,
                ("code",),
                ("iata",),
                ("icao",),
                ("airport", "iata"),
                ("airport", "icao"),
            )
            or _pick(arrival, ("airport", "iata"), ("airport", "icao"), ("code",), ("iata",), ("icao",))
        ),
        "origin_name": _pick(origin, ("name",)) or _pick(departure_airport, ("name",)),
        "destination_name": _pick(destination, ("name",)) or _pick(arrival_airport, ("name",)),
        "origin_city": _pick(origin, ("municipalityName",)) or _pick(departure_airport, ("municipalityName",)),
        "destination_city": _pick(destination, ("municipalityName",)) or _pick(arrival_airport, ("municipalityName",)),
        "origin_country": _pick(origin, ("countryCode",)) or _pick(departure_airport, ("countryCode",)),
        "destination_country": _pick(destination, ("countryCode",)) or _pick(arrival_airport, ("countryCode",)),
        "origin_timezone": _pick(origin, ("timeZone",)) or _pick(departure_airport, ("timeZone",)),
        "destination_timezone": _pick(destination, ("timeZone",)) or _pick(arrival_airport, ("timeZone",)),
        "status": _pick(item, ("status",), ("flight", "status")),
        "flight_plan_route": _pick(flight_plan, ("route",)),
        "great_circle_distance_km": _pick(great_circle_distance, ("km",)),
        "terminal_origin": _pick(origin, ("terminal",), ("gate",)) or _pick(departure, ("terminal",), ("gate",)),
        "terminal_destination": _pick(destination, ("terminal",), ("gate",)) or _pick(arrival, ("terminal",), ("gate",)),
        "gate_origin": _pick(departure, ("gate",)) or _pick(origin, ("gate",)),
        "gate_destination": _pick(arrival, ("gate",)) or _pick(destination, ("gate",)),
        "runway_origin": _pick(departure, ("runway",)) or _pick(origin, ("runway",)),
        "runway_destination": _pick(arrival, ("runway",)) or _pick(destination, ("runway",)),
        "baggage_belt": _pick(arrival, ("baggageBelt",)),
        "departure_quality": _quality_values(departure),
        "arrival_quality": _quality_values(arrival),
        "scheduled_departure": _parse_dt(
            _pick(
                item,
                ("scheduledTime", "utc"),
                ("scheduledTime",),
                ("scheduled_out",),
                ("departure_time",),
            )
            or _pick(departure, ("scheduledTime", "utc"), ("scheduledTime",), ("scheduled_out",), ("departure_time",))
        ),
        "scheduled_arrival": _parse_dt(
            _pick(
                item,
                ("scheduledTime", "utc"),
                ("scheduledTime",),
                ("scheduled_in",),
                ("arrival_time",),
            )
            or _pick(arrival, ("scheduledTime", "utc"), ("scheduledTime",), ("scheduled_in",), ("arrival_time",))
        ),
        "estimated_departure": _parse_dt(
            _pick(item, ("estimatedTime", "utc"), ("estimatedTime",), ("estimated_out",), ("estimated_departure",))
            or _pick(departure, ("estimatedTime", "utc"), ("estimatedTime",), ("estimated_out",), ("estimated_departure",))
        ),
        "estimated_arrival": _parse_dt(
            _pick(item, ("estimatedTime", "utc"), ("estimatedTime",), ("estimated_in",), ("estimated_arrival",))
            or _pick(arrival, ("estimatedTime", "utc"), ("estimatedTime",), ("estimated_in",), ("estimated_arrival",))
        ),
        "actual_departure": _parse_dt(
            _pick(item, ("actualTime", "utc"), ("actualTime",), ("actual_out",), ("actual_departure",))
            or _pick(departure, ("actualTime", "utc"), ("actualTime",), ("actual_out",), ("actual_departure",))
        ),
        "actual_arrival": _parse_dt(
            _pick(item, ("actualTime", "utc"), ("actualTime",), ("actual_in",), ("actual_arrival",))
            or _pick(arrival, ("actualTime", "utc"), ("actualTime",), ("actual_in",), ("actual_arrival",))
        ),
        "source": source,
        "raw": item,
    }


def normalize_aerodatabox(payload: dict[str, Any] | list[Any], flight_date: date | None = None) -> CanonicalFlight:
    candidates = _extract_candidates(payload)
    records = [CanonicalFlight(**_record_kwargs(item, source="AeroDataBox")) for item in candidates]
    return _pick_best_record(records, flight_date)
