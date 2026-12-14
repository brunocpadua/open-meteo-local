"""Config and options flow for Open-Meteo Local."""

from __future__ import annotations

from typing import Any
from zoneinfo import available_timezones

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE, CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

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
    DEFAULT_NAME,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEZONE,
    DOMAIN,
    MAX_FORECAST_DAYS,
    MAX_FORECAST_HOURS,
    MODELS,
)

OPTION_KEYS = (CONF_FORECAST_DAYS, CONF_FORECAST_HOURS, CONF_MODEL, CONF_SCAN_INTERVAL, CONF_TIMEZONE)


def _options_schema(values: dict[str, Any]) -> dict[Any, Any]:
    """Fields shared by setup and the options dialog."""
    return {
        vol.Required(
            CONF_FORECAST_DAYS, default=values.get(CONF_FORECAST_DAYS, DEFAULT_FORECAST_DAYS)
        ): NumberSelector(
            NumberSelectorConfig(min=1, max=MAX_FORECAST_DAYS, step=1, mode=NumberSelectorMode.SLIDER)
        ),
        vol.Required(
            CONF_FORECAST_HOURS, default=values.get(CONF_FORECAST_HOURS, DEFAULT_FORECAST_HOURS)
        ): NumberSelector(
            NumberSelectorConfig(min=24, max=MAX_FORECAST_HOURS, step=24, mode=NumberSelectorMode.SLIDER)
        ),
        vol.Required(CONF_MODEL, default=values.get(CONF_MODEL, DEFAULT_MODEL)): SelectSelector(
            SelectSelectorConfig(
                options=[SelectOptionDict(value=k, label=v) for k, v in MODELS.items()],
                mode=SelectSelectorMode.DROPDOWN,
            )
        ),
        vol.Required(
            CONF_SCAN_INTERVAL, default=values.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        ): NumberSelector(
            NumberSelectorConfig(
                min=10, max=180, step=5, mode=NumberSelectorMode.BOX, unit_of_measurement="min"
            )
        ),
        vol.Required(CONF_TIMEZONE, default=values.get(CONF_TIMEZONE, DEFAULT_TIMEZONE)): str,
    }


def _clean_options(user_input: dict[str, Any]) -> dict[str, Any]:
    """Cast numbers to int and keep only option keys."""
    out = {k: user_input[k] for k in OPTION_KEYS if k in user_input}
    for key in (CONF_FORECAST_DAYS, CONF_FORECAST_HOURS, CONF_SCAN_INTERVAL):
        if key in out:
            out[key] = int(out[key])
    out[CONF_TIMEZONE] = (out.get(CONF_TIMEZONE) or DEFAULT_TIMEZONE).strip()
    return out


async def _validate(flow, lat: float, lon: float, options: dict[str, Any]) -> str | None:
    """Return an error key, or None if a test request works."""
    tz = options.get(CONF_TIMEZONE, DEFAULT_TIMEZONE)
    if tz != "auto" and tz not in await flow.hass.async_add_executor_job(available_timezones):
        return "invalid_timezone"
    params = build_params(
        latitude=lat,
        longitude=lon,
        timezone=flow.hass.config.time_zone if tz == "auto" else tz,
        forecast_days=options[CONF_FORECAST_DAYS],
        forecast_hours=options[CONF_FORECAST_HOURS],
        model=options[CONF_MODEL],
    )
    try:
        await async_fetch(async_get_clientsession(flow.hass), params)
    except OpenMeteoError:
        return "cannot_connect"
    return None


class OpenMeteoLocalConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle setup."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            lat = float(user_input[CONF_LATITUDE])
            lon = float(user_input[CONF_LONGITUDE])
            await self.async_set_unique_id(f"{lat:.4f}_{lon:.4f}")
            self._abort_if_unique_id_configured()
            options = _clean_options(user_input)
            if not (error := await _validate(self, lat, lon, options)):
                return self.async_create_entry(
                    title=user_input[CONF_NAME],
                    data={CONF_NAME: user_input[CONF_NAME], CONF_LATITUDE: lat, CONF_LONGITUDE: lon},
                    options=options,
                )
            errors["base"] = error

        values = user_input or {}
        schema = {
            vol.Required(CONF_NAME, default=values.get(CONF_NAME, DEFAULT_NAME)): str,
            vol.Required(CONF_LATITUDE, default=values.get(CONF_LATITUDE, self.hass.config.latitude)): vol.All(
                vol.Coerce(float), vol.Range(min=-90, max=90)
            ),
            vol.Required(CONF_LONGITUDE, default=values.get(CONF_LONGITUDE, self.hass.config.longitude)): vol.All(
                vol.Coerce(float), vol.Range(min=-180, max=180)
            ),
            **_options_schema(values),
        }
        return self.async_show_form(step_id="user", data_schema=vol.Schema(schema), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return OpenMeteoLocalOptionsFlow()


class OpenMeteoLocalOptionsFlow(OptionsFlow):
    """Change days, model, interval and time zone after setup."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        entry = self.config_entry
        if user_input is not None:
            options = _clean_options(user_input)
            if not (error := await _validate(self, entry.data[CONF_LATITUDE], entry.data[CONF_LONGITUDE], options)):
                return self.async_create_entry(data=options)
            errors["base"] = error
        values = user_input or {**entry.data, **entry.options}
        return self.async_show_form(step_id="init", data_schema=vol.Schema(_options_schema(values)), errors=errors)
