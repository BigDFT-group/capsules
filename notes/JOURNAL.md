# bigdft-install journal (raw material for the capsule)

## Context (2026-12-01T08:55:05Z)
- Host: RTX 5070 Ti Laptop (Blackwell sm_120, 12 GB), driver 595.99.02, Docker 29.1.3 + nvidia runtime, 24 cores, 62 GB RAM
- ContainerXP: 7765ad82240881d906c0d6e71682c8915301f69c (branch oneapi-2026.1-cuda12.8-ubuntu24)
- BigDFT suite: 1cafd12b7e445462fcc28d570850e191b78ab531 (branch devel)
- Chain: oneapi-cuda-hpc, BLACKWELL120 (sm_120 needs CUDA >= 12.8; cuda128 rc hard-codes sm_75)
- Pre-flight: Intel apt repo reachable over IPv6 and IPv4; Docker had 0 images

## Step 1: ground image
- Failed attempt 1 (instant): `docker build --progress=plain` -> "unknown flag: --progress". Host has no buildx; legacy builder in use. Recipes only use `# syntax=` (ignored by legacy) so the legacy builder is acceptable. Porting rule: check `docker buildx version`; drop BuildKit-only flags or install buildx.
- Ground build relaunched with the legacy builder at 08:55:31 UTC.

## Step 2 preparation: Suite source
- Local BigDFT checkout is 15 GB with 267 uncommitted changes (incl. modulesets/suite.modules, psolver/src/Makefile.am) and no .dockerignore: unsuitable as a build context.
- Decision: clean export of the committed HEAD with `git archive 1cafd12b7e445462fcc28d570850e191b78ab531` -> $WORKDIR/suite-src (335 MB), used with BIGDFT_SUITE_SOURCE_MODE=copy. Subrepos are vendored, so the export is complete.
- The export contains BLACKWELL120 support in rcfiles/oneapi-cuda-hpc{,-upstream}.rc and psolver/kokkos.
- Ground built OK: 08:55:31 -> 09:20:39 UTC (25 min), image bigdft/ground:oneapi-2026.1-ubuntu26-cuda13.3-lean id 7dbad3d11475, 23.1 GB.
- Ground validation (docker run --gpus all): GPU compute_cap 12.0, driver 595.99.02, CUDA 13.3 (V13.3.73), cuInit OK, 1 device; oneAPI 2026.1.1 icpx/ifx, Intel MPI 2021.18.1. Script: "Ground validation A-C: OK; continue D-F from the SDK after intellvm is built." Log: logs/ground-validate.log
- Watch: icpx warns about GCC 15 vs GCC 16 libstdc++ selection (Ubuntu 26.04 has GCC 16); possible nvcc host-compiler issue later.

## Step 2a: SDK (core, baseline CUDA upstream)
- SDK 2a started 09:21:09 UTC with SDK_PACKAGES='intellvm onemath boost swig core-upstream-suite', SDK_CONDITIONS='+sycl,+python,+devdoc,+simulation,+sirius,+kokkos' (mirrors the validated 13.3 catalog entry except BLACKWELL120).
- Finding (Suite inconsistency, not fixed here): `+oneapi` gates intellvm-oneapi-2026.1 (UR v7.0.0, synchronized with oneAPI 2026.1.1.20260724) and onemath in futile-plugins. Our build names `intellvm` explicitly = UR v6.3.0 ("legacy compatibility"). oneapi-cuda-hpc-upstream.rc (the BLACKWELL120-capable rc) configures CUDA adapter args only for `intellvm`; intellvm-oneapi-2026.1 is configured only in oneapi-cuda128-hpc-upstream.rc, which hard-codes sm_75. Validation item: does sycl-ls show the CUDA device with the v6.3.0 adapter?
- Correction: intellvm builds only the unified-runtime subdirectory, not full LLVM; earlier "LLVM dominates" estimate was wrong.
- Docs/skills survey (background agent, read-only) saved to notes/docs-skills-survey.md.
- Failed attempt 2 (SDK, 09:21-09:25): intellvm configure failed: "The CXX compiler identification is unknown ... icpx: error: C++ header location not resolved; check installed C++ dependencies" (logs/sdk.attempt1.log l.5389-5417).
  Cause: Ubuntu 26.04 ground installs gcc-16 (pulled by gfortran-16) but no g++-16/libstdc++-16-dev; only /usr/include/c++/15 exists. oneAPI 2026.1 icpx/icx choose the newest GCC dir (16) -> no C++ headers. The validated catalog build likely predates gcc-16 in the 26.04 archive.
  Fix (local, no repo change): derived layer ground-fix/Dockerfile appending `--gcc-install-dir=/usr/lib/gcc/x86_64-linux-gnu/15` to icpx.cfg and icx.cfg (not ifx.cfg: ifx warns "unknown option" and works without it). Tag bigdft/ground:oneapi-2026.1-ubuntu26-cuda13.3-lean-gcc15. Verified: icpx C++ (std::vector), icx C, ifx Fortran, mpiicpx compile and run.
  Upstream proposal: fix in ContainerXP Dockerfile-ground-oneapi-latest (pin gfortran-15 or write the cfg lines). Porting rule: on a new distro check `ls /usr/lib/gcc/*/` vs `/usr/include/c++/*` before building.
