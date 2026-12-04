#!/bin/bash
set +e
source /opt/bigdft/install/bin/bigdftvars.sh >/dev/null 2>&1
export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)   # bug 12
SRC=/opt/bigdft/sources/bigdft/tests/DFT/sirius/Si_pseudo; A=10.2609
POS=$(python3 - <<PY
a=$A
fr=[(0,0,0),(0.5,0.5,0),(0.5,0,0.5),(0,0.5,0.5),(0.25,0.25,0.25),(0.75,0.75,0.25),(0.75,0.25,0.75),(0.25,0.75,0.75)]
print("\n".join(f"  - {{Si: [{x*a:.6f}, {y*a:.6f}, {z*a:.6f}]}}" for x,y,z in fr))
PY
)
for pu in cpu; do d=/tmp/si8gen-$pu; mkdir -p $d; cd $d; cp /v/Si.gen.json Si.json
cat > input.yaml <<YML
mode:
  method: sirius
  sirius_config: '{"parameters": {"electronic_structure_method": "pseudopotential", "pw_cutoff": 20.0, "gk_cutoff": 10.0, "xc_functionals": ["XC_GGA_X_PBE", "XC_GGA_C_PBE"], "smearing_width": 0.001, "use_symmetry": true}, "control": {"processing_unit": "$pu"}}'
dft:
  itermax: 1
posinp:
  units: bohr
  cell: [$A, $A, $A]
  positions:
$POS
YML
t0=$(date +%s.%N); ( bigdft > out.txt 2>&1 ) & pid=$!; gpu=0; while kill -0 $pid 2>/dev/null; do nvidia-smi --query-compute-apps=pid --format=csv,noheader | grep -q . && gpu=1; sleep 0.3; done; wait $pid; rc=$?; t1=$(date +%s.%N)
E=$(grep -m1 "^ Energy (Hartree)" log.yaml | awk '{print $NF}')
echo "si8gen-$pu | rc=$rc | E=$E | $(grep -m1 -E 'processing unit' out.txt | sed 's/^\[[a-z]*\] *//; s/ \+/ /g') | gpu-process-seen=$gpu | wall=$(python3 -c "print(round($t1-$t0,1))") s | $(grep -m1 -E 'SIRIUS: run-time error|Umpire|FAKE' out.txt)"
mkdir -p /out/si8gen-$pu; cp input.yaml out.txt log.yaml /out/si8gen-$pu/ 2>/dev/null; done
chown -R ${HOST_UID:-0}:${HOST_GID:-0} /out
