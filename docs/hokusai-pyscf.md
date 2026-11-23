# PySCF on HOKUSAI (BigWaterfall2) — runbook

Facility slug for hpc-mcp calls: **`hokusai`**. Accounts (mandatory on every
submission): **`hp260089`** (HPCI-derived) or **`rb230090`** (RIKEN) — verified
live 2026-10-31. Login host `hokusai.riken.jp` (agent reaches it; interactive
use is ssh-key-only via the https://hokusai.riken.jp/hbw2/ portal).

## Partitions (from the bundled facility guide)

| partition | cores/node | memory/node | max wall | use for |
|---|---|---|---|---|
| `mpc` (default) | 112 | ~112 GiB | 24 h | everyday CPU work |
| `mpc_l` | 112 | ~112 GiB | 72 h | longer CPU runs |
| `lmc` | 96 | ~2.7 TiB | 24 h | huge-memory jobs |
| `gpu` / `gpu_i` | 112 | large | 72 h / 24 h | GPU work (ask GPUs explicitly; 1 GPU ~ reserves 28 cores) |

**Default wall time is ONE HOUR** unless you set `--time`!! Per-core memory
share is 1 GiB on mpc (requesting more memory bills more cores). Fair-share
accounting: steady use beats bursts; exhausted allowance stops new jobs
starting.

## Software environment

Software comes via modules; Intel oneAPI (`module load intel`) is the primary
toolchain (brings Intel MPI). For MPI launch use `srun` (Slurm inherits the
allocation — do NOT pass process counts). Open MPI exists as an alternative
but conflicts with Intel MPI (purge first). Gaussian/GROMACS/etc are
preinstalled.

**PySCF environment — recreate the genoa pattern**: login-node uv venv
(network on login works):

```sh
uv venv /home/wddawson/tcdft/.venv     
uv pip install --python /home/wddawson/tcdft/.venv/bin/python pyscf
```

Threaded code must be given a thread count explicitly (export
`OMP_NUM_THREADS=N` matching the cores reserved per process — the mpc default
is not threaded).

## Job template

```bash
#!/bin/bash
#SBATCH --job-name=mylabel
#SBATCH --partition=mpc          # or mpc_l for >24h work
#SBATCH --account=hp260089       # mandatory
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=32       # PySCF thread knee (see perf section)
#SBATCH --time=08:00:00          # default is 1 h - always set
#SBATCH --output=slurm-%j.out
PY=/home/wddawson/tcdft/.venv/bin/python
export OMP_NUM_THREADS=32
$PY my_script.py
```

(For MPI-flavored invocation, `srun` replaces the plain execution line; PySCF
itself is thread-parallel and does not need MPI.)

## Performance numbers (transported from the genoa measurements)

Same physics, similar CPU generation (Genoa rccs-cloud vs HBW2 Xeons — expect
same order), so the genoa table applies structurally; re-measure if anything
matters:

- **DF everywhere**: single-point SCF/TDDFT energies with `density_fit()`
  are 20-30x faster than exact ERIs and match to ~meV.
- **32 threads is the knee** for ~18-55-atom TDDFT/Hessians; per-core memory
  share on mpc (1 GiB/core) means a 32-thread job is only billed ~32 cores 🔒
  an `OMP_NUM_THREADS=32` single-node shape is also the *cheapest* shape.
- **Hessian ∝ nao^2.36**; a 54-atom analytic Hessian is an overnight-scale
  object (~2-3 h at this thread count) — `mpc_l` (72 h) is the partition for
  those, with the sbatch wall raised accordingly.
- **Analytic TDDFT excited gradients are unreliable** on 2CzPN-class CT
  systems in PySCF (Krylov non-convergence on both RPA/TDA) — plan FD
  (mode-resolved, chunked; see tcdft/phonons/mode_grad.py) or use ORCA on
  HBW2 (`module load orca` if installed - verify live).
- **Walls are the real budget**: chunk mode-resolved FD scans by mode count
  (~12 modes per job at ~12 min/pt at ~600 def2-SVP basis functions).

## MCP agent notes

Same patterns as rccs-cloud: `fs_upload`/`fs_download` for files, submit via
`run_command_on_cluster(facility="hokusai", command="sbatch ...")`, monitor
with `get_job_status`/`squeue`/`sacct`, cancel with `scancel`. Write sbatch
files locally and upload them (long heredocs inside the agent's shell channel
mangle quoting).
