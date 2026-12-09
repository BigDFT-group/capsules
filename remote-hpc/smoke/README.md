# H₂ CPU smoke test

Run this in a fresh writable job directory with the same module stack as the
build. Copy [input.yaml](input.yaml) into that directory. It reconstructs a
small isolated H₂ test at 0.74 Å and 0.4 bohr grid spacing. It is suitable for
checking the installed executable, MPI launch and Python post-processing.

Source the installed Suite environment or run inside the same jhbuild
environment used for the build. In the allocation set `OMP_NUM_THREADS=1`
and launch `bigdft` with the cluster's MPI launcher. Summer used
`mpirun -np 2 bigdft`. On Adastra Genoa start with `srun --ntasks=1 bigdft`.
For a clean aligned-allocation smoke, use `FUTILE_PROFILING_DEPTH=-1` in
the job environment.

When the executable completes, run the checker with the matching Python
and verify the scheduler's terminal status:

```bash
python3 /remote/path/to/capsule/remote-hpc/smoke/check.py log.yaml
```

The check requires a finite energy between −2.0 and −0.5 Ha. This broad
window catches common startup failures and nonsensical output from this
two-electron input while allowing compiler and grid effects. The Summer
run returned −1.135757398372 Ha. This observed energy is a reference for
the validated setup. Precision benchmarks and GPU equivalence need
tighter, separately justified tolerances. Read the output and verify the
intended backend took part in the calculation.
