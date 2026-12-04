#!/bin/bash
# PBE comparison SIRIUS (plane waves) vs BigDFT (wavelets) with the identical SS HGH+NLCC Si pseudopotential.
set +e
source /opt/bigdft/install/bin/bigdftvars.sh >/dev/null 2>&1
export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)   # bug 12
SRC=/opt/bigdft/sources/bigdft/tests/DFT/sirius/Si_pseudo
PSP=/opt/bigdft/sources/PyBigDFT/BigDFT/Database/psppar/SS/psppar.Si.yaml
A=10.2609; Q=$(python3 -c "print($A/4)")   # Si diamond a = 5.4298 A = 10.2609 bohr (conventional 8-atom cell)
POS=$(python3 - <<PY
a=$A
fr=[(0,0,0),(0.5,0.5,0),(0.5,0,0.5),(0,0.5,0.5),(0.25,0.25,0.25),(0.75,0.75,0.25),(0.75,0.25,0.75),(0.25,0.75,0.75)]
print("\n".join(f"  - {{Si: [{x*a:.6f}, {y*a:.6f}, {z*a:.6f}]}}" for x,y,z in fr))
PY
)
run() { d=/tmp/$1; mkdir -p $d; cd $d; cp $SRC/Si.json . ; printf "%s\n" "$2" > input.yaml; ( bigdft > out.txt 2>&1 ); rc=$?
  E=$(grep -m1 "^ Energy (Hartree)" log.yaml | awk '{print $NF}'); echo "$1 | rc=$rc | E=$E | $(grep -m1 -oE 'FAKE[A-Z ]*|SIRIUS: run-time error' out.txt)"; mkdir -p /out/$1; cp input.yaml out.txt log.yaml /out/$1/ 2>/dev/null; }
# 1) SIRIUS Si_pseudo test as shipped (single atom, 5 bohr cubic cell)
run sirius-Si_pseudo-asis "$(cat $SRC/input.yaml)"
# 2) Si8 diamond, Gamma, PBE, SIRIUS at two cutoffs (gk_cutoff in a.u.^-1; Ecut_wfc = gk^2/2)
for gk in 8 10; do pw=$((2*gk))
run sirius-Si8-gk$gk "mode:
  method: sirius
  sirius_config: '{\"parameters\": {\"electronic_structure_method\": \"pseudopotential\", \"pw_cutoff\": $pw.0, \"gk_cutoff\": $gk.0, \"xc_functionals\": [\"XC_GGA_X_PBE\", \"XC_GGA_C_PBE\"], \"smearing_width\": 0.001, \"use_symmetry\": true}}'
dft:
  itermax: 1
posinp:
  units: bohr
  cell: [$A, $A, $A]
  positions:
$POS"
done
# 3) Si8 diamond, Gamma, PBE, BigDFT wavelets with the SS psppar at two grid spacings
for h in 0.35 0.25; do
run bigdft-Si8-h$h "dft: {hgrids: $h, rmult: [5.0, 8.0], ixc: PBE, itermax: 50, gnrm_cv: 1.e-5}
psppar.Si: $(python3 -c "import yaml,json;print(json.dumps(yaml.safe_load(open('$PSP'))))")
posinp:
  units: bohr
  cell: [$A, $A, $A]
  positions:
$POS"
done
chown -R ${HOST_UID:-0}:${HOST_GID:-0} /out
