# CheSS/futile fake BLAS/ScaLAPACK routines exit with status 0 ("stop 'FAKE ...'") — silent false success

**Environment.** bigdft-suite devel `1cafd12b7`, ContainerXP SDK image `oneapi-2026.1-ubuntu26-cuda13.3`, rcfile `oneapi-cuda-hpc.rc` (BLACKWELL120), oneAPI 2026.1 + Intel MPI 2021.18, CUDA 13.3, RTX 50xx (sm_120). Full logs and scripts: bigdft-install capsule (local, not yet published).

**Problem.**
- CheSS `sparsematrix/blacs_fake.f90` (compiled when no ScaLAPACK is detected) and futile `wrappers/cublas_fake.f90` (always compiled) implement the missing routines as `stop 'FAKE DESCINIT'`, `stop 'FAKE DGEMM'`, etc.
- A Fortran `stop` with a message exits with status **0**, and the message goes to stderr.
- Observed: a BigDFT+SIRIUS run printed "FAKE DESCINIT" and exited 0 without computing anything. A test that only checks the exit status, or only stdout, passes.

**Proposed fix.**
- Use `error stop` (or `call f_err_throw` / `abort`) in all fake routines.
- Detect MKL ScaLAPACK in `linalg.m4`, so fakes are not compiled when real ScaLAPACK is in `--with-ext-linalg`.
- Never link fakes together with the real library.

(capsule bug 20; the cuBLAS fakes are reached through `accel: CUDAGPU`, see the CUDAGPU issue)
