"""
Integracijos sluoksnis (framework request handler).

Priima užklausą → validuoja → perduoda duomenis moduliams per run_module() →
atvaizduoja rezultatą. View nekviečia algoritmų tiesiogiai.
"""

from django.shortcuts import render

from .forms import SequenceInputForm
from .module_runner import ModuleRunnerError, run_module
from .validators import clean_sequence, validate_sequence_by_type

MAX_MATRIX_SIZE = 30


def _build_matrix_display(alignment_result, sequence_1, sequence_2):
    """UI paruošimas: score matrica ir traceback (karkaso prezentacijos sluoksnis)."""
    seq1_chars = ["-"] + list(sequence_1)
    seq2_chars = ["-"] + list(sequence_2)
    matrix_display = []
    traceback_set = set(alignment_result["traceback_path"])

    for i, row in enumerate(alignment_result["score_matrix"]):
        display_row = []
        for j, value in enumerate(row):
            display_row.append({
                "value": value,
                "is_traceback": (i, j) in traceback_set,
            })
        matrix_display.append({
            "header": seq1_chars[i],
            "cells": display_row,
        })

    alignment_result["matrix_display"] = matrix_display
    alignment_result["seq1_chars"] = seq1_chars
    alignment_result["seq2_chars"] = seq2_chars
    return alignment_result


def sequence_input(request):
    """
    Bendras modulių paleidimo taškas.

    Framework gauna duomenis → parenka modulį (slug) → runner paleidžia →
    rezultatas atvaizduojamas vienoje sąsajoje.
    """
    if request.method == 'POST':
        form = SequenceInputForm(request.POST)

        if form.is_valid():
            # 1. Įvesties normalizavimas
            sequence_1 = clean_sequence(form.cleaned_data['sequence_1'])
            sequence_2 = clean_sequence(form.cleaned_data['sequence_2'])
            sequence_type = form.cleaned_data['sequence_type']

            match_score = form.cleaned_data['match_score']
            mismatch_penalty = form.cleaned_data['mismatch_penalty']
            gap_penalty = form.cleaned_data['gap_penalty']

            # Vieningas payload — runner pats parenka, ką perduoti moduliui
            framework_payload = {
                "sequence_1": sequence_1,
                "sequence_2": sequence_2,
                "sequence_type": sequence_type,
                "match": match_score,
                "mismatch": mismatch_penalty,
                "gap": gap_penalty,
            }

            # 2. Validacija (karkaso sluoksnis, prieš modulių paleidimą)
            seq1_valid = True
            seq2_valid = True

            if not sequence_1:
                form.add_error('sequence_1', 'Seka negali būti tuščia.')
                seq1_valid = False
            elif not validate_sequence_by_type(sequence_1, sequence_type):
                form.add_error(
                    'sequence_1',
                    'Pirma seka neatitinka pasirinkto sekos tipo.',
                )
                seq1_valid = False

            if not sequence_2:
                form.add_error('sequence_2', 'Seka negali būti tuščia.')
                seq2_valid = False
            elif not validate_sequence_by_type(sequence_2, sequence_type):
                form.add_error(
                    'sequence_2',
                    'Antra seka neatitinka pasirinkto sekos tipo.',
                )
                seq2_valid = False

            # 3. Modulių paleidimas per runner (framework → modulis → rezultatas)
            if seq1_valid and seq2_valid:
                try:
                    analysis_1 = run_module("basic-analysis", {
                        "sequence": sequence_1,
                        "sequence_type": sequence_type,
                    })
                    analysis_2 = run_module("basic-analysis", {
                        "sequence": sequence_2,
                        "sequence_type": sequence_type,
                    })
                    alignment_result = run_module("needleman-wunsch", framework_payload)

                    reverse_result_1 = None
                    reverse_result_2 = None
                    if sequence_type == "DNA":
                        reverse_result_1 = run_module("reverse-complement", {
                            "sequence": sequence_1,
                        })
                        reverse_result_2 = run_module("reverse-complement", {
                            "sequence": sequence_2,
                        })
                except ModuleRunnerError as exc:
                    form.add_error(None, str(exc))
                    return render(request, 'sequences/input.html', {'form': form})

                show_matrix = (
                    len(sequence_1) <= MAX_MATRIX_SIZE
                    and len(sequence_2) <= MAX_MATRIX_SIZE
                )
                if show_matrix:
                    alignment_result = _build_matrix_display(
                        alignment_result, sequence_1, sequence_2,
                    )
                else:
                    alignment_result["matrix_display"] = []
                    alignment_result["seq1_chars"] = ["-"] + list(sequence_1)
                    alignment_result["seq2_chars"] = ["-"] + list(sequence_2)

                return render(request, 'sequences/input.html', {
                    'form': form,
                    'success_message': 'Sekos sėkmingai apdorotos per modulių runner sluoksnį.',
                    'cleaned_sequence_1': sequence_1,
                    'cleaned_sequence_2': sequence_2,
                    'selected_type': sequence_type,
                    'match_score': match_score,
                    'mismatch_penalty': mismatch_penalty,
                    'gap_penalty': gap_penalty,
                    'analysis_1': analysis_1,
                    'analysis_2': analysis_2,
                    'alignment_result': alignment_result,
                    'reverse_result_1': reverse_result_1,
                    'reverse_result_2': reverse_result_2,
                    'show_matrix': show_matrix,
                })

    else:
        form = SequenceInputForm()

    return render(request, 'sequences/input.html', {
        'form': form,
    })
