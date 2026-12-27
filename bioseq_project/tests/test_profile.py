"""Testai: lygiavimo profilis (konsensusas, entropija, konservatyvumas)."""

import tempfile
from pathlib import Path

from django.test import SimpleTestCase

from alignment.profile import build_profile, shannon_entropy


def write_alignment(text):
    path = Path(tempfile.mkdtemp()) / "aln.afa"
    path.write_text(text)
    return str(path)


class ProfileTests(SimpleTestCase):
    def test_entropy(self):
        self.assertEqual(shannon_entropy({"A": 4}), 0)
        self.assertAlmostEqual(shannon_entropy({"A": 1, "C": 1}), 1.0)

    def test_conserved_and_variable_columns(self):
        path = write_alignment(">a\nACGT\n>b\nACGA\n>c\nACGC\n>d\nAC-G\n")
        result = build_profile(path)
        cols = result["profile"]["columns"]
        self.assertEqual(result["consensus"], "ACGT")
        self.assertEqual(cols[0]["conservation"], 1.0)   # visi A
        self.assertLess(cols[2]["conservation"], 1.0)    # yra tarpas
        self.assertLess(cols[3]["conservation"], 0.5)    # visi skirtingi

    def test_unequal_lengths_rejected(self):
        with self.assertRaises(ValueError):
            build_profile(write_alignment(">a\nACGT\n>b\nAC\n"))
