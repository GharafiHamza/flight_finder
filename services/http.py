from __future__ import annotations

import os
from typing import Any

import requests

from services.errors import ProviderRequestError


DEFAULT_TIMEOUT = 20


def get_json(
    url: str,
    *,
    provider: str,
    headers: dict[str, str] | None = None,
    params: dict[str, Any] | None = None,
) -> dict[str, Any] | list[Any]:
    try:
        response = requests.get(url, headers=headers, params=params, timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
    except requests.HTTPError as exc:
        status_code = exc.response.status_code if exc.response is not None else None
        message = _error_message(exc.response, fallback=str(exc))
        raise ProviderRequestError(provider=provider, message=message, status_code=status_code) from exc
    except requests.RequestException as exc:
        raise ProviderRequestError(provider=provider, message=str(exc)) from exc

    try:
        return response.json()
    except ValueError as exc:
        raise ProviderRequestError(provider=provider, message="Provider returned invalid JSON.") from exc


def env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name, default)
    if value:
        return value

    try:
        import streamlit as st  # type: ignore
    except Exception:
        return None

    try:
        secret_value = st.secrets[name]
    except Exception:
        return None
    return str(secret_value) if secret_value else None


def _error_message(response: requests.Response | None, fallback: str) -> str:
    if response is None:
        return fallback
    try:
        payload = response.json()
    except ValueError:
        text = response.text.strip()
        return text or fallback
    if isinstance(payload, dict):
        for key in ("message", "error", "detail", "description"):
            value = payload.get(key)
            if value:
                return str(value)
    return fallback
