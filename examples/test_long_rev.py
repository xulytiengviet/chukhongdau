import json
import unittest
from pathlib import Path
from long_rev import encode, decode, fold, pack, unpack
ROOT = Path(__file__).resolve().parents[1]
GOLD = json.loads((ROOT / "site/reversible/gold.json").read_text(encoding="utf-8"))
class Gold(unittest.TestCase):
    def test_roundtrip(self):
        for v in GOLD["vectors"]:
            with self.subTest(v=v):
                self.assertEqual(encode(v["input"]), v["packet"])
                self.assertEqual(decode(v["packet"]), v["expected"])
                self.assertEqual(fold(v["input"]), v["packet"]["folded"])
                self.assertEqual(unpack(pack(v["input"])), v["expected"])
    def test_bad(self):
        for p in GOLD["malformed"]:
            with self.assertRaises((ValueError, TypeError)):
                decode(p)
        p = pack("má")
        p["patches"] = [[1, "à"]]
        with self.assertRaises(ValueError):
            unpack(p)
        with self.assertRaises(UnicodeError):
            encode("\ud800")
if __name__ == "__main__":
    unittest.main()
