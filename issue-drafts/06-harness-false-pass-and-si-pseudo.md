# Test harness: text check passes on broken runs; tests/DFT/sirius/Si_pseudo cannot run

**Environment.** bigdft-suite devel `1cafd12b7`, ContainerXP SDK image `oneapi-2026.1-ubuntu26-cuda13.3`, rcfile `oneapi-cuda-hpc.rc` (BLACKWELL120), oneAPI 2026.1 + Intel MPI 2021.18, CUDA 13.3, RTX 50xx (sm_120). Full logs and scripts: bigdft-install capsule (local, not yet published).

1. **Text check gives false passes.**
   - `GPU.check` (fldiff text) reported "Max discrepancy: 0.0 (succeeded)" for a run with NaN energies and zero charge, while `GPU.yaml-check` failed with discrepancy 343.
   - Likewise, a SIRIUS run that reached the CheSS fakes passed the text check: the FAKE message goes to stderr, which the harness does not capture.
   - Only the yaml check caught both.
   - Also, `make X.check` always exits 0. Only `make check` fails, through the `report` target (`report.py`).
   - **Proposal:** fail the text check on NaN or missing values, or rely on yaml checks in CI. Capture stderr. Document that CI must call `make check` (or `X.check report`).
2. **`tests/DFT/sirius/Si_pseudo` cannot run.** Its references are named `Si_pseudo.ref`/`.ref.yaml` instead of `Si_pseudo.out.ref`/`.out.ref.yaml`, so the implicit rule tries to `cp` the source directory ("cp: -r not specified; omitting directory"). **Proposal:** rename the references.
3. No CI job runs `tests/DFT/sirius` today. A proposal with validated references is ready (`Si8-sirius`, plus an opt-in `Si8-siriusgpu` with a `check-gpu` target).

(capsule bugs 15, 17)
