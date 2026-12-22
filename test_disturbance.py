import json
from pathlib import Path
import unittest

import disturbance as model


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads(Path(__file__).with_name('example.json').read_text(encoding="utf-8"))

    def test_connectivity(self):
        p = model.analyze(self.sample)["patches"]
        self.assertEqual([len(x["cells"]) for x in p], [3,2,1])
        self.assertAlmostEqual(p[0]["area_ha"],.27)

    def test_recovery_and_mask(self):
        self.assertEqual(model.classify(self.sample["series"]["R"]), "recovery")
        self.assertEqual(model.classify([None]*3), "unknown")

    def test_scale(self):
        with self.assertRaises(ValueError):
            model.classify([[0,0,3,1]]*3)


if __name__ == "__main__":
    unittest.main()
