import sys
import unittest
from native_bridge import NativeBridge

class BridgeTests(unittest.TestCase):
    def bridge(self,source,timeout=5):
        return NativeBridge([sys.executable,"-c",source],timeout)
    def test_roundtrip(self):
        b=self.bridge("import json,sys; r=json.load(sys.stdin); print(json.dumps({'status':'ok','actual':[r['fixture'],r['category'],r['input']]}))")
        self.assertEqual(b.evaluate("brush",{"x":2},"a.json"),["a.json","brush",{"x":2}])
    def test_unsupported(self):
        with self.assertRaises(NotImplementedError):
            self.bridge("print('{\"status\":\"unsupported\"}')").evaluate("a",{},"b")
    def test_invalid_json(self):
        with self.assertRaisesRegex(RuntimeError,"invalid native engine JSON"):
            self.bridge("print('not json')").evaluate("a",{},"b")
    def test_nonzero_exit(self):
        with self.assertRaisesRegex(RuntimeError,"exit 3"):
            self.bridge("raise SystemExit(3)").evaluate("a",{},"b")
    def test_timeout(self):
        with self.assertRaisesRegex(RuntimeError,"timeout"):
            self.bridge("import time; time.sleep(3)",.1).evaluate("a",{},"b")
    def test_missing_actual(self):
        with self.assertRaisesRegex(RuntimeError,"missing actual"):
            self.bridge("print('{\"status\":\"ok\"}')").evaluate("a",{},"b")
    def test_engine_error(self):
        with self.assertRaisesRegex(RuntimeError,"render failed"):
            self.bridge("print('{\"status\":\"error\",\"message\":\"render failed\"}')").evaluate("a",{},"b")
if __name__=="__main__":
    unittest.main()
