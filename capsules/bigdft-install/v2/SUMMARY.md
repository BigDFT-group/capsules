# Research Capsule

Install and validate BigDFT devel on bare-metal remote HPC systems and port the build to additional architectures

Origin: local-json — Bare-metal HPC extension curated from the December 2026 Summer and Adastra installation and RemoteManager staging work.

## Knowledge

### corr-cudagpu-dead (correction, verified)

Correction of res-cudagpu (its remark 'kernels are compiled for sm_120' was wrong): accel CUDAGPU is a dead option. init_material_acceleration has the GPUconv switch commented out and only sets futile's GPUblas; src/CUDA/Makefile.am compiles only commonDef.cpp and cudafct.cu (kernel sources are EXTRA_DIST); libbigdft-1.so contains 0 kernel functions (libPSolver 110). GPUblas routes futile BLAS wrappers to cublas_fake.f90, whose every routine is stop 'FAKE ...' (exit 0). Use OCLGPU for convolutions and PSolver CUDA/KOKKOSGPU for the Poisson solver.

Evidence: ev-bigdft
Provenance: run-2026-12-01
Supersedes: res-cudagpu

### corr-sirius-gpu (correction, verified)

Correction of q-sirius-gpu: SIRIUS is no longer CPU-only. With MKL ScaLAPACK, Umpire/camp v2026.07.2 and CUDA flags for spfft/spla/umpire/sirius (sm_120, g++ host), SIRIUS runs on the GPU and reproduces the CPU energy to 4e-13 Ha (res-sirius-gpu).

Evidence: ev-sirius
Provenance: run-2026-12-01
Supersedes: q-sirius-gpu

### ctx-host (context, verified)

Reference workstation: RTX 5070 Ti Laptop GPU (Blackwell, compute capability 12.0, 12 GB), driver 595.99.02, Docker 29.1.3 with NVIDIA runtime and legacy builder (no buildx), 24 cores, 62 GB RAM.

Evidence: ev-build, ev-sdk-validate
Provenance: run-2026-12-01
Supersedes: none

### ctx-license (context, verified)

License decided by the owner on 2026-12-04: Apache-2.0 for the material of this capsule (LICENSE, LICENSE-NOTE.md). Changes to BigDFT Suite files are Suite commits under the Suite's license; external artifacts are referenced by digest only.

Evidence: ev-owner-2026-12-04
Provenance: owner-2026-12-04
Supersedes: none

### ctx-sources (context, verified)

Sources: ContainerXP 7765ad82240881d906c0d6e71682c8915301f69c; BigDFT Suite devel 1cafd12b7 exported with git archive (the local checkout had 267 uncommitted changes and was not used); local one-line rcfile patch for UR v7.0.0.

Evidence: ev-build
Provenance: run-2026-12-01
Supersedes: none

### dec-chain (decision, verified)

Use codename oneapi-cuda-hpc (Ubuntu 26.04, oneAPI 2026.1, CUDA 13.3) with BIGDFT_KOKKOS_CUDA_ARCH=BLACKWELL120: sm_120 requires CUDA >= 12.8 and oneapi-cuda128-hpc-upstream.rc hard-codes sm_75. Core SDK (core-upstream-suite).

Evidence: ev-build
Provenance: run-2026-12-01
Supersedes: none

### dec-ci-v3 (decision, verified)

Owner decisions on the BigDFT CI proposal (2026-12-01): (1) the stand-alone crosscheck script is only a blueprint; tests must use references and tolerance files in the usual scheme; (2) no cross-code comparison in CI: the SIRIUS reference is validated offline against BigDFT, CI protects the SIRIUS code path against regression, BigDFT is covered by other tests.

Evidence: ev-ci
Provenance: run-2026-12-01, owner-2026-12-01
Supersedes: q-ci-crosscheck

### dec-gcc16 (decision, verified)

On Ubuntu 26.04 build the ground image with --build-arg EXTRA_APT_PACKAGES='g++-16' so that every installed GCC has C++ headers; no change to the oneAPI configuration is then needed.

Evidence: ev-build
Provenance: run-2026-12-01
Supersedes: none

### dec-sirius-scalapack (decision, verified)

