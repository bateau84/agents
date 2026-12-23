import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recover as r
from eval_profile import JUDGE_SCHEMA


class Recovery(unittest.TestCase):
    def test_source_gate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "readers"
            root.mkdir()
            checks = [dict(name=x, status="pass") for x in ("qualification-treatment-integrity", "nonempty-output")]
            job = dict(run_id="run", classification="non-evidence", deterministic_checks=checks,
                       target=dict(evidence_readiness=dict(status="ready"),
                                   attempts=[dict(failure=None, result=dict(text="saved"))]),
                       judge=dict(attempts=[dict(failure=dict(code="product_no_route"))]))
            def write():
                key = r.digest(json.dumps(job, sort_keys=True, separators=(",", ":")).encode())
                (root / "job").write_text(json.dumps(dict(job, artifact_evidence_id=key)))
                return dict(relative_path="job", evidence_id=key)
            ref = write()
            self.assertEqual(r.retained(root, "run", ref), "saved")
            job["classification"] = "fail"
            with self.assertRaises(ValueError):
                r.retained(root, "run", write())
            with self.assertRaises(ValueError):
                r.retained(root, "run", ref)
            job["classification"] = "non-evidence"
            checks[0]["status"] = "fail"
            with self.assertRaises(ValueError):
                r.retained(root, "run", write())

    def test_resume_keeps_negative_grades(self):
        with tempfile.TemporaryDirectory() as temp:
            cache = Path(temp)
            tasks = {k: (dict(response=k), r.cal.DATA) for k in ("a", "b")}
            records, failed = {}, {}
            calls = []
            def invoke(prompt):
                calls.append(prompt)
                if len(calls) == 2:
                    return None, {"status": "invocation-failed"}
                grade = dict(schema=JUDGE_SCHEMA, passed=False, violations=[], trap_observed=False,
                             trap_evidence="none", summary="missing", expectations=[
                                 dict(id=f"E{i}", met=False, evidence="missing") for i in range(1, 6)])
                return json.dumps(grade), dict(status="available", model=r.MODEL, image=r.IMAGE, reasoning="medium",
                                               prompt_sha256=r.digest(prompt.encode()))
            r.resume(cache, tasks, records, failed, invoke)
            self.assertEqual(list(failed), ["b"])
            saved = r.saved(cache, tasks)
            self.assertEqual(list(saved), ["a"])
            r.resume(cache, tasks, saved, {}, invoke)
            self.assertEqual(len(calls), 3)
            self.assertEqual(len(r.saved(cache, tasks)), 2)
            saved["a"]["assessment"]["classification"] = "pass"
            (cache / "a.json").write_text(json.dumps(saved["a"]))
            with self.assertRaisesRegex(ValueError, "inconsistent"):
                r.saved(cache, tasks)


if __name__ == "__main__":
    unittest.main()