- SDK attempt 2 relaunched on the -gcc15 base.
- Failed attempt 3 (SDK on -gcc15 base, 09:26:55-09:31:32): compilers OK; intellvm (UR v6.3.0) configure fails at source/adapters/cuda/CMakeLists.txt:70 "set_target_properties called with incorrect number of arguments".
  Cause: v6.3.0 passes ${CUDAToolkit_INCLUDE_DIRS} unquoted; CUDA 13.x FindCUDAToolkit returns two dirs (include;include/cccl). UR v7.0.0 quotes the variables (checked raw sources of both tags). => UR 6.3.0 incompatible with CUDA 13; use intellvm-oneapi-2026.1 (v7.0.0), introduced 2026-09-02 (80888426a, 1b9dbbdea) for the cuda128 chain only; oneapi-cuda-hpc-upstream.rc (5d01a9ebb, 2026-08-31) was never updated.
- Test (container, -gcc15 base): UR v7.0.0 unified-runtime with CUDA adapter sm_120 against CUDA 13.3:
  * without -DCMAKE_POSITION_INDEPENDENT_CODE=ON: configure OK, link fails "relocation R_X86_64_32 ... recompile with -fPIC" in libur_common.a (logs/ur7-link-error.log). Plausibly the earlier "7.0.0 does not work on Ubuntu 26" observation.
  * with PIC ON (as the rcfile passes): configure + build OK -> libur_adapter_cuda.so.0.12.0 (logs/ur7-test-pic.log).
  => no evidence that this chain needs Ubuntu 24.04.
- Local patch to the export (notes/suite-local.patch): module_cmakeargs["intellvm-oneapi-2026.1"] = module_cmakeargs["intellvm"] in rcfiles/oneapi-cuda-hpc-upstream.rc. Proposed upstream fix.
- Ground r2 started 09:31:50 with --build-arg EXTRA_APT_PACKAGES='g++-16' (no cfg hack), tag ...-lean-r2.
- Validation additions requested by the owner: onemath headers usable from the SDK.
- Ground r2 OK: 09:31:50 -> 09:49:33 UTC, bigdft/ground:oneapi-2026.1-ubuntu26-cuda13.3-lean-r2 id ece1d2b8daee. With EXTRA_APT_PACKAGES='g++-16': /usr/include/c++/{15,16}; icpx C++, mpiicpx, ifx compile+run without any cfg change. The -gcc15 layer is obsolete.

## Step 2a (final attempt): SDK on ground r2, +oneapi, patched export
- Final SDK OK: 09:49:55 -> 10:05:19 UTC (15 min), bigdft/core-sdk:oneapi-2026.1-ubuntu26-cuda13.3-blackwell120-r1 id 059b74fa2abd, size 33.1GB.
  Modules installed (31): boost swig GaIn libxc spglib-dev fftw-double spfft spla costa fmt camp umpire gsl hdf5 sirius libyaml PyYAML simgrid-dev sphinx-fortran libffi ninja meson glib gobject-introspection glib-post pygobject intellvm-oneapi-2026.1 onemath dbfft kokkos fftw-float kokkosfft 

