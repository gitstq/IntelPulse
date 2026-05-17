"""
IntelPulse Base Command
IntelPulse 基础命令类

All intelligence query commands inherit from this base class.
"""

from abc import ABC, abstractmethod
from intelpulse.core.http_client import HttpClient
from intelpulse.core.config import Config


class BaseCommand(ABC):
    """Abstract base class for all IntelPulse commands."""

    def __init__(self, config: Config):
        self.config = config
        self.http = HttpClient(timeout=config.timeout)

    @abstractmethod
    def execute(self, *args, **kwargs):
        """Execute the intelligence query command."""
        pass

    def _get_cached(self, key):
        """Get cached result."""
        return self.config.get_cached(key)

    def _set_cached(self, key, data):
        """Cache a result."""
        self.config.set_cached(key, data)
