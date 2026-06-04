"""
Modulių paleidimo adapteris (runner sluoksnis).

Karkasas perduoda vieningą payload; runner pagal modulio tipą paleidžia:
- python — importuoja entry_point funkciją
- command — išorinę programą per subprocess (JSON įvestis/išvestis)

View sluoksnis nepriklauso nuo modulio realizacijos kalbos.
"""

import importlib
import json
import subprocess
import tempfile
from pathlib import Path

from django.conf import settings

from .modules import get_module_by_slug


class ModuleRunnerError(Exception):
    """Bendra modulio vykdymo klaida."""


class UnknownModuleError(ModuleRunnerError):
    """Modulis nerastas registre."""


def _resolve_entry_path(entry_point):
    """Absoliutus kelias command tipo moduliams (pvz. tools/gc_tool)."""
    path = Path(entry_point)
    if path.is_absolute():
        return path
    return Path(settings.BASE_DIR) / path


def _extract_module_input(module_spec, payload):
    """Iš payload parenka tik moduliui reikalingus laukus."""
    module_input = {}
    for key in module_spec["input_format"]:
        if key not in payload:
            raise ModuleRunnerError(
                f'Moduliui "{module_spec["slug"]}" trūksta įvesties lauko: {key}'
            )
        module_input[key] = payload[key]
    return module_input


def _import_callable(entry_point):
    """Importuoja Python funkciją pagal 'paketas.modulis.funkcija'."""
    if "." not in entry_point:
        raise ModuleRunnerError(f'Neteisingas Python entry_point: {entry_point}')

    module_path, function_name = entry_point.rsplit(".", 1)
    module = importlib.import_module(module_path)
    return getattr(module, function_name)


def _run_python_module(module_spec, module_input):
    """Paleidžia Python modulį — kviečia entry_point su input_format laukais."""
    func = _import_callable(module_spec["entry_point"])

    # analyze_sequence(seq, sequence_type) — poziciniai pirmi du argumentai
    if module_spec["slug"] == "basic-analysis":
        return func(
            module_input["sequence"],
            module_input["sequence_type"],
        )

    # needleman_wunsch(seq1, seq2, match=..., mismatch=..., gap=...)
    if module_spec["slug"] == "needleman-wunsch":
        return func(
            module_input["sequence_1"],
            module_input["sequence_2"],
            match=module_input["match"],
            mismatch=module_input["mismatch"],
            gap=module_input["gap"],
        )

    # Bendras atvejis: visi input_format laukai kaip keyword argumentai
    return func(**module_input)


def _run_command_module(module_spec, module_input):
    """
    Paleidžia išorinę programą.

    Konvencija: programa gauna kelią į JSON failą su įvestimi,
    į stdout grąžina JSON su rezultatu.
    """
    executable = _resolve_entry_path(module_spec["entry_point"])
    if not executable.exists():
        raise ModuleRunnerError(
            f'Išorinis modulis nerastas: {executable}. '
            "Įdiekite vykdomą failą arba įjunkite modulį registre."
        )

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".json",
        delete=False,
        encoding="utf-8",
    ) as input_file:
        json.dump(module_input, input_file)
        input_path = input_file.name

    try:
        completed = subprocess.run(
            [str(executable), input_path],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    except OSError as exc:
        raise ModuleRunnerError(
            f'Nepavyko paleisti modulio "{module_spec["slug"]}": {exc}'
        ) from exc

    if completed.returncode != 0:
        raise ModuleRunnerError(
            f'Modulis "{module_spec["slug"]}" baigėsi su klaida '
            f'(kodas {completed.returncode}): {completed.stderr or completed.stdout}'
        )

    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise ModuleRunnerError(
            f'Modulis "{module_spec["slug"]}" grąžino netinkamą JSON: {completed.stdout}'
        ) from exc


def run_module(module_slug, payload):
    """
    Karkaso modulio paleidimo taškas.

    Args:
        module_slug: modulio identifikatorius (pvz. 'basic-analysis')
        payload: vieningas dict su įvesties duomenimis

    Returns:
        Modulio rezultatas (dict arba kitas Python objektas)
    """
    module_spec = get_module_by_slug(module_slug)
    if module_spec is None:
        raise UnknownModuleError(f'Modulis nerastas arba išjungtas: {module_slug}')

    module_input = _extract_module_input(module_spec, payload)
    module_type = module_spec["type"]

    if module_type == "python":
        return _run_python_module(module_spec, module_input)

    if module_type == "command":
        return _run_command_module(module_spec, module_input)

    raise ModuleRunnerError(f'Nepalaikomas modulio tipas: {module_type}')
