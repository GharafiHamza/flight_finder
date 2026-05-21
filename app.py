from __future__ import annotations

from datetime import date
from datetime import datetime

import streamlit as st

from services.i18n import LANGUAGES, LANGUAGE_NAMES, is_rtl, lang_dir, t
from services.lookup import lookup_flight


st.set_page_config(
    page_title="Flight Finder",
    page_icon="F",
    layout="wide",
)


def apply_language_style(language: str) -> None:
    direction = lang_dir(language)
    align = "right" if is_rtl(language) else "left"
    st.markdown(
        f"""
        <style>
        .stApp {{
            direction: {direction};
            text-align: {align};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_value(value: object) -> str:
    if value is None or value == "":
        return "-"
    if isinstance(value, dict):
        return str(value)
    if isinstance(value, list):
        return ", ".join(map(str, value)) if value else "-"
    return str(value)


def format_datetime(value: object) -> str:
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M UTC")
    return render_value(value)


def render_summary(record: dict[str, object] | None, language: str) -> None:
    if not record:
        st.info(t(language, "no_normalized_record"))
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(t(language, "flight"), render_value(record.get("flight_number")))
    c2.metric(t(language, "call_sign"), render_value(record.get("call_sign")))
    c3.metric(t(language, "immatriculation"), render_value(record.get("aircraft_registration")))
    c4.metric(t(language, "status"), render_value(record.get("status")))

    c5, c6 = st.columns(2)
    c5.write(
        f"{t(language, 'from')}: {render_value(record.get('origin'))} - {render_value(record.get('origin_name'))}"
    )
    c6.write(
        f"{t(language, 'to')}: {render_value(record.get('destination'))} - {render_value(record.get('destination_name'))}"
    )


def render_card(title: str, value: object) -> None:
    st.markdown(f"**{title}**")
    st.write(render_value(value))


def render_datetime_card(title: str, value: object) -> None:
    st.markdown(f"**{title}**")
    st.write(format_datetime(value))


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


def render_provider_tab(provider_result: dict[str, object], language: str) -> None:
    if provider_result["error"]:
        st.error(str(provider_result["error"]))
    if provider_result["record"]:
        record = provider_result["record"]
        render_summary(record, language)

        st.subheader(t(language, "aircraft"))
        if record.get("aircraft_image_url"):
            st.image(str(record["aircraft_image_url"]), caption=render_value(record.get("aircraft_image_author")))
        render_key_value_grid(
            record,
            [
                (t(language, "immatriculation"), "aircraft_registration"),
                (t(language, "mode_s"), "aircraft_mode_s"),
                (t(language, "model"), "aircraft_type"),
                (t(language, "call_sign"), "call_sign"),
                (t(language, "airline_iata"), "airline_iata"),
                (t(language, "airline_icao"), "airline_icao"),
            ],
        )

        st.subheader(t(language, "route"))
        render_key_value_grid(
            record,
            [
                (t(language, "from_airport"), "origin_name"),
                (t(language, "from_code"), "origin"),
                (t(language, "from_city"), "origin_city"),
                (t(language, "from_country"), "origin_country"),
                (t(language, "from_timezone"), "origin_timezone"),
                (t(language, "to_airport"), "destination_name"),
                (t(language, "to_code"), "destination"),
                (t(language, "to_city"), "destination_city"),
                (t(language, "to_country"), "destination_country"),
                (t(language, "to_timezone"), "destination_timezone"),
                (t(language, "flight_route"), "flight_plan_route"),
                (t(language, "great_circle_distance_km"), "great_circle_distance_km"),
            ],
        )

        st.subheader(t(language, "timing"))
        render_datetime_grid(
            record,
            [
                (t(language, "scheduled_departure"), "scheduled_departure"),
                (t(language, "scheduled_arrival"), "scheduled_arrival"),
                (t(language, "estimated_departure"), "estimated_departure"),
                (t(language, "estimated_arrival"), "estimated_arrival"),
                (t(language, "actual_departure"), "actual_departure"),
                (t(language, "actual_arrival"), "actual_arrival"),
            ],
        )
        st.write(
            f"{t(language, 'arrival_dates')}: "
            f"scheduled={format_datetime(record.get('scheduled_arrival'))}, "
            f"estimated={format_datetime(record.get('estimated_arrival'))}, "
            f"actual={format_datetime(record.get('actual_arrival'))}"
        )
        st.write(f"{t(language, 'arrival_terminal')}: {render_value(record.get('terminal_destination'))}")

        st.subheader(t(language, "airport_details"))
        render_key_value_grid(
            record,
            [
                (t(language, "departure_terminal"), "terminal_origin"),
                (t(language, "departure_gate"), "gate_origin"),
                (t(language, "departure_runway"), "runway_origin"),
                (t(language, "arrival_terminal"), "terminal_destination"),
                (t(language, "arrival_gate"), "gate_destination"),
                (t(language, "arrival_runway"), "runway_destination"),
                (t(language, "baggage_belt"), "baggage_belt"),
            ],
        )
        if record.get("departure_quality") or record.get("arrival_quality"):
            st.write(f"{t(language, 'departure_quality')}: {render_value(record.get('departure_quality'))}")
            st.write(f"{t(language, 'arrival_quality')}: {render_value(record.get('arrival_quality'))}")
    else:
        st.warning(t(language, "no_flight_data"))
    with st.expander(t(language, "raw_response")):
        st.json(provider_result["raw"])


def main() -> None:
    language = st.session_state.get("language", "en")
    selected_language = st.sidebar.selectbox(
        t(language, "language_label"),
        options=LANGUAGES,
        index=LANGUAGES.index(language) if language in LANGUAGES else 0,
        format_func=lambda code: LANGUAGE_NAMES[language][code],
    )
    st.session_state.language = selected_language
    language = selected_language
    apply_language_style(language)

    st.title(t(language, "title"))
    st.caption(t(language, "page_caption"))

    with st.form("flight_lookup"):
        flight_number = st.text_input(t(language, "flight_number"), placeholder=t(language, "flight_number_placeholder"))
        flight_date = st.date_input(t(language, "flight_date"), value=date.today())
        submitted = st.form_submit_button(t(language, "submit"))

    if not submitted:
        st.info(t(language, "intro"))
        return

    if not flight_number.strip():
        st.error(t(language, "flight_number_required"))
        return

    with st.spinner(t(language, "loading")):
        result = lookup_flight(flight_number=flight_number.strip(), flight_date=flight_date)

    st.write(f"{t(language, 'lookup_date')}: {flight_date.isoformat()}")

    render_provider_tab(result["aerodatabox"], language)


if __name__ == "__main__":
    main()
