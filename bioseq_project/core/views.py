from django.shortcuts import render

from datasets.models import Dataset, Job
from structures.models import Structure
from toolkit.registry import load_tools


def home(request):
    return render(request, "core/home.html", {
        "tool_count": len(load_tools()),
        "dataset_count": Dataset.objects.count(),
        "job_count": Job.objects.count(),
        "structure_count": Structure.objects.count(),
    })


def about(request):
    return render(request, "core/about.html")
