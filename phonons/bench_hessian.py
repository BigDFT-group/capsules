#!/usr/bin/env python3
"""Hessian benchmark: time SCF and analytic Hessian separately across
molecule sizes and thread counts. One node, thread count set in-script.

Usage: bench_hessian.py  (embedded plan)
Writes: bench_hessian.json + prints one line per point.
"""
import json, time

import numpy as np
from pyscf import dft, gto, lib
from pyscf.hessian.rks import Hessian as RksHessian

SYMS = ("H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne",
        "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar")

def load_xyz(path):
    lines = open(path).read().splitlines()
    return "\n".join(l for l in lines if l.split()
                     and l.split()[0].capitalize() in SYMS)

def bench_one(atom_str, label, threads, results):
    lib.num_threads(threads)
    mol = gto.M(atom=atom_str, basis="def2-svp", charge=0, spin=0, verbose=0)
    mol.max_memory = 12000
    mf = dft.RKS(mol).density_fit()
    mf.xc = "pbe"
    mf.grids.level = 4
    mf.conv_tol = 1e-10
    t0 = time.perf_counter()
    mf.kernel()
    t1 = time.perf_counter()
    RksHessian(mf).kernel()
    t2 = time.perf_counter()
    rec = {"label": label, "natm": mol.natm, "nao": mol.nao_nr(),
           "threads": threads,
           "t_scf": round(t1 - t0, 1), "t_hess": round(t2 - t1, 1)}
    results.append(rec)
    print(f"{label:14s} nao={mol.nao_nr():4d} thr={threads:3d} "
          f"scf={rec['t_scf']:8.1f}s  hess={rec['t_hess']:9.1f}s", flush=True)

def main():
    results = []
    mols = {
        "ethylene":  load_xyz("ethylene_experimental_d2h.xyz"),
        "acetone":   load_xyz("acetone_t300_000001.xyz"),
        "benzene":   load_xyz("benzene_experimental_d6h.xyz"),
        "naphthalene": load_xyz("naphthalene_cccbdb_experimental.xyz"),
    }
    small_threads = [8, 16, 32, 64]
    for label in ["ethylene", "acetone", "benzene"]:
        for thr in small_threads:
            bench_one(mols[label], label, thr, results)
    for thr in [8, 16, 32, 48, 64, 96]:
        bench_one(mols["naphthalene"], "naphthalene", thr, results)
    with open("bench_hessian.json", "w") as fh:
        json.dump(results, fh, indent=1)
    print("wrote bench_hessian.json", flush=True)

if __name__ == "__main__":
    main()
