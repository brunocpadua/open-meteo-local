# Open-Meteo Local

Home Assistant integration for the [Open-Meteo](https://open-meteo.com/) forecast with **days in your own time zone**.

The built-in Open-Meteo integration requests data in UTC. In time zones such as Brasília (UTC−3) this means:
- today **disappears from the forecast at 21:00**;
- each day's rain is summed from **21:00 to 21:00** instead of midnight to midnight.

This integration requests the data in Home Assistant's time zone (or one you choose), which fixes both.

## Features

- **Daily** forecast (up to 16 days) and **hourly** forecast (up to 384 h), in your time zone.
- **Selectable model:** best match, ECMWF, GFS, ICON, GEM, Météo-France, UK Met Office, JMA.
- Precipitation probability and amount, apparent temperature, wind and gusts, UV index, dew point, pressure and cloud cover.
- `clear-night` after sunset instead of "sunny".
- If the API is down, keeps the last good forecast for up to 6 h instead of going unavailable.
- Extra attributes: `sunrise`, `sunset` (today), `model`, `forecast_days`, `observed_at`.
- No API key, no cost.

## Installation

### HACS

1. HACS → ⋮ → **Custom repositories** → add `https://github.com/brunocpadua/open-meteo-local`, category **Integration**.
2. Install **Open-Meteo Local** and restart Home Assistant.
3. **Settings → Devices & services → Add integration → Open-Meteo Local**.

### Manual

Copy `custom_components/open_meteo_local` into your `config/custom_components/` folder and restart Home Assistant.

## Options

| Option | Default | Notes |
|---|---|---|
| Forecast days | 7 | 1–16. Beyond ~7–10 days it is only a trend. |
| Hourly forecast | 48 h | 24–384 h |
| Model | best match | Not every model covers 16 days (ICON ~7, ECMWF 15). Days without data are hidden. |
| Update interval | 30 min | 10–180 min |
| Time zone | `auto` | `auto` = Home Assistant's time zone, or an IANA name (`America/Sao_Paulo`). |

Everything can be changed later with **Configure** on the integration.

Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0).
