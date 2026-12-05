import unittest
from adapter_dispatch import Dispatch

class DispatchTests(unittest.TestCase):
    def test_fixture_specific(self):
        d=Dispatch()
        d.register("a.json","same",lambda x:x+1)
        d.register("b.json","same",lambda x:x*2)
        self.assertEqual(d.evaluate("same",3,"a.json"),4)
        self.assertEqual(d.evaluate("same",3,"b.json"),6)
    def test_unsupported(self):
        with self.assertRaises(NotImplementedError):
            Dispatch().evaluate("missing",{},"a.json")
    def test_duplicate(self):
        d=Dispatch()
        d.register("a","b",lambda x:x)
        with self.assertRaises(ValueError):
            d.register("a","b",lambda x:x)
    def test_noncallable(self):
        with self.assertRaises(TypeError):
            Dispatch().register("a","b",42)
    def test_coverage(self):
        d=Dispatch()
        d.register("z","x",lambda x:x)
        d.register("a","y",lambda x:x)
        self.assertEqual(d.coverage(),[("a","y"),("z","x")])
    def test_engine_exception(self):
        def fail(x): raise RuntimeError("engine failure")
        d=Dispatch()
        d.register("a","b",fail)
        with self.assertRaises(RuntimeError):
            d.evaluate("b",None,"a")
if __name__=="__main__":
    unittest.main()
