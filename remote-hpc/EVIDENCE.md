# Evidence ledger for native HPC installation

These are sanitized observations from the remote installation sessions. The
raw scheduler, compiler and SSH logs remain with the originating workspace
and were not bundled. The public parent contains the workstation ContainerXP
validation and its original evidence. The following observations refer to
BigDFT Suite `1a73391b6b0e9feaa883fed8de05bfdafbbe4801`.

## Summer CPU

- Native frontend build finished on site on 2026-12-09 at 00:52:04 CET. The
  executable existed in the Suite prefix and the client imported PyBigDFT,
  Futile, ASE and `Bio.PDB.PDBParser`.
- Loaded `gcc/9.3.0 impi/20 mkl/20 python/3.12`. Python 3.12.6 and NumPy
  2.1.1 were observed. The site Python also supplied SciPy and Matplotlib.
  A newer CMake and the Python-compatible generated Automake helper were
  used during recovery.
- ATlab passed after selecting system `strndup`. NTPoly was rebuilt shared
  with PIC. The final Suite link passed after recompiling the GaIn static
  archive with PIC.
- An initial two-slot request was rejected by the `standard` queue minimum.
  The accepted job reserved four slots, launched two MPI ranks and produced
  an H₂ energy of **−1.135757398372 Ha**. PyBigDFT parsed it and the same job
  passed the Futile, ASE and Biopython import checks. The smoke used a
  0.74 Å H₂ geometry and 0.4 bohr grid spacing. Its energy check was a broad
  startup sanity gate, not a basis-set or convergence benchmark.
- Futile reported an aligned-allocation fallback at routine depth 7 with
  the default profiling limit 0. Ordinary Fortran storage was used and the
  calculation completed. No follow-up with full profiling was recorded.

## Adastra Genoa

- Native frontend build finished on site on 2026-12-09 at 00:33:47 CET.
  After the shared NTPoly and PIC GaIn fixes, the Suite installed and the
  four client imports passed. The login-node executable printed help.
- GNU Cray wrappers, Cray MPICH, Cray FFTW and LibSci were used. A
  compute-node launcher test, a two-rank MPI probe and a separate threaded MPI
  initialization probe passed.
- The one- and two-rank BigDFT jobs timed out before producing H₂ output.
  A bounded debugger run interrupted the process inside the dynamic loader.
  The trace is an observation from startup. It does not establish the
  root cause. Staging the executable and selected Suite libraries on the
  documented Scratch filesystem still left both `--help` and the numerical
  smoke timing out. The numerical runtime gate remains open.

## Adastra GPU

- MI250X loaded the site toolchain and passed a syntax-only oneAPI SYCL probe
  for `gfx90a`. The catalog records the HIP Kokkos/KokkosFFT setup and the
  separate oneMath/rocFFT path. The full binary and a GPU numerical result
  remain unverified.
- MI300A's `MI300` constraint and `gfx942` architecture were confirmed in
  the CINES guide. The build procedure maps that target to Kokkos
  `AMD_GFX942_APU`. The profile remains a candidate pending a live build
  and numerical validation.
- A later SSH reachability check timed out for both clusters. The results
  above are the last verified cluster observations carried into the capsule.

## RemoteManager staging and reuse

RemoteComputer revision `11a7301517c6fa7a369d150961788fd8a164eee8` staged all
four jobs offline with the expected launch templates, native driver
arguments and private path overrides. A localhost frontend run reached a
stub driver. All 47 catalog tests passed. This did not submit the new
RemoteManager-generated jobs to a cluster.

The capsule's new prose, reference rcfiles and smoke examples are proposed
under the parent's Apache-2.0 license. They carry configuration and small
reproduction inputs. They contain no cluster credentials, private paths,
compiled binaries, third-party source archives or site modulefiles.

[Adastra documentation](https://dci.dci-gitlab.cines.fr/webextranet/user_support/index.html)  
[Futile allocator at the tested Suite revision](https://gitlab.com/l_sim/bigdft-suite/-/blob/1a73391b6b0e9feaa883fed8de05bfdafbbe4801/futile/flib/dynamic_memory.f90)
