#!/bin/bash
# BigDFT Si8 grid-spacing scan, CPU vs OpenCL GPU (perf accel OCLGPU), PBE, SS psp.
set +e
source /opt/bigdft/install/bin/bigdftvars.sh >/dev/null 2>&1
export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)   # bug 12
export OMP_NUM_THREADS=24 MKL_NUM_THREADS=1 OMP_STACKSIZE=512M                                   # bug 22
N=${N:-1}; PSP=/opt/bigdft/sources/PyBigDFT/BigDFT/Database/psppar/SS/psppar.Si.yaml
a=10.2609; L=$(python3 -c "print(round($a*$N,6))"); NAT=$((8*N*N*N))
POS=$(python3 - <<PY
a=$a; N=$N
fr=[(0,0,0),(0.5,0.5,0),(0.5,0,0.5),(0,0.5,0.5),(0.25,0.25,0.25),(0.75,0.75,0.25),(0.75,0.25,0.75),(0.25,0.75,0.75)]
print("\n".join(f"  - {{Si: [{(x+i)*a:.6f}, {(y+j)*a:.6f}, {(z+k)*a:.6f}]}}" for i in range(N) for j in range(N) for k in range(N) for x,y,z in fr))
PY
)
PSPJ=$(python3 -c "import yaml,json;print(json.dumps(yaml.safe_load(open('$PSP'))))")
for h in ${HLIST:-0.25 0.30 0.35 0.40 0.45 0.50}; do for acc in ${ACCS:-NO OCLGPU}; do
  name=Si${NAT}-h$h-$acc; d=/tmp/$name; mkdir -p $d; cd $d
  extra=""; [ "$acc" = OCLGPU ] && extra=", ocl_platform: NVIDIA"
  cat > input.yaml <<YML
dft: {hgrids: $h, rmult: [5.0, 8.0], ixc: PBE, itermax: 50, gnrm_cv: 1.e-5}
perf: {accel: $acc$extra}
psppar.Si: $PSPJ
posinp:
  units: bohr
  cell: [$L, $L, $L]
  positions:
$POS
YML
  t0=$(date +%s.%N); bigdft > out.txt 2>&1; rc=$?; t1=$(date +%s.%N)
  E=$(grep -m1 "^ Energy (Hartree)" log.yaml | awk '{print $NF}'); it=$(grep -cE "^ *iter: +[0-9]+, EKS" log.yaml)
  grid=$(grep -m1 -A1 "Box Grid spacings" log.yaml | head -1 | grep -oE "\[.*\]"); acc_used=$(grep -m1 -E "Material acceleration" log.yaml | cut -d: -f2 | cut -c1-24)
  echo "$name | rc=$rc | E=$E | iter=$it | wall=$(python3 -c "print(round($t1-$t0,1))")s | grid=$grid | accel=$acc_used | $(grep -m1 -iE 'error|ERR_|not implemented|cannot' out.txt | cut -c1-80)"
  mkdir -p /out/$name; cp input.yaml log.yaml /out/$name/ 2>/dev/null; tail -40 out.txt > /out/$name/out.tail.txt
done; done
chown -R ${HOST_UID:-0}:${HOST_GID:-0} /out
