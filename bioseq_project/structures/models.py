"""
Sava struktūrų bazė.

Kiekviena iš AlphaFold DB gauta struktūra išsaugoma lokaliai. Kitą kartą tos
pačios struktūros prašant, ji imama iš savos DB, o ne iš išorinio serviso.
StructureLookup registruoja kiekvieną užklausą – iš to matyti, kiek užklausų
aptarnauta lokaliai.
"""

from django.db import models
from django.urls import reverse


class Structure(models.Model):
    class Source(models.TextChoices):
        ALPHAFOLD = "afdb", "AlphaFold DB (prognozė)"

    uniprot_id = models.CharField(max_length=20, unique=True)
    source = models.CharField(max_length=10, choices=Source.choices, default=Source.ALPHAFOLD)
    entry_id = models.CharField(max_length=50, blank=True)  # pvz. AF-P69905-F1
    model_version = models.PositiveIntegerField(null=True, blank=True)
    description = models.CharField(max_length=300, blank=True)
    sequence_length = models.PositiveIntegerField(null=True, blank=True)
    mean_plddt = models.FloatField(null=True, blank=True)
    experimental_pdb_ids = models.JSONField(default=list, blank=True)
    file = models.FileField(upload_to="structures/")
    fetched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fetched_at"]

    def __str__(self):
        return f"{self.uniprot_id} ({self.entry_id})"

    def get_absolute_url(self):
        return reverse("structure_detail", args=[self.uniprot_id])

    @property
    def confidence_label(self):
        """pLDDT intervalai, kaip AlphaFold DB svetainėje."""
        if self.mean_plddt is None:
            return "nežinoma"
        if self.mean_plddt >= 90:
            return "labai aukštas"
        if self.mean_plddt >= 70:
            return "aukštas"
        if self.mean_plddt >= 50:
            return "žemas"
        return "labai žemas"


class StructureLookup(models.Model):
    uniprot_id = models.CharField(max_length=20)
    from_cache = models.BooleanField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
