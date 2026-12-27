# Research Capsule

Assess how the sign of a T-CDFT constraint affects comparisons with TDDFT in DMABN

Origin: local-file — Public DMABN methods investigation. Read RECEIVING.md first.

## Knowledge

### about-investigation (context, verified)

Start with INVESTIGATION.md. The sign of the DMABN constraint changes the signed ordering. The original 2CzPN mechanism remains unresolved.

Evidence: baseline-audit, dmabn-archive
Provenance: study-history, discussion
Supersedes: none

### baseline-audit (evidence, verified)

The earlier audit of 2czpn-vibronic/v1 reproduced the 137 signed slopes. The three proposed overshoots are assumptions from a separate discussion note. Consult the published source for the underlying energy pairs.

Evidence: none
Provenance: study-history, discussion
Supersedes: none

### baseline-hypothesis (hypothesis, hypothesis)

Changes in electronic localization or mixing might account for both weaker sampled TDDFT gradients and larger T-CDFT overshoots. No identity relates the base gap discrepancy to a total excited-state derivative.

Evidence: baseline-audit
Provenance: study-history, discussion
Supersedes: none

### case-selection (decision, verified)

Missing mode vectors and constraint outputs prevented a direct 2CzPN test. We used rigid donor rotations and a C1 to N10 stretch in DMABN to test branch sensitivity within a 29-minute limit.

Evidence: baseline-audit, dmabn-archive
Provenance: study-history, discussion
Supersedes: none

### diagnostic-evidence (evidence, verified)

Water solver histories and selected BigDFT restart records document the failed runs and the successful controls. Failed optical stages supply no excitation gaps.

Evidence: none
Provenance: study-history, discussion
Supersedes: none

### dmabn-archive (evidence, verified)

Archived DMABN tables cover the torsion scan, signed optical constraints, support basis checks and C–N displacement tests. The original binary files remain local.

Evidence: none
Provenance: dmabn-20261227
Supersedes: none

### dmabn-decision (question, unresolved)

Can one independently identified change in electronic character account for both observables? The DMABN methods study is complete. Phase tracking preserves continuity but cannot assign either constrained density to TDDFT S1. Donor loss alone does not explain the slope ordering. One Cartesian stretch at two twists cannot test a distribution of mass-normalized modes below 600 inverse centimetres. The 2CzPN overshoots and their assignment remain assumptions because the original constraint outputs are missing.

Evidence: dmabn-archive
Provenance: dmabn-20261227
Supersedes: none

### dmabn-displacement (procedure, verified)

The study used a frozen-core CCSD(T)/cc-pVTZ geometry from Loos et al., supplementary section S6.6, page S22, DOI 10.1021/acs.jctc.1c00226.s001. Rigid donor rotations preceded gas-phase PBE calculations without relaxation. Use the same eight Cartesian displacements for both methods. Track S1 and the phase of each frontier orbital against the corresponding zero geometry. Compare central slopes at 0.010 and 0.005 angstrom separately for r09 and r10. No authorization transfers with this capsule.

Evidence: dmabn-archive
Provenance: dmabn-20261227
Supersedes: none

### dmabn-electronic (result, verified)

At r10 the two signs give different donor losses at 60 degrees. At 90 degrees the optical minus reference density profiles integrated over planes perpendicular to the molecular axis agree within the recorded resolution. This cannot establish equality of the three-dimensional densities. Absolute optical gaps remain provisional. All 12 d10 multiplier steps pass the 20 meV check. Five of six d10 gaps shift by more than 50 meV from r10 at the common multiplier. Only branch B at 60 degrees passes this comparison.

Evidence: dmabn-archive
Provenance: dmabn-20261227
Supersedes: none

### dmabn-response (result, verified)

