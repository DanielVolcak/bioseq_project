"""
Basic sequence analysis module.

This module provides functions for:
- sequence length calculation
- symbol frequency calculation
- GC content calculation
"""


def get_sequence_length(seq):
    return len(seq)


def get_symbol_frequencies(seq):
    result = {}
    for symbol in seq:
        result[symbol] = result.get(symbol, 0) + 1
    return result


def get_gc_content(seq):
    if not seq:
        return 0.0

    count = 0
    for symbol in seq:
        if symbol == 'G' or symbol == 'C':
            count += 1

    return round((count / len(seq)) * 100, 2)


def analyze_sequence(sequence, sequence_type):
    seq = sequence
    analysis = {
        'length': get_sequence_length(seq),
        'frequencies': get_symbol_frequencies(seq),
    }

    if sequence_type in ['DNA', 'RNA']:
        analysis['gc_content'] = get_gc_content(seq)
    else:
        analysis['gc_content'] = None

    return analysis
