# Research Capsule

Continue the 2CzPN exciton-phonon coupling study

Origin: local-file — T-CDFT/2CzPN vibronic campaign 2026-11, tcdft repo

## Knowledge

### coupling-distribution-result (result, verified)

Band-summed |V|: _4 0.109 concentrated 49% at 450-600 cm-1 (dominant ~592-594 pair |V| 0.011); _6 0.071 sharing 300-600 (leader 446, |V| 0.0092); rigid3 0.029 spread everywhere with no dominant driver (max 0.003 at 284). Ultrasoft (<100 cm-1) holds only ~6-13% - floppy modes do NOT carry the coupling.

Evidence: modegrad-evidence
Provenance: tcdft-campaign
Supersedes: none

### crystalline-fail (evidence, verified)

genoa jobs 454341/454342/454343 (RPA) and 454390 (TDA) died with 'krylov solver failed to converge' in the gradient Z-vector path; DF-TDDFT gradient returns NotImplementedError in-code.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### csd-mode-fd (correction, verified)

Mode-resolved central finite differences along mass-weighted normal coordinates give the driving force directly: two RPA/DF single points per mode (max atom disp 0.010 A). Validated by midpoint curvature <=5% on the strongest drivers; T energies converge robustly where their gradients do not. Measured pace 9-12.5 min per TDDFT point at 594 def2-SVP functions on genoa.

Evidence: midpoint-evidence, modegrad-evidence
Provenance: tcdft-campaign
Supersedes: fail-analytic-rpa-gradient, fail-analytic-tda-gradient, fail-df-gradient-unavailable

### df-speedup (decision, verified)

density_fit() wherever gradients are not needed: S1 energies match exact ERIs to ~0.3 meV, 20-30x faster; mandatory for the FD scans (each displaced point dropped from ~17 to ~5 min... ~9-12.5 min in practice at 594 functions including auxbasis rebuild).

Evidence: scaling-evidence
Provenance: tcdft-campaign
Supersedes: none

### extension-full-spectrum (question, unresolved)

Extend coupling FD to the 600-3500 cm-1 region (ring stretches 1200-1700 being the classical Huang-Rhys carriers) for full reorganization energies and S_nu factors.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### fail-analytic-rpa-gradient (failed_attempt, superseded)

PySCF analytic RPA TDDFT excited-state gradient: TDHF Z-vector/krylov lib.krylov fails to converge on all three conformers (54 atoms, PBE/def2-SVP, exact ERIs), genoa jobs 454341-343.

Evidence: crystalline-fail
Provenance: tcdft-campaign
Supersedes: none

### fail-analytic-tda-gradient (failed_attempt, superseded)

TDA analytic gradient hits the same Krylov wall (genoa 454390). TDA is not the workaround for this system class.

Evidence: crystalline-fail
Provenance: tcdft-campaign
Supersedes: none

### fail-df-gradient-unavailable (failed_attempt, superseded)

DF-TDDFT analytic excited gradient is NotImplementedError in PySCF (density_fit), so there is no gradient in the fast DF path at all.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### fail-parallel-memory (failed_attempt, superseded)

Three parallel 54-atom Hessians on the laptop exceed swap: local runs must be sequential; bigger runs go to genoa (96c nodes) in three-parallel jobs each owning a node.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### fail-sorted-index-matching (failed_attempt, superseded)

Cross-conformer comparison by sorted frequency rank: rank-list reordering scrambles the deltas (false hundreds of cm-1 shifts). 

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### freqs-evidence (evidence, verified)

Analytic PBE/def2-SVP Hessians at the input geometries for all three conformers (156 modes each, all frequencies >= 0).

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### functional-sensitivity (question, unresolved)

Repeat representative drivers (592, 446, 284 cm-1) under PBE0 and def2-TZVP before drawing quantitative conclusions about conformer coupling fractions.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### genoa-runbook (procedure, verified)

Complete submitted/pacing recipe for rccs-cloud incl. chunked submissions (~12 modes/job), walls (Hessian 8h; FD chunks 5-10h), retry patterns and the MCP agent's working calls.

Evidence: scaling-evidence
Provenance: tcdft-campaign
Supersedes: none

### goal-excitons (context, unverified)

Measure mode-resolved exciton-phonon driving forces (|dE_S1/dQ|) of three 2CzPN conformers' CT S1 states, and explain their structural origin, so a future study can continue on validated data and method.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### hessian-scaling-law (result, verified)

