"""Model routing with a per-task-class quality floor (stdlib-only, deterministic)."""
from .models import MODELS, TASK_CLASSES, QUALITY_FLOOR, LATENCY_SLA_MS
from .policies import POLICIES

__all__ = ["MODELS", "TASK_CLASSES", "QUALITY_FLOOR", "LATENCY_SLA_MS", "POLICIES"]
__version__ = "0.1.0"
