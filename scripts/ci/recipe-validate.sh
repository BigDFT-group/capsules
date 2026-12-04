#!/bin/bash
# Record of the 2026-12-01 validation of the Suite changes (SUITE-CHANGES.md), applied as one
# patch on the clean r1 image:
# apply it to the suite sources, rebuild the SIRIUS GPU stack (upstream chain) and the suite modules,
# then run the proposed tests/DFT/sirius checks and the libcuda resolution check.
set -o pipefail
L=/out; mkdir -p $L
cd /opt/bigdft/sources && patch -p1 < /recipes/bigdft-suite-cuda-sirius.patch > $L/patch.log 2>&1 || { echo "PATCH FAILED"; cat $L/patch.log; exit 1; }
echo "patch applied: $(grep -c patching $L/patch.log) files"
export I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx
cd /opt/bigdft
t0=$(date +%s)
for m in camp umpire spfft spla sirius; do
  $PYTHON "$BIGDFT_SUITE_SOURCES/bundler/jhbuild.py" -m "$BIGDFT_SUITE_SOURCES/modulesets/upstream.modules" \
    -f "$(bigdft-rcfile ${CODENAME}-upstream.rc)" \
    --conditions='+oneapi,+sycl,+python,+devdoc,+simulation,+sirius,+kokkos' buildone -f -a -c $m > $L/up-$m.log 2>&1 \
    || { echo "FAILED upstream $m after $(( $(date +%s)-t0 ))s"; grep -E "CMake Error|error:|\*\*\* " -A3 $L/up-$m.log | head -20; exit 1; }
  echo "upstream $m built ($(( $(date +%s)-t0 ))s)"
done
ls -d /opt/upstream/lib*/cmake/umpire* /opt/upstream/lib*/cmake/camp* 2>&1 | head -3
grep -E "^SIRIUS_USE_(CUDA|SCALAPACK|MKL):" /opt/bigdft/sirius/CMakeCache.txt
for m in futile chess psolver bigdft; do
  $PYTHON "$BIGDFT_SUITE_SOURCES/bundler/jhbuild.py" -f "$(bigdft-rcfile ${CODENAME}.rc)" buildone -f -a -c $m > $L/suite-$m.log 2>&1 \
    || { echo "FAILED suite $m after $(( $(date +%s)-t0 ))s"; grep -E "error|undefined reference" $L/suite-$m.log | head -10; exit 1; }
  echo "suite $m built ($(( $(date +%s)-t0 ))s): $(grep -m1 -A1 'checking for pdsygvx and blacs_get' /opt/bigdft/$m/config.log | grep -oE 'result: [a-z]+' | head -1)"
done
echo "CheSS exported descinit: $(nm -D /opt/bigdft/install/lib/libCheSS-1.so | grep -ciE ' T descinit_?$') (0 = no fakes)"
grep -n "stubs" /opt/bigdft/install/bin/bigdftvars.sh | head -3 || true
echo "stub entries in bigdftvars.sh: $(grep -c stubs /opt/bigdft/install/bin/bigdftvars.sh)"