Analytic Hessian walltime follows t ~ nao^2.36 (genoa, PBE/def2-SVP, fit on ethylene..naphthalene nao 48-180): acetone 28.9s, benzene 51.9s, naphthalene 156s @32thr; 2CzPN (594) ~2.2h @64thr. Thread knee ~32 cores for these sizes; >48 buys <10%.

Evidence: scaling-evidence
Provenance: tcdft-campaign
Supersedes: none

### hokusai-runbook (procedure, hypothesis)

HOKUSAI recipe incl. mandatory --account (hp260089/rb230090), partition walls (1h default trap), uv-venv pattern on login (pyscf verified), the ssh-flaky workaround, benchmarks pending (job 9730478 queued on occupied mpc).

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### mass-metric-for-overlap (correction, verified)

Mode overlap across frames needs the mass metric: PySCF norm_mode is displacement representation M^{-1/2}e, Euclidean dot products are wrong (self-overlap came out 0.08, then 0.999 with the metric). Even with the metric, cross-packing matches stay ill-posed - see structures-are-packings.

Evidence: freqs-evidence
Provenance: tcdft-campaign
Supersedes: fail-sorted-index-matching

### midpoint-evidence (evidence, verified)

FD-window linearity: (E+ + E-)/2 - E_base <= 5% of the swing for the strongest drivers (592 cm-1: 5.0 meV midpoint vs 93.7 meV swing).

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### modegrad-evidence (evidence, verified)

46 mode-resolved V = dE_S1/dQ per conformer (92 TDDFT points each) with displaced energy pairs retained for validation.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### no-geometry-optimization (decision, unverified)

Frequencies and gradients are evaluated AT the input geometries, no optimization (user-imposed condition for cross-structure comparability). Non-stationary structures legitimately carry nonzero gradients and soft modes; imaginary-free outcome is not required first-grade data.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### orca-on-hokusai (hypothesis, unresolved)

ORCA on HOKUSAI (accounts hp260089/rb230090) is the documented alternative route to analytic excited gradients; replicate at least 2CzPN_4 to cross-validate FD.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### scaling-evidence (evidence, verified)

genoa-measured scaling table (bench_hessian.json) and TDDFT pacing (~12.5 min per point at 594 def2-SVP basis functions).

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### softcounts-evidence (evidence, verified)

Mode counts below 100 cm-1: 13 / 14 / 12 (_4/_6/rigid3); 12 of _4 have ~6 sub-20 cm-1 ultrasoft torsions vs rigid3's stiffened 6 - quantity anchors the different-packings claim.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### structures-are-packings (result, verified)

The three 2CzPN xyz geometries are different packings in 3D, not dihedral-twist variants: best rigid-fit RMSD 4.46 A (4 vs 6) and 1.37 A (4 vs rigid3), 52/54 atoms displaced >1 A. Any per-mode identity across conformers is physically ill-posed; comparisons must be distributional (bands).

Evidence: softcounts-evidence, freqs-evidence
Provenance: tcdft-campaign
Supersedes: none

### tcft-relation-note (context, unverified)

This repo also hosts the T-CDFT campaign: TDDFT-vs-T-CDFT excitation overshoots (+0.59/+2.07/+2.22 eV) are a separate track; couplings and reorganization energies here should eventually be contrasted with that ordering.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

### units-pyscf-geometry (decision, unverified)

PySCF: gto.M(atom=string) parses Angstrom; atom_coords() returns BOHR; numeric atom lists parse as BOHR regardless of unit=. The x1.8897 silent corruption once poisoned displaced geometries.

Evidence: none
Provenance: tcdft-campaign
Supersedes: none

## Source references

- tcdft-campaign: urn:tcdft:2czpn-exciton-phonon:2026-11 — Generated from the tcdf repo's phonons/ and docs/ plus measured results

## Conflicts

None declared or detected.

## Environment

Python >=3.11,<4
- numpy>=1.26,<3

## Receiving instructions

Inspect the manifest, knowledge, evidence, procedures, and tests before approval.
Verify integrity and environment requirements. Import/inspection never run code.
Run tests only after explicit trust using `capsule-maker verify PATH --trust-code`.
Checksums establish integrity, not authorship or scientific validity.