Build SIRIUS 7.10 with -DSIRIUS_USE_MKL=ON -DSIRIUS_USE_SCALAPACK=ON -DMKL_MPI=intelmpi, g++ as C++ compiler and SIRIUS_BUILD_APPS=OFF; put MKL ScaLAPACK/BLACS inside --with-ext-linalg (mkl_configuration) for futile, chess, psolver and bigdft. With --with-ext-linalg, linalg.m4 detects ScaLAPACK only inside that line; this removes CheSS's exit-0 fake BLACS routines.

Evidence: ev-sirius
Provenance: run-2026-12-01
Supersedes: none

### dec-suite-commits (decision, verified)

The BigDFT Suite changes found and validated in this work (UR v7 rcfile arguments; CUDA stub off LD_LIBRARY_PATH and MKL ScaLAPACK for futile/chess in oneapi-cuda-hpc.rc; Umpire/camp v2026.07.2; SIRIUS CPU/GPU settings in a dedicated rcfile pair oneapi-cuda-sirius(.rc, -upstream.rc); Si8-sirius/Si8-siriusgpu regression tests; CI jobs gated by RUN_SIRIUS_TESTS) are provided as Suite commits on branch feat/sirius-oneapi-cuda (devel 1e61016a4), proposed for merging. SUITE-CHANGES.md lists them with the bugs they fix.

Evidence: ev-owner-2026-12-04
Provenance: owner-2026-12-04
Supersedes: none

### dec-umpire2026 (decision, verified)

For SIRIUS on the GPU with CUDA 13, bump Umpire and camp to v2026.07.2 (release tarballs with bundled BLT); build Umpire with g++, CUDA host compiler g++ for all CUDA modules, CMAKE_CUDA_ARCHITECTURES=120.

Evidence: ev-sirius
Provenance: run-2026-12-01
Supersedes: none

### dec-ur7 (decision, verified)

Use +oneapi (intellvm-oneapi-2026.1, Unified Runtime v7.0.0) and give it the CUDA adapter arguments via a local rcfile patch. UR v6.3.0 cannot configure against CUDA 13 (unquoted CUDAToolkit_INCLUDE_DIRS, two dirs in CUDA 13); v7.0.0 quotes them and builds with PIC.

Evidence: ev-build
Provenance: run-2026-12-01
Supersedes: none

### ev-accuracy (evidence, verified)

Logs of the BigDFT grid scans (Si8, Si64) and the SIRIUS cutoff scan with the identical SS HGH-K+NLCC psp, used to validate the SIRIUS build against BigDFT.

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### ev-bigdft (evidence, verified)

BigDFT variant runs (Si8 periodic; N2 free BC), GPU usage probe, CPU vs CUDAGPU comparison, harness text vs yaml check.

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### ev-build (evidence, verified)

Build evidence: ground validation, failure excerpts of the failed attempts, SHA-256 of the full logs, UR v7.0.0 PIC/no-PIC tests, stub diagnosis.

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### ev-ci (evidence, verified)

Outputs of the CI v3 harness runs (exit codes of the exact CI commands, fldiff_yaml report verdicts per configuration) and the owner's CI decisions as recorded in notes/CI-PROPOSAL.md.

Evidence: none
Provenance: run-2026-12-01, owner-2026-12-01
Supersedes: none

### ev-owner-2026-12-04 (evidence, verified)

Owner decisions in the capsules conversation, 2026-12-04: the SIRIUS-related build changes are BigDFT Suite commits (SUITE-CHANGES.md); the capsule is licensed under Apache-2.0 (LICENSE-NOTE.md).

Evidence: none
Provenance: owner-2026-12-04
Supersedes: none

### ev-psolver (evidence, verified)

PSolver regression reports (PS_Basics_ortho, Fock) for CPU, Kokkos-CUDA and native CUDA, with the backend actually used.

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### ev-recipe (evidence, verified)

Outputs of the recipe validation: patch application, rebuild summary, CI tests on the rebuilt image, stub-free bigdftvars.sh check.

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### ev-sdk-validate (evidence, verified)

SDK validation output: environment, stub hygiene, nvidia-smi, clinfo, sycl-ls failure with UR traces, Kokkos config, onemath header and libraries.

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### ev-sirius (evidence, verified)

