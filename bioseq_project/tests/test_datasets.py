"""Testai: FASTA įkėlimas ir duomenų rinkinių puslapiai."""

from datasets.models import Dataset
from datasets.services import DatasetError, create_fasta_dataset

from .helpers import MediaTestCase, make_family


class FastaUploadTests(MediaTestCase):
    def test_upload_counts_records(self):
        dataset = create_fasta_dataset("seimos", make_family(n=5), "PROTEIN")
        self.assertEqual(dataset.n_records, 5)
        self.assertEqual(dataset.format, "fasta")

    def test_invalid_symbols_rejected(self):
        with self.assertRaises(DatasetError):
            create_fasta_dataset("bloga", ">s1\nACGT123\n", "DNA")

    def test_text_without_header_rejected(self):
        with self.assertRaises(DatasetError):
            create_fasta_dataset("bloga", "ACGTACGT", "DNA")

    def test_upload_view(self):
        response = self.client.post("/data/upload/", {
            "up-name": "testas", "up-sequence_type": "PROTEIN",
            "up-text": make_family(n=3), "upload": "1",
        })
        dataset = Dataset.objects.get()
        self.assertRedirects(response, dataset.get_absolute_url())
        page = self.client.get(dataset.get_absolute_url())
        self.assertContains(page, "fam1")
        # MAFFT priima FASTA, todėl turi būti pasiūlytas kaip kitas žingsnis
        self.assertContains(page, "/tools/mafft/?dataset=")

    def test_history_page(self):
        create_fasta_dataset("seimos", make_family(n=2), "PROTEIN")
        self.assertContains(self.client.get("/data/"), "seimos")
