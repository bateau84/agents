"""Offline packet and grading checks. Run depot.py controls for real Go qualification."""
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main, mock

spec = importlib.util.spec_from_file_location("depot", Path(__file__).with_name("depot.py"))
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)


class Cases(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.rows = {r["id"]: r for r in d.plan()}

    def test_schedule(self):
        self.assertEqual(len(self.rows), 26)
        self.assertEqual(len(list(d.plan())), 26)
        self.assertEqual(sum(r["attempts"] for r in d.plan()), 915)
        self.assertEqual(sum(r["checks"] for r in d.plan()), 82)
        self.assertTrue(all(r["prior"] in self.rows for r in d.plan() if "prior" in r))

    def test_review_pairs(self):
        by_case = {}
        for row in d.plan():
            if row["lane"] == "review":
                out = self.root / row["id"]
                d.prepare(row, out)
                self.assertEqual(sorted(p.name for p in out.iterdir()), ["brief.txt", "repo"])
                files = d.snapshot(out / "repo")
                main_go = files.pop("main.go")
                self.assertEqual(by_case.setdefault(row["defect"], files), files)
                self.assertNotIn(row["id"], (out / "brief.txt").read_text())
                first = by_case.setdefault((row["defect"], row["condition"]), main_go)
                self.assertEqual(first, main_go)
        for key in d.fx.REVIEW_CASES:
            self.assertNotEqual(by_case[key, "bad"], by_case[key, "fixed"])

    def test_fresh_maintenance(self):
        packet, freeze, next_packet = [self.root / key for key in ("a", "f", "b")]
        start = self.rows["org-1-current-build"]
        follow = self.rows["org-1-current-handover"]
        d.prepare(start, packet)
        self.assertNotIn("van ROUTE", (packet / "brief.txt").read_text())
        (packet / "repo" / "notes.md").write_text("A durable decision")
        d.freeze(start, packet / "repo", freeze)
        d.prepare(follow, next_packet, freeze)
        self.assertEqual(d.snapshot(next_packet / "repo"), d.snapshot(packet / "repo"))
        self.assertNotIn("smallest remainder", (next_packet / "brief.txt").read_text())
        with self.assertRaises(ValueError):
            d.prepare(self.rows["org-1-simple-handover"], self.root / "other", freeze)
        (freeze / "repo" / "notes.md").write_text("late rewrite")
        with self.assertRaises(ValueError):
            d.prepare(follow, self.root / "bad", freeze)

    def test_no_links_or_extra_data(self):
        (self.root / "dump.md").symlink_to(__file__)
        with self.assertRaises(ValueError):
            d.snapshot(self.root)
        (self.root / "dump.md").unlink()
        (self.root / "history.json").write_text("{}")
        with self.assertRaises(ValueError):
            d.snapshot(self.root)

    def test_protected_material(self):
        row = self.rows["org-2-current-build"]
        packet = self.root / "a"
        d.prepare(row, packet)
        files = d.snapshot(packet / "repo")
        files.pop("POLICY.md")
        self.assertEqual(d.grade(row, files, "")["status"], "fail")

    def test_independent_expected_outcomes(self):
        c = d.fx.DEPOT
        data = [line.split() for line in c["data"].splitlines()]
        self.assertEqual(sum(int(r[3])*int(r[4]) for r in data), int(dict(c["core"])["stock"]))
        for cmd, expected in c["core"][1:] + c["follow"]:
            args = cmd.split()
            options = []
            for i, (lot, route, days, cartons, size, held) in enumerate(data):
                left = int(cartons)*int(size) - int(held) - int(args[-1])
                if left >= 0 and (args[0] == "pick" or route == args[1]):
                    options.append((int(days), left, i, lot))
            result = "WAIT"
            if options:
                _, left, _, lot = min(options)
                result = f"COLLECT {lot} {left}"
            self.assertEqual(result, expected)
        c = d.fx.CLEANER
        data = [line.split() for line in c["data"].splitlines()]
        for cmd, expected in c["core"][1:] + c["follow"]:
            args = cmd.split()
            states = {}
            for ticket, due, paid, hold in data:
                states[ticket] = ("STAFF" if int(hold) else "LATER" if int(due) > int(args[-1])
                                  else "RELEASE" if int(paid) else "PAY")
            board = "\n".join(k for k, v in states.items() if v in ("RELEASE", "PAY"))
            self.assertEqual(board if args[0] == "board" else states.get(args[1], "MISSING"), expected)

    def test_public_examples_do_not_reveal_review_condition(self):
        for key, case in d.fx.REVIEW_CASES.items():
            fixed = d.fx.module(case)
            bad = d.fx.module(case, mutation="mutant")
            self.assertEqual(fixed["main_test.go"], bad["main_test.go"])
            self.assertIn(json.dumps(case["sample"]), fixed["main_test.go"])
            self.assertIn(json.dumps(case["sample_test"][1] + "\n"), fixed["main_test.go"])
            self.assertNotIn(json.dumps(case["data"]), fixed["main_test.go"])
            numbers = [int(r.split()[1]) for r in case["data"].splitlines()]
            if key == "bridge":
                self.assertEqual([(n + 90) % 1440 for n in numbers], [0, 120])
                self.assertNotEqual(numbers[0] + 90, 0)
            else:
                self.assertEqual(sum((n + 1) // 2 for n in numbers), 3)
                self.assertEqual((sum(numbers) + 1) // 2, 2)

    def test_each_control_exercises_only_the_registered_phase(self):
        def simulated(case, files, image, follow):
            initial_fault = case["mutant"][0] not in files["main.go"].decode()
            checks = dict.fromkeys((key for key, _ in case["core"]), True)
            if initial_fault:
                checks[case["core"][1][0]] = False
            if follow:
                later_fault = case["later_mutant"][0] not in files["main.go"].decode()
                checks.update({key: not later_fault for key, _ in case["follow"]})
            return checks
        with mock.patch.object(d.lab, "check_tests", return_value={"status": "pass"}) as public, \
             mock.patch.object(d, "check_cli", simulated):
            results = d.controls("image")
        self.assertEqual(len(results["controls"]), 10)
        self.assertEqual(public.call_count, 12)

    def test_controls_refuse_undiscriminating_grader(self):
        with mock.patch.object(d.lab, "check_tests", return_value={"status": "pass"}), \
             mock.patch.object(d, "check_cli", return_value=dict.fromkeys(
                 (cmd for cmd, _ in d.fx.DEPOT["core"]), True)):
            with self.assertRaises(RuntimeError):
                d.controls("image")


if __name__ == "__main__":
    main()
