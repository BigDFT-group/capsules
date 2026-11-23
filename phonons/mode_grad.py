#!/usr/bin/env python3
"""Mode-resolved excited-state DRIVING FORCE V_nu = dE_S1/dQ_nu at the
input geometry, via two symmetric single-point TDDFT-RPA energies per
normal mode (central FD along mass-weighted normal coordinates).

This is the cheap, robust route to linear vibronic coupling for systems
where PySCF's analytic response-gradient Krylov fails (verified on all
three 2CzPN conformers for RPA and TDA, 2026-11-02/03).

UNITS (verified):
  atom_coords() in bohr; string input parsed as ANGSTROM (BOHR2ANG).
  L saved by vib_run = M^{-1/2}e: displacement x = L * dQ with dQ in
  (sqrt(amu) * bohr). Step: dQ_nu chosen so max atom displacement =
  0.010 angstrom. Central difference | 2 points per mode.

Outputs per mode: nu, dQ, V_nu [Eh/(sqrt(amu) bohr)], lambda [Ha],
S [dimensionless]. Only modes with nu < CUTOFF are evaluated (default
600 cm-1: the coupling-relevant soft/mid band).

Usage: mode_grad.py <xyz> <label> [cutoff_cm-1]
Writes: <label>_modegrad.json
"""
import json, os, pathlib, sys, time

import numpy as np
from pyscf import dft, gto, lib, tddft

lib.num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
BOHR2ANG = 0.529177210903
MAX_DISP_ANG = 0.010
SYMS = ("H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne")

def load_xyz_str(path):
    lines = pathlib.Path(path).read_text().splitlines()
    return "\n".join(l for l in lines if l.split()
                     and l.split()[0].capitalize() in SYMS)

def make_mol(coords_bohr, syms):
    lines = [f"{s} {x:.10f} {y:.10f} {z:.10f}"
             for s, (x, y, z) in zip(syms, coords_bohr * BOHR2ANG)]
    m = gto.M(atom="\n".join(lines), basis="def2-svp", charge=0, spin=0,
              verbose=0)
    m.max_memory = 12000
    return m

def rpa_s1(mol, use_df=True):
    mf = dft.RKS(mol).density_fit() if use_df else dft.RKS(mol)
    mf.xc = "pbe"
    mf.grids.level = 4
    mf.conv_tol = 1e-9
    mf.max_cycle = 100
    mf.kernel()
    assert mf.converged, "SCF not converged"
    td = tddft.TDDFT(mf)
    td.nstates = 1
    td.kernel()
    assert td.converged[0]
    return float(td.e_tot[0]), mf, td

def main():
    xyz, label = sys.argv[1], sys.argv[2]
    cutoff = float(sys.argv[3]) if len(sys.argv) > 3 else 600.0
    HERE = pathlib.Path(__file__).parent
    atom_str = load_xyz_str(xyz)
    mol0 = gto.M(atom=atom_str, basis="def2-svp", charge=0, spin=0,
                 verbose=0)
    mol0.max_memory = 12000
    xyz0 = mol0.atom_coords()                       # bohr
    syms = [a[0] for a in mol0._atom]
    fq = json.loads((HERE / label / "freqs.json").read_text())
    nu = np.array(fq["freq_wavenumber_cm-1"])
    L = np.load(HERE / label / "norm_modes.npy")     # (n_modes, natm, 3)

    t0 = time.perf_counter()
    e1_base, mf0, _ = rpa_s1(mol0)
    e0 = mf0.e_tot
    print(f"base S1 (RPA/exact-ERI) = {(e1_base - e0) * 27.211386245988:.4f} eV",
          flush=True)

    sel = nu < cutoff
    ids = np.where(sel)[0]
    # chunk slicing for parallel jobs: argv[4]=chunk_index argv[5]=n_chunks
    if len(sys.argv) > 5:
        ci, nc = int(sys.argv[4]), int(sys.argv[5])
        ids = ids[ci::nc]
        label_out = f"{label}_chunk{ci}of{nc}"
    else:
        label_out = label
    out_modes = []
    for j, m in enumerate(ids):
        Lm = L[m]
        maxdisp = np.abs(Lm).max()                # |L| max per-atom comp (bohr/sqrt(amu))
        dQ = (MAX_DISP_ANG / BOHR2ANG) / maxdisp  # sqrt(amu) bohr
        eplus, _, _  = rpa_s1(make_mol(xyz0 + dQ * Lm, syms))
        eminus, _, _ = rpa_s1(make_mol(xyz0 - dQ * Lm, syms))
        V = (eplus - eminus) / (2.0 * dQ)          # Eh/(sqrt(amu) bohr)
        w = nu[m] / 219474.6313705                 # Ha
        lam = V ** 2 / (2 * w ** 2) if w > 0 else float("nan")
        S = V ** 2 / (2 * w ** 3) if w > 0 else float("nan")
        out_modes.append({"nu_cm-1": float(nu[m]), "dQ": float(dQ),
                          "V": float(V), "lambda_Ha": float(lam),
                          "S": float(S),
                          "Eplus": eplus, "Eminus": eminus})
        print(f"[{j+1}/{len(ids)}] nu={nu[m]:8.2f}  V={V:+.4e}  "
              f"lam={lam:9.2e}  ({time.perf_counter()-t0:.0f}s)", flush=True)

    lam_arr = np.array([m["lambda_Ha"] for m in out_modes])
    nu_arr = np.array([m["nu_cm-1"] for m in out_modes])
    res = {
        "label": label_out,
        "method": ("RPA(TDDFT)/PBE def2-SVP density-fitted, central FD "
                   "along mass-weighted normal modes; max atom disp 0.010 A"),
        "e_s1_ev": float((e1_base - e0) * 27.211386245988),
        "e_ground_ha": float(e0),
        "n_modes_evaluated": len(out_modes),
        "cutoff_cm-1": cutoff,
        "modes": out_modes,
        "lambda_tot_Ha": float(np.nansum(lam_arr)),
        "lambda_below50_Ha": float(np.nansum(lam_arr[nu_arr < 50])),
        "lambda_50_600_Ha": float(np.nansum(lam_arr[nu_arr >= 50])),
    }
    (HERE / f"{label_out}.json").write_text(json.dumps(res, indent=1))
    print(f"[{label_out}] lam={res['lambda_tot_Ha']*27.2114e3:.2f} meV "
          f"modes={len(out_modes)}  wall={time.perf_counter()-t0:.0f}s",
          flush=True)

if __name__ == "__main__":
    main()
