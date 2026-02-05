#!/usr/bin/env python3
"""
Japan Weather Visualization Tool
Fetches 7-day forecasts for Japanese cities and generates visualizations.

Uses Open-Meteo API (free, no API key required).
"""

import json
import urllib.request
from datetime import datetime
from dataclasses import dataclass
from typing import Optional

# Japanese cities with coordinates
CITIES = {
    "Tokyo": (35.6762, 139.6503),
    "Niseko": (42.8048, 140.6874),
    "Osaka": (34.6937, 135.5023),
    "Kyoto": (35.0116, 135.7681),
    "Sapporo": (43.0618, 141.3545),
    "Hakuba": (36.6983, 137.8619),  # Ski resort
    "Nozawa Onsen": (36.9215, 138.4407),  # Ski resort
}

# Weather codes from Open-Meteo
WEATHER_CODES = {
    0: ("☀️", "Clear sky"),
    1: ("🌤️", "Mainly clear"),
    2: ("⛅", "Partly cloudy"),
    3: ("☁️", "Overcast"),
    45: ("🌫️", "Foggy"),
    48: ("🌫️", "Depositing rime fog"),
    51: ("🌧️", "Light drizzle"),
    53: ("🌧️", "Moderate drizzle"),
    55: ("🌧️", "Dense drizzle"),
    61: ("🌧️", "Slight rain"),
    63: ("🌧️", "Moderate rain"),
    65: ("🌧️", "Heavy rain"),
    66: ("🌨️", "Light freezing rain"),
    67: ("🌨️", "Heavy freezing rain"),
    71: ("🌨️", "Slight snow"),
    73: ("❄️", "Moderate snow"),
    75: ("❄️", "Heavy snow"),
    77: ("🌨️", "Snow grains"),
    80: ("🌦️", "Slight rain showers"),
    81: ("🌦️", "Moderate rain showers"),
    82: ("⛈️", "Violent rain showers"),
    85: ("🌨️", "Slight snow showers"),
    86: ("❄️", "Heavy snow showers"),
    95: ("⛈️", "Thunderstorm"),
    96: ("⛈️", "Thunderstorm with slight hail"),
    99: ("⛈️", "Thunderstorm with heavy hail"),
}


@dataclass
class DailyForecast:
    date: str
    temp_max: float
    temp_min: float
    precipitation: float
    snow: float
    weather_code: int
    wind_speed: float
    
    @property
    def weather_emoji(self) -> str:
        return WEATHER_CODES.get(self.weather_code, ("❓", "Unknown"))[0]
    
    @property
    def weather_desc(self) -> str:
        return WEATHER_CODES.get(self.weather_code, ("❓", "Unknown"))[1]
    
    @property
    def is_snowy(self) -> bool:
        return self.snow > 0 or self.weather_code in [71, 73, 75, 77, 85, 86]


@dataclass
class CityForecast:
    name: str
    lat: float
    lon: float
    daily: list[DailyForecast]
    elevation: float = 0


def fetch_forecast(city: str, lat: float, lon: float) -> Optional[CityForecast]:
    """Fetch 7-day forecast from Open-Meteo API."""
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}"
        f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,"
        f"snowfall_sum,weather_code,wind_speed_10m_max"
        f"&timezone=Asia/Tokyo"
    )
    
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode())
    except Exception as e:
        print(f"Error fetching {city}: {e}")
        return None
    
    daily_data = data.get("daily", {})
    dates = daily_data.get("time", [])
    
    forecasts = []
    for i, date in enumerate(dates):
        forecasts.append(DailyForecast(
            date=date,
            temp_max=daily_data["temperature_2m_max"][i],
            temp_min=daily_data["temperature_2m_min"][i],
            precipitation=daily_data["precipitation_sum"][i] or 0,
            snow=daily_data["snowfall_sum"][i] or 0,
            weather_code=daily_data["weather_code"][i],
            wind_speed=daily_data["wind_speed_10m_max"][i],
        ))
    
    return CityForecast(
        name=city,
        lat=lat,
        lon=lon,
        daily=forecasts,
        elevation=data.get("elevation", 0),
    )


