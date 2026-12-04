#!/bin/bash
set +e
source /opt/bigdft/install/bin/bigdftvars.sh >/dev/null 2>&1
export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)   # bug 12
L=$MKLROOT/lib; PRE="$L/libmkl_scalapack_lp64.so $L/libmkl_intel_lp64.so $L/libmkl_sequential.so $L/libmkl_core.so $L/libmkl_blacs_intelmpi_lp64.so"   # bug 18 (diagnostic)
for lib in /opt/upstream/lib/libsirius*.so /opt/upstream/lib/libspfft.so /opt/upstream/lib/libspla.so; do [ -e $lib ] && echo "$(basename $lib): $(/usr/local/cuda-13.3/bin/cuobjdump --list-elf $lib 2>/dev/null | grep -oE 'sm_[0-9]+' | sort -u | tr '\n' ' ')"; done
for pu in cpu gpu; do d=/tmp/si-$pu; cp -r /opt/bigdft/sources/bigdft/tests/DFT/sirius/Si $d; cd $d
cat > input.yaml <<YML
mode:
  method: sirius
  sirius_config: '{"parameters": {"electronic_structure_method": "full_potential_lapwlo"}, "control": {"processing_unit": "$pu"}}'
dft:
  itermax: 1
output:
  verbosity: 3
posinp:
  cell: [5., 5., 5.]
  positions:
  - {Si: [2.5, 2.5, 2.5]}
YML
( LD_PRELOAD="$PRE" bigdft > out.txt 2>&1 ) & pid=$!; gpu=0; while kill -0 $pid 2>/dev/null; do nvidia-smi --query-compute-apps=pid --format=csv,noheader | grep -q . && gpu=1; sleep 0.5; done; wait $pid; rc=$?
E=$(grep -m1 "^ Energy (Hartree)" log.yaml | awk '{print $NF}'); PU=$(grep -m1 -oE "processing_unit[^,}]*" out.txt log.yaml | head -1)
echo "sirius $pu | rc=$rc | E=$E | gpu-process-seen=$gpu | $PU | $(grep -m1 -E 'SIRIUS: run-time|Exception' out.txt)"
mkdir -p /out/si-$pu; cp input.yaml out.txt log.yaml /out/si-$pu/ 2>/dev/null; done
chown -R ${HOST_UID:-0}:${HOST_GID:-0} /out
