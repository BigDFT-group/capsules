# BigDFT core SDK and Suite with CUDA + Kokkos on a local workstation (ContainerXP route)

Status: executed and validated on 2026-12-01 on one workstation (see "Context").
Every command below is the exact one that succeeded. Failed variants and their
fixes are in `notes/JOURNAL.md` and `evidence/build/failure-excerpts.txt`.

## Context

- **Host**:
  - NVIDIA GeForce RTX 5070 Ti Laptop GPU (Blackwell, compute capability 12.0, 12 GB)
  - driver 595.99.02
  - Docker 29.1.3 with the NVIDIA container runtime, **legacy builder (no buildx)**
  - 24 cores, 62 GB RAM
- **Sources**:
  - ContainerXP `7765ad82240881d906c0d6e71682c8915301f69c`
  - BigDFT Suite `devel` @ `1cafd12b74...` (exported with `git archive`)
  - the UR v7 rcfile fix, a Suite change listed in `SUITE-CHANGES.md`
- **Chain**: codename `oneapi-cuda-hpc`, Ubuntu 26.04, oneAPI 2026.1, CUDA 13.3, `BIGDFT_KOKKOS_CUDA_ARCH=BLACKWELL120`.
- **SDK type**: *core* (`core-upstream-suite`). Client and suite SDKs are not covered here.

## 0. Clean source export (never build from a dirty checkout)

```sh
COMMIT=$(git -C BigDFT rev-parse HEAD)            # 1cafd12b74... here
mkdir -p $WORKDIR/suite-src
git -C BigDFT archive $COMMIT | tar -x -C $WORKDIR/suite-src
# Use a Suite that contains the UR v7 rcfile fix (SUITE-CHANGES.md)
```

The patch gives `intellvm-oneapi-2026.1` (Unified Runtime v7.0.0) the same CUDA
adapter arguments as `intellvm`. UR v6.3.0 does not configure against CUDA 13.

## 1. Ground image (about 18 min)

From the ContainerXP checkout:

```sh
docker build --network=host --file Dockerfiles/Dockerfile-ground-oneapi-latest \
  --build-arg FORCE_IPV6=1 --build-arg UBUNTU_VERSION=26.04 --build-arg CUDA_TOOLKIT=13-3 \
  --build-arg EXTRA_APT_PACKAGES='g++-16' \
  --tag bigdft/ground:oneapi-2026.1-ubuntu26-cuda13.3-lean-r2 .
docker run --rm --gpus all bigdft/ground:oneapi-2026.1-ubuntu26-cuda13.3-lean-r2 validate-nvidia-oneapi-stack
```

`g++-16` is required on Ubuntu 26.04. Without it, `gcc-16` (pulled in by
`gfortran-16`) has no C++ headers and `icpx` fails with "C++ header location not resolved".

## 2. Core SDK (about 15 min)

From the clean export directory (the build context):

```sh
cd $WORKDIR/suite-src
docker build --file <ContainerXP>/Dockerfiles/Dockerfile-bigdft-sdk --target sdk \
  --build-arg BASE_IMAGE=bigdft/ground:oneapi-2026.1-ubuntu26-cuda13.3-lean-r2 \
  --build-arg CODENAME=oneapi-cuda-hpc \
  --build-arg BIGDFT_SUITE_SOURCE_MODE=copy --build-arg BIGDFT_SUITE_COPY_SUBDIR=. \
  --build-arg SDK_KOKKOS_CUDA_ARCH=BLACKWELL120 \
  --build-arg SDK_PACKAGES='boost swig core-upstream-suite' \
  --build-arg SDK_CONDITIONS='+oneapi,+sycl,+python,+devdoc,+simulation,+sirius,+kokkos' \
  --tag bigdft/core-sdk:oneapi-2026.1-ubuntu26-cuda13.3-blackwell120-r1 .
```

`+oneapi` selects `intellvm-oneapi-2026.1` and `onemath`. Do not list `intellvm`
explicitly: that is UR v6.3.0, which is incompatible with CUDA 13.

This build installed 31 modules: boost swig GaIn libxc spglib-dev fftw-double
spfft spla costa fmt camp umpire gsl hdf5 sirius libyaml PyYAML simgrid-dev
sphinx-fortran libffi ninja meson glib gobject-introspection glib-post
pygobject intellvm-oneapi-2026.1 onemath dbfft kokkos fftw-float kokkosfft.
The SIRIUS family is CPU-only in this build.

## 3. Suite build (about 5 min)

```sh
docker run --name bigdft-suite-build bigdft/core-sdk:oneapi-2026.1-ubuntu26-cuda13.3-blackwell120-r1 \
  bash -c 'set -eo pipefail; cd /opt/bigdft; rc="$(bigdft-rcfile "${CODENAME}.rc")"; \
           $PYTHON "$BIGDFT_SUITE_SOURCES/Installer.py" build -f "$rc" -y'
docker commit bigdft-suite-build bigdft/core-built:oneapi-2026.1-ubuntu26-cuda13.3-blackwell120-r1
```

