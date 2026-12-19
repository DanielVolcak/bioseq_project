"""
AlphaFold DB ir PDBe REST API klientas.

AlphaFold DB turi nemokamą API, kuriame paieška vyksta pagal UniProt numerį.
(AlphaFold Server – tik naršyklės portalas, oficialios API neturi.)
"""

import io

import requests
from Bio.PDB import PDBParser
from django.conf import settings


class AlphaFoldError(Exception):
    pass


def _get(url):
    try:
        response = requests.get(url, timeout=settings.BIOSEQ_HTTP_TIMEOUT)
    except requests.RequestException as exc:
        raise AlphaFoldError(f"Nepavyko pasiekti {url}: {exc}") from exc
    return response


def fetch_prediction(accession):
    """Grąžina AlphaFold DB įrašo metaduomenis (pirmas fragmentas, F1)."""
    response = _get(settings.ALPHAFOLD_API_URL.format(accession=accession))
    if response.status_code == 404:
        raise AlphaFoldError(f"AlphaFold DB neturi struktūros baltymui {accession}")
    response.raise_for_status()
    entries = response.json()
    if not entries:
        raise AlphaFoldError(f"AlphaFold DB neturi struktūros baltymui {accession}")
    return entries[0]


def download_text(url):
    response = _get(url)
    response.raise_for_status()
    return response.text


def mean_plddt(pdb_text):
    """
    AlphaFold PDB faile pLDDT įrašytas B-faktoriaus stulpelyje.
    Skaičiuojamas CA atomų vidurkis (vienas atomas – viena liekana).
    """
    structure = PDBParser(QUIET=True).get_structure("model", io.StringIO(pdb_text))
    values = [atom.get_bfactor() for atom in structure.get_atoms() if atom.get_id() == "CA"]
    if not values:
        return None
    return round(sum(values) / len(values), 2)


def fetch_experimental_ids(accession, limit=5):
    """Eksperimentiškai nustatytos struktūros PDB (per PDBe). Klaida – tuščias sąrašas."""
    try:
        response = _get(settings.PDBE_BEST_STRUCTURES_URL.format(accession=accession))
        if response.status_code != 200:
            return []
        items = response.json().get(accession, [])
    except (AlphaFoldError, ValueError):
        return []
    ids = []
    for item in items:
        pdb_id = item.get("pdb_id")
        if pdb_id and pdb_id not in ids:
            ids.append(pdb_id)
    return ids[:limit]
