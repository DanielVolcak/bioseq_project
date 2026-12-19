"""
Užduočių (Job) vykdymas.

Naudojama Django 6 įtaisyta užduočių sistema (django.tasks). Kol kas nustatytas
ImmediateBackend – užduotis vykdoma iškart. Ilgoms analizėms (pvz. nuotoliniams
servisams) pakaktų nustatymuose pakeisti backend'ą į foninį, kodo keisti nereikia.
"""

from pathlib import Path

from django.conf import settings
from django.db import transaction
from django.tasks import task
from django.utils import timezone

from datasets.models import Dataset, Job
from datasets.services import create_dataset

from .registry import get_tool
from .runner import ToolRunError, execute


def submit_job(tool, form):
    """Sukuria Job įrašą ir įtraukia jį į eilę."""
    job = Job.objects.create(
        tool_id=tool.id,
        tool_version=tool.version,
        params=form.job_params(),
    )
    for spec in tool.dataset_inputs:
        job.inputs.add(form.cleaned_data[spec["name"]])

    # Paleidžiama tik po to, kai Job tikrai įrašytas į DB
    transaction.on_commit(lambda: run_job.enqueue(job.pk))
    return job


def _resolve_params(tool, params):
    """Duomenų rinkinių id pakeičiami failų keliais – įrankiai dirba su failais."""
    internal = {spec["name"] for spec in tool.inputs if spec.get("internal")}
    resolved = {k: v for k, v in params.items() if k not in internal}
    for spec in tool.dataset_inputs:
        dataset = Dataset.objects.get(pk=params[spec["name"]])
        resolved[spec["name"]] = dataset.file.path
    return resolved


def _save_outputs(tool, job, result):
    """Failų išvestys -> nauji Dataset; kitos reikšmės -> job.result (JSON)."""
    for spec in tool.file_outputs:
        path = Path(result.pop(spec["name"]))
        create_dataset(
            name=f"{spec.get('label', spec['name'])} (#{job.pk})",
            fmt=spec["format"],
            content=path.read_text(encoding="utf-8"),
            source=Dataset.Source.JOB,
            source_detail=tool.id,
            job=job,
        )
    job.result = result


@task
def run_job(job_id):
    job = Job.objects.get(pk=job_id)
    tool = get_tool(job.tool_id)

    job.status = Job.Status.RUNNING
    job.started = timezone.now()
    job.save(update_fields=["status", "started"])

    workdir = Path(settings.MEDIA_ROOT) / "jobs" / str(job.pk)
    try:
        if tool is None:
            raise ToolRunError(f"Įrankis '{job.tool_id}' nebėra registre")
        result = execute(tool, _resolve_params(tool, job.params), workdir)
        _save_outputs(tool, job, result)
        job.status = Job.Status.DONE
    except Exception as exc:  # klaida rodoma naudotojui istorijoje
        job.status = Job.Status.ERROR
        job.error_message = str(exc)

    job.finished = timezone.now()
    job.save()
    return job.status
