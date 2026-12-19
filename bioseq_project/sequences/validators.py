"""
Sekų valymas ir validacija.

Naudojama ir formose (įklijuota seka), ir įkeliant FASTA failus.
"""

DNA_ALLOWED = set("ATCG")
RNA_ALLOWED = set("AUCG")
PROTEIN_ALLOWED = set("ACDEFGHIKLMNPQRSTVWY")

# IUPAC dviprasmiški simboliai (pvz. N – bet kuris nukleotidas, X – bet kuri aminorūgštis)
DNA_IUPAC = DNA_ALLOWED | set("NRYKMSWBDHV")
RNA_IUPAC = RNA_ALLOWED | set("NRYKMSWBDHV")
PROTEIN_IUPAC = PROTEIN_ALLOWED | set("XBZUO*")

ALPHABETS = {
    "DNA": DNA_ALLOWED,
    "RNA": RNA_ALLOWED,
    "PROTEIN": PROTEIN_ALLOWED,
}

IUPAC_ALPHABETS = {
    "DNA": DNA_IUPAC,
    "RNA": RNA_IUPAC,
    "PROTEIN": PROTEIN_IUPAC,
}


def clean_sequence(seq):
    """Pašalina FASTA antraštes (>...), tarpus ir eilučių pabaigas, paverčia didžiosiomis."""
    lines = [line for line in seq.splitlines() if not line.strip().startswith(">")]
    return "".join("".join(lines).split()).upper()


def validate_sequence_by_type(seq, sequence_type, allow_iupac=False):
    alphabets = IUPAC_ALPHABETS if allow_iupac else ALPHABETS
    allowed = alphabets.get(sequence_type)
    if allowed is None:
        return False
    return bool(seq) and set(seq).issubset(allowed)


def invalid_symbols(seq, sequence_type, allow_iupac=False):
    """Grąžina netinkamus simbolius (naudinga klaidos pranešimui)."""
    alphabets = IUPAC_ALPHABETS if allow_iupac else ALPHABETS
    allowed = alphabets.get(sequence_type, set())
    return sorted(set(seq) - allowed)


def validate_dna(seq):
    return validate_sequence_by_type(seq, "DNA")


def validate_rna(seq):
    return validate_sequence_by_type(seq, "RNA")


def validate_protein(seq):
    return validate_sequence_by_type(seq, "PROTEIN")
