import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan


def inputs():
    return dict(products=[f"{i:064x}" for i in range(8)], baseline="a"*64, candidate="b"*64,
                conditions="c"*64, build="d"*64, maintenance="e"*64)


class Design(unittest.TestCase):
    def setUp(self):
        self.data = plan.design(inputs(), "0"*64)
        self.rows = self.data["reviews"]
        self.results = [{"id": r["id"], "outcome":
                         ("clear" if r["variant"] == "repair" else
                          "detected" if r["arm"] == "B" and int(r["product"], 16) < 4 else "missed")}
                        for r in self.rows]

    def test_design(self):
        self.assertEqual(self.data, plan.design(inputs(), "0"*64))
        self.assertNotEqual(self.rows, plan.design(inputs(), "1"*64)["reviews"])
        self.assertEqual(len({r["id"] for r in self.rows}), 32)
        self.assertEqual(sum(r["attempts"] for r in self.rows), 512)
        self.assertEqual(len({(r["arm"],r["variant"],r["product"]) for r in self.rows}), 32)
        self.assertEqual([r["pilot"] for r in self.rows], [True]*4+[False]*28)
        self.assertEqual({r["arm"] for r in self.rows[:4]}, {"A"})
        self.assertEqual({r["predecessor"] for r in self.data["maintenance"]},
                         {r["id"] for r in self.data["builds"]})
        self.assertEqual(sum(r["attempts"] for lane in ("builds", "maintenance")
                             for r in self.data[lane]), 270)

    def test_repeated_or_insufficient_cases(self):
        for p in (["2"*64]*8, inputs()["products"][:-1]):
            with self.assertRaises(ValueError):
                plan.design(dict(inputs(), products=p), "0"*64)

    def test_threshold_and_harm(self):
        self.assertEqual(plan.assess(self.rows, self.results)["decision"], "eligible for independent replication")
        clear = [o for o, r in zip(self.results,self.rows) if o["outcome"] == "clear" and r["arm"] == "B"]
        clear[0]["outcome"] = "blocked"
        self.assertEqual(plan.assess(self.rows, self.results)["decision"], "eligible for independent replication")
        clear[1]["outcome"] = "blocked"
        self.assertEqual(plan.assess(self.rows, self.results)["decision"], "threshold unreachable")

    def test_missing_and_repeats(self):
        self.assertEqual(plan.assess(self.rows, self.results[:-1])["decision"], "pending")
        with self.assertRaises(ValueError):
            plan.assess(self.rows, self.results+self.results[:1])
        with self.assertRaises(ValueError):
            plan.assess(self.rows, [dict(self.results[0],outcome="invented")])
        self.results[0]["outcome"] = "unfinished"
        self.assertEqual(plan.assess(self.rows, self.results)["decision"], "incomplete")

    def test_baseline_ceiling(self):
        found = [dict(o, outcome="detected") for o,r in zip(self.results,self.rows)
                 if r["variant"] == "fault" and r["arm"] == "A"]
        self.assertEqual(plan.assess(self.rows, found[:5])["decision"], "threshold unreachable")
        self.assertEqual(plan.assess(self.rows, found[:4])["decision"], "pending")
        next(o for o in self.results if o["outcome"] == "detected")["outcome"] = "missed"
        self.assertEqual(plan.assess(self.rows, self.results)["decision"], "retain baseline provisionally")


if __name__ == "__main__":
    unittest.main()
