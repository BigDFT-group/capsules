# rcfiles/modulesets: SIRIUS in the oneapi-cuda-hpc chain is built without ScaLAPACK/MKL/CUDA; fixes for CPU and GPU

**Environment.** bigdft-suite devel `1cafd12b7`, ContainerXP SDK image `oneapi-2026.1-ubuntu26-cuda13.3`, rcfile `oneapi-cuda-hpc.rc` (BLACKWELL120), oneAPI 2026.1 + Intel MPI 2021.18, CUDA 13.3, RTX 50xx (sm_120). Full logs and scripts: bigdft-install capsule (local, not yet published).

**Problems** (each confirmed, with the fix validated locally):
1. **No SIRIUS options.** The oneapi-cuda-hpc chain passes no arguments to SIRIUS 7.10.0, so CMake defaults apply: `SIRIUS_USE_SCALAPACK=OFF`, `SIRIUS_USE_MKL=OFF`, `SIRIUS_USE_CUDA=OFF`. `tests/DFT/sirius/Si` converges and then aborts with "gemm ... not compiled with ScaLAPACK". Only `oneapi-sirius.rc` sets options, and it uses the pre-7.x names (`-DUSE_MKL=ON`).
2. **ScaLAPACK/BLACS not exported as link dependencies.** With `-DSIRIUS_USE_MKL=ON -DSIRIUS_USE_SCALAPACK=ON -DMKL_MPI=intelmpi`, SIRIUS 7.10 does not record them as dependencies of its targets:
   - the SIRIUS apps fail to link (`pzheevx_`, `Cblacs_gridexit`);
   - BigDFT fails at run time (`libsirius_cxx.so: undefined symbol: Csys2blacs_handle`).
   **Fix:** put `-lmkl_scalapack_lp64 -lmkl_blacs_intelmpi_lp64` inside `--with-ext-linalg` for futile, chess, psolver and bigdft, and build SIRIUS with `-DSIRIUS_BUILD_APPS=OFF`.
3. **CheSS fakes shadow MKL.** If only bigdft gets ScaLAPACK, CheSS's fake `descinit` shadows MKL's. The run prints "FAKE DESCINIT" and exits with status 0 (see the fakes issue). Hence ScaLAPACK must be in ext-linalg for all four modules.
4. **GPU: host compiler.** nvcc rejects icx/icpx as host compiler, so pass `-DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++` to SIRIUS, SpFFT and SpLA. SIRIUS itself is built with `-DCMAKE_CXX_COMPILER=g++`, since icpx 2026 breaks the bundled fmt.
5. **GPU: Umpire/camp pins.** SIRIUS+CUDA allocates through Umpire "PINNED". Umpire/camp v2024.07.0 (`sirius.modules`) do not compile against CUDA 13: the `cudaMemAdvise` signature changed, and BLT tests use the removed `memoryClockRate`. **v2026.07.2** works: build it with g++, `-DENABLE_CUDA=ON`, tests off. One open point: under jhbuild it installed into its own source dir instead of the prefix (worked around with `-Dumpire_DIR`, root cause not investigated).

**Validation of the fixed chain.**
- PBE Si8 with the same HGH-K+NLCC psp: BigDFT vs SIRIUS agree to 7e-7 Ha/atom at their finest settings, and C8 to 2.4e-7 Ha/atom.
- SIRIUS GPU equals CPU to 5e-14 Ha.
- A ready rcfile overlay with all of the above is attached (`oneapi-cuda-hpc-upstream.rc` additions).

**Proposed fix.**
- Apply the overlay to `oneapi-cuda-hpc-upstream.rc`; update `oneapi-sirius.rc` to the 7.x option names.
- Bump umpire/camp to v2026.07.2 in `sirius.modules`.
- Optionally fix SIRIUS's exported link interface upstream.
- A CI regression is proposed separately (`tests/DFT/sirius/Si8-sirius`).

(capsule bugs 6, 16, 18, 19, 21)