def generate_terminal_report(forecasts: list[CityForecast]) -> str:
    """Generate a terminal-friendly weather report."""
    lines = []
    lines.append("=" * 70)
    lines.append("🗾 JAPAN WEATHER FORECAST - 7 DAY OUTLOOK")
    lines.append(f"   Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')} JST")
    lines.append("=" * 70)
    
    for fc in forecasts:
        lines.append("")
        lines.append(f"📍 {fc.name.upper()} (elevation: {fc.elevation}m)")
        lines.append("-" * 50)
        
        for day in fc.daily:
            date_obj = datetime.strptime(day.date, "%Y-%m-%d")
            day_name = date_obj.strftime("%a %d")
            
            snow_indicator = f" ❄️{day.snow:.0f}cm" if day.snow > 0 else ""
            rain_indicator = f" 💧{day.precipitation:.0f}mm" if day.precipitation > 0 and day.snow == 0 else ""
            
            lines.append(
                f"  {day_name}: {day.weather_emoji} {day.temp_min:+.0f}°/{day.temp_max:+.0f}°C "
                f"{day.weather_desc:<20}{snow_indicator}{rain_indicator}"
            )
    
    lines.append("")
    lines.append("=" * 70)
    
    # Ski resort summary
    ski_resorts = [fc for fc in forecasts if fc.name in ["Niseko", "Hakuba", "Nozawa Onsen"]]
    if ski_resorts:
        lines.append("")
        lines.append("⛷️  SKI CONDITIONS SUMMARY")
        lines.append("-" * 50)
        for resort in ski_resorts:
            total_snow = sum(d.snow for d in resort.daily)
            snow_days = sum(1 for d in resort.daily if d.is_snowy)
            avg_temp = sum(d.temp_max for d in resort.daily) / len(resort.daily)
            lines.append(
                f"  {resort.name}: {total_snow:.0f}cm expected over {snow_days} days, "
                f"avg high {avg_temp:+.0f}°C"
            )
    
    return "\n".join(lines)


