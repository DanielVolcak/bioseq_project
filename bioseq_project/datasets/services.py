"""
Duomenų rinkinių kūrimas: įkėlimas, importas iš UniProt, įrankių rezultatai.
"""

import io
from pathlib import Path

import requests
from Bio import SeqIO
from django.conf import settings
from django.core.files.base import ContentFile

from sequences.validators import invalid_symbols
from toolkit.formats import extension_for

from .models import Dataset


class DatasetError(Exception):
    """Netinkamas failas ar importo klaida (rodoma naudotojui)."""


def parse_fasta(text, sequence_type=None):
    """
    Perskaito FASTA tekstą su Biopython ir patikrina kiekvieną seką.
    Grąžina SeqRecord sąrašą arba meta DatasetError.
    """
    try:
        records = list(SeqIO.parse(io.StringIO(text.strip()), "fasta"))
    except ValueError:
        # Biopython meta ValueError, jei tekstas neprasideda '>'
        records = []
    if not records:
        raise DatasetError("Faile nerasta nė vienos FASTA sekos (eilutė turi prasidėti '>').")

    if sequence_type:
        for record in records:
            seq = str(record.seq).upper()
            bad = invalid_symbols(seq, sequence_type, allow_iupac=True)
            if bad:
                raise DatasetError(
                    f"Seka '{record.id}' turi netinkamų simbolių tipui {sequence_type}: "
                    f"{', '.join(bad)}"
                )
    return records


def count_records(path, fmt):
    if fmt in ("fasta", "alignment"):
        with open(path, encoding="utf-8") as f:
            return sum(1 for _ in SeqIO.parse(f, "fasta"))
    return None


def create_dataset(name, fmt, content, source=Dataset.Source.UPLOAD, source_detail="", job=None):
    """Išsaugo tekstinį turinį kaip naują duomenų rinkinį."""
    dataset = Dataset(
        name=name,
        format=fmt,
        source=source,
        source_detail=source_detail,
        created_by_job=job,
    )
    filename = f"{Path(name).stem or 'dataset'}{extension_for(fmt)}"
    dataset.file.save(filename, ContentFile(content.encode("utf-8")), save=False)
    dataset.n_records = count_records(dataset.file.path, fmt)
    dataset.save()
    return dataset


def create_fasta_dataset(name, text, sequence_type=None, source=Dataset.Source.UPLOAD, source_detail=""):
    records = parse_fasta(text, sequence_type)
    buffer = io.StringIO()
    SeqIO.write(records, buffer, "fasta")
    return create_dataset(name, "fasta", buffer.getvalue(), source, source_detail)


def import_from_uniprot(accessions, name=""):
    """
    Parsisiunčia baltymų sekas iš UniProt REST API pagal accession numerius.
    Pvz.: P69905 (HBA_HUMAN), P68871 (HBB_HUMAN), P02144 (MYG_HUMAN).
    """
    chunks = []
    for accession in accessions:
        url = settings.UNIPROT_FASTA_URL.format(accession=accession)
        try:
            response = requests.get(url, timeout=settings.BIOSEQ_HTTP_TIMEOUT)
        except requests.RequestException as exc:
            raise DatasetError(f"Nepavyko pasiekti UniProt: {exc}") from exc
        if response.status_code == 404 or not response.text.startswith(">"):
            raise DatasetError(f"UniProt nerado įrašo: {accession}")
        response.raise_for_status()
        chunks.append(response.text.strip())

    text = "\n".join(chunks) + "\n"
    return create_fasta_dataset(
        name or f"UniProt: {', '.join(accessions[:3])}{'…' if len(accessions) > 3 else ''}",
        text,
        sequence_type="PROTEIN",
        source=Dataset.Source.UNIPROT,
        source_detail=" ".join(accessions),
    )
