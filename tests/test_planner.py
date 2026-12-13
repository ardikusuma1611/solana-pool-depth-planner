import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import planner  # noqa: E402


class TestPlanner(unittest.TestCase):
    def setUp(self):
        fixture = Path(__file__).resolve().parents[1] / "fixtures" / "demo_pools.json"
        self.payload = json.loads(fixture.read_text())

    def test_impact_math(self):
        # $1,000 into $400k reserve (quote side $200k) = 0.5% premium.
        self.assertAlmostEqual(planner.impact_pct(1000, 400_000), 0.5)
        self.assertAlmostEqual(planner.max_order_usd(1.0, 400_000), 2000)
        self.assertIsNone(planner.impact_pct(1000, None))
        self.assertIsNone(planner.max_order_usd(1.0, 0))

    def test_split_equalises_impact_and_sums_to_order(self):
        plan = planner.analyse(self.payload, 5200)
        slices = plan["split_plan"]
        self.assertAlmostEqual(sum(s["order_usd"] for s in slices), 5200)
        impacts = [s["impact_pct"] for s in slices]
        self.assertAlmostEqual(max(impacts), min(impacts), places=9)

    def test_verdict_bands(self):
        pools = [planner.Pool("A", 400_000)]
        self.assertIn("EXECUTABLE", planner.verdict(1000, pools))
        self.assertIn("SPLIT OR SHRINK", planner.verdict(3000, pools))
        self.assertIn("TOO BIG", planner.verdict(6000, pools))
        self.assertIn("DO NOT SEND", planner.verdict(20_000, pools))
        self.assertIn("UNKNOWN", planner.verdict(1000, []))

    def test_missing_reserve_stays_unknown(self):
        plan = planner.analyse({"token": {"name": "X", "symbol": "X"},
                                "pools": [{"name": "P", "reserve_usd": None}]}, 500)
        self.assertIsNone(plan["total_reserve_usd"])
        self.assertEqual(plan["split_plan"], [])
        self.assertIn("UNKNOWN", plan["verdict"])
        self.assertIn("UNKNOWN", planner.render_markdown(plan, "test"))

    def test_normalize_onchain_top_pools(self):
        raw = {"data": {"attributes": {"name": "USD Coin", "symbol": "USDC"}},
               "included": [
                   {"type": "pool", "id": "p1", "attributes": {
                       "name": "USDC / SOL", "reserve_in_usd": "123456.7",
                       "volume_usd": {"h24": "9999"}}},
                   {"type": "token", "attributes": {"name": "ignore me"}}]}
        payload = planner.normalize_onchain(raw, "MINT")
        self.assertEqual(len(payload["pools"]), 1)
        self.assertAlmostEqual(payload["pools"][0]["reserve_usd"], 123456.7)
        self.assertAlmostEqual(payload["pools"][0]["volume_24h_usd"], 9999)

    def test_concentration_hhi(self):
        pools = [planner.Pool("A", 300), planner.Pool("B", 100)]
        self.assertAlmostEqual(planner.concentration_hhi(pools), 0.625)
        self.assertIsNone(planner.concentration_hhi([]))


if __name__ == "__main__":
    unittest.main()
