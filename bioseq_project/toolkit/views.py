"""
Vienas bendras view visiems įrankiams.

View nežino, koks įrankis paleidžiamas: forma sugeneruojama iš aprašo,
vykdymas eina per Job, rezultatai rodomi pagal išvesties tipus.
"""

from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from datasets.models import Job

from .forms import ToolForm
from .registry import get_tool, tools_by_category
from .render import prepare_outputs
from .tasks import submit_job


def tool_list(request):
    return render(request, "toolkit/tool_list.html", {"groups": tools_by_category()})


def tool_run(request, tool_id):
    tool = get_tool(tool_id)
    if tool is None:
        raise Http404("Įrankis nerastas")

    initial = {}
    # Iš duomenų rinkinio puslapio galima atidaryti įrankį su jau parinktu failu
    if request.GET.get("dataset"):
        for spec in tool.dataset_inputs:
            initial[spec["name"]] = request.GET["dataset"]

    form = ToolForm(tool, request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        job = submit_job(tool, form)
        return redirect(job)

    return render(request, "toolkit/tool_run.html", {"tool": tool, "form": form})


def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk)
    tool = get_tool(job.tool_id)
    outputs = prepare_outputs(tool, job) if tool and job.status == Job.Status.DONE else []
    return render(request, "toolkit/job_detail.html", {"job": job, "tool": tool, "outputs": outputs})
