# Install BigDFT devel on bare-metal HPC systems

This guide extends the workstation ContainerXP installation in version 1. Start
with [the evidence matrix](EVIDENCE.md) and choose a CPU or GPU profile. Read
[the porting checklist](PORTING.md) to adapt the build to another architecture.
[RemoteManager and scheduler instructions](REMOTEMANAGER.md) show how to stage
build jobs and run the installed application.

| System | Compiler and libraries | Scheduler | Evidence |
| --- | --- | --- | --- |
| Summer CPU | GNU 9.3 through Intel MPI 2020, MKL 2020 | Torque | Native installation and two-rank H₂ passed |
| Adastra Genoa | Cray GNU wrappers, Cray MPICH, FFTW, LibSci | Slurm | Native installation and Python imports passed. BigDFT compute-node startup timed out |
| Adastra MI250X | Cray MPICH, oneAPI, ROCm, target `gfx90a`, Kokkos `AMD_GFX90A` | Slurm | oneAPI syntax probe passed. Full GPU installation and numerical execution await validation |
| Adastra MI300A | Cray MPICH, oneAPI, ROCm, target `gfx942`, Kokkos `AMD_GFX942_APU` | Slurm | Candidate configuration. Full GPU installation and numerical execution await validation |

The installations used BigDFT Suite `devel` at
`1a73391b6b0e9feaa883fed8de05bfdafbbe4801`. The capsule rcfiles consolidate the
observed native settings for reuse and were checked locally with substituted
module variables. The cluster evidence predates these capsule-specific files.
Select an authorized account and queue and confirm available modules at the site.

## Stage the inputs

1. Place an exact Suite Git checkout in a remote directory accessible from the
   build and compute nodes. Check the revision with `git -C "$SOURCE_DIR" rev-parse HEAD`.
   If the host cannot fetch from GitLab, transfer a pinned Git ref or bundle
   from a workstation through an approved connection.
2. Keep the source, build, upstream install and Suite install directories
   distinct. Use a separate build tree and prefixes for each compiler, MPI and
   accelerator combination. Reuse an archive cache across compatible builds.
3. If compute nodes lack internet access, stage dependency tarballs and any
   required source checkouts first. Record the archive SHA-256 values and the
   Suite moduleset revision. Keep a copy of modified rcfiles and build logs.
4. Use a site-permitted low-parallelism frontend build for Summer or Genoa, or
   request a compute allocation. Build and verify GPU variants in a matching
   GPU allocation.

Set absolute paths in your private job environment. Transfer the capsule files
to a readable directory on the remote or reproduce the rcfiles from this capsule.

```bash
export CAPSULE_DIR=/remote/path/to/capsule
export SOURCE_DIR=/remote/path/to/bigdft-suite
export BUILD_ROOT=/remote/path/to/build
export BIGDFT_UPSTREAM_PREFIX=/remote/path/to/upstream-install
export BIGDFT_PREFIX=/remote/path/to/suite-install
export BIGDFT_SUITE_TARBALLDIR=/remote/path/to/shared-tarballs
export BUILD_JOBS=2
```

## Load a CPU environment

Summer, from a login shell:

```bash
module purge
module load gcc/9.3.0 impi/20 mkl/20 python/3.12
export BIGDFT_NATIVE_FLAVOUR=summer
export BIGDFT_FC=mpif90 BIGDFT_CC=mpicc BIGDFT_CXX=mpicxx
export PATH=/remote/path/to/build-tools/bin:$PATH
source /remote/path/to/python312-venv/bin/activate
```

Summer's site Python supplied NumPy, SciPy and Matplotlib. The build used a
Python 3.12 venv created with `--system-site-packages`. Put a suitable newer
CMake and Automake in the build tools directory before autogen. System CMake
2.8.12.2 was too old. The old Automake helper imported the Python `imp` module,
which Python 3.12 removed. Regenerate with Automake 1.17 or a compatible later
release. The recovery run replaced the generated Futile and BigDFT helpers
with the Automake 1.17 helper. The Summer rcfile also sets
`HAVE_STRNDUP=1` for ATlab to select the system declaration.

Adastra Genoa, from a login shell:

```bash
module purge
module load cpe/25.09 PrgEnv-gnu/8.6.0 craype-x86-genoa \
  cray-fftw/3.3.10.11 cray-libsci/25.09.0 python/3.12.1 cmake/3.27.9
export BIGDFT_NATIVE_FLAVOUR=genoa
export BIGDFT_FC=ftn BIGDFT_CC=cc BIGDFT_CXX=CC
```

Keep these modules available at runtime. Cray's wrappers supply the compiler
and MPI pairing. The Genoa rcfile also uses the FFTW, LibSci and Cray MPICH
paths supplied by the module environment.

## Build the upstream dependencies, then the Suite

In the same shell, select the Python and Suite rcfile:

