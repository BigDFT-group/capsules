#!/bin/bash
# Local test (nothing committed): Umpire/camp v2026.07.2 (CUDA 13 API support) + SIRIUS GPU stack, sm_120.
set -e
M=/opt/bigdft/modulesets-overlay; rm -rf $M; cp -a $BIGDFT_SUITE_SOURCES/modulesets $M
python3 - $M/sirius.modules <<'PY'
import sys, pathlib, re
p = pathlib.Path(sys.argv[1]); s = p.read_text()
s = s.replace('href="https://github.com/LLNL/Umpire/archive/refs/tags/"', 'href="https://github.com/LLNL/Umpire/releases/download/v2026.07.2/"')
s = s.replace('href="https://github.com/LLNL/camp/releases/download/v2024.07.0/"', 'href="https://github.com/LLNL/camp/releases/download/v2026.07.2/"')
s = s.replace('module="v2024.07.0.tar.gz" version="2024.07.0" checkoutdir="Umpire"', 'module="umpire-v2026.07.2.tar.gz" version="2026.07.2" checkoutdir="Umpire-2026.07.2"')
s = s.replace('module="camp-v2024.07.0.tar.gz" version="2024.07.0" checkoutdir="camp"', 'module="camp-v2026.07.2.tar.gz" version="2026.07.2" checkoutdir="camp-2026.07.2"')
assert "umpire-v2026.07.2" in s and "camp-v2026.07.2" in s
p.write_text(s); print("moduleset overlay: umpire/camp -> v2026.07.2")
PY
# rcfile overlay (GPU stage) via the existing script's logic
O=/opt/bigdft/rcfiles-overlay; rm -rf $O; cp -a /opt/bigdft/sources/rcfiles $O
cat >> $O/oneapi-cuda-hpc-upstream.rc <<'PY'

# ---- local overlay: SIRIUS CPU options (MKL+ScaLAPACK) + CUDA stack for sm_120 ----
module_cmakeargs["sirius"] = " ".join(("-DSIRIUS_USE_MKL=ON", "-DSIRIUS_USE_SCALAPACK=ON", "-DSIRIUS_USE_OPENMP=ON",
    "-DCMAKE_CXX_COMPILER=/usr/bin/g++", "-DMKL_MPI=intelmpi", "-DSIRIUS_BUILD_APPS=OFF"))
_cuda_gpu = " -DCMAKE_CUDA_ARCHITECTURES={} -DCMAKE_CUDA_COMPILER={} -DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++".format(_cuda_architecture, _cuda_nvcc)
module_cmakeargs["sirius"] += " -DSIRIUS_USE_CUDA=ON -Dumpire_DIR=/opt/upstream/lib/cmake/umpire" + _cuda_gpu
module_cmakeargs["spfft"] = module_cmakeargs.get("spfft", "") + " -DSPFFT_GPU_BACKEND=CUDA" + _cuda_gpu
module_cmakeargs["spla"] = module_cmakeargs.get("spla", "") + " -DSPLA_GPU_BACKEND=CUDA" + _cuda_gpu
_ck = "/opt/bigdft/checkoutdir"
module_cmakeargs["camp"] = module_cmakeargs.get("camp", "") + " -DENABLE_CUDA=ON -DENABLE_TESTS=OFF -DCAMP_ENABLE_TESTS=OFF -DBLT_SOURCE_DIR=" + _ck + "/camp-2026.07.2/extern/blt" + _cuda_gpu
module_cmakeargs["umpire"] = module_cmakeargs.get("umpire", "") + " -DCMAKE_CXX_COMPILER=/usr/bin/g++ -DENABLE_CUDA=ON -DENABLE_TESTS=OFF -DUMPIRE_ENABLE_TESTS=OFF -DENABLE_BENCHMARKS=OFF -DENABLE_EXAMPLES=OFF -DBLT_SOURCE_DIR=" + _ck + "/Umpire-2026.07.2/blt" + _cuda_gpu
PY
export BIGDFT_RCFILES_DIR=$O I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx
cd /opt/bigdft
for m in ${MODULES:-camp umpire spfft spla sirius}; do
  $PYTHON "$BIGDFT_SUITE_SOURCES/bundler/jhbuild.py" -m $M/upstream.modules -f "$(bigdft-rcfile ${CODENAME}-upstream.rc)" \
    --conditions='+oneapi,+sycl,+python,+devdoc,+simulation,+sirius,+kokkos' buildone -f -a -c $m > /tmp/u-$m.log 2>&1 \
    || { echo "FAILED $m"; grep -E "CMake Error|error:" -A3 /tmp/u-$m.log | head -12; ls $( dirname /opt/bigdft/checkoutdir/x )/ | grep -iE "umpire|camp"; exit 1; }
  echo "$m: built"
done
grep -E "^SIRIUS_USE_CUDA|^SIRIUS_USE_SCALAPACK" /opt/bigdft/sirius/CMakeCache.txt
