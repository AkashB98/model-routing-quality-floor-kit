#!/usr/bin/env python3
"""Demo: the cheapest router passes the overall floor and fails a class."""
import sys
from model_routing_quality_floor_kit.simulator import evaluate_all


def main() -> int:
    report = evaluate_all()
    print(f"Model routing quality-floor demo  (seed={report['seed']}, tasks={report['n_tasks']}, "
          f"floor={report['quality_floor']}, latency SLA={report['latency_sla_ms']}ms pass/fail)")
    print(f"{'policy':<28} {'quality':>8} {'cost/correct':>13} {'overall':>8} {'per-class':>10} {'latency':>8}")
    for name, r in report["policies"].items():
        print(f"{name:<28} {r['overall_quality']:>8.4f} {r['cost_per_correct_usd']:>13.6f} "
              f"{'PASS' if r['overall_floor_pass'] else 'FAIL':>8} "
              f"{'PASS' if r['per_class_floor_pass'] else 'FAIL':>10} "
              f"{'PASS' if r['latency_pass'] else 'FAIL':>8}")
    cf = report["policies"]["cheapest-first"]
    print()
    print(f"HEADLINE TWIST: cheapest-first overall quality {cf['overall_quality']:.4f} "
          f"passes the {report['quality_floor']} overall floor,")
    for c in cf["failing_classes"]:
        print(f"  but {c} quality is {cf['per_class_quality'][c]:.4f} — below the floor. "
              f"An overall-only floor hides it; a per-class floor catches it.")
    print("Score = cost per correct answer, subject to the per-class quality floor.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
