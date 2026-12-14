"""Weather entity for Open-Meteo Local."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from homeassistant.components.weather import (
    ATTR_FORECAST_CLOUD_COVERAGE,
    ATTR_FORECAST_CONDITION,
    ATTR_FORECAST_HUMIDITY,
    ATTR_FORECAST_NATIVE_APPARENT_TEMP,
    ATTR_FORECAST_NATIVE_DEW_POINT,
    ATTR_FORECAST_NATIVE_PRECIPITATION,
    ATTR_FORECAST_NATIVE_PRESSURE,
    ATTR_FORECAST_NATIVE_TEMP,
    ATTR_FORECAST_NATIVE_TEMP_LOW,
    ATTR_FORECAST_NATIVE_WIND_GUST_SPEED,
    ATTR_FORECAST_NATIVE_WIND_SPEED,
    ATTR_FORECAST_PRECIPITATION_PROBABILITY,
    ATTR_FORECAST_UV_INDEX,
    ATTR_FORECAST_WIND_BEARING,
    Forecast,
    SingleCoordinatorWeatherEntity,
    WeatherEntityFeature,
)
from homeassistant.const import (
    CONF_NAME,
    UnitOfPrecipitationDepth,
    UnitOfPressure,
    UnitOfSpeed,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import (
    ATTRIBUTION,
    CONF_FORECAST_DAYS,
    CONF_MODEL,
    DEFAULT_FORECAST_DAYS,
    DEFAULT_MODEL,
    DEFAULT_NAME,
    DOMAIN,
    wmo_condition,
)
from .coordinator import OpenMeteoLocalConfigEntry, OpenMeteoLocalCoordinator, entry_option

PARALLEL_UPDATES = 0


def _val(block: dict[str, Any], key: str, index: int, default: Any = None) -> Any:
    """Value `index` of series `key`, or default if missing."""
    values = block.get(key)
    if not values or index >= len(values) or values[index] is None:
        return default
    return values[index]

# Open-Meteo daily/hourly key -> HA forecast key
DAILY_MAP = {
    "temperature_2m_max": ATTR_FORECAST_NATIVE_TEMP,
    "temperature_2m_min": ATTR_FORECAST_NATIVE_TEMP_LOW,
    "apparent_temperature_max": ATTR_FORECAST_NATIVE_APPARENT_TEMP,
    "precipitation_sum": ATTR_FORECAST_NATIVE_PRECIPITATION,
    "precipitation_probability_max": ATTR_FORECAST_PRECIPITATION_PROBABILITY,
    "wind_speed_10m_max": ATTR_FORECAST_NATIVE_WIND_SPEED,
    "wind_gusts_10m_max": ATTR_FORECAST_NATIVE_WIND_GUST_SPEED,
    "wind_direction_10m_dominant": ATTR_FORECAST_WIND_BEARING,
    "uv_index_max": ATTR_FORECAST_UV_INDEX,
}
HOURLY_MAP = {
    "temperature_2m": ATTR_FORECAST_NATIVE_TEMP,
    "apparent_temperature": ATTR_FORECAST_NATIVE_APPARENT_TEMP,
    "relative_humidity_2m": ATTR_FORECAST_HUMIDITY,
    "precipitation": ATTR_FORECAST_NATIVE_PRECIPITATION,
    "precipitation_probability": ATTR_FORECAST_PRECIPITATION_PROBABILITY,
    "cloud_cover": ATTR_FORECAST_CLOUD_COVERAGE,
    "wind_speed_10m": ATTR_FORECAST_NATIVE_WIND_SPEED,
    "wind_gusts_10m": ATTR_FORECAST_NATIVE_WIND_GUST_SPEED,
    "wind_direction_10m": ATTR_FORECAST_WIND_BEARING,
    "dew_point_2m": ATTR_FORECAST_NATIVE_DEW_POINT,
    "pressure_msl": ATTR_FORECAST_NATIVE_PRESSURE,
    "uv_index": ATTR_FORECAST_UV_INDEX,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: OpenMeteoLocalConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the weather entity."""
    async_add_entities([OpenMeteoLocalWeather(entry, entry.runtime_data)])


