"""
Testai: sequences/validators.py

Scenarijai: sekos valymas ir validacija pagal DNR / RNR / baltymo tipą.
"""

from django.test import SimpleTestCase

from sequences.validators import (
    clean_sequence,
    validate_dna,
    validate_sequence_by_type,
)


class CleanSequenceTests(SimpleTestCase):
    """Scenarijus: įvesties normalizavimas (tarpai, registras)."""

    def test_clean_sequence_removes_whitespace_and_uppercases(self):
        raw = "a c\n g t"
        self.assertEqual(clean_sequence(raw), "ACGT")


class DnaValidationTests(SimpleTestCase):
    """Scenarijus: DNR sekos simbolių tikrinimas."""

    def test_valid_dna_sequence(self):
        self.assertTrue(validate_dna("ACGT"))

    def test_invalid_dna_sequence_with_wrong_symbol(self):
        # Scenarijus: DNR seka su neteisingu simboliu (pvz. U)
        self.assertFalse(validate_dna("ACGU"))


class SequenceTypeValidationTests(SimpleTestCase):
    """Scenarijus: validate_sequence_by_type() pagal pasirinktą tipą."""

    def test_dna_type_accepts_valid_sequence(self):
        self.assertTrue(validate_sequence_by_type("ATCG", "DNA"))

    def test_dna_type_rejects_invalid_sequence(self):
        self.assertFalse(validate_sequence_by_type("ATCX", "DNA"))


class FastaHeaderTests(SimpleTestCase):
    """Scenarijus: įklijuota FASTA seka su antrašte."""

    def test_clean_sequence_removes_fasta_header(self):
        raw = ">sp|P69905|HBA_HUMAN Hemoglobin\nMVLSPAD\nKTNVKAA"
        self.assertEqual(clean_sequence(raw), "MVLSPADKTNVKAA")


class IupacTests(SimpleTestCase):
    """Scenarijus: dviprasmiški IUPAC simboliai (N, X)."""

    def test_n_rejected_by_default(self):
        self.assertFalse(validate_sequence_by_type("ACGN", "DNA"))

    def test_n_accepted_with_iupac(self):
        self.assertTrue(validate_sequence_by_type("ACGN", "DNA", allow_iupac=True))

    def test_rna_and_protein(self):
        self.assertTrue(validate_sequence_by_type("ACGU", "RNA"))
        self.assertFalse(validate_sequence_by_type("ACGT", "RNA"))
        self.assertTrue(validate_sequence_by_type("MVLSPADK", "PROTEIN"))
        self.assertFalse(validate_sequence_by_type("MVLJ", "PROTEIN"))
