"""Run a policy over the task stream and score it."""
from .models import LATENCY_SLA_MS, QUALITY_FLOOR, TASK_CLASSES
from .policies import POLICIES
from .tasks import generate_tasks


def run_policy(policy_name: str, tasks, floor: float = QUALITY_FLOOR,
               latency_sla_ms: int = LATENCY_SLA_MS) -> dict:
    policy = POLICIES[policy_name]
    total_cost = 0.0
    correct = 0
    latency_violations = 0
    per_class_total = {c: 0 for c in TASK_CLASSES}
    per_class_correct = {c: 0 for c in TASK_CLASSES}
    calls = 0
    for task in tasks:
        chain = policy(task)
        calls += len(chain)
        total_cost += sum(m.cost_per_call for m in chain)
        latency = sum(m.latency_ms for m in chain)
        if latency > latency_sla_ms:
            latency_violations += 1
        final = chain[-1]
        is_correct = task.correct[final.name]
        per_class_total[task.task_class] += 1
        if is_correct:
            correct += 1
            per_class_correct[task.task_class] += 1
    n = len(tasks)
    per_class_quality = {
        c: round(per_class_correct[c] / per_class_total[c], 4) if per_class_total[c] else 0.0
        for c in TASK_CLASSES
    }
    overall_quality = round(correct / n, 4) if n else 0.0
    return {
        "policy": policy_name,
        "tasks": n,
        "calls": calls,
        "correct": correct,
        "overall_quality": overall_quality,
        "per_class_quality": per_class_quality,
        "overall_floor_pass": overall_quality >= floor,
        "per_class_floor_pass": all(v >= floor for v in per_class_quality.values()),
        "failing_classes": sorted(c for c, v in per_class_quality.items() if v < floor),
        "total_cost_usd": round(total_cost, 4),
        # Headline score: cost per correct answer.
        "cost_per_correct_usd": round(total_cost / correct, 6) if correct else None,
        # Latency is a pass/fail constraint only, never an optimisation axis.
        "latency_sla_ms": latency_sla_ms,
        "latency_violations": latency_violations,
        "latency_pass": latency_violations == 0,
    }


def evaluate_all(n_tasks: int = 1000, seed: int = 42) -> dict:
    tasks = generate_tasks(n=n_tasks, seed=seed)
    results = {name: run_policy(name, tasks) for name in POLICIES}
    return {
        "seed": seed,
        "n_tasks": n_tasks,
        "quality_floor": QUALITY_FLOOR,
        "latency_sla_ms": LATENCY_SLA_MS,
        "note": "Synthetic data only; fictional models; deterministic (seeded).",
        "policies": results,
        "headline": {
            "cheapest_first_overall_floor_pass": results["cheapest-first"]["overall_floor_pass"],
            "cheapest_first_per_class_floor_pass": results["cheapest-first"]["per_class_floor_pass"],
            "cheapest_first_failing_classes": results["cheapest-first"]["failing_classes"],
            "lesson": "An overall quality floor can pass while a task class fails; enforce the floor per task class.",
        },
    }