SIRIUS evidence: CPU+ScaLAPACK final run, rcfile relink logs, PBE cross-checks Si8 and C8, GPU vs CPU, generated-psp run, psp identity check, failure excerpts of the SIRIUS/Umpire attempts, generated C.json.

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### fail-buildx (failed_attempt, verified)

docker build --progress=plain failed instantly: no buildx on the host; the legacy builder rejects --progress. Fixed by dropping the flag.

Evidence: ev-build
Provenance: run-2026-12-01
Supersedes: none

### fail-gcc16 (failed_attempt, verified)

First SDK build: intellvm configure failed, 'icpx: error: C++ header location not resolved'. Ubuntu 26.04 installs gcc-16 (via gfortran-16) without g++-16; icpx picks GCC 16. Fixed by dec-gcc16 (a cfg-based GCC 15 pin also worked).

Evidence: ev-build
Provenance: run-2026-12-01
Supersedes: none

### fail-mpi-fc (failed_attempt, verified)

make check in the build tree failed: Intel MPI mpif90 called gfortran because I_MPI_F90/CC/CXX are only set inside the Installer. Worked around by exporting I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx.

Evidence: ev-psolver
Provenance: run-2026-12-01
Supersedes: none

### fail-sirius (failed_attempt, verified)

SIRIUS path failures and fixes: default build aborts after SCF (no ScaLAPACK); icpx breaks fmt consteval (use g++); MKL_MPI defaulted to mpich; SIRIUS apps fail to link ScaLAPACK (apps off); global linker flags break CMake OpenMP_Fortran detection; libsirius_cxx lacks ScaLAPACK dependency (link it in BigDFT linalg); CheSS fakes stop with exit status 0; nvcc rejects icx host; Umpire 2024.07 incompatible with CUDA 13; SIRIUS+CUDA needs Umpire PINNED allocator; Umpire 2026 installs into its source dir under jhbuild.

Evidence: ev-sirius
Provenance: run-2026-12-01
Supersedes: none

### fail-stubs (failed_attempt, verified)

First GPU test runs failed with 'cudaErrorStubLibrary' (Kokkos) and 'GPUassert: CUDA driver is a stub library' (futile): oneapi-cuda-hpc.rc l.27 prepends the CUDA stub dir to LD_LIBRARY_PATH and the Installer freezes it into bigdftvars.sh. Worked around by stripping /stubs from LD_LIBRARY_PATH.

Evidence: ev-build, ev-psolver
Provenance: run-2026-12-01
Supersedes: none

### fail-ur63 (failed_attempt, verified)

Second SDK build: UR v6.3.0 CUDA adapter configure failed at source/adapters/cuda/CMakeLists.txt:70 (set_target_properties wrong argument count) against CUDA 13.3. Fixed by dec-ur7.

Evidence: ev-build
Provenance: run-2026-12-01
Supersedes: none

### fail-wrapper (failed_attempt, verified)

/bin/compile_bigdft-suite.sh exits 3 in 1 s: it re-sources oneAPI setvars.sh already sourced by the container entrypoint, and set -e aborts. Worked around by calling Installer.py build directly.

Evidence: ev-build
Provenance: run-2026-12-01
Supersedes: none

### hpc-adastra-genoa-result (result, verified)

Genoa native compilation and client imports passed with Cray GNU wrappers, Cray MPICH, FFTW and LibSci. Slurm and threaded MPI probes worked. BigDFT H2 runs timed out during startup on compute nodes and the numerical gate remains unresolved.

Evidence: hpc-native-ledger
Provenance: hpc-native-installation-session
Supersedes: none

### hpc-adastra-genoa-startup (failed_attempt, verified)

A compute-node debugger sample caught startup in the dynamic loader. Scratch staging still left both CLI help and H2 runs timing out. The sample identifies a startup stage but does not establish a root cause.

Evidence: hpc-native-ledger
Provenance: hpc-native-installation-session
Supersedes: none

### hpc-h2-smoke-example (procedure, unverified)

A reconstructed H2 input and Python sanity check provide a portable start for a CPU smoke. The observed Summer run was -1.135757398372 Ha. The included checker requires a finite energy in a deliberately broad interval rather than claiming convergence or GPU equivalence.

Evidence: hpc-native-ledger
Provenance: hpc-native-installation-session, hpc-tested-suite
Supersedes: none

### hpc-native-ledger (evidence, verified)

