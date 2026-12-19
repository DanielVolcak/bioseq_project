"""
Daugybinio lygiavimo profilis.

Kiekvienai lygiavimo pozicijai (stulpeliui) skaičiuojama:
- simbolių dažniai,
- konsensuso simbolis (dažniausias),
- Šenono entropija H = -Σ p·log2(p),
- konservatyvumas = 1 - H / Hmax (1 – visos sekos vienodos, 0 – visiškai įvairu).

Tai paprasčiausias profilio variantas; profilinis HMM (hmmbuild) papildomai
modeliuoja įterpimus ir delecijas.
"""

import math
from collections import Counter

from Bio import SeqIO

GAP = "-"


def read_alignment(path):
    with open(path, encoding="utf-8") as f:
        sequences = [str(record.seq).upper() for record in SeqIO.parse(f, "fasta")]
    if not sequences:
        raise ValueError("Lygiavimo faile nėra sekų")
    if len({len(s) for s in sequences}) != 1:
        raise ValueError("Visos lygiavimo sekos turi būti vienodo ilgio")
    return sequences


def shannon_entropy(counts):
    total = sum(counts.values())
    return -sum((n / total) * math.log2(n / total) for n in counts.values() if n)


def column_profile(column, max_entropy):
    counts = Counter(column)
    gap_fraction = counts.pop(GAP, 0) / len(column)

    if not counts:  # stulpelis vien iš tarpų
        return {"consensus": GAP, "frequency": 0.0, "entropy": None,
                "conservation": 0.0, "gap_fraction": gap_fraction}

    symbol, count = counts.most_common(1)[0]
    entropy = shannon_entropy(counts)
    # Tarpai mažina konservatyvumą proporcingai
    conservation = (1 - entropy / max_entropy) * (1 - gap_fraction)
    return {
        "consensus": symbol,
        "frequency": round(count / len(column), 3),
        "entropy": round(entropy, 3),
        "conservation": round(conservation, 3),
        "gap_fraction": round(gap_fraction, 3),
    }


def build_profile(alignment):
    """Įrankio entry_point: gauna lygiavimo failo kelią, grąžina profilį."""
    sequences = read_alignment(alignment)
    letters = {ch for s in sequences for ch in s if ch != GAP}
    # Baltymams – 20 aminorūgščių, nukleotidams – 4
    alphabet_size = 4 if letters <= set("ACGTUN") else 20
    max_entropy = math.log2(alphabet_size)

    columns = []
    for i in range(len(sequences[0])):
        column = [s[i] for s in sequences]
        info = column_profile(column, max_entropy)
        info["position"] = i + 1
        columns.append(info)

    consensus = "".join(c["consensus"] for c in columns if c["consensus"] != GAP)
    return {
        "consensus": consensus,
        "profile": {
            "n_sequences": len(sequences),
            "length": len(columns),
            "columns": columns,
            "mean_conservation": round(sum(c["conservation"] for c in columns) / len(columns), 3),
        },
    }
