"""
Alignment module.

This module implements the Needleman-Wunsch global alignment algorithm.
"""


def needleman_wunsch(sequence_1, sequence_2, match=1, mismatch=-1, gap=-2):
    # Argumentų pavadinimai sutampa su tool aprašo laukais,
    # todėl runner'is gali kviesti func(**inputs).
    seq1, seq2 = sequence_1, sequence_2

    rows = len(seq1) + 1
    cols = len(seq2) + 1

    score_matrix = [[0] * cols for _ in range(rows)]

    for i in range(1, rows):
        score_matrix[i][0] = score_matrix[i - 1][0] + gap

    for j in range(1, cols):
        score_matrix[0][j] = score_matrix[0][j - 1] + gap

    for i in range(1, rows):
        for j in range(1, cols):
            if seq1[i - 1] == seq2[j - 1]:
                diagonal_score = score_matrix[i - 1][j - 1] + match
            else:
                diagonal_score = score_matrix[i - 1][j - 1] + mismatch

            up_score = score_matrix[i - 1][j] + gap
            left_score = score_matrix[i][j - 1] + gap

            score_matrix[i][j] = max(diagonal_score, up_score, left_score)

    aligned_seq1 = ""
    aligned_seq2 = ""
    traceback_path = []

    i = len(seq1)
    j = len(seq2)

    while i > 0 and j > 0:
        current_score = score_matrix[i][j]
        diagonal_prev = score_matrix[i - 1][j - 1]
        up_prev = score_matrix[i - 1][j]
        left_prev = score_matrix[i][j - 1]

        if seq1[i - 1] == seq2[j - 1]:
            diagonal_score = diagonal_prev + match
        else:
            diagonal_score = diagonal_prev + mismatch

        traceback_path.append((i, j))

        if current_score == diagonal_score:
            aligned_seq1 = seq1[i - 1] + aligned_seq1
            aligned_seq2 = seq2[j - 1] + aligned_seq2
            i -= 1
            j -= 1
        elif current_score == up_prev + gap:
            aligned_seq1 = seq1[i - 1] + aligned_seq1
            aligned_seq2 = "-" + aligned_seq2
            i -= 1
        elif current_score == left_prev + gap:
            aligned_seq1 = "-" + aligned_seq1
            aligned_seq2 = seq2[j - 1] + aligned_seq2
            j -= 1
        else:
            break

    while i > 0:
        traceback_path.append((i, j))
        aligned_seq1 = seq1[i - 1] + aligned_seq1
        aligned_seq2 = "-" + aligned_seq2
        i -= 1

    while j > 0:
        traceback_path.append((i, j))
        aligned_seq1 = "-" + aligned_seq1
        aligned_seq2 = seq2[j - 1] + aligned_seq2
        j -= 1

    traceback_path.append((0, 0))

    return {
        "score_matrix": score_matrix,
        "aligned_seq1": aligned_seq1,
        "aligned_seq2": aligned_seq2,
        "alignment_score": score_matrix[rows - 1][cols - 1],
        "traceback_path": traceback_path,
    }
