"""ImportanceScorer — ocena wagi projektu i dobór granularności kroków."""

from __future__ import annotations

from dataclasses import dataclass

from .context_reader import ProjectContext


@dataclass
class ImportanceScore:
    value: float        # 0.0 – 1.0
    granularity: int    # liczba sugerowanych kroków w sekcji Next
    rationale: str


def score(ctx: ProjectContext) -> ImportanceScore:
    points = 0.0

    if ctx.has_client:
        points += 0.35

    components = ctx.component_count
    if components >= 6:
        points += 0.30
    elif components >= 3:
        points += 0.15

    goal = ctx.goal.lower()
    unknown_signals = ["integr", "migr", "refactor", "bezpiecz", "security", "auth", "api"]
    if any(sig in goal for sig in unknown_signals):
        points += 0.20

    stack = ctx.stack.lower()
    complex_signals = ["kubernetes", "kafka", "grpc", "ml", "ai", "llm", "vector"]
    if any(sig in stack for sig in complex_signals):
        points += 0.15

    value = min(points, 1.0)

    if value >= 0.7:
        granularity, rationale = 8, "projekt wysokiego ryzyka — drobne, weryfikowalne kroki"
    elif value >= 0.4:
        granularity, rationale = 5, "projekt średniej wagi — umiarkowana granularność"
    else:
        granularity, rationale = 3, "projekt własny / prosty — wystarczy kilka kroków"

    return ImportanceScore(value=round(value, 2), granularity=granularity, rationale=rationale)