class OpenMeteoLocalWeather(SingleCoordinatorWeatherEntity[OpenMeteoLocalCoordinator]):
    """Open-Meteo forecast whose days run midnight to midnight in local time."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True
    _attr_name = None
    _attr_native_precipitation_unit = UnitOfPrecipitationDepth.MILLIMETERS
    _attr_native_pressure_unit = UnitOfPressure.HPA
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_native_wind_speed_unit = UnitOfSpeed.KILOMETERS_PER_HOUR
    _attr_supported_features = (
        WeatherEntityFeature.FORECAST_DAILY | WeatherEntityFeature.FORECAST_HOURLY
    )

    def __init__(self, entry: OpenMeteoLocalConfigEntry, coordinator: OpenMeteoLocalCoordinator) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = entry.entry_id
        self._attr_device_info = DeviceInfo(
            entry_type=DeviceEntryType.SERVICE,
            identifiers={(DOMAIN, entry.entry_id)},
            manufacturer="Open-Meteo",
            name=entry.data.get(CONF_NAME, DEFAULT_NAME),
            configuration_url="https://open-meteo.com/",
        )

    # ---- helpers -------------------------------------------------------
    @property
    def _current(self) -> dict[str, Any]:
        return (self.coordinator.data or {}).get("current") or {}

    @property
    def _tz(self) -> ZoneInfo:
        name = (self.coordinator.data or {}).get("timezone") or self.coordinator.timezone
        try:
            return ZoneInfo(name)
        except (KeyError, ValueError):
            return dt_util.get_default_time_zone()

    def _iso(self, timestamp: int) -> str:
        return datetime.fromtimestamp(timestamp, tz=self._tz).isoformat()

    # ---- current conditions -------------------------------------------
    @property
    def condition(self) -> str | None:
        """Current condition."""
        return wmo_condition(self._current.get("weather_code"), self._current.get("is_day"))

    @property
    def native_temperature(self) -> float | None:
        return self._current.get("temperature_2m")

    @property
    def native_apparent_temperature(self) -> float | None:
        return self._current.get("apparent_temperature")

    @property
    def humidity(self) -> float | None:
        return self._current.get("relative_humidity_2m")

    @property
    def native_dew_point(self) -> float | None:
        return self._current.get("dew_point_2m")

    @property
    def native_pressure(self) -> float | None:
        return self._current.get("pressure_msl")

    @property
    def cloud_coverage(self) -> float | None:
        return self._current.get("cloud_cover")

    @property
    def uv_index(self) -> float | None:
        return self._current.get("uv_index")

    @property
    def native_wind_speed(self) -> float | None:
        return self._current.get("wind_speed_10m")

    @property
    def native_wind_gust_speed(self) -> float | None:
        return self._current.get("wind_gusts_10m")

    @property
    def wind_bearing(self) -> float | str | None:
        return self._current.get("wind_direction_10m")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Settings and today's sunrise/sunset, handy for cards."""
        data = self.coordinator.data or {}
        daily = data.get("daily") or {}
        attrs: dict[str, Any] = {
            "model": entry_option(self._entry, CONF_MODEL, DEFAULT_MODEL),
            "forecast_days": entry_option(self._entry, CONF_FORECAST_DAYS, DEFAULT_FORECAST_DAYS),
            "forecast_timezone": data.get("timezone"),
            "elevation": data.get("elevation"),
        }
        for key in ("sunrise", "sunset"):
            values = daily.get(key) or []
            if values and values[0] is not None:
                attrs[key] = self._iso(values[0])
        if (ts := self._current.get("time")) is not None:
            attrs["observed_at"] = self._iso(ts)
        return attrs

    # ---- forecasts -----------------------------------------------------
    @callback
    def _async_forecast_daily(self) -> list[Forecast] | None:
        daily = (self.coordinator.data or {}).get("daily")
        if not daily:
            return None
        forecasts: list[Forecast] = []
        for i, ts in enumerate(daily.get("time", [])):
            if _val(daily, "temperature_2m_max", i) is None:
                continue  # beyond the chosen model's range
            forecast = Forecast(datetime=self._iso(ts))
            forecast[ATTR_FORECAST_CONDITION] = wmo_condition(_val(daily, "weather_code", i))
            for src, dst in DAILY_MAP.items():
                if (value := _val(daily, src, i)) is not None:
                    forecast[dst] = value
            forecasts.append(forecast)
        return forecasts

    @callback
    def _async_forecast_hourly(self) -> list[Forecast] | None:
        hourly = (self.coordinator.data or {}).get("hourly")
        if not hourly:
            return None
        now = dt_util.utcnow().timestamp()
        forecasts: list[Forecast] = []
        for i, ts in enumerate(hourly.get("time", [])):
            if ts + 3600 <= now or _val(hourly, "temperature_2m", i) is None:
                continue
            forecast = Forecast(datetime=self._iso(ts))
            forecast[ATTR_FORECAST_CONDITION] = wmo_condition(
                _val(hourly, "weather_code", i), _val(hourly, "is_day", i, 1)
            )
            for src, dst in HOURLY_MAP.items():
                if (value := _val(hourly, src, i)) is not None:
                    forecast[dst] = value
            forecasts.append(forecast)
        return forecasts
