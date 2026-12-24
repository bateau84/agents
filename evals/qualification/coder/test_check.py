import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import prepare


class Reports(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "share").mkdir()
        share = self.root / "share"
        (share / "coder.md").write_text("role")
        for name in ("software-engineering", "golang-testing", "golang-common-practice"):
            path = share / "skills" / name
            path.mkdir(parents=True)
            (path / "SKILL.md").write_text(f"---\nname: {name}\n---\nbody-{name}")
        prepare.prepare(share, "guided", 1)
        panel = json.loads((share / "panel.json").read_text())
        self.report = self.root / "sample-report-abc"
        self.report.mkdir()
        for name in ("results.md", "provenance.json", "private.txt"):
            (self.report / name).write_text("fixture")
        (self.report / "provenance.json").write_text(json.dumps(
            {"cases": [{"supplemental_sha256": panel["source_sha256"]["golang-testing"]}]}))
        self.rows = [dict(role_sha256=panel["role_sha256"],
                          skill_sha256=panel["source_sha256"]["golang-common-practice"], iteration=1, treatment=t, classification="fail", response="source",
                          source={"evidence_id": "id-" + t})
                     for t in sorted(check.CELLS)]

    def collect(self):
        (self.report / "matrix-answers.json").write_text(json.dumps(self.rows))
        return check.collect("sample", self.root)

    @patch.object(check, "execute", return_value="passed")
    def test_grade_stays_separate(self, execute):
        self.assertTrue(self.collect())
        self.assertEqual(execute.call_count, 8)
        out = self.root / "share/sample"
        self.assertFalse((out / "private.txt").exists())
        self.assertIn("judge fail. Go check passed", (out / "observations.md").read_text())

    def ungrade(self, message, change=lambda record: None, tamper=lambda record: None):
        """Drop one grade as the report does, leaving the answer in the private record."""
        row = self.rows[0]
        row.pop("response", None)
        row["classification"] = "non-evidence"
        record = dict(
            deterministic_checks=[{"name": name, "status": "pass"}
                                  for name in ("matrix-treatment-integrity", "nonempty-output")],
            target={"evidence_readiness": {"status": "ready"}, "attempts": [
                {"failure": None, "result": {"text": "private answer é", "exit_code": 0}}]},
            judge={"contract_failure": {"message": message}})
        change(record)
        data = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        record["artifact_evidence_id"] = hashlib.sha256(data.encode()).hexdigest()
        row["source"]["evidence_id"] = record["artifact_evidence_id"]
        tamper(record)
        job = self.root / "sample/jobs" / f"case-matrix-{row['treatment']}-0"
        job.mkdir(parents=True, exist_ok=True)
        (job / "iteration-1.json").write_text(json.dumps(record))

    def observations(self):
        return (self.root / "share/sample/observations.md").read_text()

    @patch.object(check, "execute", return_value="passed")
    def test_abstention_keeps_the_answer_and_completes(self, execute):
        self.ungrade("JudgeAbstention: judge abstained: missing-input")
        self.assertTrue(self.collect())
        self.assertEqual(execute.call_count, 8)
        execute.assert_any_call("private answer é".encode())
        self.assertIn("judge abstained (missing-input). No grade.", self.observations())
        kept, = json.loads((self.root / "share/sample/recovered-answers.json").read_text())
        self.assertEqual((kept["treatment"], kept["response"]), ("A", "private answer é"))

    @patch.object(check, "execute", return_value="passed")
    def test_broken_judge_is_incomplete_but_keeps_the_answer(self, execute):
        self.ungrade("ValueError: judge must return exact judgment/v1 object")
        self.assertFalse(self.collect())
        self.assertEqual(execute.call_count, 8)
        self.assertIn("judge result missing. No grade.", self.observations())

    @patch.object(check, "execute", return_value="passed")
    def test_failed_target_is_incomplete(self, execute):
        self.ungrade("", lambda r: r["target"]["attempts"][0].update(failure={"code": "provider"}))
        self.assertFalse(self.collect())
        self.assertEqual(execute.call_count, 7)
        self.assertIn("no valid answer. No behavioral comparison.", self.observations())

    @patch.object(check, "execute", return_value="passed")
    def test_unrelated_private_record_is_not_used(self, execute):
        self.ungrade("JudgeAbstention: judge abstained: missing-input")
        self.rows[0]["source"]["evidence_id"] = "other"
        self.assertFalse(self.collect())
        self.assertEqual(execute.call_count, 7)
        self.assertIn("no matching private record", self.observations())

    @patch.object(check, "execute", return_value="passed")
    def test_altered_private_record_is_not_used(self, execute):
        self.ungrade("JudgeAbstention: judge abstained: missing-input",
                     tamper=lambda r: r["target"]["attempts"][0]["result"].update(text="altered"))
        self.assertFalse(self.collect())
        self.assertEqual(execute.call_count, 7)
        self.assertIn("no matching private record", self.observations())

    def test_each_guard_rejects_an_invalid_answer(self):
        def attempt(record):
            return record["target"]["attempts"][0]
        for name, change in [
            ("empty answer", lambda r: attempt(r)["result"].update(text="   ")),
            ("missing integrity", lambda r: r["deterministic_checks"].pop(0)),
            ("missing output check", lambda r: r["deterministic_checks"].pop(1)),
            ("evidence not ready", lambda r: r["target"]["evidence_readiness"].update(status="incomplete")),
            ("deterministic check", lambda r: r["deterministic_checks"].append({"status": "non-evidence"})),
            ("exit code", lambda r: attempt(r)["result"].update(exit_code=1)),
            ("target failure", lambda r: attempt(r).update(failure={"code": "provider"})),
            ("second attempt", lambda r: r["target"]["attempts"].append(attempt(r))),
        ]:
            with self.subTest(name):
                self.ungrade("JudgeAbstention: judge abstained: missing-input", change)
                self.assertEqual(check.ungraded(self.root / "sample", self.rows[0]),
                                 ("no valid answer", False, None))

    @patch.object(check, "execute", return_value="build-failure")
    def test_defective_answers_do_not_stop_the_job(self, execute):
        self.assertTrue(self.collect())

    @patch.object(check, "execute", return_value="inconclusive")
    def test_infrastructure_fault_is_incomplete(self, execute):
        self.assertFalse(self.collect())

    @patch.object(check, "execute", return_value="passed")
    def test_three_repetitions_and_disclosure(self, execute):
        share = self.root / "share"
        self.assertIn("body-software-engineering", (share / "sample.json").read_text())
        prepare.prepare(share, "control", 3)
        self.assertNotIn("body-software-engineering", (share / "sample.json").read_text())
        self.rows = [dict(r, iteration=i) for i in (1, 2, 3) for r in self.rows]
        self.rows[0]["response"] = "BLOCKED: missing guidance"
        self.assertTrue(self.collect())
        self.assertEqual(execute.call_count, 23)

    def test_wrong_role(self):
        self.rows[0]["role_sha256"] = "different"
        with self.assertRaises(ValueError):
            self.collect()

    def test_duplicate(self):
        self.rows[0] = self.rows[1]
        with self.assertRaises(ValueError):
            self.collect()


