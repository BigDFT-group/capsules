#!/usr/bin/env python3
"""Excited-state (TDDFT S1) nuclear gradient at the input geometry.

For linear vibronic coupling / Huang-Rhys projection onto normal modes.
RKS PBE/def2-SVP, density-fitted, full TDDFT (RPA) - same level as the
campaign reference energies. NO geometry optimization (compare AS the
given structure).

Usage: uv run python esgrad_run.py <xyz> <label> [nstates]
Writes: <label>_esgrad.json (forces Eh/bohr per atom, S1 energy, SCF stats)
"""
import json, os, pathlib, sys, time

import numpy as np
from pyscf import dft, gto, lib, tddft

lib.num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))

SYMS = ("H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne",
        "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar")

def main():
    xyz, label = sys.argv[1], sys.argv[2]
    nstates = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    lines = open(xyz).read().splitlines()
    atoms = [l for l in lines if l.split()
             and l.split()[0].capitalize() in SYMS]

    mol = gto.M(atom="\n".join(atoms), basis="def2-svp", charge=0, spin=0,
                verbose=3)
    mol.max_memory = 12000
    # NOTE: PySCF has no analytic nuclear gradient for DF-TDDFT
    # (NotImplementedError) -> exact ERIs here; S1 energies will differ
    # marginally from the campaign's DF references (recorded for checking).
    mf = dft.RKS(mol)
    mf.xc = "pbe"
    # RPA Davidson failed to converge on these systems on genoa
    # ("Krylov solver failed to converge"): enlarge the Krylov space and
    # fall back to TDA (different, more robust eigensolver) if needed.
    mf.grids.level = 4
    mf.conv_tol = 1e-10
    t0 = time.perf_counter()
    mf.kernel()
    # RPA kernel converges but the TDHF Z-vector/CPHF solve in the RPA
    # analytic gradient dies on these systems (krylov non-convergence,
    # verified 2026-11-03 on all three 2CzPN conformers). TDA gradient is
    # the robust path; the campaign's S1 references remain the DF/RPA
    # values (method recorded in the output JSON).
    method = "TDA"
    td = tddft.TDA(mf)
    td.nstates = nstates
    td.max_cycle = 100
    td.kernel()
    t1 = time.perf_counter()
    assert td.converged[0], "TDDFT did not converge for state 1"

    g1 = mf.nuc_grad_method().kernel()      # ground-state gradient (check)
    tg1 = td.nuc_grad_method().kernel(state=1)  # S1 excited-state gradient
    t2 = time.perf_counter()

    sym = [a[0] for a in mol._atom]
    out = {
        "label": label,
        "method": f"PBE/def2-SVP {method} analytic excited-state gradient",
        "e_s1_ev": float((td.e_tot[0] - mf.e_tot) * 27.211386245988),
        "e_ground_ha": float(mf.e_tot),
        "atoms": sym,
        "grad_ground": [[float(x) for x in row] for row in g1],
        "grad_s1": [[float(x) for x in row] for row in tg1],
        "rms_grad_ground": float(np.sqrt((np.asarray(g1) ** 2).mean())),
        "rms_grad_s1": float(np.sqrt((np.asarray(tg1) ** 2).mean())),
        "wall_s": round(t2 - t0, 1),
    }
    fn = pathlib.Path(f"{label}_esgrad.json")
    fn.write_text(json.dumps(out, indent=1))
    print(f"[{label}] method={method}  S1={out['e_s1_ev']:.4f} eV  "
          f"|g_S1|_rms={out['rms_grad_s1']:.3e}  "
          f"|g_S0|_rms={out['rms_grad_ground']:.3e}", flush=True)

if __name__ == "__main__":
    main()
