# Porting rules: installing the BigDFT core SDK on another machine

These rules were derived from what broke, or nearly broke, on the reference
workstation (see BUILD.md). Each rule gives what to check and what to change.

**Scope.** Only the container route (ContainerXP) was executed. Each rule is marked
**[C]** container-specific, or **[B]** also expected to apply to a bare-metal
installation (not executed; to be confirmed).

## Before building

1. [B] **GPU architecture → Kokkos arch and minimum CUDA.** Read the compute capability with
   `nvidia-smi --query-gpu=name,compute_cap --format=csv`.
   - 12.0 → `BLACKWELL120`; 7.5 → `TURING75`. These are the only two values
     accepted by `oneapi-cuda-hpc*.rc` today. Another GPU needs an rcfile
     extension, mapping both the Kokkos name and the numeric CUDA architecture.
   - sm_120 needs CUDA >= 12.8. This is a general CUDA requirement, not checked by the rcfiles.
2. [B] **Driver ↔ toolkit.** The host driver must support the CUDA toolkit installed in
   the ground image. Here, driver 595.99 with CUDA 13.3 worked. Check with
   `validate-nvidia-oneapi-stack` (`cuInit` must return 0).
3. [C] **Docker builder.** Run `docker buildx version`. Without buildx, drop BuildKit-only
   flags such as `--progress`. The ContainerXP recipes work with the legacy builder.
4. [C] **Container GPU runtime.** `docker info` must list the `nvidia` runtime, and
   `docker run --gpus all <ground> nvidia-smi` must work.

## Choosing the chain

5. [B] **CUDA 13.x requires Unified Runtime v7.0.0.** Use `+oneapi` (which selects
   `intellvm-oneapi-2026.1`) and use a Suite that contains the UR v7
   rcfile fix (see `SUITE-CHANGES.md`). Never list `intellvm` (UR v6.3.0) with CUDA 13:
   it fails at `set_target_properties` because CUDA 13 returns two include directories.
   Build UR with position-independent code. Without it the CUDA adapter fails
   to link: "relocation R_X86_64_32 ... recompile with -fPIC".
6. [B] **Distribution compilers.** Compare `ls /usr/lib/gcc/x86_64-linux-gnu/` with
   `ls /usr/include/c++/` in the ground image. Every GCC major present must have
   its C++ headers, otherwise the oneAPI `icpx`/`icx` drivers pick a GCC without
   headers. On Ubuntu 26.04 this means `EXTRA_APT_PACKAGES='g++-16'`.
7. [C] **Ubuntu 24.04 vs 26.04.** No evidence was found that 26.04 must be avoided.
   The two traps observed (PIC for UR, g++-16 headers) are understood.

## Sources and provenance

8. [B] **Never use a dirty checkout as build context.** Export the commit with
   `git archive` and record the commit hash and any local patch. The reference
   checkout here was 15 GB with 267 uncommitted changes. The export was 335 MB.
9. [C] Record the ContainerXP commit, the codename, every build argument, the
   resulting image IDs, and the SHA-256 of the full logs.

## After building (runtime)

10. [B] **Stub hygiene.** In every runtime shell, remove `.../stubs` from
    `LD_LIBRARY_PATH` (bug: `oneapi-cuda-hpc.rc` l.27). Verify with `ldd` that
    `libcuda.so.1` resolves to the host driver. Symptoms otherwise:
    "cudaErrorStubLibrary" (Kokkos) and "GPUassert: CUDA driver is a stub library" (futile).
11. [B] **MPI compiler variables.** Export `I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx`
    before `make check` in a build tree; otherwise Intel MPI calls `gfortran`.
12. [B] **GPU-enabled binaries need the driver.** The CUDA-enabled `bigdft` does not
    start without `libcuda.so.1`, even for CPU runs. Run containers with `--gpus all`.

## Validation (do not skip; harness passes can be false)

13. [C] **SDK**: `scripts/sdk-validate.sh`. Expect the Kokkos CUDA config, the onemath
    header, and an NVIDIA OpenCL platform. `sycl-ls` currently fails on CUDA (open issue).
14. [B] **PSolver**: `scripts/psolver-validate.sh cpu|kokkosgpu|cuda`. Expect "Test set
    (2 tests) succeeded". A report with "(0 tests) succeeded" means nothing ran.
15. [B] **BigDFT**: compare CPU with GPU-PSolver energies in **both** free and periodic
    BC (`scripts/bigdft-freebc.sh`, `scripts/bigdft-variants.sh`). Known today:
    free BC agrees (1e-14 Ha); periodic BC has a constant offset. Always read
    `X.yaml-check`, not only `X.check`: the text check passed a NaN run.

## Generalisation status

These rules come from one machine. Rules 1, 5, 6 and 10 are the most likely to
change between machines. A second installation should confirm or amend each rule
and record the outcome as a new capsule version.

## SIRIUS (section 6 of BUILD.md)

16. [B] **Check SIRIUS options in CMakeCache** (`SIRIUS_USE_MKL/SCALAPACK/CUDA`): the
    oneapi chains pass none. Run a SIRIUS test to completion; a converged SCF followed
    by "not compiled with ScaLAPACK" means the options are missing.
17. [B] **ScaLAPACK goes inside `--with-ext-linalg`** for futile, chess, psolver and
    bigdft. Then check that `libCheSS` exports no `descinit` (CheSS fakes stop with
    exit status 0, a silent false success).
18. [B] **Force rebuilds** after changing rcfile options: `jhbuild buildone -f -a -c`.
19. [B] **Compilers:** fmt 11.0.2 does not compile with icpx 2026, so build SIRIUS
    and Umpire with g++. nvcc needs `-DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++`.
20. [B] **CUDA 13 requires Umpire/camp >= v2026.07.2** for SIRIUS on the GPU; check
    that Umpire really installed into the prefix (`lib/cmake/umpire/umpire-config.cmake`).
21. [B] **Cross-check physics, not only builds**: compare BigDFT and SIRIUS with an
    identical HGH psp (generate the SIRIUS JSON with `hgh2sirius.py`), at two
    resolutions per code. Expected agreement on diamond Si8/C8 is below 1e-5 Ha/atom.

## Learned later the same day

22. [B] **Do not use `perf: accel: CUDAGPU`.** No CUDA wavefunction convolutions are
    built behind it: the kernel sources are not compiled and the `GPUconv` switch is
    commented out. It only routes BLAS calls to fake cuBLAS stubs, so results are
    silently wrong (bug 14). Use `OCLGPU` for the convolutions, and
    `psolver: setup: accel: CUDA|KOKKOSGPU` for the Poisson solver.
23. [B] **Exit codes of the BigDFT harness.** `make X.check` always exits 0. Only
    `make check`, or a target that also depends on `report`, fails, through
    `report.py`. Trust the yaml report over the text report: the text report passes
    NaN runs, and runs whose error went to stderr.
24. [B] **Large cells on one MPI rank (bug 22, outside the scope of installation).**
    The SCF can diverge when one process holds very large arrays (Si64 at h 0.244).
    The leading hypothesis is an integer-kind overflow in a size computation
    (default integer instead of futile's `f_size_t`), to be fixed by the
    `f_size_t` campaign. Until then, compare the estimated memory peak per process
    with the host memory before a large run.
25. [B] **Recipes.** The rcfile and moduleset changes are the Suite changes of
    `SUITE-CHANGES.md`; `recipes/bare-metal-env.sh` sets the runtime environment.
    `recipes/VALIDATION.md` records what was rebuilt with them.
