# accel: CUDAGPU is a dead option (no CUDA convolutions are built) and gives wrong results silently — deprecate it

**Environment.** bigdft-suite devel `1cafd12b7`, ContainerXP SDK image `oneapi-2026.1-ubuntu26-cuda13.3`, rcfile `oneapi-cuda-hpc.rc` (BLACKWELL120), oneAPI 2026.1 + Intel MPI 2021.18, CUDA 13.3, RTX 50xx (sm_120). Full logs and scripts: bigdft-install capsule (local, not yet published).

**Observation.**
- Si8 periodic with `perf: accel: CUDAGPU`: the log says "Material acceleration: CUDA" and the process appears on the GPU, yet the total electronic charge is 0.0 from iteration 1, Ekin/Epot are NaN and EKS = Eion.
- No error is printed and the exit status is 0.

**Source inspection.**
- `init_material_acceleration` (`src/initialization.f90`) sets only futile's `GPUblas=.true.` for `iacceleration=1`; the `GPUconv=.true.` line is commented out.
- `src/CUDA/Makefile.am` with `--enable-cuda-gpu` compiles only `commonDef.cpp` and `cudafct.cu` (memory/stream helpers).
  - `precond.cu`, `density.cu`, `anasyn.cu`, `locpot.cu`, `kinetic.cu` and `compress.cu` are EXTRA_DIST only.
  - `binding_s_gpu.c`/`locham.cu` are commented out.
  - `cuobjdump` finds no kernel in `libbigdft-1.so`; all CUDA kernels live in `libPSolver` and `libpsolverkokkos`.
- `GPUblas` routes the futile `linalg.f90` wrappers to `cublas_*`, which only `wrappers/cublas_fake.f90` provides (`stop 'FAKE ...'`, exit 0). The exact path to zero charge was not traced.

**Proposed fix.**
- Deprecate `accel: CUDAGPU`: reject it with an explicit error pointing to `OCLGPU` (convolutions) and `psolver: setup: accel: CUDA|KOKKOSGPU` (Poisson solver). Alternatively map it to OCLGPU with a warning.
- Remove `GPUblas`, or implement real cuBLAS wrappers.
- Remove the dead CUDA convolution sources, and document that `--enable-cuda-gpu` now serves PSolver/futile only.
- Make the fakes fail loudly (see the fakes issue).

(capsule bug 14)
