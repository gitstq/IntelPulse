"""
IntelPulse WHOIS Command
IntelPulse 域名WHOIS查询命令

Performs WHOIS lookups using RDAP (Registration Data Access Protocol).
Provides domain registration details, registrar info, nameservers, and status.
"""

from intelpulse.commands.base import BaseCommand


class WhoisCommand(BaseCommand):
    """Domain WHOIS lookup via RDAP."""

    IANA_RDAP = "https://rdap.org/domain/"

    def execute(self, domain: str):
        """
        Perform a WHOIS lookup for a domain.

        Args:
            domain: Domain name (e.g., example.com)

        Returns:
            dict: Formatted WHOIS data
        """
        domain = domain.strip().lower()
        # Remove common prefixes/suffixes
        domain = domain.removeprefix("http://").removeprefix("https://").removesuffix("/")

        cache_key = self.config.get_cache_key("whois", domain)

        cached = self._get_cached(cache_key)
        if cached:
            cached["cached"] = True
            return cached

        try:
            data = self.http.get(f"{self.IANA_RDAP}{domain}", headers={
                "Accept": "application/rdap+json",
            })

            if not data:
                return self._no_data_response(domain)

            rows = []

            # Domain name
            rows.append(["Domain Name", data.get("ldhName", domain)])

            # Handle unicode domain names
            if "unicodeName" in data:
                rows.append(["Unicode Name", data["unicodeName"]])

            # Status
            statuses = data.get("status", [])
            if statuses:
                rows.append(["Status", ", ".join(statuses)])

            # Registration dates
            events = data.get("events", [])
            for event in events:
                action = event.get("eventAction", "")
                date = event.get("eventDate", "")
                if "registration" in action.lower():
                    rows.append(["Registered", date.replace("T", " ").replace("Z", " UTC")])
                elif "expiration" in action.lower():
                    rows.append(["Expires", date.replace("T", " ").replace("Z", " UTC")])
                elif "last update" in action.lower() or "last changed" in action.lower():
                    rows.append(["Last Updated", date.replace("T", " ").replace("Z", " UTC")])

            # Nameservers
            nameservers = data.get("nameservers", [])
            if nameservers:
                ns_list = [ns.get("ldhName", "") for ns in nameservers]
                rows.append(["Nameservers", ", ".join(ns_list)])

            # Registrar / Entity
            entities = data.get("entities", [])
            for entity in entities:
                roles = entity.get("roles", [])
                vcard = entity.get("vcardArray", [])
                name = self._extract_vcard_name(vcard) or entity.get("publicIds", [{}])[0].get("identifier", "N/A")

                if "registrar" in [r.lower() for r in roles]:
                    rows.append(["Registrar", name])
                elif "registrant" in [r.lower() for r in roles]:
                    rows.append(["Registrant", name])
                elif "administrative" in [r.lower() for r in roles]:
                    rows.append(["Admin Contact", name])
                elif "technical" in [r.lower() for r in roles]:
                    rows.append(["Tech Contact", name])

            # Handle errors
            if data.get("rdapConformance") is None and not rows:
                return self._no_data_response(domain)

            result = {
                "title": f"📋 WHOIS: {domain}",
                "columns": ["Property", "Value"],
                "rows": rows,
                "count": len(rows),
            }

            self._set_cached(cache_key, result)
            return result

        except Exception as e:
            error_msg = str(e)
            if "404" in error_msg or "Not Found" in error_msg:
                return self._no_data_response(domain)
            return {
                "title": f"📋 WHOIS: {domain}",
                "error": f"Failed to lookup domain: {e}",
                "hint": "The domain may not exist or the RDAP server may be unavailable.",
            }

    def _extract_vcard_name(self, vcard):
        """Extract organization name from vCard data."""
        if not vcard or len(vcard) < 2:
            return None

        for item in vcard:
            if isinstance(item, list) and len(item) >= 4:
                if item[0] == "fn" or item[0] == "org":
                    return str(item[3]) if item[3] else None
        return None

    def _no_data_response(self, domain):
        """Return a no-data response."""
        return {
            "title": f"📋 WHOIS: {domain}",
            "columns": ["Status"],
            "rows": [["Domain not found or no WHOIS data available."]],
            "count": 0,
            "hint": "Check the domain spelling or try a different TLD.",
        }
