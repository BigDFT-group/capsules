# Continuing the 2CzPN exciton-phonon study

## What you receive
Mode-resolved singlet-excited (S1, CT) vibronic driving forces
V = |dE_S1/dQ_nu| for three 2CzPN geometries (nu < 600 cm-1), their
harmonic frequency sets (analytic PBE/def2-SVP Hessians at the input
geometries), and the complete method chain (validated pitfalls included).
Everything references packaged evidence in ./evidence/.

## Position you are in
- Coupling distribution is conformer-specific (band_summary.json):
  twisted 2CzPN_4 couples hardest (0.109), concentrated at 450-600 cm-1
  with a dominant ~592-594 pair; 2CzPN_6 (0.071) centered 300-600 with a
  446 leader; rigid3 (0.029) is even and weak.
- The ultrasoft (<100 cm-1) pile carries only ~6-13% of |V| - the naive
  1/omega^2 intuition fails in raw V space.
- The three structures are DIFFERENT PACKINGS (RMSD 4.46/1.37 A), so
  modes cannot be matched across conformers; analyze per conformer.
- New S1 formulas used: RPA/PBE exact-consistent DFT-D3? no. FD along
  mass-weighted normal coordinates; max atom displacement 0.010 A;
  displacement-window linearity verified to <=5% for the strongest
  drivers. Values below ~100 cm-1 are mushy in lambda terms (anharmonic)
  - V is the honest currency there.

## How to run again
1. environment: see docs/rccs-cloud-pyscf.md (genoa recipe) and
   docs/hokusai-pyscf.md (HBW2 recipe; accounts hp260089/rb230090).
2. frequencies: phonons/vib_run.py <xyz> <label> (analytic Hessian,
   ~2.2 h at 54 atoms/64 threads/genoa).
3. couplings: phonons/mode_grad.py <xyz> <label> [cutoff_cm-1]
   [chunk_i n_chunks] - chunked submissions just like our
   phonons_2czpn dispatch; reassemble by concatenating
   <label>_chunk*of*.json "modes" arrays.
4. validation (always): midpoint check (E+ + E-)/2 vs E_base; |V| only
   where the window is linear (<=10%).

## Open branches (ordered)
1. Colleague's question: does torsion-band projection change strongly
   between distorted and rigid geometries? (band-resolved answer: yes;
   see band_summary.json fractions.)
2. Extend couplings > 600 cm-1 (the 1200-1700 cm-1 ring-stretch band is
   the classical Huang-Rhys carrier) -> overlaps the full reorganization
   energy and S_nu factors; cheap in the same chunked pattern.
3. Analytic excited gradient: PySCF unavailable for this system class
   (Krylov fails, RPA+TDA verified). ORCA on HOKUSAI is the documented
   alternative - reproduce at least 2CzPN_4 as a cross-check of FD.
4. Functional/basis sensitivity: PBE0/def2-TZVP at representative modes
   (592, 446, 284 cm-1).
5. Relation to the T-CDFT campaign (this repo's FINDINGS_TCDFT_2CZPN.md):
   the constrained-density energy overshoot vs TDDFT is a separate
   question, but the coupling-weighted reorganization energies should be
   compared against the TDDFT-vs-T-CDFT ordering.

## Interpretation cautions
- eigenvalue arrays contain exact zeros (see freqs.json): these are
  near-free internal rotations, textured with mode mixing; overlap
  matching across conformers mass-metrics correctly only for SELF
  (self-overlap must read ~1.0), and even then stays physically
  ill-posed across these packings.