Sanitized evidence from native HPC builds, H2 checks, cluster access, and the RemoteManager staging tests. The evidence ledger distinguishes observed results from candidate procedures.

Evidence: none
Provenance: hpc-native-installation-session
Supersedes: none

### hpc-native-porting (procedure, unverified)

Carry a pinned source, per-ABI prefixes, matched MPI, PIC dependency handling, and separate link, launch, client and numerical checks to each new architecture. The porting checklist distinguishes Summer recovery observations from decisions to revalidate on another site.

Evidence: hpc-native-ledger
Provenance: hpc-native-installation-session
Supersedes: none

### hpc-native-procedure (procedure, unverified)

The native installation guide specifies source staging, separate prefixes, matching compiler and MPI modules, shared/PIC dependencies, explicit ASE and Biopython, and a build and client validation sequence. Capsule reference rcfiles represent the observed settings. They were checked offline and the underlying cluster observations are recorded separately.

Evidence: hpc-native-ledger
Provenance: hpc-native-installation-session, hpc-tested-suite, hpc-cines-guide
Supersedes: none

### hpc-native-remotemanager (procedure, verified)

The RemoteComputer integration was staged offline for Summer CPU and Adastra Genoa, MI250X and MI300A. A localhost stub reached the configured native build driver. Live submission evidence comes from direct site schedulers and does not establish live use of the new RemoteManager-generated jobs.

Evidence: hpc-native-ledger
Provenance: hpc-native-installation-session, hpc-remotecomputer-catalog, hpc-rookery-adastra-pr, hpc-marketplace-pr
Supersedes: none

### hpc-native-scope (correction, verified)

The previously open native remote installation was carried out for Summer CPU and Adastra Genoa. Summer passed an H2 calculation on Torque. Adastra Genoa installed and still needs an end-to-end compute-node pass. HPC Rookery was identified as a facility integration. The parent’s ContainerXP client/Suite SDK, runtime image and issue follow-ups remain separate.

Evidence: hpc-native-ledger
Provenance: hpc-native-installation-session, hpc-rookery-adastra-pr
Supersedes: q-next

### hpc-outstanding-gpu (question, unresolved)

MI250X oneAPI syntax checking passed for gfx90a. MI250X and MI300A still need a native Suite build, HIP Kokkos and SYCL/oneMath feature and runtime verification, then a small CPU-versus-GPU numerical cross-check. MI300A uses gfx942 and the MI300 Slurm constraint.

Evidence: hpc-native-ledger
Provenance: hpc-native-installation-session, hpc-cines-guide
Supersedes: none

### hpc-summer-result (result, verified)

BigDFT devel 1a73391b6 installed natively on Summer using GNU 9.3 through Intel MPI 2020, MKL and Python 3.12. A Torque job with four reserved slots ran H2 at two ranks and produced -1.135757398372 Ha. PyBigDFT, Futile, ASE and Bio.PDB imports passed.

Evidence: hpc-native-ledger
Provenance: hpc-native-installation-session
Supersedes: none

### hyp-g0 (hypothesis, hypothesis)

The periodic-BC offset comes from a different G=0 (average potential) convention in the GPU PSolver kernels compared with the CPU solver. Supported by the identical trajectories and by its absence in free BC; not yet confirmed in the code. The project owner confirms this is a known issue that would require a partial restructuring of the PSolver acceleration approach; for now it is documented, not fixed.

Evidence: none
Provenance: run-2026-12-01, owner-2026-12-01
Supersedes: none

### proc-build (procedure, verified)

Exact ground, core SDK and Suite build commands, runtime environment workarounds and validation commands for the local workstation (BUILD.md). Scope: container route only (ContainerXP ground + SDK images); no bare-metal installation was executed.

Evidence: ev-build, ev-sdk-validate, ev-psolver, ev-bigdft
Provenance: run-2026-12-01
Supersedes: none

### proc-hgh2sirius (procedure, verified)

scripts/sirius/hgh2sirius.py converts BigDFT HGH/HGH-K(+NLCC) psppar YAML to SIRIUS species JSON (beta = 2 r p, D = h/4, core = c/(4 pi) exp(-r^2/2rc^2), Hartree, log grid). Validated: all fields of the shipped Si.json reproduced to <= 6e-11; Si8 energy with the generated file 4e-11 Ha from the shipped one; used for C8. Initial-guess valence density approximated by a Gaussian.

