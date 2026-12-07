# model-routing-quality-floor-kit

Route each task to the cheapest model that is actually good enough — where
"good enough" is a quality floor enforced **per task class**, not just overall.
A deterministic, stdlib-only simulation (POC) that measures quality first, then
compares routing policies on cost per correct answer subject to that floor.

## What it proves

- **An overall quality floor can hide a broken task class.** The cheapest-first
  router passes the overall floor and fails badly on one class (see headline
  numbers). Any routing dashboard that only reports the aggregate would ship it.
- Quality must be **measurable before it is routable**: every policy is scored
  on the same seeded task stream, per class and overall, before cost is compared.
- The cheapest policy that *legitimately* passes is not the cheapest policy:
  cost per correct answer is only meaningful subject to the per-class floor.
- Latency belongs as a **pass/fail SLA constraint**, not a second optimisation
  axis that quietly trades quality away.

## Headline numbers (seed 42, 1,000 tasks, floor = 0.80, latency SLA = 2,000 ms)

| Policy | Overall quality | Per-class floor | Cost / correct | Latency |
|---|---|---|---|---|
| cheapest-first | 0.8330 — PASS overall | **FAIL** | $0.002401 | PASS |
| quality-floor-constrained | 0.8830 | PASS | $0.004623 | PASS |
| cascade | 0.9560 | PASS | $0.010003 | PASS |

**The twist, in full:** cheapest-first scores **0.8330 overall (passes the 0.80
floor)** while **reasoning scores 0.5786** and **coding scores 0.7979** — both
below the floor. Extraction (0.9384) and summarization (0.8649) are frequent
enough in the mix to drag the average over the line.

Per-class quality:

| Policy | extraction | summarization | reasoning | coding |
|---|---|---|---|---|
| cheapest-first | 0.9384 | 0.8649 | **0.5786** | **0.7979** |
| quality-floor-constrained | 0.9384 | 0.8649 | 0.8113 | 0.8670 |
| cascade | 0.9776 | 0.9764 | 0.8868 | 0.9415 |

Reading: quality-floor-constrained is the cheapest *passing* router
($0.004623/correct). Cascade buys the highest quality (0.9560) but pays for
1,599 calls across 1,000 tasks — escalations, including wasteful ones on
unsure-but-correct answers — so it costs the most per correct answer
($0.010003). Cheapest-first is cheapest per correct ($0.002401) and is still
the wrong choice: its price is only low because it fails classes the
aggregate hides.

## Setup

Three fictional models with planted per-class profiles (synthetic, invented —
no real provider or pricing):

| Model | Cost/call | Latency | extraction | summarization | reasoning | coding |
|---|---|---|---|---|---|---|
| swift-mini | $0.002 | 120 ms | 0.92 | 0.88 | 0.55 | 0.78 |
| balanced-pro | $0.008 | 350 ms | 0.95 | 0.93 | 0.82 | 0.88 |
| apex-large | $0.025 | 900 ms | 0.97 | 0.96 | 0.92 | 0.94 |

Task stream: 1,000 tasks, class mix extraction 35% / summarization 30% /
reasoning 15% / coding 20%. For each task the outcome on every model is
pre-rolled from one seeded RNG, so all policies face exactly the same tasks.

## Policies (exactly three, no learned/adaptive routing)

1. **cheapest-first** — always `swift-mini`.
2. **quality-floor-constrained** — cheapest model whose planted quality for
   *that task's class* meets the floor; strongest model if none do.
3. **cascade** — start cheap; escalate to the next model while reported
   confidence is below 0.65; pay every call made, last answer stands.
   Confidence is a noisy, overlapping signal, not an oracle.

## Run it

```bash
python3 demo.py                       # headline table + the twist (exit 0)
python3 run_evals.py                  # writes eval_report.json (byte-stable)
python3 -m model_routing_quality_floor_kit          # full JSON report
python3 -m model_routing_quality_floor_kit --tasks 500 --seed 7
python3 -m unittest discover -s tests -v             # 13 tests
```

No dependencies, no network, no API keys. Python 3.10+ standard library only.

## Honest limits

- **Simulated, not measured.** Correctness is a Bernoulli roll against planted
  probabilities, not a real model's output on real tasks. The numbers
  demonstrate the *measurement trap*, they do not benchmark any real model.
- Confidence in the cascade is a synthetic noisy signal with planted overlap;
  real confidence calibration is harder and model-specific.
- The floor-constrained policy routes on *known* planted quality. In
  production that quality must itself be estimated per class from labelled
  evals — which is exactly why the per-class eval harness comes first.
- Latency is a fixed per-model constant and a single SLA check; no queueing,
  variance, retries, or timeouts are modelled.
- Fixed class mix and fixed floor (0.80). Changing either changes the verdict;
  both are parameters, not findings.

## POC framing

This is a proof-of-concept measurement kit, not a production router: it shows
how to structure the eval (per-class floors, common-random-number task
streams, cost-per-correct subject to a floor, latency as a constraint) before
plugging in real models, real labelled tasks, and real prices.

## License

MIT — see `LICENSE`.
