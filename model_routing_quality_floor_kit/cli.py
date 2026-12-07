"""CLI: python -m model_routing_quality_floor_kit [--tasks N] [--seed S]"""
import argparse
import json
from .simulator import evaluate_all


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Model routing quality-floor simulation (synthetic).")
    p.add_argument("--tasks", type=int, default=1000)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args(argv)
    report = evaluate_all(n_tasks=args.tasks, seed=args.seed)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