Eight signed discrepancy slopes pass the 5 percent step check, four at each radius. At r10 a +0.010 angstrom stretch changes the discrepancy by 1.34 percent of the base value for A at 60 degrees and 0.88 percent for both branches at 90 degrees. A predominantly constant offset remains possible. The step test gives no absolute error bound. Displaced d10 and grid convergence tests are unavailable.

Evidence: dmabn-archive
Provenance: dmabn-20261227
Supersedes: none

### dmabn-signed-comparison (result, verified)

From 60 to 90 degrees the magnitude of the TDDFT total excited energy slope decreases. At r10 the signed gap discrepancy falls from +3.992 to +2.763 eV for A. For B it rises from -0.087 to +2.763 eV. Only B follows the proposed direction and it starts with an undershoot. The d10 base gaps preserve the orderings. Both branches share the same TDDFT data. The signed table in the report gives the archived values.

Evidence: dmabn-archive
Provenance: dmabn-20261227
Supersedes: none

### dmabn-warning (result, verified)

The carbon boundary statistic uses a capped diagnostic shell. The actual outer edge weight falls as the support radius rises. Warning counts do not measure gap errors.

Evidence: dmabn-archive
Provenance: dmabn-20261227
Supersedes: none

### offset-interpretation (decision, superseded)

Earlier interpretation, withdrawn after review. A nonzero slope was taken to rule out an offset explanation.

Evidence: dmabn-archive
Provenance: study-history, discussion
Supersedes: none

### offset-review (correction, verified)

A local slope can coexist with a predominantly constant contribution. At 90 degrees a +0.010 angstrom stretch changes the r10 discrepancy by 0.88 percent. The size of an offset cannot be inferred from this slope alone.

Evidence: dmabn-archive
Provenance: study-history, discussion
Supersedes: offset-interpretation

### restart-failures (failed_attempt, superseded)

The initial run carried an undefined core correction. The next run checked the wrong coefficient filename. The first restart failed while exporting orbitals.

Evidence: diagnostic-evidence
Provenance: study-history, discussion
Supersedes: none

### restart-recovery (correction, verified)

Omit the undefined hydrogen placeholder. Check minBasis_coeff. Start from clean ground copies and disable full-domain orbital export. The export failure remains unexplained.

Evidence: diagnostic-evidence
Provenance: study-history, discussion
Supersedes: restart-failures

### sign-continuity (decision, verified)

Keep both branches. A stored LUMO phase reversal between 75 and 80 degrees would exchange labels if the input sign stayed fixed. Projector overlap cannot select the physical state.

Evidence: dmabn-archive
Provenance: study-history, discussion
Supersedes: none

### water-control (correction, verified)

The control used GPU lindep 1e-16 with the residual threshold unchanged at 1e-8. Water converged in eight GPU cycles. This result is specific to the tested setup.

Evidence: diagnostic-evidence
Provenance: study-history, discussion
Supersedes: water-cutoff

### water-cutoff (failed_attempt, superseded)

With GPU lindep 1e-12, the first GPU diagnostic stopped at linear dependence after 26 cycles.

Evidence: diagnostic-evidence
Provenance: study-history, discussion
Supersedes: none

## Source references

- discussion: urn:sha256:f4e2d929288cb1d7d1bca4a6128821bb2a3c4d9488a8176a6d231ae4d2a9a755 — Published 2czpn-vibronic/v1 baseline, used for the slope audit. The proposed overshoots come from a separate discussion note and remain assumptions.
- dmabn-20261227: urn:dmabn:methods:results — DMABN numerical tables and signed comparison
- study-history: urn:dmabn:methods:history — DMABN study protocol and review of archived diagnostics

## Conflicts

None declared or detected.

## Environment

Python >=3.11,<4

## Receiving instructions

Inspect the manifest, knowledge, evidence, procedures, and tests before approval.
Verify integrity and environment requirements. Import/inspection never run code.
Run tests only after explicit trust using `capsule-maker verify PATH --trust-code`.
Checksums establish integrity, not authorship or scientific validity.
