"""
IntelPulse Satellite Tracking Command
IntelPulse 卫星追踪命令

Fetches satellite TLE (Two-Line Element) data and provides pass predictions
for a given observer location using CelesTrak data.
"""

import math
from datetime import datetime, timedelta
from intelpulse.commands.base import BaseCommand


class SatelliteCommand(BaseCommand):
    """Query satellite data and pass predictions."""

    CELESTRAK_API = "https://celestrak.org/NORAD/elements/gp.php"
    N2YO_API = "https://api.n2yo.com/rest/v1/satellite"

    # Common satellite categories on CelesTrak
    CATEGORIES = {
        "visual": "visual",
        "communication": "communications",
        "navigation": "gnss",
        "weather": "weather",
        "military": "military",
        "amateur": "amateur",
        "scientific": "science",
        "all": "active",
    }

    def execute(self, lat=None, lon=None, limit=10, category="all"):
        """
        Query satellite data.

        Args:
            lat: Observer latitude
            lon: Observer longitude
            limit: Maximum number of results
            category: Satellite category filter

        Returns:
            dict: Formatted satellite data
        """
        cache_key = self.config.get_cache_key("satellite", lat, lon, category)

        cached = self._get_cached(cache_key)
        if cached:
            cached["cached"] = True
            return cached

        try:
            # Fetch TLE data from CelesTrak
            tle_data = self._fetch_tle_data(category)

            if not tle_data:
                return self._no_data_response(category)

            # Parse TLE entries
            satellites = self._parse_tle_data(tle_data, limit)

            if not satellites:
                return self._no_data_response(category)

            # If observer location provided, calculate pass predictions
            if lat is not None and lon is not None:
                for sat in satellites:
                    sat["elevation"] = self._estimate_max_elevation(
                        float(sat["inclination"]), lat
                    )

            rows = []
            for sat in satellites:
                row = [
                    sat["name"],
                    sat["norad_id"],
                    sat["inclination"],
                    sat["period"],
                    sat.get("elevation", "—"),
                    sat["epoch"],
                ]
                rows.append(row)

            cat_label = category.title() if category != "all" else "All Active"
            result = {
                "title": f"🛰️ Satellite Tracking — {cat_label} Satellites",
                "columns": ["Name", "NORAD ID", "Incl(°)", "Period(min)", "Max El(°)", "Epoch"],
                "rows": rows,
                "count": len(rows),
            }

            self._set_cached(cache_key, result)
            return result

        except Exception as e:
            return {
                "title": f"🛰️ Satellite Tracking",
                "error": f"Failed to fetch satellite data: {e}",
                "hint": "CelesTrak may be temporarily unavailable. Try again later.",
            }

    def _fetch_tle_data(self, category):
        """Fetch TLE data from CelesTrak."""
        group = self.CATEGORIES.get(category, "active")
        url = f"{self.CELESTRAK_API}?GROUP={group}&FORMAT=tle"

        try:
            text = self.http.get_text(url)
            return text.strip()
        except Exception:
            return None

    def _parse_tle_data(self, tle_text, limit):
        """Parse TLE (Two-Line Element) data."""
        lines = tle_text.strip().split("\n")
        satellites = []

        i = 0
        while i + 2 < len(lines) and len(satellites) < limit:
            name = lines[i].strip()
            line1 = lines[i + 1].strip()
            line2 = lines[i + 2].strip()

            if line1.startswith("1 ") and line2.startswith("2 "):
                sat = self._parse_tle_entry(name, line1, line2)
                if sat:
                    satellites.append(sat)

            i += 3

        return satellites

    def _parse_tle_entry(self, name, line1, line2):
        """Parse a single TLE entry."""
        try:
            # Extract NORAD ID from line 1 (columns 3-7)
            norad_id = line1[2:7].strip()

            # Extract inclination from line 2 (columns 9-16)
            inclination = line2[8:16].strip()
            inclination = f"{float(inclination):.2f}"

            # Extract period (RAAN) - approximate from mean motion
            # Mean motion is in line 2 columns 53-63 (revs per day)
            mean_motion_str = line2[52:63].strip()
            mean_motion = float(mean_motion_str)

            # Period in minutes = 1440 / mean_motion
            if mean_motion > 0:
                period = f"{1440.0 / mean_motion:.1f}"
            else:
                period = "N/A"

            # Extract epoch year and day from line 1 (columns 19-32)
            epoch_str = line1[18:32].strip()
            try:
                epoch_year = int(epoch_str[:2])
                epoch_year = 2000 + epoch_year if epoch_year < 57 else 1900 + epoch_year
                epoch_day = float(epoch_str[2:])
                epoch_date = datetime(epoch_year, 1, 1) + timedelta(days=epoch_day - 1)
                epoch = epoch_date.strftime("%Y-%m-%d")
            except (ValueError, IndexError):
                epoch = "Unknown"

            return {
                "name": name,
                "norad_id": norad_id,
                "inclination": inclination,
                "period": period,
                "epoch": epoch,
            }

        except (ValueError, IndexError):
            return None

    def _estimate_max_elevation(self, inclination_deg, observer_lat):
        """Estimate maximum elevation for a satellite pass."""
        # Simplified estimation based on inclination vs observer latitude
        inc_rad = math.radians(inclination_deg)
        lat_rad = math.radians(observer_lat)

        # Maximum elevation occurs when the satellite ground track
        # is closest to the observer's latitude
        max_el = 90.0 - abs(inclination_deg - abs(observer_lat))

        if max_el > 0:
            return f"{max_el:.1f}"
        return "0.0"

    def _no_data_response(self, category):
        """Return a no-data response."""
        return {
            "title": f"🛰️ Satellite Tracking",
            "columns": ["Status"],
            "rows": [["No satellite data available for this category."]],
            "count": 0,
            "hint": "Try a different category or check your network connection.",
        }
