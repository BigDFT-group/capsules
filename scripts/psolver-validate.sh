#!/bin/bash
# PSolver regression in one mode; $1 = cpu | kokkosgpu | cuda. Reports copied to /out/<mode>/.
set +e
source /opt/bigdft/install/bin/bigdftvars.sh >/dev/null 2>&1
# Same MPI compiler selection as oneapi-cuda-hpc.rc during the build (not exported by bigdftvars.sh).
export I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx
# Workaround bug 12: the CUDA link-time stub dir leaks into LD_LIBRARY_PATH via bigdftvars.sh.
export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)
echo "libcuda resolves to: $(ldd /opt/bigdft/install/lib/libfutile-1.so | grep -oE 'libcuda.so.1 => [^ ]+')" > /out/$1.libcuda.txt 2>/dev/null
cd /opt/bigdft/psolver/tests || exit 2
mode=$1; mkdir -p /out/$mode
case $mode in
  cpu)       make check CHECK_ONLY=PS_Basics_ortho > /out/$mode/make.log 2>&1
             make check CHECK_ONLY=Fock >> /out/$mode/make.log 2>&1 ;;
  kokkosgpu) make check-kokkos-gpu > /out/$mode/make.log 2>&1 ;;
  cuda)      make check CHECK_ONLY=PS_Basics_ortho PSOLVER_ACCEL="-f /v/psaccel-cuda.yaml" > /out/$mode/make.log 2>&1
             make check CHECK_ONLY=Fock PSOLVER_FOCK_ACCEL="-i '{setup: {accel: CUDA, use_gpu_direct: Yes}}'" >> /out/$mode/make.log 2>&1 ;;
esac
echo "make exit=$?" >> /out/$mode/make.log
make report CHECK_ONLY=PS_Basics_ortho,Fock > /out/$mode/report.log 2>&1
cp *.report.yaml *.out.yaml /out/$mode/ 2>/dev/null
grep -hE "accel|Accel|GPU|CUDA|KOKKOS" PS_Basics_ortho.out.yaml Fock.out.yaml 2>/dev/null | sort | uniq -c | head -8 > /out/$mode/accel-evidence.txt
tail -15 /out/$mode/report.log
chown -R ${HOST_UID:-0}:${HOST_GID:-0} /out/$mode
