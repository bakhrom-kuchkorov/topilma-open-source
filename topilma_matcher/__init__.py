"""Dependency-free candidate matching for lost-and-found systems."""

from .matcher import Feature, Match, Report, compare, rank_matches

__version__ = "0.1.0"
__all__ = ["Feature", "Match", "Report", "compare", "rank_matches", "__version__"]
