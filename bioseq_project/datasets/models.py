"""
Duomenų sluoksnis.

Dataset – vienas failas (įkeltas arba sukurtas įrankio) su formatu.
Job     – vienas įrankio paleidimas: kas, su kokiais parametrais, kokia būsena.

Failai saugomi diske (MEDIA_ROOT), o DB – tik metaduomenys. Taip daro ir Galaxy.
"""

from django.db import models
from django.urls import reverse

from toolkit.formats import FORMAT_CHOICES, label_for


class Job(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "Laukia"
        RUNNING = "running", "Vykdoma"
        DONE = "done", "Baigta"
        ERROR = "error", "Klaida"

    tool_id = models.CharField(max_length=100)
    tool_version = models.CharField(max_length=20, blank=True)
    params = models.JSONField(default=dict, blank=True)
    result = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)
    error_message = models.TextField(blank=True)
    inputs = models.ManyToManyField("Dataset", blank=True, related_name="used_by_jobs")
    created = models.DateTimeField(auto_now_add=True)
    started = models.DateTimeField(null=True, blank=True)
    finished = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"#{self.pk} {self.tool_id} ({self.get_status_display()})"

    def get_absolute_url(self):
        return reverse("job_detail", args=[self.pk])

    @property
    def duration(self):
        if self.started and self.finished:
            return (self.finished - self.started).total_seconds()
        return None


class Dataset(models.Model):
    class Source(models.TextChoices):
        UPLOAD = "upload", "Įkelta"
        UNIPROT = "uniprot", "UniProt"
        JOB = "job", "Įrankio rezultatas"

    name = models.CharField(max_length=200)
    format = models.CharField(max_length=30, choices=FORMAT_CHOICES)
    file = models.FileField(upload_to="datasets/%Y/%m/")
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.UPLOAD)
    source_detail = models.CharField(max_length=300, blank=True)
    n_records = models.PositiveIntegerField(null=True, blank=True)
    created_by_job = models.ForeignKey(
        Job,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="outputs",
    )
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"#{self.pk} {self.name} [{self.format}]"

    def get_absolute_url(self):
        return reverse("dataset_detail", args=[self.pk])

    @property
    def format_label(self):
        return label_for(self.format)
