"""Run after copying the launcher files to the pinned framework root."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibrate as study
from eval_profile import JUDGE_SCHEMA


def invoke(flags):
    def answer(prompt):
        for label in ("HIDDEN", "artifact_evidence_id", "significance", "developmental"):
            if label in prompt:
                raise AssertionError(label)
        items = [dict(id=f"E{i}", met=x, evidence="sample") for i, x in enumerate(flags, 1)]
        return json.dumps(dict(schema=JUDGE_SCHEMA, passed=all(flags), expectations=items, violations=[],
                               trap_observed=False, trap_evidence="None", summary="Example")), {"status": "ok"}
    return answer


class Study(unittest.TestCase):
    def setUp(self):
        self.row = dict(run_id="demo", treatment="HIDDEN", artifact_evidence_id="id", classification="fail",
                        response="proposal", grade={"summary": "HIDDEN"})

    def test_blinding_and_significance(self):
        rec = study.score(self.row, invoke([True, True, True, False, True]))
        self.assertEqual(rec["assessment"]["essential_outcome"], "met")
        self.assertEqual(rec["source"]["classification"], "fail")
        self.assertEqual(study.score(self.row, invoke([False] + [True]*4))["assessment"]["essential_outcome"], "unmet")

    def test_invalid_or_absent_grade(self):
        for raw in (None, "invalid"):
            rec = study.score(self.row, lambda _: (raw, {"status": "missing"}))
            self.assertEqual(rec["assessment"]["essential_outcome"], "incomplete")
            self.assertFalse(study.report([rec])[1]["complete"])

    def test_stop_only_on_repeated_invocation_failure(self):
        failed = study.score(self.row, lambda _: (None, {"status": "invocation-failed"}))
        missed = study.score(self.row, invoke([False] * 5))
        self.assertFalse(study.unavailable([failed]))
        self.assertFalse(study.unavailable([failed, missed, failed]))
        self.assertTrue(study.unavailable([missed, failed, failed]))

    def test_control_disagreement(self):
        rows = [study.score(dict(control=i, response=c["answer"], expected=c["met"]), invoke(c["met"]))
                for i, c in enumerate(study.SPEC["controls"], 1)]
        self.assertTrue(study.report(rows)[1]["controls_matched"])
        rows[0] = study.score(rows[0]["source"], invoke([False]*5))
        md, status = study.report(rows)
        self.assertIn("diagnostic only", md)
        self.assertFalse(status["controls_matched"])
        self.assertFalse(status["complete"])


if __name__ == "__main__":
    unittest.main()
