from django.contrib import messages
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render

from toolkit.registry import load_tools

from .forms import FastaUploadForm, UniProtImportForm
from .models import Dataset, Job
from .previews import build_preview
from .services import DatasetError, create_fasta_dataset, import_from_uniprot


def history(request):
    """Analizių istorija: visi duomenų rinkiniai ir paleistos užduotys."""
    return render(request, "datasets/history.html", {
        "datasets": Dataset.objects.select_related("created_by_job")[:100],
        "jobs": Job.objects.all()[:50],
    })


def upload(request):
    upload_form = FastaUploadForm(prefix="up")
    import_form = UniProtImportForm(prefix="uni")

    if request.method == "POST" and "upload" in request.POST:
        upload_form = FastaUploadForm(request.POST, request.FILES, prefix="up")
        if upload_form.is_valid():
            data = upload_form.cleaned_data
            try:
                dataset = create_fasta_dataset(data["name"], data["content"], data["sequence_type"])
                messages.success(request, f"Įkelta sekų: {dataset.n_records}")
                return redirect(dataset)
            except DatasetError as exc:
                upload_form.add_error(None, str(exc))

    if request.method == "POST" and "import" in request.POST:
        import_form = UniProtImportForm(request.POST, prefix="uni")
        if import_form.is_valid():
            try:
                dataset = import_from_uniprot(
                    import_form.cleaned_data["accessions"], import_form.cleaned_data["name"]
                )
                messages.success(request, f"Importuota sekų iš UniProt: {dataset.n_records}")
                return redirect(dataset)
            except DatasetError as exc:
                import_form.add_error(None, str(exc))

    return render(request, "datasets/upload.html", {
        "upload_form": upload_form,
        "import_form": import_form,
    })


def dataset_detail(request, pk):
    dataset = get_object_or_404(Dataset, pk=pk)

    # Įrankiai, kurie priima šio formato duomenis (kitas grandinės žingsnis)
    next_tools = []
    for tool in load_tools().values():
        for spec in tool.dataset_inputs:
            formats = spec["format"] if isinstance(spec["format"], list) else [spec["format"]]
            if dataset.format in formats:
                next_tools.append(tool)
                break

    return render(request, "datasets/detail.html", {
        "dataset": dataset,
        "preview": build_preview(dataset),
        "next_tools": next_tools,
    })


def dataset_download(request, pk):
    dataset = get_object_or_404(Dataset, pk=pk)
    filename = dataset.file.name.split("/")[-1]
    return FileResponse(dataset.file.open("rb"), as_attachment=True, filename=filename)
