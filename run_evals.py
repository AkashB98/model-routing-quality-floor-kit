#!/usr/bin/env python3
"""Write eval_report.json deterministically (sorted keys, no timestamps)."""
import json
import pathlib
import sys
from model_routing_quality_floor_kit.simulator import evaluate_all


def main() -> int:
    out = pathlib.Path(__file__).parent / "eval_report.json"
    report = evaluate_all()
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {out.name}: {report['n_tasks']} tasks, seed={report['seed']}")
    for name, r in report["policies"].items():
        print(f"  {name}: quality={r['overall_quality']:.4f} "
              f"cost_per_correct=${r['cost_per_correct_usd']:.6f} "
              f"per_class_pass={r['per_class_floor_pass']} failing={r['failing_classes']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
