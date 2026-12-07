"""Fictional models with planted per-class quality / cost / latency profiles.

All numbers are synthetic and invented for this POC. No real model, provider,
or pricing is represented.
"""
from dataclasses import dataclass

TASK_CLASSES = ("extraction", "summarization", "reasoning", "coding")
# Class mix in the deterministic task stream (sums to 1.0).
CLASS_WEIGHTS = {"extraction": 0.35, "summarization": 0.30, "reasoning": 0.15, "coding": 0.20}

QUALITY_FLOOR = 0.80          # minimum acceptable accuracy, per task class AND overall
LATENCY_SLA_MS = 2000         # single pass/fail constraint per task (not optimised)
CASCADE_CONFIDENCE_THRESHOLD = 0.65


@dataclass(frozen=True)
class Model:
    name: str
    cost_per_call: float      # fictional USD per call
    latency_ms: int           # fictional fixed latency per call
    quality: dict             # task class -> probability of a correct answer

    def meets_floor(self, task_class: str, floor: float = QUALITY_FLOOR) -> bool:
        return self.quality[task_class] >= floor


# Ordered cheapest -> most expensive.
MODELS = (
    Model("swift-mini", 0.002, 120, {
        "extraction": 0.92, "summarization": 0.88, "reasoning": 0.55, "coding": 0.78}),
    Model("balanced-pro", 0.008, 350, {
        "extraction": 0.95, "summarization": 0.93, "reasoning": 0.82, "coding": 0.88}),
    Model("apex-large", 0.025, 900, {
        "extraction": 0.97, "summarization": 0.96, "reasoning": 0.92, "coding": 0.94}),
)

MODELS_BY_NAME = {m.name: m for m in MODELS}
