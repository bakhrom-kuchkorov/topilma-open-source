"""Deterministic, explainable lost/found candidate ranking."""

from dataclasses import dataclass
from datetime import date, datetime
from math import isfinite
from typing import Iterable, Literal

from .normalization import (
    CATEGORIES, COLORS, LOCATIONS, canonical, description_tokens, normalize,
)


@dataclass(frozen=True)
class Report:
    """An item report. Use only opaque IDs and non-sensitive attributes."""

    report_id: str
    status: Literal["lost", "found"]
    category: str
    description: str = ""
    color: str = ""
    locality: str = ""
    event_date: date | None = None

    def __post_init__(self) -> None:
        limits = {"report_id": 128, "category": 80, "description": 500,
                  "color": 80, "locality": 80}
        for field, limit in limits.items():
            value = getattr(self, field)
            if not isinstance(value, str):
                raise TypeError(f"{field} must be a string")
            if len(value) > limit:
                raise ValueError(f"{field} exceeds {limit} characters")
        if not self.report_id.strip() or not normalize(self.category):
            raise ValueError("report_id and category must not be empty")
        if self.status not in ("lost", "found"):
            raise ValueError("status must be 'lost' or 'found'")
        if self.event_date is not None and (
            not isinstance(self.event_date, date) or isinstance(self.event_date, datetime)
        ):
            raise TypeError("event_date must be a date or None")


@dataclass(frozen=True)
class Feature:
    """Contribution from a feature; None means one or both values are absent."""

    name: str
    weight: int
    similarity: float | None

    @property
    def points(self) -> float:
        return self.weight * self.similarity if self.similarity is not None else 0.0


@dataclass(frozen=True)
class Match:
    """A heuristic score (0–100), not a probability or proof of ownership."""

    lost_id: str
    found_id: str
    eligible: bool
    score: float
    coverage: int
    features: tuple[Feature, ...]
    reason: str | None = None


def _equal(left: str, right: str, vocabulary: dict[str, str]) -> float | None:
    a, b = canonical(left, vocabulary), canonical(right, vocabulary)
    if not (a and b):
        return None
    return float(a == b)


def _description(left: str, right: str) -> float | None:
    a, b = description_tokens(left), description_tokens(right)
    if not (a and b):
        return None
    return len(a & b) / len(a | b)


def _date_similarity(lost: date | None, found: date | None) -> float | None:
    if lost is None or found is None:
        return None
    days = (found - lost).days
    # Dates are event dates, not submission dates. Earlier findings get no points.
    return max(0.0, 1.0 - days / 30) if days >= 0 else 0.0


def compare(lost: Report, found: Report) -> Match:
    """Compare one lost report and one found report in that order."""
    if lost.status != "lost" or found.status != "found":
        raise ValueError("compare requires a lost report followed by a found report")

    features = (
        Feature("category", 30, _equal(lost.category, found.category, CATEGORIES)),
        Feature("description", 30, _description(lost.description, found.description)),
        Feature("color", 10, _equal(lost.color, found.color, COLORS)),
        Feature("locality", 15, _equal(lost.locality, found.locality, LOCATIONS)),
        Feature("date", 15, _date_similarity(lost.event_date, found.event_date)),
    )
    reason = None
    if lost.report_id == found.report_id:
        reason = "same_report"
    elif features[0].similarity != 1.0:
        reason = "category_mismatch"
    eligible = reason is None
    score = round(sum(feature.points for feature in features), 6) if eligible else 0.0
    coverage = sum(feature.weight for feature in features if feature.similarity is not None)
    return Match(lost.report_id, found.report_id, eligible, score, coverage, features, reason)


def rank_matches(
    lost: Report,
    candidates: Iterable[Report],
    *,
    min_score: float = 45,
    limit: int | None = 20,
) -> list[Match]:
    """Rank eligible candidates by descending score, then opaque ID.

    Duplicate candidate IDs are rejected instead of silently selecting a report.
    The threshold is a configurable heuristic, not a validated decision boundary.
    """
    if lost.status != "lost":
        raise ValueError("rank_matches requires a lost report")
    if isinstance(min_score, bool) or not isinstance(min_score, (float, int)):
        raise TypeError("min_score must be a number")
    if not isfinite(min_score) or not 0 <= min_score <= 100:
        raise ValueError("min_score must be finite and between 0 and 100")
    if limit is not None and (type(limit) is not int or limit < 0):
        raise ValueError("limit must be a non-negative integer or None")
    seen: set[str] = set()
    matches = []
    for found in candidates:
        if found.report_id in seen:
            raise ValueError("duplicate candidate report_id")
        seen.add(found.report_id)
        match = compare(lost, found)
        if match.eligible and match.score >= min_score:
            matches.append(match)
    matches.sort(key=lambda match: (-match.score, match.found_id))
    return matches if limit is None else matches[:limit]
