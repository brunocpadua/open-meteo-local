"""Constants for Open-Meteo Local."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Final

from homeassistant.components.weather import (
    ATTR_CONDITION_CLEAR_NIGHT,
    ATTR_CONDITION_CLOUDY,
    ATTR_CONDITION_FOG,
    ATTR_CONDITION_LIGHTNING_RAINY,
    ATTR_CONDITION_PARTLYCLOUDY,
    ATTR_CONDITION_POURING,
    ATTR_CONDITION_RAINY,
    ATTR_CONDITION_SNOWY,
    ATTR_CONDITION_SNOWY_RAINY,
    ATTR_CONDITION_SUNNY,
)

DOMAIN: Final = "open_meteo_local"
LOGGER = logging.getLogger(__package__)

API_URL: Final = "https://api.open-meteo.com/v1/forecast"
ATTRIBUTION: Final = "Weather data by Open-Meteo.com"

CONF_FORECAST_DAYS: Final = "forecast_days"
CONF_FORECAST_HOURS: Final = "forecast_hours"
CONF_MODEL: Final = "model"
CONF_SCAN_INTERVAL: Final = "scan_interval"
CONF_TIMEZONE: Final = "timezone"

DEFAULT_NAME: Final = "Open-Meteo Local"
DEFAULT_FORECAST_DAYS: Final = 7
DEFAULT_FORECAST_HOURS: Final = 48
DEFAULT_MODEL: Final = "best_match"
DEFAULT_SCAN_INTERVAL: Final = 30  # minutes
DEFAULT_TIMEZONE: Final = "auto"  # "auto" = Home Assistant's time zone

MAX_FORECAST_DAYS: Final = 16
MAX_FORECAST_HOURS: Final = 384

# If the API fails, keep serving the last good data for this long before
# the entity becomes unavailable.
STALE_DATA_MAX: Final = timedelta(hours=6)
REQUEST_TIMEOUT: Final = 30  # seconds

# value -> label. Not every model covers all 16 days (ICON ~7, ECMWF 15);
# days beyond a model's range come back empty and are dropped.
MODELS: Final[dict[str, str]] = {
    "best_match": "Best match (Open-Meteo picks per region)",
    "ecmwf_ifs025": "ECMWF IFS 0.25° (Europe, up to 15 days)",
    "ecmwf_aifs025_single": "ECMWF AIFS 0.25° (AI model, Europe)",
    "gfs_seamless": "NOAA GFS (USA, up to 16 days)",
    "icon_seamless": "DWD ICON (Germany, up to ~7 days)",
    "gem_seamless": "GEM (Canada)",
    "meteofrance_seamless": "Météo-France ARPEGE",
    "ukmo_seamless": "UK Met Office",
    "jma_seamless": "JMA (Japan)",
}

CURRENT_VARS: Final = (
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "is_day",
    "weather_code",
    "cloud_cover",
    "pressure_msl",
    "wind_speed_10m",
    "wind_direction_10m",
    "wind_gusts_10m",
    "dew_point_2m",
    "uv_index",
    "precipitation",
)
DAILY_VARS: Final = (
    "weather_code",
    "temperature_2m_max",
    "temperature_2m_min",
    "apparent_temperature_max",
    "precipitation_sum",
    "precipitation_probability_max",
    "wind_speed_10m_max",
    "wind_gusts_10m_max",
    "wind_direction_10m_dominant",
    "uv_index_max",
    "sunrise",
    "sunset",
)
HOURLY_VARS: Final = (
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "precipitation_probability",
    "precipitation",
    "weather_code",
    "cloud_cover",
    "wind_speed_10m",
    "wind_direction_10m",
    "wind_gusts_10m",
    "dew_point_2m",
    "pressure_msl",
    "uv_index",
    "is_day",
)

# WMO weather code -> Home Assistant condition. https://open-meteo.com/en/docs
WMO_TO_HA: Final[dict[int, str]] = {
    0: ATTR_CONDITION_SUNNY,
    1: ATTR_CONDITION_SUNNY,
    2: ATTR_CONDITION_PARTLYCLOUDY,
    3: ATTR_CONDITION_CLOUDY,
    45: ATTR_CONDITION_FOG,
    48: ATTR_CONDITION_FOG,
    51: ATTR_CONDITION_RAINY,
    53: ATTR_CONDITION_RAINY,
    55: ATTR_CONDITION_RAINY,
    56: ATTR_CONDITION_SNOWY_RAINY,
    57: ATTR_CONDITION_SNOWY_RAINY,
    61: ATTR_CONDITION_RAINY,
    63: ATTR_CONDITION_RAINY,
    65: ATTR_CONDITION_POURING,
    66: ATTR_CONDITION_SNOWY_RAINY,
    67: ATTR_CONDITION_SNOWY_RAINY,
    71: ATTR_CONDITION_SNOWY,
    73: ATTR_CONDITION_SNOWY,
    75: ATTR_CONDITION_SNOWY,
    77: ATTR_CONDITION_SNOWY,
    80: ATTR_CONDITION_RAINY,
    81: ATTR_CONDITION_RAINY,
    82: ATTR_CONDITION_POURING,
    85: ATTR_CONDITION_SNOWY,
    86: ATTR_CONDITION_SNOWY,
    95: ATTR_CONDITION_LIGHTNING_RAINY,
    96: ATTR_CONDITION_LIGHTNING_RAINY,
    99: ATTR_CONDITION_LIGHTNING_RAINY,
}


def wmo_condition(code: int | None, is_day: int | None = 1) -> str | None:
    """Map a WMO code to an HA condition, using clear-night after sunset."""
    if code is None:
        return None
    condition = WMO_TO_HA.get(int(code))
    if condition == ATTR_CONDITION_SUNNY and is_day == 0:
        return ATTR_CONDITION_CLEAR_NIGHT
    return condition
