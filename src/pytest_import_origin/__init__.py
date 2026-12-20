"""Observe actual loaded module origins against distribution manifests."""

__version__ = "0.1.0"

from .origin import OriginObserver, OriginReport, verify_origin

__all__ = ["OriginObserver", "OriginReport", "verify_origin"]