Evidence: ev-sirius
Provenance: run-2026-12-01
Supersedes: none

### proc-porting (procedure, unverified)

Porting rules for another machine (PORTING-RULES.md): GPU arch to Kokkos arch and minimum CUDA, driver/toolkit, builder, UR v7 + PIC, distribution compilers, clean export, stub hygiene, MPI variables, driver requirement, validation pitfalls. Derived from one machine; to be confirmed by a second installation.

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### proc-recipes (procedure, verified)

Recipes for other machines (container or bare metal): recipes/bigdft-suite-cuda-sirius.patch (patch -p1 on bigdft-suite 1cafd12b7) changes oneapi-cuda-hpc.rc (no CUDA stub on LD_LIBRARY_PATH; MKL ScaLAPACK/BLACS inside --with-ext-linalg also for futile/chess), oneapi-cuda-hpc-upstream.rc (UR v7 CUDA args; SIRIUS 7.x options MKL/ScaLAPACK/OpenMP/MKL_MPI=intelmpi/apps off/g++; SIRIUS+SpFFT+SpLA CUDA with g++ host, switch BIGDFT_SIRIUS_CUDA=0; camp/Umpire CUDA, tests off) and sirius.modules (Umpire/camp v2026.07.2). recipes/bare-metal-env.sh sets the runtime environment. Knobs: BIGDFT_KOKKOS_CUDA_ARCH, CUDA root, /opt/upstream prefix.

Evidence: ev-recipe
Provenance: run-2026-12-01
Supersedes: none

### q-ci-crosscheck (question, superseded)

Owner request: add a BigDFT CI test cross-checking BigDFT wavelets and SIRIUS plane waves on Si8/C8 PBE with identical SS psp (tolerance from the observed convergence), plus SIRIUS GPU vs CPU on GPU runners. Proposal written in notes/CI-PROPOSAL.md (test layout, references, tolerances, integration); nothing committed.

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### q-gitlab-issues (question, unresolved)

GitLab issue drafts for BigDFT Suite on installation/build problems (issue-drafts/, INDEX.md): bugs 12, 6/16/18/19/21, 20, 14, 13, 15/17; ContainerXP items (bugs 1, 3, 4, 7) listed separately. Runtime/physics drafts (07 SCF divergence, 08 virtual states, 09 GGA+NLCC grid) are kept outside this capsule. Posting requires the owner's explicit go per issue.

Evidence: none
Provenance: run-2026-12-01, owner-2026-12-01
Supersedes: none

### q-large-cell-int-overflow (question, unresolved)

