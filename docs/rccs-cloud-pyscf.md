# PySCF on R-CCS Cloud (genoa) — runbook

Facility slug for hpc-mcp calls: **`rccs-cloud`**. Account: **`cloud-users`**
(the only project this user has; `get_projects(facility="rccs-cloud")` to
verify before a campaign).

## Nodes and partitions

`genoa` partition: 96-core AMD EPYC Genoa nodes (x86_64; home filesystem also
mounted as `/hs/work0/home/users/<user>`). ~16 nodes exist; occupancy varies —
read live state with `get_resources(facility="rccs-cloud")` before submitting
large batches. Other partitions (GPU/arm) exist but are not needed for PySCF CPU.

## Python environment (proven)

Working threaded PySCF venv: **`/home/users/william.dawson/tcdft/.venv`**
(PySCF 2.14.0, python 3.12, OpenBLAS threaded; built per the Oct-2025 campaign
via `uv`). Recreate or extend it **on the login node** (network is fine there;
if you must install from a compute context use the compute proxy
`http_proxy=$SLURM_SUBMIT_HOST:3128`):

```sh
uv venv /path/to/venv
uv pip install --python /path/to/venv/bin/python pyscf==2.14.0
```

micromamba/conda FAILS on the Lustre-backed home (libmamba transaction bug) —
use uv.

## Job template

```bash
#!/bin/bash
#SBATCH --job-name=mylabel
#SBATCH --partition=genoa
#SBATCH --account=cloud-users
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=32        # thread knee for our system sizes (see perf)
#SBATCH --time=08:00:00           # 54-atom analytic Hessian needs >= 4-8 h
#SBATCH --output=slurm-%j.out
PY=/home/users/william.dawson/tcdft/.venv/bin/python
export OMP_NUM_THREADS=32
$PY my_script.py
```

The same line must export `OMP_NUM_THREADS` AND (for full certainty) set
`lib.num_threads(N)` in the script: `from pyscf import lib;
lib.num_threads(int(os.environ.get("OMP_NUM_THREADS","1")))`.

## Operating via the MCP agent (what actually worked)

- Submit sbatch files with `run_command_on_cluster(facility, "sbatch file && squeue -u user")`. **Do not build long multiline payloads with heredocs inside that call — quoting through the MCP layer mangles them.** Write sbatch files locally and `fs_upload()` them instead (bulletproof), or keep shell one-liners short.
- `fs_upload`/`fs_download` are the robust file movers (rsync-verified).
- `get_job_status`, `squeue -u <user>`, `sacct -j <ids> --format=State,Elapsed -n` for watching; `scancel <ids>` politely.
- Watch out: facility $ csh-style variables in your sbatch (e.g. `$SLURM_JOB_ID`) are fine, but escaping layer-evaluation in TypeScript templates: single-quote issues consumed us twice — use file upload every time.

## Performance numbers (measured, Nov 2026)

| quantity | measured | regime/guidance |
|---|---:|---|
| Hessian time (analytic, PBE/def2-SVP RKS) | ∝ nao^2.36 (fit on nao 48-180) | naph(180 nao): 156 s @32thr; 2CzPN(594): ~2.2 h @64 thr |
| Thread scaling (naph-threshold) | 8->16: 1.6x, 16->32: 1.3x, 32->48: 1.08x, 48->96: flat | **32 threads is the price-performance point** for ~18-55-atom runs; use 64 only when nodes are free and walls matter |
| TDDFT-RPA single point, DF, 594 nao | ~12.5 min @32 threads | exact-ERI same point: ~17 min and fails the analytic gradient anyway (see below) |
| DF vs exact ERIs | S1 energies match ~0.3 meV | **Always density_fit() unless you specifically need exact ERIs**; 20-30x faster |
| Analytic TDDFT excited gradient | Krylov Z-vector non-converges on 2CzPN-family CT systems (RPA+TDA) | Plan mode-resolved finite differences instead (see tcdft/phonons/mode_grad.py); DF-TDDFT gradient is NotImplemented in PySCF outright |
| Geometry strings (gto.M(atom=str)) | parsed as Angstrom; atom_coords() returns **bohr**; numeric lists parse as bohr | Convert explicitly - silent x1.8897 errors are easy to ship |
| Memory | 8-12 GB @ ~600 nao TDDFT-DF | max_memory=12000 safe on any node |

**Chunking rule of thumb**: per-point ~10-13 min @ 594 nao => chunk mode scans
at ~12 modes / 4-5 h wall per job, several jobs in parallel. Walls: 5 h tight
for 12 modes at anomalous points, 8-10 h old comfortable for a full molecule
chunk.

## Quirks encountered (so you don't rediscover them)

- If a job script names files with `$c`/`${c}`-shaped wildcards the *submitting* shell won't expand them through a printf-written file; bake names per file.
- `slurmstepd: CANCELLED DUE TO TIME LIMIT` = the per-mode pace (~12 min/pt) ate the window: walls are your real budget, nodes are free CPU on this partition.
- Stale tails (`tail` through a pipe) hide progress: log files directly.
