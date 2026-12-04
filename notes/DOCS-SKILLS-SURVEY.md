# Survey: installation docs and skills vs the ContainerXP upstream-SDK route

Read-only survey, 2026-12-01. Suite read from the clean export of devel @1cafd12b7.

## Inventory and staleness

- `project-skills/skills/bigdft-installation/SKILL.md` (545 lines): an
  interactive rcfile generator for bare-metal `Installer.py` builds. It does not
  mention ContainerXP, `bigdft-upstream`, the `-upstream.rc` pairing or Kokkos.
  GPU guidance is `--enable-cuda-gpu` plus `-arch sm_80` (l.304-312).
- `project-skills/skills/containerxp-maintainer/` (SKILL.md, references, agents):
  current. It covers the codename pairing, core/client/suite, stubs vs runtime
  driver and the catalog. It has no concrete commands, no architecture or CUDA
  table, and nothing on the builder or on source export.
- `ContainerXP/README.md`: host wrappers; example images are `bigdft/sdk:oneapi25`.
- `ContainerXP/Dockerfiles/README.md`: **stale**.
  - Its active list (l.15-27) omits `Dockerfile-bigdft-sdk`, `-ci-sdk`,
    `-runtime`, `-ground-oneapi-latest`, `-ground-ci`, flang and nvhpc.
  - It describes ONEAPI 2025.2 and CUDA 12-5.
  - It calls `release-matrix.yaml` the "source of truth" (l.179-182), which
    contradicts the catalog and the skill.
- `container-catalog.yaml`: the live ledger. It has 6 entries, all CUDA ones
  TURING75, and no BLACKWELL120 entry.
- `release-matrix.yaml`: legacy (oneAPI 2025.3, `Dockerfile-bigdft`, tarballs `total`).
- `hpccm/README.md`: unrelated to the current route (CUDA 11.4 examples).
- Suite docs:
  - `INSTALL` and `README`: tarball era.
  - `bigdft-doc/users/install.rst`: pip, Docker `bigdft/runtime:openmpi`,
    conda, spack, brew, source.
  - `bigdft-doc/users/source-install.rst`: rcfile semantics and a short
    two-stage "upstream-suite + no_upstream" section (l.201-227), the closest
    match to the SDK route. It also has 1.8.x/2013 Intel examples (l.230-304)
    and cites `dynamic.rc` and `mira.rc`, now only in `rcfiles/legacy/`.
  - `bigdft-doc/users/minimum-install.rst`: Ubuntu 20.04/WSL2.
  - `bigdft-doc/users/errors-and-fixes.rst`.
  - `bigdft-doc/Dockerfile-tmp`: ubuntu18.04, CUDA 10.2. Dead.

## Gaps and contradictions

1. **GPU/CUDA**: the real rcfiles require `BIGDFT_KOKKOS_CUDA_ARCH` ∈
   {TURING75, BLACKWELL120} (`oneapi-cuda-hpc.rc` l.14-19,
   `-upstream.rc` l.13-33). The Dockerfile receives it as `SDK_KOKKOS_CUDA_ARCH`.
   - No file states that BLACKWELL120 needs CUDA >= 12.8. That is external
     knowledge, and the rcfiles don't check it.
   - Stubs vs driver appear only in the ContainerXP skill and catalog.
2. **Core/client/suite**: they exist only in the ContainerXP skill and in the
   moduleset metamodules (`upstream.modules` l.154-212).
3. **Source of truth**: Dockerfiles/README says the matrix; the skill and the
   catalog say the catalog.
4. **Builder**: legacy vs buildx is undocumented anywhere.
5. **Source export**: the Kokkos and flang catalog entries use `git archive`.
   The cuda12.8 entry copies a local checkout. No skill says to use `git archive`.
6. **Conditions**: SKILL.md l.545 omits kokkos, oneapi, no_intel_gpu,
   python37, cython3, vsim and babel. `+oneapi` gates `intellvm-oneapi-2026.1`
   and `onemath`. The 13.3 catalog entry lacks `oneapi` yet lists intellvm and
   onemath, and its command passes no `SDK_PACKAGES` although the Dockerfile
   requires one.
7. **Versions**: the catalog says Kokkos 5.1.0; the rcfiles hard-code
   `kokkos-5.2.2`. The stub paths are x86_64-only.
8. **Skill rcfile table**: it lacks the oneapi-*, ubuntu-system, kokkos-ci and
   ruche-* files, and does not explain the `-upstream.rc` pairing or
   `/opt/upstream` + `no_upstream`.

## Facts the capsule should capture (testable)

- Ground and SDK: exact commands and build arguments, versions read back from
  the image, base digest, tarball commit, builder and Docker version.
- Source provenance: commit, `git archive` export, no `.git` or dirty files in
  the context.
- Inside the SDK:
  - `BIGDFT_KOKKOS_CUDA_ARCH`;
  - `bigdft-upstream list <root>`;
  - `bigdftvars.sh` and `nvcc_wrapper` present;
  - the Kokkos version.
- CUDA architecture evidence: `cuobjdump --list-elf` showing `sm_120`.
- Stub hygiene: stubs at link time only. With `--gpus all`: `nvidia-smi`,
  `clinfo` (NVIDIA + POCL), `sycl-ls`. Record the host driver.
- Suite build command, rcfile, `install/bin/bigdft` present.
- PSolver GPU test with the declared tolerance; wall times, image sizes,
  failures and fixes.
- The core/client/suite → metamodules and conditions table.

## Proposed docs restructuring (proposal)

1. Choosing a route.
2. Concepts: modulesets, metamodules, conditions, rcfile pairs, /opt/upstream.
3. Bare-metal source install.
4. Two-stage / SDK install.
5. GPU builds.
6. Reference rcfiles table.
7. Errors and fixes.
8. Developer rebuilds.

Also:
- mark `Dockerfiles/README.md` as superseded where it conflicts, and point it to the catalog;
- retire `Dockerfile-tmp`;
- add a container/SDK branch to `bigdft-installation` that hands off to `containerxp-maintainer`.