def generate_html_report(forecasts: list[CityForecast]) -> str:
    """Generate an HTML weather report with visual charts."""
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Japan Weather Forecast</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #eee;
            min-height: 100vh;
            padding: 2rem;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        h1 {
            text-align: center;
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
            background: linear-gradient(90deg, #ff6b6b, #feca57);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .subtitle { text-align: center; color: #888; margin-bottom: 2rem; }
        .city-card {
            background: rgba(255,255,255,0.05);
            border-radius: 16px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
        }
        .city-name {
            font-size: 1.5rem;
            font-weight: 600;
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        .elevation { font-size: 0.9rem; color: #888; font-weight: normal; }
        .forecast-grid {
            display: grid;
            grid-template-columns: repeat(7, 1fr);
            gap: 0.5rem;
        }
        .day-cell {
            background: rgba(255,255,255,0.03);
            border-radius: 12px;
            padding: 1rem 0.5rem;
            text-align: center;
            transition: transform 0.2s;
        }
        .day-cell:hover { transform: translateY(-4px); }
        .day-name { font-size: 0.85rem; color: #888; margin-bottom: 0.5rem; }
        .weather-icon { font-size: 2rem; margin: 0.5rem 0; }
        .temps {
            font-size: 1.1rem;
            font-weight: 600;
        }
        .temp-max { color: #ff6b6b; }
        .temp-min { color: #74b9ff; }
        .precip {
            font-size: 0.8rem;
            margin-top: 0.5rem;
            color: #74b9ff;
        }
        .snow { color: #a29bfe; }
        .ski-summary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 16px;
            padding: 1.5rem;
            margin-top: 2rem;
        }
        .ski-summary h2 { margin-bottom: 1rem; }
        .ski-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; }
        .ski-item {
            background: rgba(255,255,255,0.1);
            border-radius: 8px;
            padding: 1rem;
        }
        .ski-item strong { display: block; margin-bottom: 0.5rem; }
        @media (max-width: 768px) {
            .forecast-grid { grid-template-columns: repeat(4, 1fr); }
            body { padding: 1rem; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🗾 Japan Weather Forecast</h1>
        <p class="subtitle">7-Day Outlook • Generated {timestamp}</p>
"""
    
    for fc in forecasts:
        html += f"""
        <div class="city-card">
            <div class="city-name">
                📍 {fc.name}
                <span class="elevation">({fc.elevation:.0f}m)</span>
            </div>
            <div class="forecast-grid">
"""
        for day in fc.daily:
            date_obj = datetime.strptime(day.date, "%Y-%m-%d")
            day_name = date_obj.strftime("%a %d")
            
            precip_html = ""
            if day.snow > 0:
                precip_html = f'<div class="precip snow">❄️ {day.snow:.0f}cm</div>'
            elif day.precipitation > 0:
                precip_html = f'<div class="precip">💧 {day.precipitation:.0f}mm</div>'
            
            html += f"""
                <div class="day-cell">
                    <div class="day-name">{day_name}</div>
                    <div class="weather-icon">{day.weather_emoji}</div>
                    <div class="temps">
                        <span class="temp-max">{day.temp_max:+.0f}°</span>
                        <span class="temp-min">{day.temp_min:+.0f}°</span>
                    </div>
                    {precip_html}
                </div>
"""
        html += """
            </div>
        </div>
"""
    
    # Ski summary
    ski_resorts = [fc for fc in forecasts if fc.name in ["Niseko", "Hakuba", "Nozawa Onsen"]]
    if ski_resorts:
        html += """
        <div class="ski-summary">
            <h2>⛷️ Ski Resort Conditions</h2>
            <div class="ski-grid">
"""
        for resort in ski_resorts:
            total_snow = sum(d.snow for d in resort.daily)
            snow_days = sum(1 for d in resort.daily if d.is_snowy)
            avg_temp = sum(d.temp_max for d in resort.daily) / len(resort.daily)
            html += f"""
                <div class="ski-item">
                    <strong>{resort.name}</strong>
                    ❄️ {total_snow:.0f}cm over {snow_days} days<br>
                    🌡️ Avg high: {avg_temp:+.0f}°C
                </div>
"""
        html += """
            </div>
        </div>
"""
    
    html += """
    </div>
</body>
</html>
"""
    return html.replace("{timestamp}", datetime.now().strftime("%Y-%m-%d %H:%M JST"))


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Japan Weather Visualization")
    parser.add_argument("--html", "-o", help="Output HTML file path")
    parser.add_argument("--cities", "-c", nargs="+", help="Cities to include (default: all)")
    parser.add_argument("--json", "-j", action="store_true", help="Output raw JSON")
    args = parser.parse_args()
    
    cities_to_fetch = args.cities if args.cities else list(CITIES.keys())
    
    print("Fetching weather data...")
    forecasts = []
    for city in cities_to_fetch:
        if city in CITIES:
            lat, lon = CITIES[city]
            print(f"  → {city}...", end=" ", flush=True)
            fc = fetch_forecast(city, lat, lon)
            if fc:
                forecasts.append(fc)
                print("✓")
            else:
                print("✗")
        else:
            print(f"  ⚠ Unknown city: {city}")
    
    if not forecasts:
        print("No data fetched!")
        return 1
    
    if args.json:
        import dataclasses
        data = [dataclasses.asdict(fc) for fc in forecasts]
        print(json.dumps(data, indent=2))
    elif args.html:
        html = generate_html_report(forecasts)
        with open(args.html, "w") as f:
            f.write(html)
        print(f"\n✓ HTML report saved to: {args.html}")
    else:
        print(generate_terminal_report(forecasts))
    
    return 0


if __name__ == "__main__":
    exit(main())
