DNA_ALLOWED = set('ATCG')
RNA_ALLOWED = set('AUCG')
PROTEIN_ALLOWED = set('ACDEFGHIKLMNPQRSTVWY')


def clean_sequence(seq):
    return ''.join(seq.split()).upper()


def validate_dna(seq):
    return bool(seq) and set(seq).issubset(DNA_ALLOWED)


def validate_rna(seq):
    return bool(seq) and set(seq).issubset(RNA_ALLOWED)


def validate_protein(seq):
    return bool(seq) and set(seq).issubset(PROTEIN_ALLOWED)


def validate_sequence_by_type(seq, sequence_type):
    if sequence_type == 'DNA':
        return validate_dna(seq)
    if sequence_type == 'RNA':
        return validate_rna(seq)
    if sequence_type == 'PROTEIN':
        return validate_protein(seq)
    return False
