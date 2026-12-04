# rcfiles: CUDA stub directory frozen into bigdftvars.sh makes GPU runs fail at run time

**Environment.** bigdft-suite devel `1cafd12b7`, ContainerXP SDK image `oneapi-2026.1-ubuntu26-cuda13.3`, rcfile `oneapi-cuda-hpc.rc` (BLACKWELL120), oneAPI 2026.1 + Intel MPI 2021.18, CUDA 13.3, RTX 50xx (sm_120). Full logs and scripts: bigdft-install capsule (local, not yet published).

**Problem.** `rcfiles/oneapi-cuda-hpc.rc` (l.27) prepends `.../cuda/targets/x86_64-linux/lib/stubs` to `LD_LIBRARY_PATH`. The Installer freezes the build-time `LD_LIBRARY_PATH` into `install/bin/bigdftvars.sh`, so at run time `libcuda.so.1` resolves to the stub:
- Kokkos: `cudaGetDeviceCount ... cudaErrorStubLibrary`
- futile: `GPUassert: CUDA driver is a stub library`

This contradicts the comment in `oneapi-cuda-hpc-upstream.rc`: "Never add their directory to LD_LIBRARY_PATH".

**Reproduce.** Build with `oneapi-cuda-hpc.rc` and `source install/bin/bigdftvars.sh`. Then `ldd install/bin/bigdft | grep libcuda` points to `.../stubs/libcuda.so.1`, and any Kokkos or CUDA PSolver run fails.

**Workaround.** Strip `*/stubs` from `LD_LIBRARY_PATH` before running on a GPU node. Note the reverse case: on CPU-only CI runners the stub is what lets a CUDA-enabled build start at all, so it must then be added explicitly.

**Proposed fix.**
- Drop l.27 and keep `-Wl,-rpath-link=<stubs>` (l.25), which is enough for linking.
- Make the Installer not freeze stub paths into `bigdftvars.sh`.
- Add a post-install check: `ldd` must not resolve `libcuda.so.1` into `/stubs/`.

(capsule bug 12)
