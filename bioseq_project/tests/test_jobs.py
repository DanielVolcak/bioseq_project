"""Testai: įrankis paleidžiamas per formą -> Job -> rezultatas istorijoje."""

from datasets.models import Job

from .helpers import MediaTestCase


class JobTests(MediaTestCase):
    def test_needleman_wunsch_job(self):
        job = self.run_tool("needleman-wunsch", {
            "sequence_type": "DNA", "sequence_1": "ACGT", "sequence_2": "ACT",
            "match": 1, "mismatch": -1, "gap": -2,
        })
        self.assertEqual(job.status, Job.Status.DONE, job.error_message)
        self.assertEqual(job.result["alignment_score"], 1)
        # sequence_type naudojamas tik validacijai (internal: true)
        self.assertIn("sequence_type", job.params)

        page = self.client.get(job.get_absolute_url())
        self.assertContains(page, "Balų matrica")
        self.assertContains(page, "traceback-cell")

    def test_reverse_complement_job(self):
        job = self.run_tool("reverse-complement", {"sequence": "AACG"})
        self.assertEqual(job.result["reverse_complement"], "CGTT")

    def test_invalid_input_does_not_create_job(self):
        response = self.client.post("/tools/reverse-complement/", {"sequence": "ACGU"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Job.objects.count(), 0)

    def test_tool_list_page(self):
        response = self.client.get("/tools/")
        self.assertContains(response, "Daugybinis lygiavimas (MAFFT)")
        self.assertContains(response, "Profiliai ir HMM")
