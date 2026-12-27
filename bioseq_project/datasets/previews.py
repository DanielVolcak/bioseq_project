"""
Duomenų rinkinių peržiūra pagal formatą.

Kiekvienam formatui – funkcija, kuri paruošia duomenis šablonui.
"""

from itertools import islice

from Bio import SeqIO

MAX_RECORDS = 50
BLOCK_WIDTH = 60


def _read_text(path, max_lines=None):
    with open(path, encoding="utf-8", errors="replace") as f:
        if max_lines is None:
            return f.read()
        return "".join(islice(f, max_lines))


def preview_fasta(path):
    with open(path, encoding="utf-8") as f:
        records = [
            {"id": r.id, "description": r.description, "length": len(r.seq)}
            for r in islice(SeqIO.parse(f, "fasta"), MAX_RECORDS)
        ]
    return {"records": records}


def conservation_symbol(column):
    """'*' – visi vienodi, ':' – dauguma (>= 75 %) vienodi, ' ' – kitaip."""
    letters = [c for c in column if c != "-"]
    if len(letters) < len(column):
        return " "
    most_common = max(set(letters), key=letters.count)
    share = letters.count(most_common) / len(column)
    if share == 1:
        return "*"
    if share >= 0.75:
        return ":"
    return " "


def preview_alignment(path):
    """Suskaido lygiavimą į blokus po 60 stulpelių, kaip Clustal formate."""
    with open(path, encoding="utf-8") as f:
        records = list(SeqIO.parse(f, "fasta"))[:MAX_RECORDS]
    if not records:
        return {"blocks": [], "length": 0}

    length = len(records[0].seq)
    sequences = [str(r.seq).upper() for r in records]
    ids = [r.id[:20] for r in records]
    conservation = "".join(
        conservation_symbol([s[i] for s in sequences]) for i in range(length)
    )

    blocks = []
    for start in range(0, length, BLOCK_WIDTH):
        end = start + BLOCK_WIDTH
        blocks.append({
            "start": start + 1,
            "rows": [(ids[k], sequences[k][start:end]) for k in range(len(sequences))],
            "conservation": conservation[start:end],
        })

    identical = conservation.count("*")
    return {
        "blocks": blocks,
        "length": length,
        "n_sequences": len(records),
        "identity_percent": round(identical / length * 100, 1) if length else 0,
    }


def parse_tblout(path):
    """HMMER --tblout lentelė: target, E-value, score."""
    hits = []
    for line in _read_text(path).splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split()
        hits.append({
            "target": cols[0],
            "query": cols[2],
            "evalue": float(cols[4]),
            "score": float(cols[5]),
            "description": " ".join(cols[18:]),
        })
    return sorted(hits, key=lambda h: h["evalue"])


def preview_tblout(path):
    return {"hits": parse_tblout(path)}


def preview_text(path):
    return {"text": _read_text(path, max_lines=40)}


PREVIEWS = {
    "fasta": preview_fasta,
    "alignment": preview_alignment,
    "hmmer_tblout": preview_tblout,
    "hmm": preview_text,
    "text": preview_text,
    "pdb": preview_text,
}


def build_preview(dataset):
    func = PREVIEWS.get(dataset.format, preview_text)
    return func(dataset.file.path)
