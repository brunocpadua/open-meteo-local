"""Small client for the Open-Meteo forecast API."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .const import API_URL, CURRENT_VARS, DAILY_VARS, HOURLY_VARS, REQUEST_TIMEOUT


class OpenMeteoError(Exception):
    """Raised when the API cannot be reached or returns an error."""


def build_params(
    *,
    latitude: float,
    longitude: float,
    timezone: str,
    forecast_days: int,
    forecast_hours: int,
    model: str,
) -> dict[str, Any]:
    """Build the query string. Daily values follow `timezone`, not UTC."""
    params: dict[str, Any] = {
        "latitude": latitude,
        "longitude": longitude,
        "timezone": timezone,
        "forecast_days": forecast_days,
        "forecast_hours": forecast_hours,
        "timeformat": "unixtime",
        "wind_speed_unit": "kmh",
        "current": ",".join(CURRENT_VARS),
        "daily": ",".join(DAILY_VARS),
        "hourly": ",".join(HOURLY_VARS),
    }
    if model and model != "best_match":
        params["models"] = model
    return params


async def async_fetch(
    session: aiohttp.ClientSession, params: dict[str, Any]
) -> dict[str, Any]:
    """Fetch one forecast; raise OpenMeteoError on any failure."""
    try:
        async with asyncio.timeout(REQUEST_TIMEOUT):
            async with session.get(API_URL, params=params) as resp:
                data = await resp.json(content_type=None)
                if resp.status != 200 or data.get("error"):
                    raise OpenMeteoError(
                        f"HTTP {resp.status}: {data.get('reason', 'unknown error')}"
                    )
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        raise OpenMeteoError(str(err) or type(err).__name__) from err
    if "daily" not in data or "current" not in data:
        raise OpenMeteoError("response without current/daily data")
    return data
