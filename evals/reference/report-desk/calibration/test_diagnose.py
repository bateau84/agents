import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from contextlib import redirect_stdout
from hashlib import sha256

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnose import inspect, reason


class Diagnose(unittest.TestCase):
    def test_private_error(self):
        event = {"type": "error", "error": {"type": "provider.no-route", "message": "sensitive"}}
        self.assertEqual(reason({"failure": {"code": "product_error"},
                                 "result": {"stdout": json.dumps(event)}}), "model unavailable")

    def test_verified_jobs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = root / "bus-board-sample/matrix"
            store.mkdir(parents=True)
            (store / ".eval-run-owner.json").write_text('{"run_id":"fixture"}')
            refs = []
            for i in range(8):
                job = dict(run_id="fixture", case=i, deterministic_checks=[],
                           target=dict(attempts=[dict(result=dict(text="private"))],
                                       evidence_readiness=dict(status="ready")),
                           judge=dict(attempts=[dict(failure=dict(code="product_error"))]))
                identity = sha256(json.dumps(job, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
                refs.append(dict(evidence_id=identity))
                path = store / f"jobs/case-{i}/iteration-1.json"
                path.parent.mkdir(parents=True)
                path.write_text(json.dumps(dict(job, artifact_evidence_id=identity)))
            raw = io.BytesIO()
            with tarfile.open(fileobj=raw, mode="w:gz") as t:
                doc = json.dumps(dict(source_run="fixture", cases=[dict(source_artifacts=refs)])).encode()
                info = tarfile.TarInfo("matrix-report/provenance.json")
                info.size = len(doc)
                t.addfile(info, io.BytesIO(doc))
            with redirect_stdout(io.StringIO()) as output:
                self.assertTrue(inspect(root, "bus", raw.getvalue()))
            self.assertIn("target returned, judge product_error", output.getvalue())
            self.assertNotIn("private", output.getvalue())
            path.write_text(path.read_text().replace("private", "modified"))
            with self.assertRaises(ValueError):
                inspect(root, "bus", raw.getvalue())


if __name__ == "__main__":
    unittest.main()
