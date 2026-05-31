from django.shortcuts import render
from .forms import SequenceInputForm
from .validators import clean_sequence, validate_sequence_by_type
from .utils import analyze_sequence
from alignment.algorithms import needleman_wunsch


def sequence_input(request):
    if request.method == 'POST':
        form = SequenceInputForm(request.POST)

        if form.is_valid():
            sequence_1 = clean_sequence(form.cleaned_data['sequence_1'])
            sequence_2 = clean_sequence(form.cleaned_data['sequence_2'])
            sequence_type = form.cleaned_data['sequence_type']

            match_score = form.cleaned_data['match_score']
            mismatch_penalty = form.cleaned_data['mismatch_penalty']
            gap_penalty = form.cleaned_data['gap_penalty']

            seq1_valid = validate_sequence_by_type(sequence_1, sequence_type)
            seq2_valid = validate_sequence_by_type(sequence_2, sequence_type)

            if not seq1_valid:
                form.add_error('sequence_1', 'Pirma seka neatitinka pasirinkto sekos tipo.')

            if not seq2_valid:
                form.add_error('sequence_2', 'Antra seka neatitinka pasirinkto sekos tipo.')

            if seq1_valid and seq2_valid:
                analysis_1 = analyze_sequence(sequence_1, sequence_type)
                analysis_2 = analyze_sequence(sequence_2, sequence_type)

                alignment_result = needleman_wunsch(
                    sequence_1,
                    sequence_2,
                    match=match_score,
                    mismatch=mismatch_penalty,
                    gap=gap_penalty,
                )
                MAX_SIZE = 30

                show_matrix = (
                    len(sequence_1) <= MAX_SIZE
                    and len(sequence_2) <= MAX_SIZE
                )

                seq1_chars = ["-"] + list(sequence_1)
                seq2_chars = ["-"] + list(sequence_2)
                matrix_display = []

                if show_matrix:
                    traceback_path = alignment_result["traceback_path"]

                    for i, row in enumerate(alignment_result["score_matrix"]):
                        display_row = []

                        for j, value in enumerate(row):
                            display_row.append({
                                "value": value,
                                "is_traceback": (i, j) in traceback_path,
                            })

                        matrix_display.append({
                            "header": seq1_chars[i],
                            "cells": display_row,
                        })

                alignment_result["matrix_display"] = matrix_display
                alignment_result["seq1_chars"] = seq1_chars
                alignment_result["seq2_chars"] = seq2_chars

                return render(request, 'sequences/input.html', {
                    'form': form,
                    'success_message': 'Sekos sėkmingai išvalytos, patikrintos, išanalizuotos ir sulygiuotos.',
                    'cleaned_sequence_1': sequence_1,
                    'cleaned_sequence_2': sequence_2,
                    'selected_type': sequence_type,
                    'match_score': match_score,
                    'mismatch_penalty': mismatch_penalty,
                    'gap_penalty': gap_penalty,
                    'analysis_1': analysis_1,
                    'analysis_2': analysis_2,
                    'alignment_result': alignment_result,
                    'show_matrix': show_matrix,
                })

    else:
        form = SequenceInputForm()

    return render(request, 'sequences/input.html', {
        'form': form
    })