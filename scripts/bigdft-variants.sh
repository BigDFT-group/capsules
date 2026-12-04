#!/bin/bash
set +e
source /opt/bigdft/install/bin/bigdftvars.sh >/dev/null 2>&1
export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)   # bug 12
P=/opt/bigdft/sources/bigdft/utils/PSPfiles/HGH/psppar.Si
run() { name=$1; perf=$2; ps=$3; d=/tmp/$name; mkdir -p $d; cd $d
  cp /opt/bigdft/sources/bigdft/tests/DFT/cubic/GPU/{posinp.xyz,GPU.config} . ; cp $P psppar.Si
  sed "s/accel: CUDAGPU/accel: $perf/" /v/bigdft-gpu-input.yaml > input.yaml
  [ -n "$ps" ] && printf " psolver:\n   setup:\n     accel: $ps\n" >> input.yaml
  ( bigdft > out.txt 2>&1 ) & pid=$!; gpu=0; while kill -0 $pid 2>/dev/null; do nvidia-smi --query-compute-apps=pid --format=csv,noheader | grep -q . && gpu=1; sleep 0.5; done
  E=$(grep -m1 "^ Energy (Hartree)" log.yaml | awk '{print $NF}'); Q=$(grep -m1 "Total electronic charge" log.yaml | awk '{print $NF}')
  M=$(grep -oE "MODEL_[A-Z]+" log.yaml | sort -u | tr '\n' ' '); A=$(grep -m1 "Material acceleration" log.yaml | cut -d: -f2 | cut -c1-12)
  echo "$name | perf=$perf psolver=${ps:-none} | E=$E | charge=$Q | wfn-accel=$A | ps-model=$M | gpu-process-seen=$gpu"
  mkdir -p /out/$name; cp input.yaml log.yaml out.txt /out/$name/ 2>/dev/null; }
#run cpu NO ""
#run ps-kokkosgpu NO KOKKOSGPU
#run ps-cuda NO CUDA
#run wfn-cudagpu CUDAGPU ""
run cpu-psblock NO none
chown -R ${HOST_UID:-0}:${HOST_GID:-0} /out
