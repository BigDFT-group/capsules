# Port the installation to another HPC architecture

Use the [installation procedure](INSTALL.md) as a template and carry the
validation stages with the port. Record the observed configuration and test
results in a new evidence record.

| Decision | Check before building |
| --- | --- |
| Scheduler and resources | Identify the login shell, build policy, scheduler, account, node class, queue minima, cores and memory. Verify read-only scheduler data before sending a job |
| Storage and source | Pick a compute-visible writable work area and an archive cache. Pin the Suite SHA and record any patch and module versions. Establish which hosts can download dependencies |
| Compiler and MPI ABI | Pick Fortran, C and C++ compilers and one MPI implementation. Confirm wrappers, Fortran modules, thread support and runtime launch in the actual allocation |
| CPU libraries | Choose a consistent BLAS/LAPACK and FFT stack. Include ScaLAPACK/BLACS where required and verify their linkage. Record OpenMP runtime, threading and processor tuning |
| GPU libraries | Map the installed GPU to the toolkit target and Kokkos architecture. Check runtime drivers and MPI GPU transport. Select the Kokkos, oneMath or vendor path based on the backend being tested |
| Python | Load a Python module or venv with the required packages. Use that interpreter for Installer, configure and the installed client. Test the actual client imports under job modules |

For CPU-only ports, start with the Summer or Genoa rcfile and adapt the
compiler and library paths. On a new platform, add a profile or implement a
new rcfile for its toolchain. For AMD HIP, map both the ROCm target
(`gfx90a`, `gfx942`, or the local target) and the corresponding Kokkos
architecture. For native NVIDIA or SIRIUS ports, consult the parent's
[PORTING-RULES.md](../PORTING-RULES.md) and [SUITE-CHANGES.md](../SUITE-CHANGES.md)
for CUDA toolkit, driver, device architecture, and numerical checks from the
workstation. Repeat those checks on the target architecture. The parent's
NVIDIA/SIRIUS results apply to the workstation configuration.

## Build and runtime gates

1. **Configuration.** Save the resolved compilers, module versions, complete
   configure flags, CMake summaries, enabled PSolver feature macros, and source
   and dependency revisions.
2. **Linking.** Check actual installed binaries and check their shared-library
   paths under the runtime module stack. For GPU binaries, verify the real
   runtime driver libraries resolve. Keep build-time stubs out of runtime search
   paths.
3. **Scheduler and MPI.** Run a tiny scheduler command and an MPI initialization
   probe. Match the MPI thread level requested by the application when diagnosing
   startup. Verify `bigdft --help` in the same compute environment.
4. **Application and client.** Run a small calculation and check the scheduler
   terminal state, real log, finite energy, and Python result parsing. Use the
   [included H₂ smoke](smoke/README.md) for a CPU sanity check.
5. **GPU numerical validation.** Confirm device discovery and the requested
   solver backend in logs. Compare GPU with a CPU reference on the same input,
   pseudopotentials, resolution and boundary conditions. Start with one rank
   per GPU and record the binding. Use a physics tolerance justified by the
   intended calculation. The parent records a periodic offset for a particular
   GPU/PSolver path, so check both free and periodic boundary conditions where
   applicable.

## Lessons from Summer and Adastra

| Symptom | Recovery or isolation |
| --- | --- |
| Relocation error while making a Suite shared library | Rebuild static GaIn with `FCFLAGS=-O2 -fPIC`. In the staged upstream build, use `jhbuild.py -f "$upstream_rc" --no-interact buildone -a -c -f GaIn` with the same compiler and cache, then relink |
| NTPoly linked without PIC | Reconfigure its build as position-independent and shared. In the stage owning the dependency, use `buildone -a -f ntpoly` with that stage's rcfile |
| Python 3.12 byte compilation fails on `imp` | Regenerate with Automake 1.17 or a compatible later release. The Summer recovery refreshed the generated helper |
| ATlab conflicts with Summer's system `strndup` | Apply `CPPFLAGS=-DHAVE_STRNDUP=1` to ATlab on Summer. Check the system declaration before carrying this override to another OS |
| `Routine depth 7 exceeds profiling limit 0` | Futile used ordinary Fortran storage for a requested aligned allocation. Set `FUTILE_PROFILING_DEPTH=-1` before launch when the alignment guarantee matters |
| MPI probe works and BigDFT still stalls in a compute allocation | Compare login and compute environments, module/library paths and loader behavior. Preserve the failing logs and mark the numerical smoke unresolved |

For reruns, reuse a build tree when the toolchain and dependency ABI are still
compatible. A compiler, MPI, accelerator, or ABI change calls for fresh build
and install paths. Keep only the smallest logs useful to reproduce a diagnosis,
and remove credentials, project names and private paths before publication.
