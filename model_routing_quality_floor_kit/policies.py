"""Exactly three routing policies. No learned / adaptive routing."""
from .models import MODELS, CASCADE_CONFIDENCE_THRESHOLD, QUALITY_FLOOR


def cheapest_first(task):
    """Always the cheapest model, regardless of class."""
    m = MODELS[0]
    return [m]


def quality_floor_constrained(task, floor: float = QUALITY_FLOOR):
    """Cheapest model whose *planted per-class quality* meets the floor
    for this task's class. Falls back to the strongest model if none meet it."""
    for m in MODELS:  # MODELS is cheapest -> most expensive
        if m.meets_floor(task.task_class, floor):
            return [m]
    return [MODELS[-1]]


def cascade(task, threshold: float = CASCADE_CONFIDENCE_THRESHOLD):
    """Cheap first; escalate to the next model while reported confidence is
    below threshold. Pays every call made; the last model's answer stands."""
    chain = []
    for m in MODELS:
        chain.append(m)
        if task.confidence[m.name] >= threshold:
            break
    return chain


POLICIES = {
    "cheapest-first": cheapest_first,
    "quality-floor-constrained": quality_floor_constrained,
    "cascade": cascade,
}
