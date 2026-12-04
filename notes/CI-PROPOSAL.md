# Proposal (v3): SIRIUS regression tests in BigDFT CI

Status: the tests and CI jobs are Suite commits on `feat/sirius-oneapi-cuda` (see
`../SUITE-CHANGES.md`).

## Decision history

- **v1:** a stand-alone `crosscheck.py` that ran BigDFT and SIRIUS and compared them.
  The owner judged it a blueprint only, because tests must use references +
  tolerances in the usual scheme.
- **v2:** harness-based, with a cross-code comparison rule.
- **v3** (owner, 2026-12-01): no cross-code comparison in CI. The SIRIUS
  reference was validated offline against BigDFT; CI only protects the SIRIUS
  code path against regression. BigDFT is covered by the other test directories.

## v3 in short

| Item | Content |
|---|---|
| `tests/DFT/sirius/Si8-sirius` | Si8, PBE, SIRIUS CPU, gk 8 / pw 16, SS HGH-K+NLCC `Si.json`; references `Si8-sirius.out.ref(.yaml)`; in `SHORT_TESTDIRS` |
| `tests/DFT/sirius/Si8-siriusgpu` | same input with `processing_unit: gpu`, own references; `EXTRA_TESTDIRS`, run by `make check-gpu` |
| Tolerances | default Epsilon 1.1e-11 (no new label); text precision 1e-7, because SIRIUS prints Ry with 8 decimals |
| CI jobs | `sirius-cpu` (needs `oneapi26-cuda`, stub libcuda on CPU runners) and opt-in `sirius-gpu` (tag `gpu`) |

Validation of the reference: BigDFT and SIRIUS agree to 7e-7 Ha/atom at their
finest settings (SIRIUS gk 16 vs BigDFT h 0.2138). gk 8 is 9.6e-5 Ha/atom above
the converged value, which is intended: the test is cheap and guards the code path.

Validated with the real harness in the SDK containers (`validate/ci-harness.sh`,
`validate/results-ci3/`):

| Case | Result |
|---|---|
| CPU job command, CPU-only runner simulation | exit 0; ≤ 1.4e-12 Ha over 1/2/4 ranks, 1–4 threads, MKL AVX2/COMPATIBLE, CUDA-build image |
| pre-fix image (CheSS fakes) | exit 2, "Missing Keys" (no energy) |
| `make check-gpu` | exit 0 (2.9e-12 Ha) |
| `make check-gpu`, reference shifted by 5.6e-8 Ha | exit 2 |

## Harness facts learned

- The run name is the text after the first `_` of the reference basename. Use `-`
  in directory names.
- `make X.check` always exits 0. Only `make check` (or a target that depends on
  `report`) fails, through `report.py`.
- The text report passes on broken runs (NaN, or fakes reached with the message
  on stderr). The yaml report is the effective check (bug 15).
