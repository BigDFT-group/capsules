# Run or stage HPC builds with RemoteManager

The [RemoteComputer catalog](https://gitlab.com/l_sim/remote/computers) defines
portable application and platform specifications. RemoteManager uses those
definitions to stage a Dataset. Keep login aliases, credentials, project
accounts, source locations and install paths in private configuration.

## Catalog compilation profiles

| Catalog key | Build platform | Application/recipe | Runtime platform |
| --- | --- | --- | --- |
| `summer` | `frontend` | `bigdft_devel_cpu` | `cpu` (Torque) |
| `adastra` | `frontend` | `bigdft_devel_genoa` | `genoa` (Slurm) |
| `adastra` | `mi250x` | `bigdft_devel_mi250x` | `mi250x` (Slurm) |
| `adastra` | `mi300a` | `bigdft_devel_mi300a` | `mi300a` (Slurm) |

These profiles record Irene-style fields such as `fc`, `cc`, `cxx`, `linalg`,
`modules`, `sourcedir`, `builddir`, `tarballdir`, `upstream_prefixes` and
`prefix`. The catalog's build driver performs the upstream and Suite stages,
including the client. A recipe's `build_platform` identifies where to start
the build. Record the matching scheduler class and launcher for execution.

The exact driver integration used in the local staging tests was
RemoteComputer commit `11a7301517c6fa7a369d150961788fd8a164eee8`, on a local
work branch at capsule preparation. Check that the checkout you use contains
these profiles and driver support. The [direct installation guide](INSTALL.md)
works from the capsule files and the pinned Suite checkout without that branch.

```python
from remotecomputer import remote_compiler

build = remote_compiler(
    machine="summer",
    platform="frontend",
    recipe="bigdft_devel_cpu",
    platform_overrides={"host": "summer"},
    application_overrides={
        "catalog_root": "/remote/path/to/remotecomputer",
        "sourcedir": "/remote/path/to/bigdft-suite",
        "builddir": "/remote/path/to/build",
        "tarballdir": "/remote/path/to/shared-tarballs",
        "upstream_prefixes": "/remote/path/to/upstream-install",
        "prefix": "/remote/path/to/suite-install",
    },
)
build.stage()
```

Inspect the staged job and environment before calling `build.run()`. In
Python, set `platform_overrides["passfile"]` only when your SSH flow needs
a private password file. For GPU Slurm builds supply the account and
walltime and select the correct platform. Read the scheduler job ID from the
submission result and check its terminal state and logs. A staged template or
successful submission alone does not establish that the driver succeeded.

## RemoteManager MCP and HPC Rookery

Point the RemoteManager MCP `machine_db` configuration to the catalog's
`computers` directory and configure a private overrides file. Use
`list_computers` and `describe_computer` to verify the merged profile. The
Python helper above handles the build. Use the site's scheduler to inspect
the live queue and filesystem, either directly over SSH or through a
configured facility in HPC Rookery. The Adastra facility and the marketplace
handover were tracked in the following pull requests at capsule preparation.
Summer used direct Torque over SSH.

- [HPC Rookery Adastra facility](https://github.com/william-dawson/hpc-rookery/pull/17)
- [BigDFT-Agents catalog integration](https://github.com/BigDFT-group/BigDFT-Agents/pull/11)

## Direct scheduler use

On Summer, inspect `qstat -Qf` over SSH and set PBS memory and time. The tested
`standard` queue required a four-slot reservation. It permitted a two-rank
`mpirun -np 2` inside that job. Submit in the chosen working directory, and
include the tested modules and installed Suite environment in the script.

```bash
qsub -q standard -l nodes=1:ppn=4 job.pbs
```

On Adastra, use the base CINES project name and the matching `GENOA`,
`MI250` or `MI300` constraint. The site's submission policy selects the
partition. Load the same modules used for the build and use `srun` for
runtime tests. Check `sacct` and the job output. See the [CINES scheduler
guide](https://dci.dci-gitlab.cines.fr/webextranet/user_support/index.html).
