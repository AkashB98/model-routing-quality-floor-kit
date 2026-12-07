"""Deterministic synthetic task stream.

For every task we pre-roll, from one seeded RNG, what *would* happen on each
model: whether it would be correct (Bernoulli on the planted quality) and the
confidence it would report. Pre-rolling makes policies comparable on exactly
the same tasks (common random numbers) and the whole run reproducible.
"""
import random
from dataclasses import dataclass
from .models import MODELS, TASK_CLASSES, CLASS_WEIGHTS

SEED = 42
DEFAULT_N_TASKS = 1000


@dataclass(frozen=True)
class Task:
    task_id: int
    task_class: str
    correct: dict       # model name -> bool
    confidence: dict    # model name -> float in [0, 1]


def generate_tasks(n: int = DEFAULT_N_TASKS, seed: int = SEED) -> list:
    rng = random.Random(seed)
    classes = list(TASK_CLASSES)
    weights = [CLASS_WEIGHTS[c] for c in classes]
    tasks = []
    for i in range(n):
        task_class = rng.choices(classes, weights=weights, k=1)[0]
        correct, confidence = {}, {}
        for model in MODELS:
            is_correct = rng.random() < model.quality[task_class]
            correct[model.name] = is_correct
            # Confidence is a noisy signal, not an oracle: correct answers
            # tend to report higher confidence, wrong ones lower, but the
            # ranges overlap widely -- some wrong answers sound confident
            # (never escalate) and some correct ones sound unsure (escalate
            # wastefully). That imperfection is the point of the cascade test.
            base = 0.72 if is_correct else 0.48
            conf = base + rng.uniform(-0.25, 0.25)
            confidence[model.name] = round(min(0.99, max(0.05, conf)), 4)
        tasks.append(Task(i, task_class, correct, confidence))
    return tasks
