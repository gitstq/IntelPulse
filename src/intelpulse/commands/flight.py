"""
IntelPulse Flight Tracking Command
IntelPulse 航班追踪命令

Tracks flights in real-time using OpenSky Network API.
Provides callsign lookup, aircraft position, altitude, speed, and route info.
"""

from intelpulse.commands.base import BaseCommand


class FlightCommand(BaseCommand):
    """Track flights by callsign using OpenSky Network API."""

    API_BASE = "https://opensky-network.org/api"

    def execute(self, callsign: str, limit: int = 5):
        """
        Track a flight by its callsign.

        Args:
            callsign: Flight callsign (e.g., AFA1Z, UAL123)
            limit: Maximum number of results

        Returns:
            dict: Formatted flight tracking results
        """
        callsign = callsign.upper().strip().replace(" ", "")
        cache_key = self.config.get_cache_key("flight", callsign)

        # Check cache first
        cached = self._get_cached(cache_key)
        if cached:
            cached["cached"] = True
            return cached

        try:
            # Query OpenSky Network for all current flights
            states = self.http.get(
                f"{self.API_BASE}/states/all",
                params={"callsign": callsign}
            )

            if not states or "states" not in states:
                return self._no_data_response(callsign)

            flights = states["states"]
            if not flights:
                return self._no_data_response(callsign)

            # Process flight data
            rows = []
            for flight in flights[:limit]:
                row = self._parse_flight_state(flight)
                if row:
                    rows.append(row)

            if not rows:
                return self._no_data_response(callsign)

            result = {
                "title": f"✈️ Flight Tracking: {callsign}",
                "columns": ["Callsign", "Aircraft", "Country", "Alt(ft)", "Speed(kts)", "Heading", "Lat", "Lon", "Squawk"],
                "rows": rows,
                "count": len(rows),
            }

            self._set_cached(cache_key, result)
            return result

        except Exception as e:
            return {
                "title": f"✈️ Flight Tracking: {callsign}",
                "error": f"Failed to fetch flight data: {e}",
                "hint": "OpenSky Network may be rate-limited. Try again in a few seconds.",
            }

    def _parse_flight_state(self, state):
        """Parse a single flight state from OpenSky API response."""
        if not state or len(state) < 17:
            return None

        callsign = (state[1] or "").strip()
        origin_country = state[2] or "Unknown"
        lat = state[6]
        lon = state[5]
        altitude = state[7]  # meters
        velocity = state[9]  # m/s
        heading = state[10]  # degrees
        squawk = state[14] or "N/A"
        icao24 = state[0] or ""

        # Convert units
        alt_ft = f"{altitude * 3.28084:.0f}" if altitude is not None else "N/A"
        speed_kts = f"{velocity * 1.94384:.0f}" if velocity is not None else "N/A"
        hdg = f"{heading:.0f}°" if heading is not None else "N/A"
        lat_str = f"{lat:.4f}" if lat is not None else "N/A"
        lon_str = f"{lon:.4f}" if lon is not None else "N/A"

        return [callsign, icao24.upper(), origin_country, alt_ft, speed_kts, hdg, lat_str, lon_str, squawk]

    def _no_data_response(self, callsign):
        """Return a no-data response."""
        return {
            "title": f"✈️ Flight Tracking: {callsign}",
            "columns": ["Status"],
            "rows": [["No active flights found for this callsign."]],
            "count": 0,
            "hint": "The aircraft may be on the ground or outside ADS-B coverage.",
        }
