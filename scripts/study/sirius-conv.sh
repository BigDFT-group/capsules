#!/bin/bash
# SIRIUS Si8 PBE cutoff convergence (GPU), to estimate SIRIUS errors for the report.
set +e
source /opt/bigdft/install/bin/bigdftvars.sh >/dev/null 2>&1
export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)
SRC=/opt/bigdft/sources/bigdft/tests/DFT/sirius/Si_pseudo; A=10.2609
POS=$(python3 - <<PY
a=$A
fr=[(0,0,0),(0.5,0.5,0),(0.5,0,0.5),(0,0.5,0.5),(0.25,0.25,0.25),(0.75,0.75,0.25),(0.75,0.25,0.75),(0.25,0.75,0.75)]
print("\n".join(f"  - {{Si: [{x*a:.6f}, {y*a:.6f}, {z*a:.6f}]}}" for x,y,z in fr))
PY
)
for gk in ${GKLIST:-6 7 8 9 10 12 14 16}; do pw=$((2*gk)); d=/tmp/sconv-gk$gk; mkdir -p $d; cd $d; cp $SRC/Si.json .
cat > input.yaml <<YML
mode:
  method: sirius
  sirius_config: '{"parameters": {"electronic_structure_method": "pseudopotential", "pw_cutoff": $pw.0, "gk_cutoff": $gk.0, "xc_functionals": ["XC_GGA_X_PBE", "XC_GGA_C_PBE"], "smearing_width": 0.001, "use_symmetry": true}, "control": {"processing_unit": "gpu"}}'
dft:
  itermax: 1
posinp:
  units: bohr
  cell: [$A, $A, $A]
  positions:
$POS
YML
t0=$(date +%s.%N); bigdft > out.txt 2>&1; rc=$?; t1=$(date +%s.%N)
echo "sirius-Si8-gk$gk | rc=$rc | E=$(grep -m1 '^ Energy (Hartree)' log.yaml | awk '{print $NF}') | wall=$(python3 -c "print(round($t1-$t0,1))")s"
mkdir -p /out/sconv-gk$gk; cp input.yaml log.yaml /out/sconv-gk$gk/; done
chown -R ${HOST_UID:-0}:${HOST_GID:-0} /out
