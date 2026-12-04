#!/bin/bash
# Run the proposed tests/DFT/sirius cross-check dirs through BigDFT's own harness (check.mk).
# Usage: ci-harness.sh <label> <np> <omp> <mode: gen|check> <dirs...>
#   gen   : run, then copy the outputs as references into /out/<label>/refs (like make X.updateref)
#   check : install the references from /refs and run make X.check (text + yaml reports)
set +e
label=$1 np=$2 omp=$3 mode=$4; shift 4; dirs="$@"
source /opt/bigdft/install/bin/bigdftvars.sh >/dev/null 2>&1
export I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx MKL_NUM_THREADS=1 OMP_NUM_THREADS=$omp
STUB=$(ls -d /usr/local/cuda-*/targets/x86_64-linux/lib/stubs | head -1)
if nvidia-smi -L >/dev/null 2>&1; then   # GPU runner: the stub must not shadow the driver (bug 12)
  export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)
else                                     # CPU-only runner: libcuda.so.1 must resolve to the stub
  export LD_LIBRARY_PATH=$STUB:$LD_LIBRARY_PATH
fi
SRC=/opt/bigdft/sources/bigdft/tests; BLD=/opt/bigdft/bigdft/tests
cp -r /p/bigdft/tests/DFT/sirius/Si8-* $SRC/DFT/sirius/
cp /p/bigdft/tests/DFT/sirius/Makefile.am $SRC/DFT/sirius/Makefile.am
[ -f /p/bigdft/tests/tols-sirius.yaml ] && cat /p/bigdft/tests/tols-sirius.yaml >> $SRC/tols-BigDFT.yaml
if [ "$mode" != gen ]; then (cd /refs && for d in Si8-*; do cp $d/* $SRC/DFT/sirius/$d/; done); fi
# placeholder text refs so that %.run discovers the runs
for d in $dirs; do f=$SRC/DFT/sirius/$d/$d.out.ref; [ -f $f ] || touch $f; done
# regenerate the build-tree Makefile from the proposed Makefile.am (automake of the build, then config.status)
cd /opt/bigdft/sources/bigdft && automake tests/DFT/sirius/Makefile > /out/automake.log 2>&1 || { echo "automake failed"; tail /out/automake.log; }
cd /opt/bigdft/bigdft && ./config.status tests/DFT/sirius/Makefile > /dev/null || echo "config.status failed"
cd $BLD/DFT/sirius
[ "$np" -gt 1 ] && export run_parallel="mpirun -np $np"
mkdir -p /out/$label
for d in $dirs; do
  rm -rf $d-test $d.in $d.run $d.check $d.yaml-check
  if [ "$mode" = ci-cpu ]; then
    CHECK_MODE=custom make check checkonly_that="$d" > /out/$label/$d.make.log 2>&1; echo "$d CI-cpu command exit=$?" | tee -a /out/$label/summary.txt
  elif [ "$mode" = ci-gpu ]; then
    make check-gpu > /out/$label/$d.make.log 2>&1; echo "$d CI-gpu command exit=$?" | tee -a /out/$label/summary.txt
  elif [ "$mode" = gen ]; then
    make $d.run > /out/$label/$d.make.log 2>&1; echo "$d run exit=$?" | tee -a /out/$label/summary.txt
    mkdir -p /out/$label/refs/$d
    cp $d-test/$d.out.out /out/$label/refs/$d/$d.out.ref; cp $d-test/log.yaml /out/$label/refs/$d/$d.out.ref.yaml
  else
    make $d.check > /out/$label/$d.make.log 2>&1; echo "$d check exit=$?" | tee -a /out/$label/summary.txt
  fi
  grep -h "Energy (Hartree)" $d-test/log*.yaml | sed "s/^/  $d: /" | tee -a /out/$label/summary.txt
  cp -r $d-test /out/$label/ 2>/dev/null
done
chown -R ${HOST_UID:-0}:${HOST_GID:-0} /out/$label
