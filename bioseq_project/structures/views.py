from django.shortcuts import get_object_or_404, render

from .models import Structure, StructureLookup
from .services import lookup_stats


def structure_list(request):
    return render(request, "structures/list.html", {
        "structures": Structure.objects.all(),
        "stats": lookup_stats(),
        "recent_lookups": StructureLookup.objects.all()[:15],
    })


def structure_detail(request, uniprot_id):
    structure = get_object_or_404(Structure, uniprot_id=uniprot_id.upper())
    return render(request, "structures/detail.html", {"structure": structure})
