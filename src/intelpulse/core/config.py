"""
IntelPulse Configuration Manager
IntelPulse 配置管理器

Manages runtime configuration, caching, and API settings.
"""

import os
import json
import tempfile
import time


class Config:
    """Runtime configuration for IntelPulse."""

    def __init__(self):
        self.timeout = 10
        self.no_cache = False
        self.cache_dir = os.path.join(tempfile.gettempdir(), "intelpulse_cache")
        self.cache_ttl = 300  # 5 minutes default cache TTL
        self._ensure_cache_dir()

    def _ensure_cache_dir(self):
        """Ensure cache directory exists."""
        if not os.path.exists(self.cache_dir):
            try:
                os.makedirs(self.cache_dir, mode=0o700)
            except OSError:
                self.cache_dir = None

    def get_cache_key(self, prefix, *args):
        """Generate a cache key from prefix and arguments."""
        key_parts = [prefix] + [str(a) for a in args if a is not None]
        return "_".join(key_parts).replace("/", "_").replace(" ", "_").lower()

    def get_cached(self, key):
        """Get cached response if available and not expired."""
        if self.no_cache or not self.cache_dir:
            return None

        cache_file = os.path.join(self.cache_dir, f"{key}.json")
        if not os.path.exists(cache_file):
            return None

        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                cached = json.load(f)

            if time.time() - cached.get("timestamp", 0) < self.cache_ttl:
                return cached.get("data")
            else:
                os.remove(cache_file)
                return None
        except (json.JSONDecodeError, OSError, KeyError):
            return None

    def set_cached(self, key, data):
        """Cache a response."""
        if self.no_cache or not self.cache_dir:
            return

        cache_file = os.path.join(self.cache_dir, f"{key}.json")
        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump({"timestamp": time.time(), "data": data}, f, ensure_ascii=False)
        except OSError:
            pass

    def clear_cache(self):
        """Clear all cached data."""
        if not self.cache_dir or not os.path.exists(self.cache_dir):
            return

        import shutil
        try:
            shutil.rmtree(self.cache_dir)
            os.makedirs(self.cache_dir, mode=0o700)
        except OSError:
            pass