Do not use the shipped `/bin/compile_bigdft-suite.sh`. It re-sources oneAPI
`setvars.sh` after the entrypoint, which returns 3, and `set -e` aborts it.
`oneapi-cuda-hpc.rc` builds futile, psolver and bigdft with
`--enable-kokkos --enable-cuda-gpu` (and `--enable-sirius`), plus
`psolverkokkos` with Kokkos' `nvcc_wrapper`. One build therefore provides both
the Kokkos and the native CUDA backends.

## 4. Runtime environment (mandatory workarounds)

In every shell that runs or tests the built code:

```sh
source /opt/bigdft/install/bin/bigdftvars.sh
# The CUDA link-time stub dir leaks into LD_LIBRARY_PATH (oneapi-cuda-hpc.rc l.27,
# frozen into bigdftvars.sh). Remove it so libcuda.so.1 is the host driver:
export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)
# Only for rebuilding or running tests in the build tree:
export I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx
```

Check: `ldd /opt/bigdft/install/lib/libfutile-1.so | grep libcuda` must show
`/usr/lib/x86_64-linux-gnu/libcuda.so.1`, not `.../stubs/`. Containers need
`--gpus all`: the CUDA-enabled `bigdft` does not even start without
`libcuda.so.1`.

## 5. Validation

Scripts are in `scripts/`; results are in `evidence/`.

| Check | Command | Result |
|---|---|---|
| SDK stack | `scripts/sdk-validate.sh` | Kokkos 5.2.2 CUDA; onemath header; NVIDIA OpenCL. **SYCL on CUDA fails** (`urDeviceGet` INVALID_BINARY) |
| PSolver CPU / Kokkos-CUDA / CUDA | `scripts/psolver-validate.sh {cpu,kokkosgpu,cuda}` | all pass PSolver's own regression (refs + `tols.yaml`) |
| BigDFT + GPU PSolver, free BC (N2) | `scripts/bigdft-freebc.sh` | GPU vs CPU energy difference 1.4e-14 Ha |
| BigDFT + GPU PSolver, periodic (Si8) | `scripts/bigdft-variants.sh` | **constant offset -2.3322908375 Ha** vs CPU (G=0 convention); identical SCF trajectory |
| BigDFT native CUDA wavefunctions | `perf: accel: CUDAGPU` | **fails silently** (zero charge, NaN) |

**`accel: CUDAGPU` is deprecated in practice (bug 14, source inspection):**
- No CUDA wavefunction convolutions are built: `src/CUDA/Makefile.am` compiles
  only `commonDef.cpp` and `cudafct.cu`, and the kernel sources are EXTRA_DIST only.
- The `GPUconv` switch is commented out in `initialization.f90`.
- The option only sets futile's `GPUblas`, which routes BLAS calls to the fake
  cuBLAS routines (`stop 'FAKE ...'`, exit status 0).

Use `perf: accel: OCLGPU` for the convolutions, and `psolver: setup: accel: CUDA`
or `KOKKOSGPU` for the Poisson solver (mind bug 13 in periodic BC). The CUDA kernels
that do exist are PSolver's (`libPSolver`, `libpsolverkokkos`).

