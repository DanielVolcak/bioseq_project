"""
Testai: basic-analysis modulis (sequences/utils.py → analyze_sequence).

Modulis paleidžiamas per karkasą kaip entry_point: sequences.utils.analyze_sequence
"""

from django.test import SimpleTestCase

from sequences.utils import analyze_sequence


class BasicAnalysisTests(SimpleTestCase):
    """Scenarijus: bazinė sekos analizė DNR tipui."""

    def test_analyze_dna_sequence_returns_length_frequencies_and_gc(self):
        sequence = "ACGT"
        result = analyze_sequence(sequence, "DNA")

        self.assertEqual(result["length"], 4)
        self.assertEqual(result["frequencies"], {"A": 1, "C": 1, "G": 1, "T": 1})
        self.assertEqual(result["gc_content"], 50.0)

    def test_analyze_protein_sequence_has_no_gc_content(self):
        result = analyze_sequence("ACDEF", "PROTEIN")

        self.assertEqual(result["length"], 5)
        self.assertIsNone(result["gc_content"])
