# 🗾 Japan Weather Visualization

A simple Python tool to fetch and visualize 7-day weather forecasts for Japanese cities, with special focus on ski resort conditions.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![API](https://img.shields.io/badge/API-Open--Meteo-orange.svg)

## Features

- 📊 7-day forecasts for major Japanese cities
- ⛷️ Ski resort snow accumulation tracking (Niseko, Hakuba, Nozawa Onsen)
- 🖥️ Terminal-friendly colorful output
- 🌐 Beautiful HTML report generation
- 📦 Zero dependencies (uses only Python standard library)
- 🆓 No API key required (uses Open-Meteo)

## Quick Start

```bash
# Terminal output (default)
python japan_weather.py

# Generate HTML report
python japan_weather.py --html forecast.html

# Specific cities only
python japan_weather.py --cities Tokyo Niseko

# JSON output for further processing
python japan_weather.py --json
```

## Included Cities

| City | Type | Coordinates |
|------|------|-------------|
| Tokyo | Urban | 35.68°N, 139.65°E |
| Osaka | Urban | 34.69°N, 135.50°E |
| Kyoto | Urban | 35.01°N, 135.77°E |
| Sapporo | Urban | 43.06°N, 141.35°E |
| Niseko | Ski Resort | 42.80°N, 140.69°E |
| Hakuba | Ski Resort | 36.70°N, 137.86°E |
| Nozawa Onsen | Ski Resort | 36.92°N, 138.44°E |

## Sample Output

```
======================================================================
🗾 JAPAN WEATHER FORECAST - 7 DAY OUTLOOK
   Generated: 2026-02-05 20:30 JST
======================================================================

📍 TOKYO (elevation: 40m)
--------------------------------------------------
  Thu 06: ☀️ +5°/+13°C Clear sky
  Fri 07: 🌤️ +4°/+12°C Mainly clear
  ...

📍 NISEKO (elevation: 180m)
--------------------------------------------------
  Thu 06: ❄️ -8°/-2°C Heavy snow          ❄️15cm
  Fri 07: ❄️ -10°/-4°C Moderate snow      ❄️8cm
  ...

⛷️  SKI CONDITIONS SUMMARY
--------------------------------------------------
  Niseko: 45cm expected over 5 days, avg high -3°C
```

## HTML Report

The HTML output includes:
- Responsive grid layout
- Dark theme with gradient accents
- Temperature color coding (red=high, blue=low)
- Precipitation indicators
- Ski resort summary panel

## API

This tool uses the [Open-Meteo API](https://open-meteo.com/), which is:
- Free for non-commercial use
- No API key required
- Reliable and accurate

## License

MIT License - feel free to use and modify!

---

Made with ❄️ for ski trip planning
