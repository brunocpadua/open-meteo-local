"""Data update coordinator for Open-Meteo Local."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import OpenMeteoError, async_fetch, build_params
from .const import (
    CONF_FORECAST_DAYS,
    CONF_FORECAST_HOURS,
    CONF_MODEL,
    CONF_SCAN_INTERVAL,
    CONF_TIMEZONE,
    DEFAULT_FORECAST_DAYS,
    DEFAULT_FORECAST_HOURS,
    DEFAULT_MODEL,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEZONE,
    DOMAIN,
    LOGGER,
    STALE_DATA_MAX,
)

type OpenMeteoLocalConfigEntry = ConfigEntry[OpenMeteoLocalCoordinator]


def entry_option(entry: ConfigEntry, key: str, default: Any) -> Any:
    """Read a setting from options, falling back to data, then default."""
    return entry.options.get(key, entry.data.get(key, default))


class OpenMeteoLocalCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetches the forecast and keeps the last good copy if the API fails."""

    config_entry: OpenMeteoLocalConfigEntry

    def __init__(self, hass: HomeAssistant, entry: OpenMeteoLocalConfigEntry) -> None:
        """Initialize."""
        super().__init__(
            hass,
            LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(
                minutes=entry_option(entry, CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
            ),
        )
        self._session = async_get_clientsession(hass)
        self._last_success = None

    @property
    def timezone(self) -> str:
        """Time zone used for the daily forecast."""
        tz = entry_option(self.config_entry, CONF_TIMEZONE, DEFAULT_TIMEZONE)
        return self.hass.config.time_zone if tz in ("", "auto", None) else tz

    async def _async_update_data(self) -> dict[str, Any]:
        entry = self.config_entry
        params = build_params(
            latitude=entry.data[CONF_LATITUDE],
            longitude=entry.data[CONF_LONGITUDE],
            timezone=self.timezone,
            forecast_days=int(entry_option(entry, CONF_FORECAST_DAYS, DEFAULT_FORECAST_DAYS)),
            forecast_hours=int(entry_option(entry, CONF_FORECAST_HOURS, DEFAULT_FORECAST_HOURS)),
            model=entry_option(entry, CONF_MODEL, DEFAULT_MODEL),
        )
        try:
            data = await async_fetch(self._session, params)
        except OpenMeteoError as err:
            now = dt_util.utcnow()
            if self.data and self._last_success and now - self._last_success < STALE_DATA_MAX:
                LOGGER.warning(
                    "Open-Meteo update failed (%s); keeping data from %s",
                    err,
                    dt_util.as_local(self._last_success).strftime("%H:%M"),
                )
                return self.data
            raise UpdateFailed(f"Open-Meteo update failed: {err}") from err
        self._last_success = dt_util.utcnow()
        return data
