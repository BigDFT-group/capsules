# Runtime environment for a BigDFT CUDA build (oneapi-cuda-hpc chain) on a bare-metal or HPC node.
# Source it after the oneAPI setvars.sh and the suite's install/bin/bigdftvars.sh.
# Each line carries its porting rule and bug reference (see ../PORTING-RULES.md, ../notes/bugs.md).

# [B] rule 10, bug 12: on a node with an NVIDIA driver, libcuda.so.1 must come from the driver,
# never from the toolkit stub directory (which older bigdftvars.sh files put on the path).
# On a node WITHOUT a driver (CPU-only CI runner), do the opposite: prepend the stub dir,
# because the CUDA-enabled libraries need libcuda.so.1 to load even for CPU code paths.
if nvidia-smi -L >/dev/null 2>&1; then
  export LD_LIBRARY_PATH=$(printf '%s' "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)
else
  _stub=$(ls -d /usr/local/cuda-*/targets/x86_64-linux/lib/stubs 2>/dev/null | sort -V | tail -1)
  [ -n "$_stub" ] && export LD_LIBRARY_PATH=$_stub:$LD_LIBRARY_PATH
fi

# [B] rule 11, bug 11: Intel MPI wrappers default to GNU compilers; make check and user builds need these.
export I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx

# [B] With OpenMP BigDFT, sequential MKL threads are faster (measured on Si64).
# (Large single-rank runs: see bug 22, likely an integer-kind overflow, f_size_t campaign.)
export MKL_NUM_THREADS=1
export OMP_STACKSIZE=${OMP_STACKSIZE:-512M}

# Check: must print the driver's libcuda (not .../stubs/) on a GPU node.
# ldd "$(command -v bigdft)" | grep libcuda.so.1