Known runtime limitation outside the scope of installation: on one MPI rank with a large per-process size (Si64 h 0.244) the SCF diverges once the DIIS history is full (bug 22). Leading hypothesis (owner): an integer-kind overflow in size computations (default integer instead of futile's f_size_t), expected to be fixed by the f_size_t campaign. Details are in a separate issue draft, not in this capsule.

Evidence: none
Provenance: run-2026-12-01, owner-2026-12-01
Supersedes: none

### q-next (question, superseded)

Not covered yet: client and suite SDK types (ContainerXP catalog/matrix), installation on a remote machine ("HPC rookery", project to be identified), a published runtime image to upgrade the bigdft-runtime capsule, and fixes for the bugs in notes/BUGS.md (21 entries). A bare-metal installation (host compilers/MPI/CUDA, bigdft-upstream into a prefix, then Installer.py) was not executed; records tagged baremetal-applicable are expected to carry over, container-tagged ones not.

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### q-si-fullpot (question, unresolved)

tests/DFT/sirius/Si (full potential) runs without any XC functional (XC terms 0 in both runs); SIRIUS 7.10 gives -269.30532785 Ha vs reference -268.97384241 Ha from SIRIUS 7.2.6, the gap lying in core/valence eigenvalue sums. Proposal: add an explicit functional to the test and regenerate the reference once the solver change is understood; Si_pseudo reference naming broken (bug 17).

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### q-sirius-gpu (question, superseded)

The SIRIUS family (spfft, spla, umpire, sirius) is built CPU-only: the GPU option is commented out in oneapi-sirius.rc (CUDA 10.1 relic) and the CUDA rcfile has no overrides. Planned step 2b: add CUDA overrides with CMAKE_CUDA_ARCHITECTURES=120. Superseded by res-sirius-gpu (2026-12-01).

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### q-sycl (question, unresolved)

SYCL on CUDA fails: urDeviceGet returns UR_RESULT_ERROR_INVALID_BINARY with the UR v7.0.0 CUDA adapter (no device code inside; links libumf.so.1 and MPI). Suspected mismatch between UMF 1.0.0-rc2 fetched by the UR build and oneAPI's UMF 1.1. Known to the owner; not resolved.

Evidence: none
Provenance: run-2026-12-01
Supersedes: none

### res-accuracy-si8 (result, verified)

Si8 PBE (SS HGH-K+NLCC, Gamma) reference E_ref = -55.9219959 Ha = mean of SIRIUS gk16 (-55.92199307) and BigDFT h0.2138 (-55.92199873), which agree to 7e-7 Ha/atom. SIRIUS error vs gk: 6:8.1e-4, 8:9.7e-5, 10:4.1e-6, 16:3.6e-7 Ha/atom (monotonic, slow tail, gk 9 failed rc 2 uninvestigated). Si64: SIRIUS gk10 vs BigDFT h0.244 differ by 4.3e-6 Ha/atom. C8 (psp from hgh2sirius.py): 2.4e-7 Ha/atom.

Evidence: ev-accuracy
Provenance: run-2026-12-01
Supersedes: none

### res-bigdft-free (result, verified)

BigDFT N2 in free BC: CPU PSolver -19.8872659858516414 Ha; KOKKOSGPU and CUDA PSolver -19.8872659858516556 Ha; difference 1.4e-14 Ha (< 1.1e-10 Ha harness threshold).

Evidence: ev-bigdft
Provenance: run-2026-12-01
Supersedes: none

### res-bigdft-periodic (result, verified)

BigDFT Si8 periodic cell: CPU -31.3456915821326234 Ha; KOKKOSGPU and CUDA PSolver -33.6779824195969013 Ha with an identical SCF trajectory (same gnrm and D); constant offset -2.3322908375 Ha from iteration 1 to the end (-0.0729 Ha per electron). An explicit CPU psolver block reproduces the CPU energy.

Evidence: ev-bigdft
Provenance: run-2026-12-01
Supersedes: none

### res-ci-v3 (result, verified)

CI proposal v3 (tests/DFT/sirius/Si8-sirius in SHORT_TESTDIRS, opt-in Si8-siriusgpu via make check-gpu, default tolerances, text precision 1e-7) validated with BigDFT's real harness in the SDK containers: CPU job command exit 0; reproducible to <= 1.4e-12 Ha over 1/2/4 ranks, 1-4 threads, MKL_CBWR AVX2/COMPATIBLE and the CUDA-build image; GPU 2.9e-12 Ha; negative cases fail with exit 2 (pre-fix image with CheSS fakes: Missing Keys; reference shifted by 5.6e-8 Ha). Harness facts: run name = text after the first '_' of the reference; make X.check always exits 0, only report.py fails; the text report passes broken runs (FAKE goes to stderr). Not committed.

Evidence: ev-ci
Provenance: run-2026-12-01
Supersedes: none

### res-cudagpu (result, superseded)

BigDFT native CUDA wavefunction path (perf accel CUDAGPU) uses the GPU but yields total electronic charge 0.0 and NaN energies from iteration 1, with no CUDA error printed; kernels are compiled for sm_120. The same input on CPU converges to -31.3456915821 Ha. BigDFT's text check falsely passes this run; yaml-check reports failure.

Evidence: ev-bigdft
Provenance: run-2026-12-01
Supersedes: none

### res-pbe-c8 (result, verified)

PBE cross-check C8 diamond (a = 6.7406 bohr) with SS psp, SIRIUS species generated by hgh2sirius.py: SIRIUS gk12 -52.05188245, gk14 -52.05193541 Ha; BigDFT h0.25 -52.05193543, h0.18 -52.05193733 Ha; difference 1.9e-6 Ha = 2.4e-7 Ha/atom.

Evidence: ev-sirius
Provenance: run-2026-12-01
Supersedes: none

### res-pbe-si8 (result, verified)

PBE cross-check Si8 diamond (a = 10.2609 bohr, Gamma) with the identical SS HGH-K+NLCC psp: SIRIUS gk8 -55.92122716, gk10 -55.92196362 Ha; BigDFT h0.35 -55.92198097, h0.25 -55.92199741 Ha; difference 3.4e-5 Ha = 4.2e-6 Ha/atom, below 1 mHa/atom and below SIRIUS's cutoff change.

Evidence: ev-sirius
Provenance: run-2026-12-01
Supersedes: none

### res-psolver (result, verified)

PSolver regressions pass in three modes against *.ref.yaml with tols.yaml: CPU (Fock 0.0, PS_Basics_ortho 1.8e-12), Kokkos-CUDA KOKKOSGPU (0.0, 9.4e-12), native CUDA (0.0, 9.4e-12); outputs confirm MODEL_KOKKOS and MODEL_CUDA.

Evidence: ev-psolver
Provenance: run-2026-12-01
Supersedes: none

### res-recipes-validated (result, verified)

The recipe patch, applied as written to the clean r1 image, rebuilds camp/umpire/spfft/spla/sirius (CUDA, MKL, ScaLAPACK ON; Umpire installs into the prefix) and futile/chess/psolver/bigdft (0 CheSS fakes); CI v3 tests pass on it (CPU 1.8e-12, GPU 7.5e-13 Ha). bigdftvars.sh is stub-free when bigdft is built from a stub-free environment. Not validated: fresh Installer build from scratch, bare metal, other GPU archs. Pitfall: docker commit after a --gpus run leaves empty driver placeholder files that break CPU-only runs.

Evidence: ev-recipe
Provenance: run-2026-12-01
Supersedes: none

### res-sdk (result, verified)

Core SDK validated: BIGDFT_KOKKOS_CUDA_ARCH=BLACKWELL120, no stubs in the SDK environment, GPU cc 12.0 visible, NVIDIA CUDA OpenCL platform, Kokkos 5.2.2 with CUDA, onemath header and cuFFT backend library present, native nvcc sm_120 kernel runs.

Evidence: ev-sdk-validate
Provenance: run-2026-12-01
Supersedes: none

### res-sirius-cpu (result, verified)

SIRIUS CPU with ScaLAPACK through the rcfile (no preload): CheSS exports 0 descinit, bigdft links MKL ScaLAPACK/BLACS, tests/DFT/sirius/Si completes (rc 0) with -269.305328214 Ha.

Evidence: ev-sirius
Provenance: run-2026-12-01
Supersedes: none

### res-sirius-gpu (result, verified)

SIRIUS on the GPU (Blackwell sm_120, CUDA 13.3, Umpire 2026.07.2): Si8 PBE gk10 processing_unit gpu -55.9219636242125 Ha vs cpu -55.9219636242129 Ha (4e-13 Ha); output reports processing unit GPU.

Evidence: ev-sirius
Provenance: run-2026-12-01
Supersedes: none

## Source references

- hpc-cines-guide: https://dci.dci-gitlab.cines.fr/webextranet/user_support/index.html — CINES Adastra access, accelerator and Slurm documentation.
- hpc-marketplace-pr: https://github.com/BigDFT-group/BigDFT-Agents/pull/11 — BigDFT-Agents marketplace integration PR, open at capsule preparation.
- hpc-native-installation-session: urn:bigdft:install:native-hpc:2026-12-09 — Sanitized observations from the Summer and Adastra native build, scheduler and smoke sessions.
- hpc-remotecomputer-catalog: https://gitlab.com/l_sim/remote/computers — RemoteComputer machine catalog. Local integration and its availability boundary are described in REMOTEMANAGER.md.
- hpc-rookery-adastra-pr: https://github.com/william-dawson/hpc-rookery/pull/17 — Adastra facility integration PR, open at capsule preparation.
- hpc-tested-suite: https://gitlab.com/l_sim/bigdft-suite/-/tree/1a73391b6b0e9feaa883fed8de05bfdafbbe4801 — Recorded BigDFT Suite source revision, including Adastra rcfiles and Futile allocation behavior.
- owner-2026-12-01: urn:bigdft:install:owner-review:2026-12-01 — Statements by the project owner in the capsules conversation on 2026-12-01 (G=0 offset known; scope question bare-metal vs Docker).
- owner-2026-12-04: urn:bigdft:install:owner-review:2026-12-04 — Decisions of the project owner in the capsules conversation on 2026-12-04: the SIRIUS-related build changes are provided as BigDFT Suite commits; license Apache-2.0 for the capsule.
- run-2026-12-01: urn:bigdft:install:workstation:2026-12-01 — Ground/SDK/Suite builds and GPU validation run on the reference workstation; ContainerXP 7765ad82240881d906c0d6e71682c8915301f69c, BigDFT Suite devel 1cafd12b7 (https://gitlab.com/l_sim/bigdft-suite), Intel LLVM UR v6.3.0/v7.0.0 sources (https://github.com/intel/llvm).

## Conflicts

None declared or detected.

## Evolution

Parent: sha256:39aaa5db849d52cb0bbdfd9c6de4f6927db1b6bc085ad4c5092310a793d9aec6
New records: hpc-adastra-genoa-result, hpc-adastra-genoa-startup, hpc-h2-smoke-example, hpc-native-ledger, hpc-native-porting, hpc-native-procedure, hpc-native-remotemanager, hpc-native-scope, hpc-outstanding-gpu, hpc-summer-result
Revised statuses: q-next

## External artifacts (not automatically fetched)

- image-core-built: docker:bigdft/core-built:oneapi-2026.1-ubuntu26-cuda13.3-blackwell120-r1 (SHA-256 b55db5e1f279805f86daadfa9531cd7269036c9686f335819459bd9eaf37f53b, 9413459066 bytes)
- image-core-built-sirius-cpu: docker:bigdft/core-built:oneapi-2026.1-ubuntu26-cuda13.3-blackwell120-sirius-cpu-scalapack-ok (SHA-256 a47c47c97e1fdf2f64c23f0dc1a6ba8326a2f770b083206635b917afb48b4db7, 9536146061 bytes)
- image-core-built-sirius-gpu: docker:bigdft/core-built:oneapi-2026.1-ubuntu26-cuda13.3-blackwell120-sirius-gpu-umpire2026 (SHA-256 42ce79043cce476ea4dbfe74308a132c0114dd776a135eb99cf261a41a534be0, 9637946003 bytes)
- image-core-sdk: docker:bigdft/core-sdk:oneapi-2026.1-ubuntu26-cuda13.3-blackwell120-r1 (SHA-256 059b74fa2abd4f458a08c60262a31ff99d2d6216aab7230da28d441717562ecf, 9287907397 bytes)
- image-ground-r2: docker:bigdft/ground:oneapi-2026.1-ubuntu26-cuda13.3-lean-r2 (SHA-256 ece1d2b8daeee44e841ef60d51f4986c8dc6fb1b15765839f9c507fb952795e2, 7055256641 bytes)
- log-ground2-log: file:///scratch/bigdft-install/logs/ground2.log (SHA-256 61dbcbd14b9f4a565709b103c0680fba879e052b2e21dfc1ffa5d63b5307f0ab, 222702 bytes)
- log-sdk-attempt1-log: file:///scratch/bigdft-install/logs/sdk.attempt1.log (SHA-256 be90bcc723d564c14184b59f5edb24677dbe3bd3072637d64e7bca715ddf9171, 812960 bytes)
- log-sdk-attempt2-log: file:///scratch/bigdft-install/logs/sdk.attempt2.log (SHA-256 e123f35784fcf98b88a0bc6e79e89b898a29aee378fed7a547e22ae5ba3453d7, 774148 bytes)
- log-sdk-log: file:///scratch/bigdft-install/logs/sdk.log (SHA-256 44d7d4e3f30d719fca6cf38684b9e87c42e39a60a553bcc178d4b16c0903a57b, 12254103 bytes)
- log-suite-log: file:///scratch/bigdft-install/logs/suite.log (SHA-256 a5cb71705e2ecaa2ec5d3eb020fd4d7b46feb3f4507d07e6b86e06e9847fdd59, 577835 bytes)

## Environment

Python >=3.11,>=3.9

## Receiving instructions

Inspect the manifest, knowledge, evidence, procedures, and tests before approval.
Verify integrity and environment requirements. Import/inspection never run code.
Run tests only after explicit trust using `capsule-maker verify PATH --trust-code`.
Checksums establish integrity, not authorship or scientific validity.
