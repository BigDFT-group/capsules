# Recipes: BigDFT with CUDA and SIRIUS (oneapi-cuda-hpc chain)

These files transfer what this capsule learned to another machine. That can be a
ContainerXP image for another GPU, or a bare-metal or HPC node with oneAPI and CUDA.
Tags as in PORTING-RULES.md:
- **[B]** expected to apply to bare metal;
- **[C]** container-only.

| File | Content |
|---|---|
| `../SUITE-CHANGES.md` | the rcfile and moduleset changes, as Suite commits on `feat/sirius-oneapi-cuda` |
| `bare-metal-env.sh` | runtime environment (stub hygiene, MPI compiler variables, MKL threads) |

## What the Suite changes do

| Change | File | Tag | Bugs |
|---|---|---|---|
| CUDA stub dir no longer put on `LD_LIBRARY_PATH` (linking keeps `-Wl,-rpath-link`) | oneapi-cuda-hpc.rc | [B] | 12 |
| MKL ScaLAPACK/BLACS inside `--with-ext-linalg`, also for futile and chess | oneapi-cuda-hpc.rc | [B] | 18, 20 |
| UR v7.0.0 (`intellvm-oneapi-2026.1`) gets the CUDA adapter arguments | oneapi-cuda-hpc-upstream.rc | [B] | 2 |
| SIRIUS 7.x options: MKL, ScaLAPACK, OpenMP, `MKL_MPI=intelmpi`, apps off, g++ | oneapi-cuda-hpc-upstream.rc | [B] | 16, 18 |
| SIRIUS/SpFFT/SpLA with CUDA, `CMAKE_CUDA_HOST_COMPILER=g++`; `BIGDFT_SIRIUS_CUDA=0` disables | oneapi-cuda-hpc-upstream.rc | [B] | 6, 19 |
| camp/Umpire with CUDA, tests off; Umpire with g++ | oneapi-cuda-hpc-upstream.rc | [B] | 19, 21 |
| Umpire/camp v2024.07.0 → v2026.07.2 (release tarballs with bundled BLT) | sirius.modules | [B] | 19, 21 |

Machine-specific knobs:
- `BIGDFT_KOKKOS_CUDA_ARCH` (`TURING75` or `BLACKWELL120`; add an entry for other GPUs in both rcfiles);
- the CUDA root, found as the newest `/usr/local/cuda-X.Y`;
- the `/opt/upstream` prefix, which is hard-coded in the oneapi rcfiles and must be writable or changed on bare metal.

Bare metal also needs:
- oneAPI 2026.1 (icx/ifx, MKL, Intel MPI);
- GCC with matching `g++` and `libstdc++` headers (rule 6);
- a CUDA 13.x toolkit supported by the node's driver (rule 2).

## Validation status

See `VALIDATION.md` (written after the rebuild of the patch as is on the clean
image). The individual changes were validated earlier as overlays (BUILD.md
section 6).

## Not covered

- `accel: CUDAGPU` (CUDA wavefunction convolutions) is a dead option: nothing is
  built behind it and results are silently wrong (bug 14). Use `OCLGPU` for the
  convolutions, and `psolver: setup: accel: CUDA` or `KOKKOSGPU` for the Poisson solver.
- **Periodic cells:** GPU PSolver adds a constant energy offset (bug 13). Use the
  CPU Poisson solver when absolute energies matter.
