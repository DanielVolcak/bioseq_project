"""
Integracinis testas: visa grandinė su tikrais MAFFT ir HMMER.

FASTA -> MAFFT -> profilis -> hmmbuild -> hmmsearch
Praleidžiamas, jei programos neįdiegtos (pvz. Windows be WSL).
"""

import shutil
from unittest import skipUnless

from datasets.models import Dataset, Job
from datasets.previews import parse_tblout
from datasets.services import create_fasta_dataset

from .helpers import MediaTestCase, make_family, make_random

HAS_TOOLS = all(shutil.which(p) for p in ("mafft", "hmmbuild", "hmmsearch"))


@skipUnless(HAS_TOOLS, "MAFFT ir HMMER neįdiegti")
class PipelineTests(MediaTestCase):
    def test_full_pipeline(self):
        family = create_fasta_dataset("seima", make_family(n=8), "PROTEIN")
        # Paieškos rinkinys: 3 tos pačios šeimos nariai + 4 atsitiktinės sekos
        search_set = create_fasta_dataset(
            "paieska", make_family(n=3, seed=1, mutation_rate=0.2) + make_random(n=4), "PROTEIN"
        )

        # 1. MAFFT
        job = self.run_tool("mafft", {"sequences": family.pk})
        self.assertEqual(job.status, Job.Status.DONE, job.error_message)
        alignment = job.outputs.get()
        self.assertEqual(alignment.format, "alignment")
        self.assertEqual(alignment.n_records, 8)

        # 2. Profilis
        job = self.run_tool("msa-profile", {"alignment": alignment.pk})
        self.assertEqual(job.status, Job.Status.DONE, job.error_message)
        self.assertGreater(job.result["profile"]["mean_conservation"], 0.5)

        # 3. hmmbuild
        job = self.run_tool("hmmbuild", {"alignment": alignment.pk, "name": "testine_seima"})
        self.assertEqual(job.status, Job.Status.DONE, job.error_message)
        hmm = job.outputs.get()
        self.assertTrue(hmm.file.open().read().startswith(b"HMMER3"))

        # 4. hmmsearch: šeimos nariai turi būti rasti, atsitiktinės sekos – ne
        job = self.run_tool("hmmsearch", {"hmm": hmm.pk, "sequences": search_set.pk, "evalue": 0.01})
        self.assertEqual(job.status, Job.Status.DONE, job.error_message)
        hits = parse_tblout(job.outputs.get().file.path)
        found = {h["target"] for h in hits}
        self.assertTrue({"fam1", "fam2", "fam3"} <= found)
        self.assertFalse(any(t.startswith("rnd") for t in found))

        # Rezultatų puslapis rodo lentelę
        page = self.client.get(job.get_absolute_url())
        self.assertContains(page, "E reikšmė")
        self.assertEqual(Dataset.objects.count(), 5)

    def test_wrong_format_not_offered(self):
        """hmmbuild priima tik lygiavimą, todėl FASTA rinkinio pasirinkti negalima."""
        fasta = create_fasta_dataset("seima", make_family(n=3), "PROTEIN")
        response = self.client.post("/tools/hmmbuild/", {"alignment": fasta.pk, "name": "x"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("alignment", response.context["form"].errors)
