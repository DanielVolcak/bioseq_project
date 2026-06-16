"""
Testai: Needleman–Wunsch modulis (alignment/algorithms.py).

Paleisti tik NW testus: make test-nw
"""

from django.test import SimpleTestCase

from alignment.algorithms import needleman_wunsch


def _assert_valid_alignment_structure(test_case, result, seq1, seq2):
    """Bendri struktūriniai reikalavimai — nepriklauso nuo traceback tie-break."""
    required_keys = {
        "score_matrix",
        "aligned_seq1",
        "aligned_seq2",
        "alignment_score",
        "traceback_path",
    }
    test_case.assertEqual(set(result.keys()), required_keys)

    rows = len(seq1) + 1
    cols = len(seq2) + 1
    test_case.assertEqual(len(result["score_matrix"]), rows)
    test_case.assertEqual(len(result["score_matrix"][0]), cols)
    test_case.assertEqual(
        result["alignment_score"],
        result["score_matrix"][-1][-1],
    )
    test_case.assertEqual(len(result["aligned_seq1"]), len(result["aligned_seq2"]))
    test_case.assertTrue(result["traceback_path"])


class NeedlemanWunschIdenticalSequencesTests(SimpleTestCase):
    """Scenarijus: dvi identiškos sekos — maksimalus sutapimų skaičius."""

    def test_identical_sequences_full_match_score(self):
        result = needleman_wunsch(
            "ACGT",
            "ACGT",
            match=1,
            mismatch=-1,
            gap=-2,
        )

        _assert_valid_alignment_structure(self, result, "ACGT", "ACGT")
        self.assertEqual(result["alignment_score"], 4)
        self.assertEqual(len(result["aligned_seq1"]), 4)


class NeedlemanWunschDifferentLengthTests(SimpleTestCase):
    """
    Scenarijus: skirtingo ilgio sekos (ACGT vs ACT).

    Tikrinamas score ir struktūra — ne vienas privalomas lygiavimo tekstas,
    nes traceback gali pasirinkti ekvivalentišką variantą.
    """

    def test_different_length_sequences_expected_score(self):
        seq1 = "ACGT"
        seq2 = "ACT"
        result = needleman_wunsch(
            seq1,
            seq2,
            match=1,
            mismatch=-1,
            gap=-2,
        )

        _assert_valid_alignment_structure(self, result, seq1, seq2)
        self.assertEqual(result["alignment_score"], 1)

    def test_single_character_sequences(self):
        result = needleman_wunsch("A", "A", match=1, mismatch=-1, gap=-2)

        _assert_valid_alignment_structure(self, result, "A", "A")
        self.assertEqual(result["alignment_score"], 1)


class NeedlemanWunschMismatchTests(SimpleTestCase):
    """Scenarijus: visiškai skirtingi simboliai — baudos už nesutapimus."""

    def test_all_mismatch_pair(self):
        result = needleman_wunsch("A", "T", match=1, mismatch=-1, gap=-2)

        _assert_valid_alignment_structure(self, result, "A", "T")
        self.assertEqual(result["alignment_score"], -1)
