#!/bin/bash
# Rebuild selected upstream modules with an rcfile overlay (capsule experiment, nothing committed).
# $1 = stage (cpu-scalapack | gpu), $2.. = modules
set -e
stage=$1; shift
O=/opt/bigdft/rcfiles-overlay; rm -rf $O; cp -a /opt/bigdft/sources/rcfiles $O
cat >> $O/oneapi-cuda-hpc-upstream.rc <<'PY'

# ---- local overlay (capsule experiment, not committed anywhere) ----
module_cmakeargs["sirius"] = " ".join((
    "-DSIRIUS_USE_MKL=ON", "-DSIRIUS_USE_SCALAPACK=ON", "-DSIRIUS_USE_OPENMP=ON",
    # keep the compilers of the original SIRIUS build (g++ for C++, Intel MPI via mpigxx);
    # MKL BLACS must match Intel MPI
    "-DCMAKE_CXX_COMPILER=/usr/bin/g++", "-DMKL_MPI=intelmpi",
    # apps (hydrogen, atom, ...) fail to link ScaLAPACK/BLACS with SIRIUS 7.10 + MKL;
    # BigDFT only needs the library
    "-DSIRIUS_BUILD_APPS=OFF",
))
PY
if [ "$stage" = gpu ]; then cat >> $O/oneapi-cuda-hpc-upstream.rc <<'PY'
# nvcc rejects the Intel icx/icpx host compiler; use GCC 15 as Kokkos nvcc_wrapper does
_cuda_gpu = " -DCMAKE_CUDA_ARCHITECTURES={} -DCMAKE_CUDA_COMPILER={} -DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++".format(_cuda_architecture, _cuda_nvcc)
module_cmakeargs["sirius"] += " -DSIRIUS_USE_CUDA=ON" + _cuda_gpu
module_cmakeargs["spfft"] = module_cmakeargs.get("spfft", "") + " -DSPFFT_GPU_BACKEND=CUDA" + _cuda_gpu
module_cmakeargs["spla"] = module_cmakeargs.get("spla", "") + " -DSPLA_GPU_BACKEND=CUDA" + _cuda_gpu
# SIRIUS+CUDA allocates through Umpire "PINNED", which needs Umpire (and camp) built with CUDA.
# BLT smoke tests use cudaDeviceProp::memoryClockRate (removed in CUDA 13): disable tests.
module_cmakeargs["camp"] = module_cmakeargs.get("camp", "") + " -DENABLE_CUDA=ON -DCAMP_ENABLE_TESTS=OFF -DENABLE_TESTS=OFF" + _cuda_gpu
module_cmakeargs["umpire"] = module_cmakeargs.get("umpire", "") + " -DENABLE_CUDA=ON -DENABLE_TESTS=OFF -DUMPIRE_ENABLE_TESTS=OFF -DENABLE_BENCHMARKS=OFF -DENABLE_EXAMPLES=OFF" + _cuda_gpu
PY
fi
export BIGDFT_RCFILES_DIR=$O
echo "rcfile used: $(bigdft-rcfile ${CODENAME}-upstream.rc)"
export I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx
# bigdft-upstream re-sources setvars.sh (bug 4); call jhbuild exactly as the wrapper does
cd /opt/bigdft
$PYTHON "$BIGDFT_SUITE_SOURCES/bundler/jhbuild.py" -m "$BIGDFT_SUITE_SOURCES/modulesets/upstream.modules" \
  -f "$(bigdft-rcfile ${CODENAME}-upstream.rc)" \
  --conditions='+oneapi,+sycl,+python,+devdoc,+simulation,+sirius,+kokkos' buildone -f -a -c "$@"
grep -E "^SIRIUS_USE_(CUDA|SCALAPACK|MKL)|^CMAKE_CUDA_ARCHITECTURES" /opt/bigdft/sirius/CMakeCache.txt
