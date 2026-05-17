"""
IntelPulse IP Geolocation Command
IntelPulse IP地理定位命令

Looks up IP address geolocation data using free public APIs.
Provides country, region, city, ISP, coordinates, and timezone info.
"""

from intelpulse.commands.base import BaseCommand


class IPLookupCommand(BaseCommand):
    """IP address geolocation lookup."""

    IP_API = "http://ip-api.com/json"

    def execute(self, address: str):
        """
        Look up geolocation data for an IP address.

        Args:
            address: IP address (e.g., 8.8.8.8)

        Returns:
            dict: Formatted geolocation data
        """
        address = address.strip()
        cache_key = self.config.get_cache_key("ip", address)

        cached = self._get_cached(cache_key)
        if cached:
            cached["cached"] = True
            return cached

        try:
            data = self.http.get(
                self.IP_API,
                params={"query": address, "fields": "status,message,country,countryCode,region,regionName,"
                        "city,zip,lat,lon,timezone,isp,org,as,query"}
            )

            if not data or data.get("status") == "fail":
                return {
                    "title": f"🌐 IP Geolocation: {address}",
                    "error": data.get("message", "Unknown error") if data else "No response from API",
                    "hint": "Make sure the IP address is valid (IPv4 or IPv6).",
                }

            result = {
                "title": f"🌐 IP Geolocation: {data.get('query', address)}",
                "columns": ["Property", "Value"],
                "rows": [
                    ["IP Address", data.get("query", "N/A")],
                    ["Country", f"{data.get('country', 'N/A')} ({data.get('countryCode', 'N/A')})"],
                    ["Region", f"{data.get('regionName', 'N/A')} ({data.get('region', 'N/A')})"],
                    ["City", data.get("city", "N/A")],
                    ["ZIP Code", data.get("zip", "N/A")],
                    ["Latitude", str(data.get("lat", "N/A"))],
                    ["Longitude", str(data.get("lon", "N/A"))],
                    ["Timezone", data.get("timezone", "N/A")],
                    ["ISP", data.get("isp", "N/A")],
                    ["Organization", data.get("org", "N/A")],
                    ["AS Number", data.get("as", "N/A")],
                ],
                "count": 11,
            }

            self._set_cached(cache_key, result)
            return result

        except Exception as e:
            return {
                "title": f"🌐 IP Geolocation: {address}",
                "error": f"Failed to lookup IP: {e}",
                "hint": "ip-api.com may be rate-limited (45 req/min). Try again shortly.",
            }
