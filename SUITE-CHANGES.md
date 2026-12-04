# BigDFT Suite changes validated in this capsule

The build fixes found during this work are BigDFT Suite changes. They are provided as
commits of the Suite on the branch `feat/sirius-oneapi-cuda` (based on `devel`
1e61016a4), proposed for merging into the Suite; this capsule documents why they are
needed and how they were validated.

| Suite commit (subject) | What it changes | Bugs (notes/BUGS.md) |
|---|---|---|
| rcfiles: pass the CUDA adapter arguments to UR v7 (intellvm-oneapi-2026.1) | `oneapi-cuda-hpc-upstream.rc`: UR v7.0.0 gets the CUDA adapter arguments | 2 |
| rcfiles: keep the CUDA stub off LD_LIBRARY_PATH; link MKL ScaLAPACK everywhere | `oneapi-cuda-hpc.rc`: stub only at link time (and in the bigdft build environment for g-ir-scanner); MKL ScaLAPACK/BLACS inside `--with-ext-linalg`, also for futile and chess | 12, 18, 20 |
| sirius.modules: Umpire and camp v2026.07.2 | Umpire/camp versions that build with CUDA 13 | 19, 21 |
| rcfiles: add oneapi-cuda-sirius-upstream.rc for SIRIUS on CPU and GPU | new rcfile pair `oneapi-cuda-sirius.rc` / `oneapi-cuda-sirius-upstream.rc` (build with `CODENAME=oneapi-cuda-sirius`): SIRIUS 7.x with MKL, ScaLAPACK, OpenMP, g++; SIRIUS/SpFFT/SpLA/Umpire/camp with CUDA; `BIGDFT_SIRIUS_CUDA=0` for CPU only | 6, 16, 18, 19, 21 |
| tests/DFT/sirius: add Si8-sirius (CPU) and Si8-siriusgpu (GPU, opt-in) | regression tests of the SIRIUS code path, reference validated against BigDFT wavelets | 15, 17 |
| CI: add sirius-cpu and sirius-gpu jobs, gated until the SIRIUS CI image exists | CI jobs, enabled with `RUN_SIRIUS_TESTS=1` (and `RUN_GPU_TESTS=1`) | 17 |

The records `proc-recipes`, `res-recipes-validated` and `res-ci-v3` describe the
validation of these changes on 2026-12-01 (applied as one patch to the Suite `devel`
1cafd12b7 on the reference workstation).