## Step 4a: SDK validation (logs/sdk-validate.log, sycl-debug.log, sycl-trace.log)
- OK: CODENAME=oneapi-cuda-hpc, BIGDFT_KOKKOS_CUDA_ARCH=BLACKWELL120; no stubs in LD_LIBRARY_PATH; nvidia-smi cc 12.0, driver 595.99.02; clinfo: NVIDIA CUDA OpenCL platform + Intel OpenCL CPU + POCL.
- OK: Kokkos 5.2.2 with KOKKOS_ENABLE_CUDA (arch macro to confirm); onemath header /opt/upstream/include/oneapi/math.hpp, libonemath + libonemath_dft_cufft + mklcpu; SYCL test program compiles for nvptx64 sm_120.
- OK: native CUDA kernel (nvcc 13.3 -arch=sm_120) runs (h[7]=14, no error).
- OPEN ISSUE: SYCL on CUDA fails. sycl-ls: "cuda backend failed with error: 7 (UR_RESULT_ERROR_INVALID_BINARY)". SYCL_UR_TRACE: urDeviceGet on the CUDA platform returns INVALID_BINARY (platform enumeration succeeds). Adapter libur_adapter_cuda.so.0.12.0 (UR v7.0.0) contains no device code; NEEDED includes libumf.so.1 and MPI libs. UR build fetched UMF 1.0.0-rc2 from GitHub while oneAPI ships intel-oneapi-umf-1.1. Hypothesis: UMF ABI/feature mismatch (CUDA memory provider) at urDeviceGet. Timeboxed (15 min); not resolved.

## Step 3: Suite build in the SDK
- oneapi-cuda-hpc.rc enables --enable-kokkos --enable-cuda-gpu (+ --enable-sirius for psolver/bigdft) and builds psolverkokkos with nvcc_wrapper: one build gives both Kokkos and native CUDA backends.
- Command: container bigdft-suite-build from the SDK image running /bin/compile_bigdft-suite.sh (Installer.py build -f oneapi-cuda-hpc.rc -y in /opt/bigdft).
- Failed attempt 4 (Suite, 1 s): /bin/compile_bigdft-suite.sh exits 3. The container entrypoint already ran oneAPI setvars.sh; the wrapper sources it again via BIGDFT_TOOLCHAIN_INIT, setvars prints "already run ... Skipping" and returns 3, and `set -euo pipefail` aborts. Wrapper bug (ContainerXP Dockerfile-bigdft-sdk, compile_bigdft-suite.sh / bigdft-source-toolchain.sh). Workaround: run the same Installer.py command directly in the entrypoint-initialized shell.
- Suite build OK: 10:07:59 -> 10:12:55 UTC (5 min). Modules: psolverkokkos futile atlab ntpoly chess psolver libABINIT liborbs PyBigDFT bigdft. "SUCCESS: The Installer seems to have built correctly bigdft bundle", install in /opt/bigdft/install. Committed as bigdft/core-built:oneapi-2026.1-ubuntu26-cuda13.3-blackwell120-r1.

## Step 4b: PSolver validation (validate/psolver-validate.sh, results-r4 kokkosgpu, results-r5 cpu+cuda)
- Harness: PSolver's own regression targets (refs *.ref.yaml + tols.yaml, fldiff_yaml). Tests PS_Basics_ortho and Fock.
- Prerequisites found: export I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx (bug 11); strip /stubs from LD_LIBRARY_PATH (bug 12). With that, libcuda.so.1 => /usr/lib/x86_64-linux-gnu/libcuda.so.1 (host driver).
- CPU: Fock Succeeded 0.0e+00; PS_Basics_ortho Succeeded 1.8e-12.
- Kokkos-CUDA (accel KOKKOSGPU, output MODEL_KOKKOS 5): Fock 0.0e+00; PS_Basics_ortho 9.4e-12. (make check-kokkos-gpu)
- Native CUDA (accel CUDA, output MODEL_CUDA 1): Fock 0.0e+00; PS_Basics_ortho 9.4e-12.
- My own harness mistakes (not code bugs): sed delimiter, root-owned output, inline -i YAML breaking the regtest parser (use -f file), comma CHECK_ONLY for check.

