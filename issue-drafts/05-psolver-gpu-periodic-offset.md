# PSolver GPU (CUDA and Kokkos) in periodic BC: constant total-energy offset vs CPU when used from BigDFT

**Environment.** bigdft-suite devel `1cafd12b7`, ContainerXP SDK image `oneapi-2026.1-ubuntu26-cuda13.3`, rcfile `oneapi-cuda-hpc.rc` (BLACKWELL120), oneAPI 2026.1 + Intel MPI 2021.18, CUDA 13.3, RTX 50xx (sm_120). Full logs and scripts: bigdft-install capsule (local, not yet published).

**Observation.** Si8 periodic cell (`tests/DFT/cubic/GPU` input, `perf: accel: NO`) with `psolver: setup: accel: KOKKOSGPU` or `CUDA`:
- the SCF trajectory is identical to CPU (same gnrm and D at all 9 iterations);
- EKS is shifted by a constant -2.3322908375 Ha: CPU gives -31.3456915821, GPU gives -33.6779824196;
- Kokkos and CUDA agree to all digits.

Controls:
- CPU with an explicit `psolver: setup: accel: none` block gives the CPU value.
- Free BC (N2): CPU and GPU agree to 1.4e-14 Ha. The offset is therefore specific to periodic BC.
- The offset is -0.0729 Ha per electron, which points to a different G=0 / average-potential convention in the GPU kernels.

PSolver's own regressions (PS_Basics_ortho, Fock) pass on all backends, so they do not cover this term.

**Proposed fix.**
- Compare the zero-mode handling of the GPU kernels with the CPU solver.
- Add a PSolver regression on the energy and on the potential average in periodic BC, and a BigDFT CPU-vs-GPU-PSolver energy test.

(capsule bug 13)
