# GitLab issue drafts (BigDFT Suite) — local, not posted

Posting needs the owner's explicit go per issue. The owner knows of no existing
issue these should be merged into (2026-12-01).

| Draft | Title | Severity | Capsule bugs |
|---|---|---|---|
| 01 | CUDA stub dir frozen into bigdftvars.sh | GPU runs fail at start | 12 |
| 02 | SIRIUS in oneapi-cuda-hpc built without ScaLAPACK/MKL/CUDA; fixes | SIRIUS unusable in that chain | 6, 16, 18, 19, 21 |
| 03 | Fake BLAS/ScaLAPACK routines exit with status 0 | silent false success | 20 (+14) |
| 04 | `accel: CUDAGPU` is dead and silently wrong: deprecate | wrong results, no error | 14 |
| 05 | PSolver GPU in periodic BC: constant energy offset | wrong absolute energies | 13 |
| 06 | Harness: text check false pass; Si_pseudo cannot run; no sirius CI | tests do not protect | 15, 17 |
| 07 | (kept outside this capsule: SCF divergence, bug 22) | | |
| 08 | (kept outside this capsule: virtual states, bug 23) | | |
| 09 | (kept outside this capsule: grid-convergence physics issue) | | |

Attachments to offer with the issues:
- 01, 02, 06: addressed by the Suite branch `feat/sirius-oneapi-cuda` (see SUITE-CHANGES.md).

Items for **ContainerXP**, not BigDFT Suite. Report there if wanted:
- bug 1: `g++-16` missing on 26.04;
- bug 3: catalog entry `turing75-core-ci` without `+oneapi` / `SDK_PACKAGES`, and no SYCL check;
- bug 4: the wrappers re-source setvars;
- bug 7: stale Dockerfiles README.

Not filed:
- bug 5: SYCL on CUDA, which the owner already knows about;
- bugs 8 and 10: docs and skills, covered by the docs restructuring proposal;
- bug 9: host setup.
