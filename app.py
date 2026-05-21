from __future__ import annotations

from datetime import date
from datetime import datetime

import streamlit as st

from services.lookup import lookup_flight


st.set_page_config(
    page_title="Flight Metadata Lookup",
    page_icon="F",
    layout="wide",
)


def render_value(value: object) -> str:
    if value is None or value == "":
        return "-"
    if isinstance(value, dict):
        return str(value)
    if isinstance(value, list):
        return ", ".join(map(str, value)) if value else "-"
    return str(value)


def render_summary(record: dict[str, object] | None) -> None:
    if not record:
        st.info("No normalized record available.")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Flight", render_value(record.get("flight_number")))
    c2.metric("Call sign", render_value(record.get("call_sign")))
    c3.metric("Immatriculation", render_value(record.get("aircraft_registration")))
    c4.metric("Status", render_value(record.get("status")))

    c5, c6 = st.columns(2)
    c5.write(f"From: {render_value(record.get('origin'))} - {render_value(record.get('origin_name'))}")
    c6.write(f"To: {render_value(record.get('destination'))} - {render_value(record.get('destination_name'))}")


def _format_dt(value: object) -> str:
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M UTC")
    return render_value(value)


def render_card(title: str, value: object) -> None:
    st.markdown(f"**{title}**")
    st.write(render_value(value))


def render_datetime_card(title: str, value: object) -> None:
    st.markdown(f"**{title}**")
    st.write(_format_dt(value))


def render_key_value_grid(record: dict[str, object], fields: list[tuple[str, str]]) -> None:
    cols = st.columns(2)
    for idx, (label, key) in enumerate(fields):
        with cols[idx % 2]:
            render_card(label, record.get(key))


def render_datetime_grid(record: dict[str, object], fields: list[tuple[str, str]]) -> None:
    cols = st.columns(2)
    for idx, (label, key) in enumerate(fields):
        with cols[idx % 2]:
            render_datetime_card(label, record.get(key))


def render_provider_tab(provider_result: dict[str, object]) -> None:
    if provider_result["error"]:
        st.error(str(provider_result["error"]))
    if provider_result["record"]:
        render_summary(provider_result["record"])
        record = provider_result["record"]

        st.subheader("Aircraft")
        if record.get("aircraft_image_url"):
            st.image(str(record["aircraft_image_url"]), caption=render_value(record.get("aircraft_image_author")))
        render_key_value_grid(
            record,
            [
                ("Immatriculation", "aircraft_registration"),
                ("Mode-S", "aircraft_mode_s"),
                ("Model", "aircraft_type"),
                ("Call sign", "call_sign"),
                ("Airline IATA", "airline_iata"),
                ("Airline ICAO", "airline_icao"),
            ],
        )

        st.subheader("Route")
        render_key_value_grid(
            record,
            [
                ("From airport", "origin_name"),
                ("From code", "origin"),
                ("From city", "origin_city"),
                ("From country", "origin_country"),
                ("From timezone", "origin_timezone"),
                ("To airport", "destination_name"),
                ("To code", "destination"),
                ("To city", "destination_city"),
                ("To country", "destination_country"),
                ("To timezone", "destination_timezone"),
                ("Flight route", "flight_plan_route"),
                ("Great circle distance (km)", "great_circle_distance_km"),
            ],
        )

        st.subheader("Timing")
        render_datetime_grid(
            record,
            [
                ("Scheduled departure", "scheduled_departure"),
                ("Scheduled arrival", "scheduled_arrival"),
                ("Estimated departure", "estimated_departure"),
                ("Estimated arrival", "estimated_arrival"),
                ("Actual departure", "actual_departure"),
                ("Actual arrival", "actual_arrival"),
            ],
        )
        st.write(
            "Arrival dates: "
            f"scheduled={_format_dt(record.get('scheduled_arrival'))}, "
            f"estimated={_format_dt(record.get('estimated_arrival'))}, "
            f"actual={_format_dt(record.get('actual_arrival'))}"
        )
        st.write(f"Arrival terminal: {render_value(record.get('terminal_destination'))}")

        st.subheader("Airport details")
        render_key_value_grid(
            record,
            [
                ("Departure terminal", "terminal_origin"),
                ("Departure gate", "gate_origin"),
                ("Departure runway", "runway_origin"),
                ("Arrival terminal", "terminal_destination"),
                ("Arrival gate", "gate_destination"),
                ("Arrival runway", "runway_destination"),
                ("Baggage belt", "baggage_belt"),
            ],
        )
        if record.get("departure_quality") or record.get("arrival_quality"):
            st.write(f"Departure quality: {render_value(record.get('departure_quality'))}")
            st.write(f"Arrival quality: {render_value(record.get('arrival_quality'))}")
    else:
        st.warning("No flight data returned from this provider.")
    with st.expander("Raw response"):
        st.json(provider_result["raw"])


def main() -> None:
    st.title("Flight Metadata Lookup")
    st.caption("Lookup a flight number against AeroDataBox and inspect the normalized flight metadata.")

    with st.form("flight_lookup"):
        flight_number = st.text_input("Flight number", placeholder="AT501")
        flight_date = st.date_input("Flight date", value=date.today())
        submitted = st.form_submit_button("Fetch flight data")

    if not submitted:
        st.info("Enter a flight number and date, then fetch the AeroDataBox result.")
        return

    if not flight_number.strip():
        st.error("Flight number is required.")
        return

    with st.spinner("Fetching flight metadata..."):
        result = lookup_flight(flight_number=flight_number.strip(), flight_date=flight_date)

    st.write(f"Lookup date: {flight_date.isoformat()}")

    render_provider_tab(result["aerodatabox"])


if __name__ == "__main__":
    main()
