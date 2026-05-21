from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class CanonicalFlight:
    flight_number: str | None = None
    call_sign: str | None = None
    airline: str | None = None
    airline_iata: str | None = None
    airline_icao: str | None = None
    aircraft_registration: str | None = None
    aircraft_mode_s: str | None = None
    aircraft_type: str | None = None
    aircraft_image_url: str | None = None
    aircraft_image_author: str | None = None
    origin: str | None = None
    destination: str | None = None
    origin_name: str | None = None
    destination_name: str | None = None
    origin_city: str | None = None
    destination_city: str | None = None
    origin_country: str | None = None
    destination_country: str | None = None
    origin_timezone: str | None = None
    destination_timezone: str | None = None
    status: str | None = None
    flight_plan_route: str | None = None
    great_circle_distance_km: float | None = None
    terminal_origin: str | None = None
    terminal_destination: str | None = None
    gate_origin: str | None = None
    gate_destination: str | None = None
    runway_origin: str | None = None
    runway_destination: str | None = None
    baggage_belt: str | None = None
    departure_quality: list[str] = field(default_factory=list)
    arrival_quality: list[str] = field(default_factory=list)
    scheduled_departure: datetime | None = None
    scheduled_arrival: datetime | None = None
    estimated_departure: datetime | None = None
    estimated_arrival: datetime | None = None
    actual_departure: datetime | None = None
    actual_arrival: datetime | None = None
    source: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)
