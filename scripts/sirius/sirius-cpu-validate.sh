#!/bin/bash
set +e
source /opt/bigdft/install/bin/bigdftvars.sh >/dev/null 2>&1
export I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx                                                   # bug 11
export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)   # bug 12
cd /opt/bigdft/bigdft/tests/DFT/sirius || { echo "no sirius test dir"; ls /opt/bigdft/bigdft/tests/DFT; exit 2; }
mkdir -p /out/sirius-cpu
for t in Si Si_pseudo; do
  rm -f $t.check $t.yaml-check
  make $t.check $t.yaml-check > /out/sirius-cpu/$t.make.log 2>&1; echo "$t make exit=$?" >> /out/sirius-cpu/$t.make.log
  grep -hE "discrepancy|succeeded|Succeeded|failed|Failed|exit=" /out/sirius-cpu/$t.make.log | tail -5
  cp $t-test/log*.yaml /out/sirius-cpu/$t.log.yaml 2>/dev/null; cp $t-test/*.report* /out/sirius-cpu/ 2>/dev/null
  grep -hE "^ Energy \(Hartree\)|SIRIUS|sirius|Plane-wave|pw" $t-test/log*.yaml 2>/dev/null | sort -u | head -5
done
chown -R ${HOST_UID:-0}:${HOST_GID:-0} /out
