"""Consistency checks between the bigdft-install records and their packaged evidence.

These tests do not run BigDFT. They re-read the evidence files produced on the
reference workstation and check each recorded claim with a stated tolerance:

- BigDFT energies are compared with 1.1e-10 Ha. That is the discrepancy threshold
  BigDFT's own regression harness applied to the same Si8 GPU test
  (evidence/bigdft/GPU.harness-check.txt: "succeeded < 1.1e-10").
- The periodic-BC offset is "constant" if it varies by less than 1e-9 Ha
  between the first and the last SCF iteration. The SCF stops at a total-energy
  change of order 1e-8 Ha (D = -4.08e-08 at the last iteration), so 1e-9 Ha
  separates a constant shift from a convergence effect.
- PSolver passes are taken from PSolver's own reports, which compare against
  *.ref.yaml with psolver/tests/tols.yaml (e.g. Hartree 1.2e-8, Inf. norm 5.5e-10).
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "evidence"
TOL_ENERGY = 1.1e-10   # Ha, BigDFT harness threshold for this test family
TOL_CONSTANT = 1e-9    # Ha, below the SCF energy-change stopping scale (~1e-8)


def energies(path):
    """Map 'variant|psolver' -> energy from the variant log lines."""
    out = {}
    for line in (EV / path).read_text().splitlines():
        m = re.match(r"(\S+(?: free)?) \| (?:perf=\S+ )?psolver=(\S+) \| E=([-0-9.E+]+)", line)
        if m:
            out[(m.group(1), m.group(2))] = float(m.group(3))
    return out


class FreeBoundaryAgreement(unittest.TestCase):
    def test_gpu_psolver_matches_cpu_in_free_bc(self):
        e = energies("bigdft/bigdft-freebc.log")
        cpu = e[("N2 free", "none")]
        for ps in ("KOKKOSGPU", "CUDA"):
            self.assertLess(abs(e[("N2 free", ps)] - cpu), TOL_ENERGY, ps)


class PeriodicOffset(unittest.TestCase):
    """Documents bug 13: a constant energy offset with GPU PSolver in periodic BC."""

    def test_offset_is_large_and_identical_for_both_gpu_backends(self):
        e = energies("bigdft/bigdft-variants.log")
        cpu = e[("cpu", "none")]
        kok = e[("ps-kokkosgpu", "KOKKOSGPU")]
        cud = e[("ps-cuda", "CUDA")]
        self.assertLess(abs(kok - cud), TOL_ENERGY)
        self.assertAlmostEqual(kok - cpu, -2.3322908375, delta=TOL_CONSTANT)

    def test_explicit_psolver_block_does_not_change_cpu_energy(self):
        e = energies("bigdft/bigdft-variants.log")
        self.assertLess(abs(e[("cpu-psblock", "none")] - e[("cpu", "none")]), TOL_ENERGY)


class PSolverRegressions(unittest.TestCase):
    def test_all_modes_report_two_succeeded_tests(self):
        for mode in ("cpu", "kokkosgpu", "cuda"):
            text = (EV / "psolver" / mode / "report.log").read_text()
            self.assertIn("Test set (2 tests) succeeded!", text, mode)

    def test_gpu_modes_used_the_requested_backend(self):
        self.assertIn("MODEL_KOKKOS", (EV / "psolver/kokkosgpu/accel-evidence.txt").read_text())
        self.assertIn("MODEL_CUDA", (EV / "psolver/cuda/accel-evidence.txt").read_text())


class KnownFailures(unittest.TestCase):
    def test_native_cuda_wavefunction_run_has_zero_charge(self):
        line = [l for l in (EV / "bigdft/bigdft-variants.log").read_text().splitlines()
                if l.startswith("wfn-cudagpu")][0]
        self.assertIn("charge=0.000000000000", line)

    def test_text_harness_false_pass_is_recorded(self):
        text = (EV / "bigdft/GPU.harness-check.txt").read_text()
        self.assertIn("succeeded < 1.1e-10", text)
        self.assertIn("Test succeeded: false", text)

    def test_sycl_cuda_device_enumeration_failure_is_recorded(self):
        self.assertIn("UR_RESULT_ERROR_INVALID_BINARY", (EV / "build/sycl-trace.log").read_text())



# ---------------------------------------------------------------- SIRIUS (BUILD.md section 6)
TOL_CROSSCODE_PER_ATOM = 1e-3   # Ha/atom: usual basis-convergence target for cross-code comparisons


def sirius_energies(path):
    out = {}
    for line in (EV / "sirius" / path).read_text().splitlines():
        m = re.match(r"(\S+) \| rc=(\d+) \| E=([-0-9.E+]+)", line)
        if m:
            out[m.group(1)] = (int(m.group(2)), float(m.group(3)))
    return out


class SiriusCrossChecks(unittest.TestCase):
    def check_pair(self, log, s_coarse, s_fine, b_coarse, b_fine, natoms):
        e = sirius_energies(log)
        for k in (s_coarse, s_fine, b_coarse, b_fine):
            self.assertEqual(e[k][0], 0, k)
        diff = abs(e[s_fine][1] - e[b_fine][1])
        self.assertLess(diff / natoms, TOL_CROSSCODE_PER_ATOM)
        # stronger, data-driven criterion: difference below the larger resolution change of the two codes
        conv = max(abs(e[s_fine][1] - e[s_coarse][1]), abs(e[b_fine][1] - e[b_coarse][1]))
        self.assertLess(diff, conv)

    def test_si8_pbe_bigdft_vs_sirius(self):
        self.check_pair("pbe-compare.log", "sirius-Si8-gk8", "sirius-Si8-gk10", "bigdft-Si8-h0.35", "bigdft-Si8-h0.25", 8)

    def test_c8_pbe_bigdft_vs_sirius_generated_psp(self):
        self.check_pair("pbe-compare-C.log", "sirius-C8-gk12", "sirius-C8-gk14", "bigdft-C8-h0.25", "bigdft-C8-h0.18", 8)

    def test_sirius_gpu_equals_cpu(self):
        e = sirius_energies("pbe-gpu.log")
        self.assertLess(abs(e["si8-gpu"][1] - e["si8-cpu"][1]), TOL_ENERGY)
        self.assertIn("processing unit : GPU", (EV / "sirius" / "pbe-gpu.log").read_text())

    def test_generated_psp_reproduces_shipped_energy(self):
        gen = sirius_energies("pbe-gen.log")["si8gen-cpu"][1]
        ref = sirius_energies("pbe-gpu.log")["si8-cpu"][1]
        self.assertLess(abs(gen - ref), TOL_ENERGY)

    def test_psp_identity_check_recorded(self):
        text = (EV / "sirius" / "psp-identity-check.log").read_text()
        m = re.search(r"max \|diff\| = ([0-9.e+-]+) Ha", text)
        self.assertIsNotNone(m)
        self.assertLess(float(m.group(1)), 1e-9)

    def test_scalapack_fix_runs_without_fakes(self):
        text = (EV / "sirius" / "sirius-cpu-final.log").read_text()
        self.assertIn("CheSS descinit exports: 0", text)
        self.assertIn("Si rc=0", text)
        self.assertNotIn("FAKE", text.split("Si rc=0")[1])


# ---------------------------------------------------------------- CI proposal v3 and CUDAGPU (2026-12-01)
class CIProposalV3(unittest.TestCase):
    """Exit codes of the exact CI commands, run with BigDFT's harness (scripts/ci/ci-harness.sh)."""

    def test_positive_and_negative_exit_codes(self):
        text = (EV / "ci" / "ci-v3-commands.log").read_text()
        self.assertIn("ci-cpu-pos/summary.txt:Si8-sirius CI-cpu command exit=0", text)
        self.assertIn("ci-gpu-pos/summary.txt:Si8-siriusgpu CI-gpu command exit=0", text)
        self.assertIn("ci-cpu-neg-fakes/summary.txt:Si8-sirius CI-cpu command exit=2", text)
        self.assertIn("ci-gpu-neg-badref/summary.txt:Si8-siriusgpu CI-gpu command exit=2", text)
        self.assertIn("Failure reason: Missing Keys", text)

    def test_reproducibility_within_default_epsilon(self):
        # fldiff_yaml default Epsilon of tests/tols-BigDFT.yaml; no new label is proposed
        eps = 1.1e-11
        lines = (EV / "ci" / "ci-v3-reproducibility.log").read_text().splitlines()
        self.assertGreaterEqual(len(lines), 6)
        for line in lines:
            self.assertIn("Test succeeded: true", line)
            self.assertLess(float(re.search(r"Maximum discrepancy: (\S+)", line).group(1)), eps, line)


class CudaGpuIsDead(unittest.TestCase):
    def test_no_kernels_in_libbigdft_and_cublas_fakes_stop(self):
        text = (EV / "bigdft" / "cudagpu-source-inspection.txt").read_text()
        self.assertRegex(text, r"kernel functions in libbigdft-1.so[^\n]*\n0\n")
        self.assertIn("!!$        GPUconv=.true.", text)   # convolution switch commented out
        self.assertIn("cublas_DGEMM() stop", text)
        self.assertNotIn("EMPTY", text)

if __name__ == "__main__":
    unittest.main()
