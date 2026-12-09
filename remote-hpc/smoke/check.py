# SPDX-License-Identifier: Apache-2.0
"""Check that the H2 smoke finished and that the client stack can parse it."""
import argparse
import math
from pathlib import Path

from BigDFT.Logfiles import Logfile
from Bio.PDB import PDBParser
from ase import Atoms

import futile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("log", nargs="?", type=Path, default=Path("log.yaml"))
log_path = parser.parse_args().log
energy = float(Logfile(str(log_path)).energy)
if not (math.isfinite(energy) and -2.0 < energy < -0.5):
    raise SystemExit(f"Unexpected H2 electronic-structure energy: {energy} Ha")
assert len(Atoms("H2")) == 2 and PDBParser is not None and futile is not None
print(f"H2 smoke passed: {energy:.12f} Ha. PyBigDFT, Futile, ASE and Bio.PDB available.")
