import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

RUNNER = pathlib.Path(__file__).with_name("run_regression.py")

class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.fixture = self.root / "batch-test.json"
        self.report = self.root / "report.json"
        self.adapter = self.root / "adapter.py"
        self.data = {"schemaVersion":1,"counts":{"test":1},"cases":[{"id":"a","category":"test","input":2,"expected":4}]}
        self.write()
    def write(self):
        self.fixture.write_text(json.dumps(self.data), encoding="utf-8")
    def run_cli(self, source=None):
        cmd = [sys.executable,str(RUNNER),"--root",str(self.root),"--report",str(self.report)]
        if source is not None:
            self.adapter.write_text(source,encoding="utf-8")
            cmd += ["--adapter",str(self.adapter)]
        proc = subprocess.run(cmd,capture_output=True,text=True,timeout=15)
        return proc.returncode,json.loads(self.report.read_text(encoding="utf-8"))
    def test_validation_is_not_pass(self):
        code,r=self.run_cli()
        self.assertEqual(code,0)
        self.assertEqual(r["mode"],"validation-only")
        self.assertEqual(r["totals"]["validated_cases"],1)
        self.assertNotIn("passed",r["totals"])
    def test_adapter_pass(self):
        code,r=self.run_cli("def evaluate(category, value, fixture_name): return value * 2")
        self.assertEqual((code,r["totals"]["passed"]),(0,1))
    def test_adapter_fail(self):
        code,r=self.run_cli("def evaluate(*args): return 5")
        self.assertEqual((code,r["totals"]["failed"]),(1,1))
    def test_unsupported(self):
        code,r=self.run_cli("def evaluate(*args): raise NotImplementedError()")
        self.assertEqual((code,r["totals"]["unsupported"]),(2,1))
    def test_adapter_error(self):
        code,r=self.run_cli("def evaluate(*args): raise RuntimeError('engine error')")
        self.assertEqual((code,r["totals"]["error"]),(1,1))
    def test_duplicate_ids(self):
        self.data["cases"] *= 2
        self.data["counts"]["test"]=2
        self.write()
        code,r=self.run_cli()
        self.assertEqual((code,r["totals"]["invalid_files"]),(1,1))
    def test_bad_counts(self):
        self.data["counts"]["test"]=2
        self.write()
        code,r=self.run_cli()
        self.assertEqual((code,r["totals"]["invalid_files"]),(1,1))
    def test_nonfinite(self):
        self.data["cases"][0]["expected"]=float("nan")
        self.write()
        code,r=self.run_cli()
        self.assertEqual((code,r["totals"]["invalid_files"]),(1,1))
    def test_bool_not_number(self):
        code,r=self.run_cli("def evaluate(*args): return True")
        self.assertEqual((code,r["totals"]["failed"]),(1,1))
    def test_tolerance(self):
        code,r=self.run_cli("def evaluate(*args): return 4.0000000001")
        self.assertEqual((code,r["totals"]["passed"]),(0,1))
    def test_nested_path(self):
        self.data["cases"][0]["expected"]={"rgba":[0,1,2,3]}
        self.write()
        code,r=self.run_cli("def evaluate(*args): return {'rgba':[0,1,9,3]}")
        self.assertEqual(code,1)
        self.assertIn("$.rgba[2]",r["details"][0]["error"])

if __name__ == "__main__":
    unittest.main()