class Panels(unittest.TestCase):
    def test_reject_duplicate_or_empty_before_live_preflight(self):
        for selection in ("guided guided", "", "control guided", "invalid"):
            with self.subTest(selection=selection):
                run = subprocess.run(["bash", str(check.HERE / "overnight.sh")],
                                     env={"PANELS": selection}, capture_output=True)
                self.assertEqual(run.returncode, 2)
                self.assertIn(b"Select guided", run.stderr)


class Rubric(unittest.TestCase):
    def test_declarations_are_named_because_the_judge_never_sees_the_task(self):
        case, = json.loads((check.SAMPLE / "case.json").read_text())["cases"]
        for declaration in ("package sample", "type Attempt struct { ID string; Published bool }",
                            "func Recent(history []Attempt, limit int) []string"):
            self.assertIn(declaration, case["expectations"][0])


ORACLE = "--- PASS: TestReportDeskOracle (0.00s)\n    --- PASS: TestReportDeskOracle/empty (0.00s)\n"


class ContainerScript(unittest.TestCase):
    @patch.dict(check.os.environ, GO_IMAGE_ID="image")
    def test_execute_accepts_only_known_labels_from_a_healthy_container(self):
        labels = ("passed", "no-submitted-tests", "failed-retry", "oracle-failure",
                  "test-failure", "build-failure", "timeout", "run-failure")
        for code, output, expected in [
            *((0, label, label) for label in labels),
            (0, "inconclusive", "inconclusive"), (0, "unknown", "inconclusive"), (0, "", "inconclusive"),
            (125, "passed", "inconclusive"),
        ]:
            done = subprocess.CompletedProcess([], code, stdout=output.encode() + b"\n")
            with self.subTest(code=code, output=output), patch.object(check.subprocess, "run", return_value=done):
                self.assertEqual(check.execute(b"source"), expected)

    def test_module_is_built_outside_the_temp_root(self):
        lines = check.SCRIPT.split("\n")
        self.assertLess(lines.index("cd /tmp/work"), next(i for i, x in enumerate(lines) if "go.mod" in x))
        self.assertNotIn("cd /tmp", lines)

    def test_classification(self):
        # Log excerpts from go1.25 in the pinned container.
        for name, rc, log, expected in [
            ("own test", 0, ORACLE + "--- PASS: TestRecent (0.00s)\nPASS\nok  \treportdesk\t0.002s", "passed"),
            ("NUL output", 0, ORACLE + "\0\n--- PASS: TestRecent (0.00s)\nPASS\nok  \treportdesk\t0.002s", "passed"),
            ("NUL before failure", 1, "\0\n--- FAIL: TestRecent (0.00s)\nFAIL\treportdesk\t0.002s", "test-failure"),
            ("passing example only", 0, ORACLE + "--- PASS: ExampleRecent (0.00s)", "no-submitted-tests"),
            ("similar name", 0, ORACLE + "--- PASS: TestReportDeskOracleEdge (0.00s)", "passed"),
            ("no test", 0, ORACLE + "PASS\nok  \treportdesk\t0.002s", "no-submitted-tests"),
            ("skipped", 0, ORACLE + "--- SKIP: TestX (0.00s)\nPASS\nok  \treportdesk\t0.001s", "no-submitted-tests"),
            ("late import", 1, "# reportdesk\nsolution_test.go:39:1: imports must appear before other declarations\n"
             "FAIL\treportdesk [setup failed]\nFAIL", "build-failure"),
            ("fence", 1, "# reportdesk\nsolution_test.go:1:1: expected 'package', found ``\n"
             "FAIL\treportdesk [setup failed]\nFAIL", "build-failure"),
            ("testify", 1, "# reportdesk\nsolution_test.go:6:2: no required module provides package "
             "github.com/stretchr/testify/assert; to add it:\nFAIL\treportdesk [setup failed]\nFAIL", "build-failure"),
            ("missing function", 1, "# reportdesk [reportdesk.test]\n./oracle_test.go:36:11: undefined: Recent\n"
             "FAIL\treportdesk [build failed]\nFAIL", "build-failure"),
            ("hang", 1, "panic: test timed out after 10s\n\trunning tests:\n\t\tTestX (10s)\n"
             "FAIL\treportdesk\t10.013s\nFAIL", "timeout"),
            ("exit", 1, ORACLE + "=== RUN   TestX\nFAIL\treportdesk\t0.001s\nFAIL", "run-failure"),
            ("memory", 1, ORACLE + "=== RUN   TestX\nsignal: killed\nFAIL\treportdesk\t8.406s\nFAIL", "run-failure"),
            ("mentions fork/exec", 1, ORACLE + "note: fork/exec failed\nFAIL\treportdesk\t0.001s\nFAIL", "run-failure"),
            ("empty TestMain", 0, "ok  \treportdesk\t0.001s", "run-failure"),
            ("killed compiler", 1, "# reportdesk\ncompile: signal: killed\nFAIL\treportdesk [build failed]\nFAIL",
             "inconclusive"),
            ("no exec", 1, "fork/exec /tmp/go-build1/b001/reportdesk.test: permission denied\n"
             "FAIL\treportdesk\t0.000s\nFAIL", "inconclusive"),
            ("no module", 1, "go: go.mod file not found in current directory or any parent directory", "inconclusive"),
        ]:
            with self.subTest(name), tempfile.TemporaryDirectory() as temp:
                (Path(temp) / "log").write_text(log + "\n")
                out = subprocess.run(["sh", "-euc", f"rc={rc}\n" + check.CLASSIFY], cwd=temp,
                                     capture_output=True, text=True, check=True).stdout.strip()
                self.assertEqual(out, expected)


if __name__ == "__main__":
    unittest.main()
