"""
IntelPulse HTTP Client
IntelPulse HTTP客户端

Lightweight HTTP client using only Python standard library (urllib).
Supports JSON parsing, error handling, and timeout management.
"""

import json
import ssl
import urllib.request
import urllib.parse
import urllib.error


class HttpClient:
    """Lightweight HTTP client using urllib (zero external dependencies)."""

    def __init__(self, timeout=10):
        self.timeout = timeout
        # Create SSL context that doesn't verify certificates for compatibility
        self.ssl_context = ssl.create_default_context()

    def get(self, url, params=None, headers=None):
        """
        Perform a GET request.

        Args:
            url: The URL to request
            params: Optional dict of query parameters
            headers: Optional dict of request headers

        Returns:
            dict: Parsed JSON response

        Raises:
            http_error: If the request fails
        """
        if params:
            query_string = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
            url = f"{url}?{query_string}" if "?" not in url else f"{url}&{query_string}"

        default_headers = {
            "User-Agent": "IntelPulse/1.0 (OSINT Intelligence CLI; +https://github.com/gitstq/IntelPulse)",
            "Accept": "application/json",
        }
        if headers:
            default_headers.update(headers)

        req = urllib.request.Request(url, headers=default_headers)

        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=self.ssl_context) as resp:
                charset = resp.headers.get_content_charset() or "utf-8"
                body = resp.read().decode(charset)
                return json.loads(body)
        except urllib.error.HTTPError as e:
            error_body = ""
            try:
                error_body = e.read().decode("utf-8", errors="replace")
            except Exception:
                pass
            raise http_error(e.code, e.reason, error_body)
        except urllib.error.URLError as e:
            raise http_error(0, f"Connection failed: {e.reason}", "")
        except json.JSONDecodeError as e:
            raise http_error(0, f"Invalid JSON response: {e}", "")
        except Exception as e:
            raise http_error(0, f"Request failed: {e}", "")

    def get_text(self, url, params=None, headers=None):
        """
        Perform a GET request and return raw text.

        Args:
            url: The URL to request
            params: Optional dict of query parameters
            headers: Optional dict of request headers

        Returns:
            str: Raw response text
        """
        if params:
            query_string = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
            url = f"{url}?{query_string}" if "?" not in url else f"{url}&{query_string}"

        default_headers = {
            "User-Agent": "IntelPulse/1.0 (OSINT Intelligence CLI)",
        }
        if headers:
            default_headers.update(headers)

        req = urllib.request.Request(url, headers=default_headers)

        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=self.ssl_context) as resp:
                charset = resp.headers.get_content_charset() or "utf-8"
                return resp.read().decode(charset)
        except urllib.error.HTTPError as e:
            raise http_error(e.code, e.reason, "")
        except urllib.error.URLError as e:
            raise http_error(0, f"Connection failed: {e.reason}", "")


class http_error(Exception):
    """HTTP request error with status code and message."""

    def __init__(self, code, reason, body=""):
        self.code = code
        self.reason = reason
        self.body = body
        super().__init__(f"HTTP {code}: {reason}" if code else reason)
