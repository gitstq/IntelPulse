"""
IntelPulse CLI Entry Point
IntelPulse 命令行入口

Usage:
    intelpulse flight <callsign> [--limit N]
    intelpulse vessel <name_or_mmsi> [--limit N]
    intelpulse quake [--region REGION] [--min-mag MAG] [--limit N]
    intelpulse satellite [--lat LAT] [--lon LON] [--limit N]
    intelpulse ip <address>
    intelpulse weather <location> [--days N]
    intelpulse whois <domain>
    intelpulse dns <domain> [--type TYPE]
    intelpulse sources
    intelpulse version
"""

import sys
import argparse
import json
import os

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from intelpulse import __version__
from intelpulse.commands.flight import FlightCommand
from intelpulse.commands.vessel import VesselCommand
from intelpulse.commands.quake import QuakeCommand
from intelpulse.commands.satellite import SatelliteCommand
from intelpulse.commands.iplookup import IPLookupCommand
from intelpulse.commands.weather import WeatherCommand
from intelpulse.commands.whois_cmd import WhoisCommand
from intelpulse.commands.dns import DNSCommand
from intelpulse.core.formatter import OutputFormatter
from intelpulse.core.config import Config


def create_parser():
    """Create the main argument parser."""
    parser = argparse.ArgumentParser(
        prog="intelpulse",
        description="🔍 IntelPulse - Lightweight Terminal OSINT Intelligence Query CLI Engine\n"
                    "   轻量级终端OSINT公开情报查询CLI引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  intelpulse flight AFA1Z              Track a flight by callsign
  intelpulse vessel EVER GIVEN          Search a vessel by name
  intelpulse quake --region pacific     Recent earthquakes in Pacific
  intelpulse satellite --lat 39.9       Satellites overhead Beijing
  intelpulse ip 8.8.8.8                IP geolocation lookup
  intelpulse weather Tokyo              Current weather conditions
  intelpulse whois example.com          Domain WHOIS lookup
  intelpulse dns example.com --type MX  DNS record query
  intelpulse sources                    List all available data sources
        """
    )
    parser.add_argument("-v", "--version", action="version", version=f"IntelPulse v{__version__}")
    parser.add_argument("-o", "--output", choices=["table", "json", "csv"], default="table",
                        help="Output format (default: table)")
    parser.add_argument("--no-cache", action="store_true", help="Disable response caching")
    parser.add_argument("--timeout", type=int, default=10, help="API request timeout in seconds (default: 10)")

    subparsers = parser.add_subparsers(dest="command", help="Intelligence query command")

    # Flight tracking
    flight_parser = subparsers.add_parser("flight", help="✈️ Track flights by callsign",
                                          aliases=["fl"])
    flight_parser.add_argument("callsign", help="Flight callsign (e.g., AFA1Z, UAL123)")
    flight_parser.add_argument("--limit", type=int, default=5, help="Max results (default: 5)")

    # Vessel tracking
    vessel_parser = subparsers.add_parser("vessel", help="🚢 Search vessels by name or MMSI",
                                          aliases=["vs"])
    vessel_parser.add_argument("query", help="Vessel name or MMSI number")
    vessel_parser.add_argument("--limit", type=int, default=5, help="Max results (default: 5)")

    # Earthquake monitoring
    quake_parser = subparsers.add_parser("quake", help="🌍 Recent earthquake data",
                                         aliases=["eq"])
    quake_parser.add_argument("--region", help="Filter by region (e.g., pacific, europe, asia)")
    quake_parser.add_argument("--min-mag", type=float, default=0.0, help="Minimum magnitude (default: 0.0)")
    quake_parser.add_argument("--limit", type=int, default=10, help="Max results (default: 10)")
    quake_parser.add_argument("--days", type=int, default=7, help="Lookback period in days (default: 7)")

    # Satellite tracking
    sat_parser = subparsers.add_parser("satellite", help="🛰️ Satellite pass predictions",
                                       aliases=["sat"])
    sat_parser.add_argument("--lat", type=float, default=None, help="Observer latitude")
    sat_parser.add_argument("--lon", type=float, default=None, help="Observer longitude")
    sat_parser.add_argument("--limit", type=int, default=10, help="Max results (default: 10)")
    sat_parser.add_argument("--category", choices=["all", "visual", "communication", "navigation",
                            "weather", "military", "amateur", "scientific"],
                            default="all", help="Satellite category filter")

    # IP geolocation
    ip_parser = subparsers.add_parser("ip", help="🌐 IP address geolocation lookup",
                                      aliases=["iplookup"])
    ip_parser.add_argument("address", help="IP address (e.g., 8.8.8.8)")

    # Weather
    weather_parser = subparsers.add_parser("weather", help="🌤️ Weather conditions",
                                           aliases=["wt"])
    weather_parser.add_argument("location", help="Location name or coordinates")
    weather_parser.add_argument("--days", type=int, default=3, help="Forecast days (default: 3)")

    # WHOIS
    whois_parser = subparsers.add_parser("whois", help="📋 Domain WHOIS lookup",
                                         aliases=["w"])
    whois_parser.add_argument("domain", help="Domain name (e.g., example.com)")

    # DNS
    dns_parser = subparsers.add_parser("dns", help="🔗 DNS record query",
                                       aliases=["ns"])
    dns_parser.add_argument("domain", help="Domain name")
    dns_parser.add_argument("--type", default="A", help="DNS record type (A, AAAA, MX, NS, TXT, CNAME, SOA)")

    # Sources list
    subparsers.add_parser("sources", help="📡 List all available intelligence data sources")

    return parser


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    config = Config()
    config.no_cache = getattr(args, "no_cache", False)
    config.timeout = getattr(args, "timeout", 10)
    formatter = OutputFormatter(format_type=getattr(args, "output", "table"))

    try:
        result = dispatch_command(args, config)
        if result is None:
            sys.exit(0)

        formatted = formatter.format(result)
        print(formatted)

    except KeyboardInterrupt:
        print("\n⚠️ Operation cancelled by user.")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


def dispatch_command(args, config):
    """Dispatch to the appropriate command handler."""
    cmd = args.command.lower()

    handlers = {
        "flight": lambda: FlightCommand(config).execute(args.callsign, args.limit),
        "fl": lambda: FlightCommand(config).execute(args.callsign, args.limit),
        "vessel": lambda: VesselCommand(config).execute(args.query, args.limit),
        "vs": lambda: VesselCommand(config).execute(args.query, args.limit),
        "quake": lambda: QuakeCommand(config).execute(
            region=args.region, min_mag=args.min_mag, limit=args.limit, days=args.days
        ),
        "eq": lambda: QuakeCommand(config).execute(
            region=args.region, min_mag=args.min_mag, limit=args.limit, days=args.days
        ),
        "satellite": lambda: SatelliteCommand(config).execute(
            lat=args.lat, lon=args.lon, limit=args.limit, category=args.category
        ),
        "sat": lambda: SatelliteCommand(config).execute(
            lat=args.lat, lon=args.lon, limit=args.limit, category=args.category
        ),
        "ip": lambda: IPLookupCommand(config).execute(args.address),
        "iplookup": lambda: IPLookupCommand(config).execute(args.address),
        "weather": lambda: WeatherCommand(config).execute(args.location, args.days),
        "wt": lambda: WeatherCommand(config).execute(args.location, args.days),
        "whois": lambda: WhoisCommand(config).execute(args.domain),
        "w": lambda: WhoisCommand(config).execute(args.domain),
        "dns": lambda: DNSCommand(config).execute(args.domain, args.type),
        "ns": lambda: DNSCommand(config).execute(args.domain, args.type),
        "sources": lambda: list_sources(),
    }

    handler = handlers.get(cmd)
    if handler:
        return handler()
    else:
        print(f"Unknown command: {cmd}")
        return None


def list_sources():
    """List all available intelligence data sources."""
    sources = [
        {"category": "✈️ Aviation", "source": "OpenSky Network", "api": "opensky-network.org",
         "data": "Real-time flight positions, callsigns, aircraft info", "auth": "Free (rate limited)"},
        {"category": "🚢 Maritime", "source": "MarineTraffic / AIS", "api": "Built-in AIS decoder",
         "data": "Vessel positions, names, MMSI, ship details", "auth": "Free (rate limited)"},
        {"category": "🌍 Seismic", "source": "USGS Earthquake Hazards", "api": "earthquake.usgs.gov",
         "data": "Real-time earthquake data, magnitudes, locations", "auth": "Free, no key required"},
        {"category": "🛰️ Satellite", "source": "N2YO / CelesTrak", "api": "Built-in TLE decoder",
         "data": "Satellite positions, pass predictions, TLE data", "auth": "Free (rate limited)"},
        {"category": "🌐 IP Geo", "source": "ip-api.com", "api": "ip-api.com/json",
         "data": "IP geolocation, ISP, timezone, coordinates", "auth": "Free (45 req/min)"},
        {"category": "🌤️ Weather", "source": "Open-Meteo", "api": "open-meteo.com",
         "data": "Current weather, forecasts, historical data", "auth": "Free, no key required"},
        {"category": "📋 WHOIS", "source": "RDAP / WHOIS", "api": "Built-in WHOIS client",
         "data": "Domain registration, registrar, nameservers", "auth": "Free, no key required"},
        {"category": "🔗 DNS", "source": "DNS Resolver", "api": "Built-in DNS resolver",
         "data": "A, AAAA, MX, NS, TXT, CNAME, SOA records", "auth": "Free, no key required"},
    ]
    return {"title": "📡 IntelPulse Available Intelligence Data Sources", "sources": sources}


if __name__ == "__main__":
    main()
