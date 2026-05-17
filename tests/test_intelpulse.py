"""
Unit tests for IntelPulse CLI Engine.
Tests core functionality without requiring network access.
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from intelpulse.core.config import Config
from intelpulse.core.formatter import OutputFormatter
from intelpulse.core.http_client import HttpClient, http_error
from intelpulse.commands.quake import QuakeCommand
from intelpulse.commands.iplookup import IPLookupCommand
from intelpulse.commands.dns import DNSCommand
from intelpulse.commands.weather import WeatherCommand


class TestConfig(unittest.TestCase):
    """Test configuration management."""

    def test_cache_key_generation(self):
        """Test cache key generation."""
        config = Config()
        key = config.get_cache_key("flight", "AFA1Z")
        self.assertEqual(key, "flight_afa1z")

    def test_cache_key_with_none(self):
        """Test cache key with None values."""
        config = Config()
        key = config.get_cache_key("quake", None, 5.0, 7)
        self.assertEqual(key, "quake_5.0_7")

    def test_cache_set_and_get(self):
        """Test cache set and retrieval."""
        config = Config()
        config.cache_ttl = 60
        config.set_cached("test_key", {"data": "test_value"})
        result = config.get_cached("test_key")
        self.assertEqual(result, {"data": "test_value"})

    def test_cache_disabled(self):
        """Test cache when disabled."""
        config = Config()
        config.no_cache = True
        config.set_cached("test_key", {"data": "test_value"})
        result = config.get_cached("test_key")
        self.assertIsNone(result)

    def test_cache_expiry(self):
        """Test cache expiration."""
        import time
        config = Config()
        config.cache_ttl = 0  # Immediate expiry
        config.set_cached("test_key", {"data": "test_value"})
        time.sleep(0.1)
        result = config.get_cached("test_key")
        self.assertIsNone(result)


class TestFormatter(unittest.TestCase):
    """Test output formatting."""

    def test_json_format(self):
        """Test JSON output format."""
        formatter = OutputFormatter(format_type="json")
        result = {"title": "Test", "columns": ["A", "B"], "rows": [["1", "2"]]}
        output = formatter.format(result)
        self.assertIn('"title": "Test"', output)
        self.assertIn('"columns"', output)

    def test_csv_format(self):
        """Test CSV output format."""
        formatter = OutputFormatter(format_type="csv")
        result = {"title": "Test", "columns": ["A", "B"], "rows": [["1", "2"]]}
        output = formatter.format(result)
        self.assertIn("A,B", output)
        self.assertIn("1,2", output)

    def test_table_format(self):
        """Test table output format."""
        formatter = OutputFormatter(format_type="table")
        result = {"title": "Test", "columns": ["Name", "Value"], "rows": [["foo", "bar"]]}
        output = formatter.format(result)
        self.assertIn("Test", output)
        self.assertIn("foo", output)
        self.assertIn("bar", output)

    def test_key_value_format(self):
        """Test key-value formatting."""
        formatter = OutputFormatter(format_type="table")
        result = {"key1": "value1", "key2": "value2"}
        output = formatter.format(result)
        self.assertIn("key1", output)
        self.assertIn("value1", output)


class TestHttpClient(unittest.TestCase):
    """Test HTTP client."""

    def test_http_error_creation(self):
        """Test HTTP error object."""
        error = http_error(404, "Not Found", "Resource not found")
        self.assertEqual(error.code, 404)
        self.assertEqual(error.reason, "Not Found")
        self.assertIn("404", str(error))


class TestQuakeCommand(unittest.TestCase):
    """Test earthquake command."""

    def test_region_mapping(self):
        """Test region bounding boxes exist."""
        self.assertIn("pacific", QuakeCommand.REGIONS)
        self.assertIn("global", QuakeCommand.REGIONS)
        self.assertIsNone(QuakeCommand.REGIONS["global"])

    def test_no_data_response(self):
        """Test no-data response format."""
        config = Config()
        config.no_cache = True
        cmd = QuakeCommand(config)
        result = cmd._no_data_response("pacific", 5.0)
        self.assertIn("title", result)
        self.assertIn("rows", result)
        self.assertEqual(result["count"], 0)


class TestDNSCommand(unittest.TestCase):
    """Test DNS command."""

    def test_supported_types(self):
        """Test supported DNS record types."""
        self.assertIn("A", DNSCommand.SUPPORTED_TYPES)
        self.assertIn("AAAA", DNSCommand.SUPPORTED_TYPES)
        self.assertIn("MX", DNSCommand.SUPPORTED_TYPES)
        self.assertIn("NS", DNSCommand.SUPPORTED_TYPES)
        self.assertIn("TXT", DNSCommand.SUPPORTED_TYPES)
        self.assertIn("CNAME", DNSCommand.SUPPORTED_TYPES)
        self.assertIn("SOA", DNSCommand.SUPPORTED_TYPES)

    def test_unsupported_type(self):
        """Test unsupported record type handling."""
        config = Config()
        config.no_cache = True
        cmd = DNSCommand(config)
        result = cmd.execute("example.com", "INVALID")
        self.assertIn("error", result)


class TestWeatherCommand(unittest.TestCase):
    """Test weather command."""

    def test_weather_code_mapping(self):
        """Test WMO weather code to text conversion."""
        config = Config()
        cmd = WeatherCommand(config)
        self.assertIn("Clear", cmd._weather_code_to_text(0))
        self.assertIn("Fog", cmd._weather_code_to_text(45))
        self.assertIn("Thunderstorm", cmd._weather_code_to_text(95))


if __name__ == "__main__":
    unittest.main()
