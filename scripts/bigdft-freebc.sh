#!/bin/bash
set +e
source /opt/bigdft/install/bin/bigdftvars.sh >/dev/null 2>&1
export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)   # bug 12
P=/opt/bigdft/sources/bigdft/utils/PSPfiles/HGH/psppar.N
for ps in none KOKKOSGPU CUDA; do d=/tmp/n2-$ps; mkdir -p $d; cd $d; cp $P psppar.N
cat > input.yaml <<YML
 dft: {hgrids: 0.4, rmult: [5.0, 8.0], itermax: 30}
 perf: {accel: NO}
 psolver: {setup: {accel: $ps}}
 posinp:
   units: angstroem
   positions:
   - N: [0.0, 0.0, 0.0]
   - N: [0.0, 0.0, 1.0977]
YML
bigdft > out.txt 2>&1
E=$(grep -m1 "^ Energy (Hartree)" log.yaml | awk '{print $NF}'); Q=$(grep -m1 "Total electronic charge" log.yaml | awk '{print $NF}'); M=$(grep -oE "MODEL_[A-Z]+" log.yaml | sort -u | tr '\n' ' '); BC=$(grep -m1 -E "Geometry Code|geocode|Boundary Conditions" log.yaml | cut -c1-60)
echo "N2 free | psolver=$ps | E=$E | charge=$Q | $M | $BC"; mkdir -p /out/n2-$ps; cp input.yaml log.yaml /out/n2-$ps/; done
chown -R ${HOST_UID:-0}:${HOST_GID:-0} /out
