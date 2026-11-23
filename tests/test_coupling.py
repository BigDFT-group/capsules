import json, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFS = ("2CzPN_4", "2CzPN_6", "2CzPN_rigid3")

class TestCouplingEvidence(unittest.TestCase):
    def test_inputs(self):
        syms = ("H", "C", "N", "O", "F")
        for c in CONFS:
            atoms = [l for l in (ROOT / f"inputs/{c}.xyz").read_text().splitlines()
                     if l.split() and l.split()[0] in syms]
            self.assertEqual(len(atoms), 54)
    def test_freqs(self):
        for c in CONFS:
            f = json.loads((ROOT / f"evidence/{c}_freqs.json").read_text())
            self.assertEqual(len(f["freq_wavenumber_cm-1"]), 156)
            self.assertTrue(all(x >= 0 for x in f["freq_wavenumber_cm-1"]))
    def test_modegrad(self):
        for c in CONFS:
            d = json.loads((ROOT / f"evidence/{c}_modegrad.json").read_text())
            self.assertEqual(d["n_modes_evaluated"], len(d["modes"]))
            for m in d["modes"]:
                self.assertTrue(isinstance(m["V"], (int, float)))
    def test_band_structure(self):
        b = json.loads((ROOT / "evidence/band_summary.json").read_text())
        tot = {r["conformer"]: r["total_absV"] for r in b["rows"]}
        self.assertGreater(tot["2CzPN_4"], tot["2CzPN_6"])
        self.assertGreater(tot["2CzPN_6"], tot["2CzPN_rigid3"])

if __name__ == "__main__":
    unittest.main()
