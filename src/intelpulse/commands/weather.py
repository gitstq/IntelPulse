"""
IntelPulse Weather Command
IntelPulse 天气查询命令

Fetches current weather conditions and forecasts using Open-Meteo API.
No API key required. Supports global locations via geocoding.
"""

from intelpulse.commands.base import BaseCommand


class WeatherCommand(BaseCommand):
    """Weather conditions and forecast query."""

    GEOCODING_API = "https://geocoding-api.open-meteo.com/v1/search"
    WEATHER_API = "https://api.open-meteo.com/v1/forecast"

    def execute(self, location: str, days: int = 3):
        """
        Get weather conditions for a location.

        Args:
            location: Location name (e.g., "Tokyo", "New York", "39.9,116.4")
            days: Number of forecast days (1-16)

        Returns:
            dict: Formatted weather data
        """
        location = location.strip()
        cache_key = self.config.get_cache_key("weather", location, days)

        cached = self._get_cached(cache_key)
        if cached:
            cached["cached"] = True
            return cached

        try:
            # Step 1: Geocode the location
            lat, lon, loc_name = self._geocode(location)
            if lat is None:
                return {
                    "title": f"🌤️ Weather: {location}",
                    "error": f"Location not found: {location}",
                    "hint": "Try a city name (e.g., Tokyo, London) or coordinates (e.g., 39.9,116.4).",
                }

            # Step 2: Fetch weather data
            weather = self._fetch_weather(lat, lon, days)
            if not weather:
                return {
                    "title": f"🌤️ Weather: {loc_name}",
                    "error": "Failed to fetch weather data.",
                }

            # Step 3: Format results
            result = self._format_weather(loc_name, weather, days)
            self._set_cached(cache_key, result)
            return result

        except Exception as e:
            return {
                "title": f"🌤️ Weather: {location}",
                "error": f"Failed to fetch weather: {e}",
                "hint": "Open-Meteo API may be temporarily unavailable.",
            }

    def _geocode(self, location):
        """Geocode a location string to coordinates."""
        # Check if location is already coordinates
        if "," in location:
            try:
                parts = location.split(",")
                lat = float(parts[0].strip())
                lon = float(parts[1].strip())
                return lat, lon, f"{lat:.2f}, {lon:.2f}"
            except (ValueError, IndexError):
                pass

        # Use Open-Meteo geocoding API
        data = self.http.get(self.GEOCODING_API, params={
            "name": location,
            "count": 1,
            "language": "en",
        })

        if data and data.get("results"):
            result = data["results"][0]
            lat = result.get("latitude")
            lon = result.get("longitude")
            name = result.get("name", location)
            country = result.get("country", "")
            admin = result.get("admin1", "")
            loc_name = f"{name}, {admin}, {country}" if admin else f"{name}, {country}"
            return lat, lon, loc_name

        return None, None, None

    def _fetch_weather(self, lat, lon, days):
        """Fetch weather data from Open-Meteo."""
        days = max(1, min(days, 16))

        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,"
                       "weather_code,wind_speed_10m,wind_direction_10m,pressure_msl",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,"
                     "wind_speed_10m_max,uv_index_max",
            "timezone": "auto",
            "forecast_days": days,
        }

        return self.http.get(self.WEATHER_API, params=params)

    def _format_weather(self, loc_name, weather, days):
        """Format weather data for display."""
        rows = []

        # Current conditions
        current = weather.get("current", {})
        current_time = current.get("time", "N/A")

        weather_code = current.get("weather_code", 0)
        weather_desc = self._weather_code_to_text(weather_code)

        rows.append(["📍 Location", loc_name])
        rows.append(["🕐 Current Time", current_time])
        rows.append(["🌡️ Temperature", f"{current.get('temperature_2m', 'N/A')}°C"])
        rows.append(["🤒 Feels Like", f"{current.get('apparent_temperature', 'N/A')}°C"])
        rows.append(["💧 Humidity", f"{current.get('relative_humidity_2m', 'N/A')}%"])
        rows.append(["🌧️ Precipitation", f"{current.get('precipitation', 'N/A')} mm"])
        rows.append(["💨 Wind Speed", f"{current.get('wind_speed_10m', 'N/A')} km/h"])
        rows.append(["🧭 Wind Direction", f"{current.get('wind_direction_10m', 'N/A')}°"])
        rows.append(["📊 Pressure", f"{current.get('pressure_msl', 'N/A')} hPa"])
        rows.append(["🌤️ Conditions", weather_desc])

        # Forecast
        daily = weather.get("daily", {})
        if daily and daily.get("time"):
            rows.append(["", ""])
            rows.append(["📅 Forecast", ""])
            dates = daily.get("time", [])
            max_temps = daily.get("temperature_2m_max", [])
            min_temps = daily.get("temperature_2m_min", [])
            precip_sums = daily.get("precipitation_sum", [])
            weather_codes = daily.get("weather_code", [])

            for i in range(min(len(dates), days)):
                date = dates[i][:10] if i > 0 else "Today"
                high = f"{max_temps[i]}°C" if i < len(max_temps) else "N/A"
                low = f"{min_temps[i]}°C" if i < len(min_temps) else "N/A"
                precip = f"{precip_sums[i]} mm" if i < len(precip_sums) else "N/A"
                code = weather_codes[i] if i < len(weather_codes) else 0
                desc = self._weather_code_to_text(code)

                rows.append([f"  {date}", f"{desc} | {high}/{low} | 💧{precip}"])

        return {
            "title": f"🌤️ Weather: {loc_name}",
            "columns": ["Property", "Value"],
            "rows": rows,
            "count": len(rows),
        }

    def _weather_code_to_text(self, code):
        """Convert WMO weather code to descriptive text."""
        codes = {
            0: "☀️ Clear sky",
            1: "🌤️ Mainly clear",
            2: "⛅ Partly cloudy",
            3: "☁️ Overcast",
            45: "🌫️ Foggy",
            48: "🌫️ Depositing rime fog",
            51: "🌦️ Light drizzle",
            53: "🌦️ Moderate drizzle",
            55: "🌦️ Dense drizzle",
            56: "🌧️ Freezing drizzle (light)",
            57: "🌧️ Freezing drizzle (dense)",
            61: "🌧️ Slight rain",
            63: "🌧️ Moderate rain",
            65: "🌧️ Heavy rain",
            66: "🌧️ Freezing rain (light)",
            67: "🌧️ Freezing rain (heavy)",
            71: "🌨️ Slight snowfall",
            73: "🌨️ Moderate snowfall",
            75: "🌨️ Heavy snowfall",
            77: "❄️ Snow grains",
            80: "🌦️ Slight rain showers",
            81: "🌦️ Moderate rain showers",
            82: "🌦️ Violent rain showers",
            85: "🌨️ Slight snow showers",
            86: "🌨️ Heavy snow showers",
            95: "⛈️ Thunderstorm",
            96: "⛈️ Thunderstorm with slight hail",
            99: "⛈️ Thunderstorm with heavy hail",
        }
        return codes.get(code, f"Condition #{code}")
