"""
Testai: modulių paleidimo sluoksnis (sequences/module_runner.py).

Parodo, kad moduliai paleidžiami per run_module(), o ne tiesiogiai iš view.
"""

from django.test import SimpleTestCase

from sequences.module_runner import ModuleRunnerError, UnknownModuleError, run_module


class ModuleRunnerBasicAnalysisTests(SimpleTestCase):
    """Scenarijus: basic-analysis modulis per run_module()."""

    def test_run_basic_analysis_module(self):
        payload = {
            "sequence": "ACGT",
            "sequence_type": "DNA",
        }
        result = run_module("basic-analysis", payload)

        self.assertEqual(result["length"], 4)
        self.assertIn("frequencies", result)
        self.assertEqual(result["gc_content"], 50.0)


class ModuleRunnerNeedlemanWunschTests(SimpleTestCase):
    """Scenarijus: needleman-wunsch modulis per run_module()."""

    def test_run_needleman_wunsch_module(self):
        payload = {
            "sequence_1": "ACGT",
            "sequence_2": "ACT",
            "match": 1,
            "mismatch": -1,
            "gap": -2,
        }
        result = run_module("needleman-wunsch", payload)

        self.assertEqual(result["alignment_score"], 1)
        self.assertIn("aligned_seq1", result)
        self.assertIn("score_matrix", result)


class ModuleRunnerRegistryTests(SimpleTestCase):
    """Scenarijus: modulių registras — neegzistuojantis slug."""

    def test_unknown_module_raises_error(self):
        with self.assertRaises(UnknownModuleError):
            run_module("neegzistuojantis-modulis", {})

    def test_missing_payload_field_raises_error(self):
        with self.assertRaises(ModuleRunnerError):
            run_module("basic-analysis", {"sequence": "ACGT"})
