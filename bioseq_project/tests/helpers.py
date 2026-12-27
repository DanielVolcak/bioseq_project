"""Bendros testų priemonės."""

import random
import shutil
import tempfile

from django.test import TestCase, override_settings

AMINO = "ACDEFGHIKLMNPQRSTVWY"


def make_family(n=6, length=80, mutation_rate=0.15, seed=1):
    """Sugeneruoja 'šeimą' – panašias baltymų sekas (bazinė seka + mutacijos)."""
    rnd = random.Random(seed)
    base = "".join(rnd.choice(AMINO) for _ in range(length))
    records = []
    for k in range(n):
        seq = "".join(rnd.choice(AMINO) if rnd.random() < mutation_rate else ch for ch in base)
        records.append(f">fam{k + 1} seimos narys {k + 1}\n{seq}")
    return "\n".join(records) + "\n"


def make_random(n=4, length=80, seed=99):
    rnd = random.Random(seed)
    return "\n".join(
        f">rnd{k + 1} atsitiktine seka\n" + "".join(rnd.choice(AMINO) for _ in range(length))
        for k in range(n)
    ) + "\n"


class MediaTestCase(TestCase):
    """Kiekvienas testas rašo failus į laikiną aplanką."""

    def setUp(self):
        self.media_dir = tempfile.mkdtemp()
        self.override = override_settings(MEDIA_ROOT=self.media_dir)
        self.override.enable()

    def tearDown(self):
        self.override.disable()
        shutil.rmtree(self.media_dir, ignore_errors=True)

    def run_tool(self, tool_id, data):
        """Pateikia formą per HTTP (kaip naudotojas) ir grąžina Job."""
        from datasets.models import Job

        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(f"/tools/{tool_id}/", data)
        if response.status_code != 302:
            self.fail(f"Forma negalioja: {response.context['form'].errors}")
        return Job.objects.latest("pk")
