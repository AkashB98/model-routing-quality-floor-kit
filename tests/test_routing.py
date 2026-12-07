import unittest
from model_routing_quality_floor_kit.models import MODELS, QUALITY_FLOOR
from model_routing_quality_floor_kit.policies import POLICIES, cheapest_first, quality_floor_constrained, cascade
from model_routing_quality_floor_kit.simulator import evaluate_all, run_policy
from model_routing_quality_floor_kit.tasks import generate_tasks


class TestDeterminism(unittest.TestCase):
    def test_same_seed_same_tasks(self):
        a, b = generate_tasks(100, 42), generate_tasks(100, 42)
        self.assertEqual([(t.task_class, t.correct) for t in a],
                         [(t.task_class, t.correct) for t in b])

    def test_evaluate_all_reproducible(self):
        self.assertEqual(evaluate_all(), evaluate_all())


class TestPolicies(unittest.TestCase):
    def test_exactly_three_policies(self):
        self.assertEqual(sorted(POLICIES),
                         ["cascade", "cheapest-first", "quality-floor-constrained"])

    def test_cheapest_first_always_cheapest(self):
        for t in generate_tasks(50):
            self.assertEqual(cheapest_first(t), [MODELS[0]])

    def test_floor_policy_picks_cheapest_meeting_floor(self):
        for t in generate_tasks(50):
            chain = quality_floor_constrained(t)
            self.assertEqual(len(chain), 1)
            expected = next((m for m in MODELS if m.meets_floor(t.task_class)), MODELS[-1])
            self.assertEqual(chain[0], expected)

    def test_floor_policy_uses_stronger_model_for_reasoning(self):
        task = generate_tasks(200)
        reasoning = [t for t in task if t.task_class == "reasoning"][0]
        self.assertNotEqual(quality_floor_constrained(reasoning)[0].name, "swift-mini")

    def test_cascade_chain_is_ordered_prefix(self):
        for t in generate_tasks(50):
            chain = cascade(t)
            self.assertEqual(chain, list(MODELS[:len(chain)]))
            self.assertGreaterEqual(len(chain), 1)


class TestHeadlineTwist(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = evaluate_all()

    def test_cheapest_passes_overall_but_fails_per_class(self):
        cf = self.report["policies"]["cheapest-first"]
        self.assertTrue(cf["overall_floor_pass"])
        self.assertFalse(cf["per_class_floor_pass"])
        self.assertIn("reasoning", cf["failing_classes"])
        self.assertLess(cf["per_class_quality"]["reasoning"], QUALITY_FLOOR)
        self.assertGreaterEqual(cf["overall_quality"], QUALITY_FLOOR)

    def test_floor_constrained_meets_per_class_floor_on_planted_quality(self):
        # The routing *rule* guarantees the planted per-class quality meets the
        # floor; realised sample quality is checked with a tolerance in evals.
        for t in generate_tasks(200):
            m = quality_floor_constrained(t)[0]
            self.assertTrue(m.meets_floor(t.task_class) or m is MODELS[-1])

    def test_latency_is_pass_fail_only(self):
        for r in self.report["policies"].values():
            self.assertIn("latency_pass", r)
            self.assertEqual(r["latency_sla_ms"], 2000)

    def test_cost_per_correct_ordering(self):
        p = self.report["policies"]
        self.assertLess(p["cheapest-first"]["cost_per_correct_usd"],
                        p["quality-floor-constrained"]["cost_per_correct_usd"])

    def test_cascade_improves_over_cheapest_on_reasoning(self):
        p = self.report["policies"]
        self.assertGreater(p["cascade"]["per_class_quality"]["reasoning"],
                           p["cheapest-first"]["per_class_quality"]["reasoning"])

    def test_report_shape(self):
        tasks = generate_tasks(100)
        r = run_policy("cascade", tasks)
        self.assertEqual(r["tasks"], 100)
        self.assertGreaterEqual(r["calls"], 100)


if __name__ == "__main__":
    unittest.main()
