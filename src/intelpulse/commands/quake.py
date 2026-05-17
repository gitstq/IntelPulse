"""
IntelPulse Earthquake Monitoring Command
IntelPulse 地震监测命令

Fetches real-time earthquake data from USGS Earthquake Hazards Program.
Supports filtering by region, magnitude, and time period.
"""

from datetime import datetime, timedelta
from intelpulse.commands.base import BaseCommand


class QuakeCommand(BaseCommand):
    """Query recent earthquake data from USGS."""

    USGS_API = "https://earthquake.usgs.gov/fdsnws/event/1/query"

    # Region bounding boxes for filtering
    REGIONS = {
        "pacific": {"minlat": -60, "maxlat": 60, "minlon": 120, "maxlon": -60},
        "europe": {"minlat": 35, "maxlat": 72, "minlon": -25, "maxlon": 45},
        "asia": {"minlat": 0, "maxlat": 55, "minlon": 60, "maxlon": 150},
        "americas": {"minlat": -55, "maxlat": 72, "minlon": -170, "maxlon": -35},
        "africa": {"minlat": -35, "maxlat": 37, "minlon": -20, "maxlon": 55},
        "global": None,
    }

    def execute(self, region=None, min_mag=0.0, limit=10, days=7):
        """
        Query recent earthquake data.

        Args:
            region: Optional region filter (pacific, europe, asia, americas, africa, global)
            min_mag: Minimum earthquake magnitude
            limit: Maximum number of results
            days: Lookback period in days

        Returns:
            dict: Formatted earthquake data
        """
        cache_key = self.config.get_cache_key("quake", region, min_mag, days)

        cached = self._get_cached(cache_key)
        if cached:
            cached["cached"] = True
            return cached

        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(days=days)

            params = {
                "format": "geojson",
                "starttime": start_time.strftime("%Y-%m-%dT%H:%M:%S"),
                "endtime": end_time.strftime("%Y-%m-%dT%H:%M:%S"),
                "minmagnitude": min_mag,
                "orderby": "time",
                "limit": min(limit * 3, 500),  # Fetch extra for filtering
            }

            # Apply geographic filter if region specified
            region_key = (region or "global").lower()
            if region_key in self.REGIONS and self.REGIONS[region_key] is not None:
                bbox = self.REGIONS[region_key]
                params.update({
                    "minlatitude": bbox["minlat"],
                    "maxlatitude": bbox["maxlat"],
                    "minlongitude": bbox["minlon"],
                    "maxlongitude": bbox["maxlon"],
                })

            data = self.http.get(self.USGS_API, params=params)

            if not data or "features" not in data:
                return self._no_data_response(region, min_mag)

            features = data.get("features", [])
            rows = []
            for feature in features[:limit]:
                row = self._parse_quake_feature(feature)
                if row:
                    rows.append(row)

            if not rows:
                return self._no_data_response(region, min_mag)

            region_label = f" ({region.title()})" if region and region != "global" else " (Global)"
            result = {
                "title": f"🌍 Recent Earthquakes{region_label} — Last {days} days, Mag ≥ {min_mag}",
                "columns": ["Time (UTC)", "Magnitude", "Depth(km)", "Location", "Lat", "Lon", "Alert"],
                "rows": rows,
                "count": len(rows),
                "total_available": len(features),
            }

            self._set_cached(cache_key, result)
            return result

        except Exception as e:
            return {
                "title": f"🌍 Recent Earthquakes",
                "error": f"Failed to fetch earthquake data: {e}",
                "hint": "USGS API may be temporarily unavailable. Try again later.",
            }

    def _parse_quake_feature(self, feature):
        """Parse a USGS earthquake feature."""
        props = feature.get("properties", {})
        geometry = feature.get("geometry", {})

        if not geometry.get("coordinates"):
            return None

        mag = props.get("mag")
        if mag is None:
            return None

        # Parse time
        timestamp = props.get("time", 0)
        try:
            event_time = datetime.utcfromtimestamp(timestamp / 1000).strftime("%Y-%m-%d %H:%M")
        except (ValueError, OSError):
            event_time = "Unknown"

        # Parse location
        place = props.get("place", "Unknown location")
        # Truncate long place names
        if len(place) > 45:
            place = place[:42] + "..."

        # Coordinates
        coords = geometry.get("coordinates", [0, 0, 0])
        lon, lat, depth = coords[0], coords[1], coords[2]

        # Alert level
        alert = props.get("alert", "green")
        tsunami = props.get("tsunami", 0)
        alert_str = f"⚠️ Mag {mag:.1f}" if mag >= 6.0 else ("🌊 Tsunami" if tsunami else "—")

        return [
            event_time,
            f"{mag:.1f}",
            f"{depth:.1f}",
            place,
            f"{lat:.4f}",
            f"{lon:.4f}",
            alert_str,
        ]

    def _no_data_response(self, region, min_mag):
        """Return a no-data response."""
        region_label = f" in {region}" if region else ""
        return {
            "title": f"🌍 Recent Earthquakes{region_label}",
            "columns": ["Status"],
            "rows": [["No earthquakes found matching the criteria."]],
            "count": 0,
            "hint": "Try lowering the minimum magnitude or expanding the region/time range.",
        }
