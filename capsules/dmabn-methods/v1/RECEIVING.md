# DMABN methods study

Read [From 2CzPN to DMABN](INVESTIGATION.md) and the [detailed report](reports/DMABN-methods.md). This standalone study cites [2czpn-vibronic/v1](https://github.com/BigDFT-group/capsules/tree/2czpn-vibronic/v1) as scientific background. Its published content ID is `sha256:f4e2d929288cb1d7d1bca4a6128821bb2a3c4d9488a8176a6d231ae4d2a9a755`. This capsule has its own Git history.

## Evidence and scope

The tables preserve the archived scientific values. They omit scheduler identifiers and wall times. The independent starting comparison uses the [coarse](tables/coarse.csv) and [fine](tables/fine.csv) scans. For the C–N stretch use [point values](tables/points.csv) and [central differences](tables/slopes.csv). Each combination of angle, basis and branch has a zero and four displacements. The basis comparison uses [separate multiplier controls](tables/basis-changes.csv). See [support warnings](tables/diagnostics.csv) before using the provisional gaps.

The inputs directory contains reference and displaced coordinates in ångströms and BigDFT parameter files. G060 and G090 denote the twist. The suffixes m10, m05, p05 and p10 specify −0.010, −0.005, +0.005 and +0.010 Å along C1–N10. Rigid rotations start from the [published geometry](https://doi.org/10.1021/acs.jctc.1c00226.s001), section S6.6. For each basis, prepare ground and virtual orbitals and then an unconstrained reference. Start both optical signs from independent copies of this reference.

GPU4PySCF used PBE with def2-SVP, def2-universal-jkfit and grid level 4. The Davidson residual threshold was 1e-8 and lindep was 1e-16. Match S₁ by reciprocal transition overlap ≥0.90 with competing overlap below 0.40. Transport the orbital signs by overlap. Each magnitude must be at least 0.90. Require projected pair weight ≥0.50 on the matched root and ≤0.20 on the others.

The td and tc columns refer to TDDFT and T-CDFT. Energies are in eV unless marked Ha. Subtract the matching ground energy before comparing gaps. Positive donor loss and cyano gain are electron counts. Hole and electron weights describe TDDFT transitions. The archived central slopes use the difference between positive and negative displacements divided by twice the step. The small step is 0.005 Å. The large step is 0.010 Å. Step sensitivity and basis sensitivity give no independent error bound.

This evidence permits inspection of the tabulated comparison. Full restart data, raw wavelets, private notes and machine-specific execution files stay outside this public capsule. Independent wavelet reconstruction requires the original archives. The capsule contains no executable job or bundled test. No new calculation is authorized.
