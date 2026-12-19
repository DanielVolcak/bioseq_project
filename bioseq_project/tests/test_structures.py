"""
Testai: AlphaFold DB integracija ir sava struktūrų bazė.

Tikras tinklas nenaudojamas – requests.get pakeičiamas (mock).
"""

from unittest import mock

from structures.models import Structure, StructureLookup
from structures.services import get_structure, lookup_stats

from .helpers import MediaTestCase

# Mažas PDB fragmentas: pLDDT įrašytas B-faktoriaus stulpelyje (90 ir 70)
PDB_TEXT = """\
ATOM      1  N   MET A   1      11.104  13.207   2.100  1.00 90.00           N
ATOM      2  CA  MET A   1      12.560  13.207   2.100  1.00 90.00           C
ATOM      3  N   VAL A   2      13.104  14.207   3.100  1.00 70.00           N
ATOM      4  CA  VAL A   2      14.560  14.207   3.100  1.00 70.00           C
END
"""

AFDB_JSON = [{
    "entryId": "AF-P69905-F1",
    "latestVersion": 4,
    "uniprotDescription": "Hemoglobin subunit alpha",
    "uniprotSequence": "MV",
    "pdbUrl": "https://alphafold.ebi.ac.uk/files/AF-P69905-F1-model_v4.pdb",
}]


def fake_get(url, timeout):
    response = mock.Mock(status_code=200)
    if "api/prediction" in url:
        response.json.return_value = AFDB_JSON
    elif "best_structures" in url:
        response.json.return_value = {"P69905": [{"pdb_id": "1a3n"}, {"pdb_id": "2dn2"}]}
    else:
        response.text = PDB_TEXT
    return response


class StructureCacheTests(MediaTestCase):
    @mock.patch("structures.afdb.requests.get", side_effect=fake_get)
    def test_second_request_served_from_own_db(self, mocked_get):
        structure, from_cache = get_structure("p69905")
        self.assertFalse(from_cache)
        self.assertEqual(structure.mean_plddt, 80.0)  # (90 + 70) / 2, tik CA atomai
        self.assertEqual(structure.experimental_pdb_ids, ["1a3n", "2dn2"])
        calls_after_first = mocked_get.call_count

        structure2, from_cache = get_structure("P69905")
        self.assertTrue(from_cache)
        self.assertEqual(structure2.pk, structure.pk)
        self.assertEqual(mocked_get.call_count, calls_after_first)  # išorinis API nekviestas

        stats = lookup_stats()
        self.assertEqual((stats["total"], stats["from_cache"], stats["cache_percent"]), (2, 1, 50.0))

    @mock.patch("structures.afdb.requests.get", side_effect=fake_get)
    def test_tool_job_and_pages(self, _):
        job = self.run_tool("alphafold-db", {"uniprot_id": "P69905"})
        self.assertEqual(job.status, "done", job.error_message)
        self.assertEqual(job.result["source"], "AlphaFold DB")
        self.assertContains(self.client.get(job.get_absolute_url()), "mol-viewer")
        self.assertContains(self.client.get("/structures/"), "P69905")
        self.assertContains(self.client.get("/structures/P69905/"), "1A3N")

    @mock.patch("structures.afdb.requests.get")
    def test_unknown_protein_gives_job_error(self, mocked_get):
        mocked_get.return_value = mock.Mock(status_code=404)
        job = self.run_tool("alphafold-db", {"uniprot_id": "Q00000"})
        self.assertEqual(job.status, "error")
        self.assertIn("neturi struktūros", job.error_message)
        self.assertEqual(Structure.objects.count(), 0)
        self.assertEqual(StructureLookup.objects.count(), 0)