```bash
export PYTHON="$(command -v python3)"
suite_rc="$CAPSULE_DIR/remote-hpc/rcfiles/native-cpu.rc"
upstream_rc="$CAPSULE_DIR/remote-hpc/rcfiles/native-upstream.rc"
mkdir -p "$BUILD_ROOT/upstream/sources"
(
    cd "$BUILD_ROOT/upstream"
    export BIGDFT_SUITE_CHECKOUTROOT="$PWD/sources"
    "$PYTHON" "$SOURCE_DIR/bundler/jhbuild.py" -f "$upstream_rc" --no-interact \
      build upstream-suite biopython
)
cd "$BUILD_ROOT"
"$PYTHON" "$SOURCE_DIR/Installer.py" autogen bigdft -y
"$PYTHON" "$SOURCE_DIR/Installer.py" build bigdft -f "$suite_rc" -a no_upstream -y
"$PYTHON" "$SOURCE_DIR/Installer.py" build bigdft-client -f "$suite_rc" -a no_upstream -y
test -x "$BIGDFT_PREFIX/bin/bigdft"
"$PYTHON" "$SOURCE_DIR/bundler/jhbuild.py" -f "$suite_rc" run "$PYTHON" -c \
  'import BigDFT, futile; from ase import Atoms; from Bio.PDB import PDBParser'
```

The upstream stage enables ASE and explicitly builds Biopython against the
same Python used by the Suite. The Suite uses the completed upstream prefix.
Build GaIn with PIC and NTPoly as a shared library with PIC. A stale dependency
must be reconfigured and rebuilt before retrying a link that reports relocation
errors. See [the porting checklist](PORTING.md) for precise recovery steps.

## Adapt the Adastra GPU candidate

Load the same base CrayPE and Python/CMake modules as the site GPU profile,
with the architecture and ROCm modules shown below. Load the compatible
locally provided oneAPI runtime, compiler and MKL modules after ROCm. The
MI250X Linux probe used `umf compiler-rt/latest tbb/latest compiler/2025.3.0
mkl/2025.3`. Resolve the module directory through the site or a private
`module use` setting.

| Profile | CPU target | Accelerator module | Slurm constraint |
| --- | --- | --- | --- |
| MI250X | `craype-x86-trento` | `craype-accel-amd-gfx90a` with `rocm/6.4.3` | `MI250` |
| MI300A | `craype-x86-genoa` | `craype-accel-amd-gfx942` with `rocm/6.4.3` | `MI300` |

For MI250X use the first pair below. On MI300A substitute the second pair.

```bash
export BIGDFT_FC=ifx BIGDFT_CC=icx BIGDFT_CXX=icpx
export BIGDFT_GPU_ARCH=gfx90a BIGDFT_KOKKOS_ARCH=AMD_GFX90A
# MI300A: export BIGDFT_GPU_ARCH=gfx942 BIGDFT_KOKKOS_ARCH=AMD_GFX942_APU
export MPICH_GPU_SUPPORT_ENABLED=1
export PYTHON="$(command -v python3)"
: "${ROCM_PATH:?Load ROCm}"
: "${MKLROOT:?Load oneAPI MKL}"
export ONEMATH_DIR=${ONEMATH_DIR:-$BIGDFT_UPSTREAM_PREFIX}
```

Check the architecture-specific Cray MPICH GPU transport variables
(`PE_MPICH_GTL_DIR_amd_*` and `PE_MPICH_GTL_LIBS_amd_*`) and that `ifx`, `icx`,
`icpx` and `hipcc` resolve. Run the upstream command above with additional
target `kokkosfft`, which selects the corresponding Kokkos dependency. Add
`onemath` when building a new rocFFT oneMath under the upstream prefix.
For reuse, point `ONEMATH_DIR` at the matching installation and omit that target.

Adapt the Suite's own `rcfiles/adastra.rc` using the included generator:

```bash
mkdir -p "$BUILD_ROOT"
suite_rc="$BUILD_ROOT/adastra-$BIGDFT_GPU_ARCH.rc"
"$PYTHON" "$CAPSULE_DIR/remote-hpc/rcfiles/adapt-adastra-gpu.py" \
  "$SOURCE_DIR/rcfiles/adastra.rc" "$suite_rc" "$BIGDFT_GPU_ARCH"
```

Run the Suite and client commands above with that `suite_rc`. Check
`HAVE_SYCL_COMPILER`, `HAVE_ONEMATH` and `HAVE_KOKKOS` in the generated
PSolver configuration before attempting GPU tests. Kokkos uses HIP directly.
SYCL device discovery through oneAPI requires a Unified Runtime HIP adapter
compatible with the compiler and ROCm. In a compute allocation check device
visibility and the selected backend before reporting numerical results.

[Adastra user guide](https://dci.dci-gitlab.cines.fr/webextranet/user_support/index.html)