## Step 4c: BigDFT validation (validate/bigdft-variants.sh; logs/bigdft-variants.log)
- Input: tests/DFT/cubic/GPU (Si8, periodic cell 5.4298 A, HGH psppar.Si), harness-generated input.yaml; variants by perf:accel and psolver:setup:accel.
- CPU reference (perf NO): E = -31.3456915821326234 Ha, charge 31.999999999945, 9 iterations. Iteration 1 matches the 2013 reference to 8e-9 Ha.
- PSolver on GPU (perf NO + psolver KOKKOSGPU -> MODEL_KOKKOS; + psolver CUDA -> MODEL_CUDA; GPU process seen): E = -33.6779824195969013 Ha for both; identical gnrm/D trajectory to CPU; constant offset -2.3322908375 Ha (bug 13). Control CPU + explicit psolver block: -31.3456915821326234 Ha.
- Native CUDA wavefunctions (perf CUDAGPU): GPU used but charge 0.0, NaN (bug 14). Harness text check false pass (bug 15).
- The CUDA-enabled bigdft binary does not start without the NVIDIA driver (--gpus all): libcuda.so.1 missing even for CPU runs. Porting rule.
- Free-BC control (validate/bigdft-freebc.sh, N2, hgrid 0.4, HGH psppar.N): CPU -19.8872659858516414 Ha; KOKKOSGPU and CUDA -19.8872659858516556 Ha; difference -1.4e-14 Ha (below the 1.1e-10 Ha threshold used by BigDFT's harness for this kind of comparison). The periodic offset (bug 13) disappears in free BC, consistent with a G=0/average-potential convention difference in the GPU kernels for periodic BC.

## Step 5: capsule draft
- capsule-memory/ (memory.json format 1.1: 26 records, 41 artifacts, 8 external artifacts = 3 image IDs + 5 full-log SHA-256) -> capsule-maker create --tag bigdft-install -> capsule-draft/ (42 inventoried files incl. SUMMARY.md), content id sha256:a31370aa827ef85db9f5766ebafa4506439d92c7d5b81fc5a42834c9d430f65f.
- verify --trust-code: integrity True, tests passed (tests/test_recorded_numbers.py: 8 consistency checks with stated tolerances). Export refused until human approval (expected).
- Lesson: create packages only artifacts referenced by selected records; the test file must be referenced (first build had no tests).

## Step 6: SIRIUS (owner request: inspect GPU capability, CPU first)
- Baseline CPU (core-built image): tests/DFT/sirius/Si (method sirius, full-potential LAPW+lo, itermax 1). SIRIUS SCF converges: Total energy -269.30532785 Ha, Efermi 0.90814766; then aborts "gemm<complex<double>> ... not compiled with ScaLAPACK" (bug 16). Reference Si.out.ref: -268.97384241 Ha, Efermi 0.93629787, from an older SIRIUS; 0.33 Ha difference, not interpreted (possible change of defaults between versions; to be checked by the owner).
- Si_pseudo cannot run (reference naming, bug 17).
- Configuration found: SIRIUS_USE_CUDA/MKL/SCALAPACK=OFF, SPLA_GPU_BACKEND=OFF, Umpire ENABLE_CUDA=Off.
- Experiment: scratch container sirius-exp from core-built, rcfile overlay copied to /opt/bigdft/rcfiles-overlay (BIGDFT_RCFILES_DIR), stage cpu-scalapack: SIRIUS with -DSIRIUS_USE_MKL=ON -DSIRIUS_USE_SCALAPACK=ON, `bigdft-upstream ... buildone sirius`.
- SIRIUS CPU with ScaLAPACK (overlay attempts 1-7, logs/sirius-cpu.attempt*.log):
  1. bigdft-upstream exits 3: same setvars bug as compile_bigdft-suite.sh (bug 4); jhbuild called directly.
  2. jhbuild skipped ("not updated"); use buildone -f -a -c.
  3. forcing mpicxx (= icpx) broke fmt consteval; the original SIRIUS build used /usr/bin/g++. MKL_MPI defaulted to mpich; set intelmpi.
  4. libsirius built but SIRIUS apps failed to link ScaLAPACK/BLACS.
  5-6. global linker flags broke CMake checks (OpenMP_Fortran).
  7. -DSIRIUS_USE_MKL=ON -DSIRIUS_USE_SCALAPACK=ON -DCMAKE_CXX_COMPILER=/usr/bin/g++ -DMKL_MPI=intelmpi -DSIRIUS_BUILD_APPS=OFF: success (CMakeCache MKL ON, SCALAPACK ON).
  BigDFT then fails "libsirius_cxx.so: undefined symbol: Csys2blacs_handle" (bug 18). With LD_PRELOAD of the MKL ScaLAPACK/intel_lp64/sequential/core/blacs_intelmpi set for bigdft only: Si test rc 0, Energy -269.305328214303245 Ha (SCF unchanged; post-SCF step now completes). Image bigdft/core-built:...-sirius-scalapack (scratch).
- GPU stage launched: umpire spfft spla sirius with CUDA (CMAKE_CUDA_ARCHITECTURES=120).
- GPU stage attempt 1: umpire configure failed, nvcc "unsupported Intel ICX compiler" (CUDA host compiler inherited icpx) -> added -DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++.
- GPU stage attempt 2: umpire build failed: (a) installed camp built without CUDA ("no type named 'Cuda' in namespace 'camp::resources'"), so camp would need a CUDA rebuild; (b) BLT CUDA smoke test uses cudaDeviceProp::memoryClockRate, removed in CUDA 13. Umpire GPU deferred; SIRIUS 7.10 has no Umpire option, so trying spfft spla sirius with CUDA and Umpire left CPU-only.
- SIRIUS GPU build OK (spfft, spla, sirius; sm_120 in libsirius_cxx.so and libspfft.so). The Si run with processing_unit gpu selects the GPU ("[info] processing unit: GPU") but aborts: Umpire 'Allocator "PINNED" not found'. The cpu run also aborts there after its SCF (-269.30532785 Ha). => Umpire (and camp) must be built with CUDA. Note: BigDFT sirius_config must be a JSON *string*, not a YAML mapping (otherwise SIRIUS tries to open file "__not_a_value__").
- Attempt: camp + umpire with CUDA, tests off; then sirius relink.
- camp (v2024.07.0) builds with CUDA. Umpire v2024.07.0 with CUDA fails: CudaAdviseOperation.cpp cudaMemAdvise int -> cudaMemLocation (CUDA 13 API change). Stopped: needs an Umpire version bump in the moduleset (bug 19). SIRIUS GPU on CUDA 13.3 not achieved; what works: SIRIUS CPU with MKL+ScaLAPACK (diagnostic preload for bug 18).
- Bug 18 consumer-side fix tested: adding -lmkl_scalapack_lp64 -lmkl_blacs_intelmpi_lp64 to bigdft --with-ext-linalg (rcfile overlay; Installer buildone skipped the module -> jhbuild buildone -f -a -c) links MKL ScaLAPACK/BLACS into bigdft. The Si run then printed "FAKE DESCINIT" and exited rc 0 (CheSS blacs_fake.f90, bug 20). Rebuild of futile/chess/psolver/bigdft with --with-blacs/--with-scalapack (MKL) launched.
- Owner request: PBE test with a psp available in both codes. tests/DFT/sirius/Si_pseudo uses PBE (XC_GGA_X_PBE+XC_GGA_C_PBE) and Si.json converted from Si.pbe-q4-hgh-Sahas.UPF (NC, NLCC, Zval 4). Identity with PyBigDFT Database/psppar/SS/psppar.Si.yaml verified: local potential matches the HGH formula with SS parameters to 1.08e-12 Ha on 535 grid points (logs/psp-identity-check.log). SIRIUS json stores potentials in Hartree.
- ScaLAPACK solved by rcfile (no preload): MKL scalapack/blacs inside --with-ext-linalg for futile, chess, psolver, bigdft (linalg.m4 with ext-linalg only probes pdsygvx+blacs_get inside that line; --with-scalapack/--with-blacs are ignored). Result: libCheSS exports 0 descinit (USE_BLACS true, fakes not compiled); bigdft links libmkl_scalapack_lp64.so.2 and libmkl_blacs_intelmpi_lp64.so.2; SIRIUS Si rc 0, Energy -269.305328214293866 Ha, no FAKE. Image ...-sirius-cpu-scalapack-ok (scratch).
- PBE cross-code comparison (validate/pbe-compare.sh, results-pbe/, logs/pbe-compare.log), Si8 diamond conventional cell a = 10.2609 bohr (5.4298 A), Gamma only, PBE, identical SS HGH-K+NLCC Si psp (BigDFT psppar from PyBigDFT Database/psppar/SS; SIRIUS Si.json from Si.pbe-q4-hgh-Sahas.UPF):
  * SIRIUS (method sirius, pseudopotential, smearing 0.001 gaussian, -TS = 0, band gap 0.248 eV): gk_cutoff 8 -> -55.92122716 Ha (25 SCF it.); gk_cutoff 10 (pw 20) -> -55.92196362 Ha (29 SCF it., dE 3e-13). Cutoff change 7.4e-4 Ha.
  * BigDFT wavelets (ixc -101130 = libxc PBE, "HGH-K + NLCC", periodic, rmult [5,8], gnrm_cv 1e-5): h 0.35 -> -55.92198097 Ha; h 0.25 -> -55.92199741 Ha. Grid change 1.6e-5 Ha.
  * Difference at finest settings: 3.4e-5 Ha total = 4.2e-6 Ha/atom, below the 1 mHa/atom cross-code criterion and below SIRIUS's own cutoff change (residual = SIRIUS cutoff convergence).
  * SIRIUS Si_pseudo test as shipped (1 atom, 5 bohr cubic): -6.70849881 Ha (no reference compared; its reference naming is broken, bug 17).
- Umpire/camp v2026.07.2 (moduleset overlay, release tarballs, bundled BLT): camp OK with CUDA; Umpire needs g++ (fmt consteval with icpx) and installs into its source dir (bug 21; copied into /opt/upstream, -Dumpire_DIR). SIRIUS 7.10 then builds with SIRIUS_USE_CUDA=ON + ScaLAPACK.
- SIRIUS GPU validation (validate/pbe-gpu.sh, results-pbe-gpu/, logs/pbe-gpu.log), Si8 PBE gk 10: processing_unit cpu -55.9219636242129354 Ha (6.2 s); processing_unit gpu ("processing unit : GPU") -55.9219636242125375 Ha (5.5 s); GPU-CPU = 4.0e-13 Ha; both equal the earlier CPU-only build result -55.9219636242119691 to 1e-12 Ha. Image ...-sirius-gpu-umpire2026 (scratch).
- UPF/JSON generalisation (owner request): scripts/hgh2sirius.py generates SIRIUS species JSON directly from BigDFT HGH/HGH-K(+NLCC) psppar YAML (PyBigDFT Database). Conventions found: beta = 2 r p_i^l(r); D_ion = h/4 (PyBigDFT h order [h11,h22,h33,h12,h13,h23]); core = c_core/(4 pi) exp(-r^2/2rc^2); potentials in Ha; log grid r0=6.513e-5, ratio 1.0125785, 1141 pts. Approximation: total_charge_density (initial guess only) = Gaussian.
  * Field-by-field vs shipped Si.json (from Si.pbe-q4-hgh-Sahas.UPF): grid 3.0e-13 (rel), local 1.5e-12 Ha, core 4.1e-11, D_ion 6.5e-12, beta 1S/2S/1P 4.2e-11/6.2e-11/6.0e-12.
  * End-to-end: Si8 PBE gk10 with generated Si.json -55.9219636242559 Ha vs shipped -55.9219636242129 Ha (4.3e-11 Ha) (logs/pbe-gen.log).
  * Second element, diamond C (8 atoms, a = 6.7406 bohr, PBE, SS psppar.C, SIRIUS C.json generated): SIRIUS gk12 -52.0518824471, gk14 -52.0519354053 (5.3e-5 change); BigDFT h0.25 -52.0519354345, h0.18 -52.0519373315 (1.9e-6 change); finest-setting difference 1.9e-6 Ha = 2.4e-7 Ha/atom (logs/pbe-compare-C.log).
