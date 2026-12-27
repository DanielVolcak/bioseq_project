"""
Struktūros gavimas: pirma sava DB, tik po to AlphaFold DB.
"""

from django.core.files.base import ContentFile
from django.db.models import Count, Q

from . import afdb
from .models import Structure, StructureLookup


def get_structure(accession):
    """Grąžina (Structure, from_cache)."""
    accession = accession.strip().upper()

    structure = Structure.objects.filter(uniprot_id=accession).first()
    if structure is not None:
        StructureLookup.objects.create(uniprot_id=accession, from_cache=True)
        return structure, True

    entry = afdb.fetch_prediction(accession)
    pdb_text = afdb.download_text(entry["pdbUrl"])

    structure = Structure(
        uniprot_id=accession,
        entry_id=entry.get("entryId", ""),
        model_version=entry.get("latestVersion"),
        description=entry.get("uniprotDescription", "")[:300],
        sequence_length=len(entry.get("uniprotSequence", "")) or None,
        mean_plddt=afdb.mean_plddt(pdb_text),
        experimental_pdb_ids=afdb.fetch_experimental_ids(accession),
    )
    structure.file.save(f"{structure.entry_id or accession}.pdb", ContentFile(pdb_text.encode()), save=False)
    structure.save()

    StructureLookup.objects.create(uniprot_id=accession, from_cache=False)
    return structure, False


def lookup_stats():
    stats = StructureLookup.objects.aggregate(
        total=Count("id"),
        from_cache=Count("id", filter=Q(from_cache=True)),
    )
    stats["external"] = stats["total"] - stats["from_cache"]
    stats["cache_percent"] = round(stats["from_cache"] / stats["total"] * 100, 1) if stats["total"] else 0
    stats["stored"] = Structure.objects.count()
    return stats


def alphafold_tool(uniprot_id):
    """Įrankio entry_point (tools/alphafold-db/tool.yaml)."""
    # AlphaFoldError pranešimas parodomas užduoties (Job) puslapyje
    structure, from_cache = get_structure(uniprot_id)
    return {
        "structure": {
            "uniprot_id": structure.uniprot_id,
            "entry_id": structure.entry_id,
            "file_url": structure.file.url,
            "mean_plddt": structure.mean_plddt,
            "experimental_pdb_ids": structure.experimental_pdb_ids,
        },
        "mean_plddt": structure.mean_plddt,
        "source": "sava DB (kešas)" if from_cache else "AlphaFold DB",
    }