Images built here (digests and sizes are in the manifest's external artifacts):
- `bigdft/ground:oneapi-2026.1-ubuntu26-cuda13.3-lean-r2`
- `bigdft/core-sdk:oneapi-2026.1-ubuntu26-cuda13.3-blackwell120-r1`
- `bigdft/core-built:oneapi-2026.1-ubuntu26-cuda13.3-blackwell120-r1`

## 6. SIRIUS: CPU with ScaLAPACK, GPU with CUDA (local overlays, validated 2026-12-01)

The shipped `oneapi-cuda-hpc` chain passes no options to SIRIUS 7.10.0, so its
default build has no MKL, no ScaLAPACK and no CUDA. The `tests/DFT/sirius/Si`
run then aborts after its SCF ("not compiled with ScaLAPACK"). The fixes below
were applied as rcfile and moduleset **overlays** (`BIGDFT_RCFILES_DIR`,
`jhbuild -m <overlay>/upstream.modules`). Nothing was committed. Scripts are in
`scripts/sirius/`.

### 6.1 ScaLAPACK everywhere (CPU)

- **Upstream rcfile, `module_cmakeargs["sirius"]`:**
  `-DSIRIUS_USE_MKL=ON -DSIRIUS_USE_SCALAPACK=ON -DSIRIUS_USE_OPENMP=ON -DCMAKE_CXX_COMPILER=/usr/bin/g++ -DMKL_MPI=intelmpi -DSIRIUS_BUILD_APPS=OFF`
  - g++, as in the original SIRIUS build: `icpx` breaks the bundled fmt (`consteval`).
  - `MKL_MPI` would otherwise default to mpich.
  - SIRIUS's own apps do not link ScaLAPACK/BLACS, hence `SIRIUS_BUILD_APPS=OFF`.
- **Suite rcfile, `mkl_configuration()`:** put
  `-lmkl_scalapack_lp64 -lmkl_blacs_intelmpi_lp64` **inside** `--with-ext-linalg`,
  and apply `mkl_configuration()` to **futile and chess** as well as psolver and bigdft.
  With `--with-ext-linalg`, `m4/linalg.m4` detects ScaLAPACK only by probing
  `pdsygvx` + `blacs_get` inside that line; `--with-scalapack`/`--with-blacs` are ignored.
  Without it, CheSS compiles `blacs_fake.f90`, which stops with exit status 0.
- **Rebuild** with `jhbuild buildone -f -a -c <module>`. A plain
  `Installer.py buildone` or `jhbuild buildone` skips modules whose sources did not change.
- **Check:** `nm -D libCheSS-1.so | grep descinit` gives nothing, and `ldd bigdft`
  shows `libmkl_scalapack_lp64` and `libmkl_blacs_intelmpi_lp64`.

### 6.2 GPU (CUDA, sm_120)

- **Umpire/camp:** bump to **v2026.07.2** (release tarballs
  `umpire-v2026.07.2.tar.gz` and `camp-v2026.07.2.tar.gz` with bundled BLT;
  `-DBLT_SOURCE_DIR=<checkout>/blt`). v2024.07.0 does not compile against the
  CUDA 13 `cudaMemAdvise` API, and SIRIUS+CUDA needs Umpire's "PINNED" allocator.
  - Umpire: `-DCMAKE_CXX_COMPILER=/usr/bin/g++ -DENABLE_CUDA=ON -DENABLE_TESTS=OFF`
  - camp: `-DENABLE_CUDA=ON -DENABLE_TESTS=OFF`
  - Umpire 2026 installed into its own source directory under jhbuild (set
    aside as `root-umpire-broken`). Copy that tree into `/opt/upstream` and give
    SIRIUS `-Dumpire_DIR=/opt/upstream/lib/cmake/umpire`.
- **CUDA flags** for all of these modules:
  `-DCMAKE_CUDA_ARCHITECTURES=120 -DCMAKE_CUDA_COMPILER=<nvcc> -DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++`.
  nvcc rejects the Intel icx/icpx host compiler.
  - spfft: `-DSPFFT_GPU_BACKEND=CUDA`
  - spla: `-DSPLA_GPU_BACKEND=CUDA`
  - sirius: `-DSIRIUS_USE_CUDA=ON` (plus the 6.1 options)
- **Run:** BigDFT's `sirius_config` must be a JSON **string** containing
  `"control": {"processing_unit": "gpu"}`.

### 6.3 Results

| Check | Result |
|---|---|
| SIRIUS `Si` (full potential), CPU + ScaLAPACK | completes, -269.30532785 Ha. Reference (SIRIUS 7.2.6) is -268.97384241 Ha. **The test runs without any XC functional** (XC terms = 0); the gap is in core/valence eigenvalue sums, attributed to SIRIUS solver changes, not interpreted further |
| PBE cross-check Si8 diamond, Gamma, identical SS HGH-K+NLCC psp | SIRIUS gk10 -55.92196362 Ha vs BigDFT h0.25 -55.92199741 Ha: **4.2e-6 Ha/atom** |
| PBE cross-check C8 diamond (SIRIUS psp generated by `hgh2sirius.py`) | SIRIUS gk14 -52.05193541 Ha vs BigDFT h0.18 -52.05193733 Ha: **2.4e-7 Ha/atom** |
| SIRIUS GPU vs CPU (Si8 PBE) | -55.9219636242125 vs -55.9219636242129 Ha: **4e-13 Ha**; "processing unit : GPU" |
| `hgh2sirius.py` vs shipped Si.json (from UPF) | all fields <= 6e-11; Si8 energy with the generated file differs by 4e-11 Ha |

### 6.4 Pseudopotential conversion (BigDFT psppar → SIRIUS JSON)

`scripts/sirius/hgh2sirius.py psppar.X.yaml --element X -o X.json`. It covers the
HGH / HGH-K(+NLCC) psppar of the PyBigDFT Database (SS, Krack). Conventions:
- beta = 2 r p_i^l(r)
- D_ion = h/4
- core = c_core/(4 pi) exp(-r^2/2 rc^2)
- energies in Hartree

Limitation: SIRIUS's initial-guess `total_charge_density` is approximated by a Gaussian.
