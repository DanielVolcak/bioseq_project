"""
Įrankių vykdymas.

Runner'is nežino nė vieno konkretaus įrankio – jis tik skaito aprašą:
- python:  importuoja entry_point ir kviečia func(**params)
- command: iš aprašo 'command' sąrašo sudaro komandą ir paleidžia programą

Failų įvestys perduodamos kaip keliai, o failų išvestys rašomos į darbo aplanką.
"""

import importlib
import shutil
import subprocess
from pathlib import Path

from django.conf import settings

from .formats import extension_for


class ToolRunError(Exception):
    """Įrankio vykdymo klaida (rodoma naudotojui)."""


def import_callable(entry_point):
    """'paketas.modulis.funkcija' -> funkcijos objektas."""
    if "." not in entry_point:
        raise ToolRunError(f"Neteisingas entry_point: {entry_point}")
    module_path, func_name = entry_point.rsplit(".", 1)
    try:
        module = importlib.import_module(module_path)
        return getattr(module, func_name)
    except (ImportError, AttributeError) as exc:
        raise ToolRunError(f"Nepavyko importuoti {entry_point}: {exc}") from exc


def output_paths(tool, workdir):
    """Kiekvienai failo išvesčiai – kelias darbo aplanke (pvz. alignment.afa)."""
    return {
        out["name"]: Path(workdir) / f"{out['name']}{extension_for(out['format'])}"
        for out in tool.file_outputs
    }


def run_python(tool, params, workdir):
    func = import_callable(tool.entry_point)
    kwargs = dict(params)
    if tool.file_outputs:
        # Funkcija gauna, kur rašyti failus, ir grąžina {išvestis: kelias}
        kwargs["outputs"] = output_paths(tool, workdir)
    result = func(**kwargs)
    if not isinstance(result, dict):
        raise ToolRunError("Python įrankis turi grąžinti žodyną (dict)")
    return result


def build_command(tool, params, workdir):
    """
    Pakeičia vietos žymes komandoje:
      {vardas}      -> parametro reikšmė arba įvesties failo kelias
      {out:vardas}  -> išvesties failo kelias darbo aplanke
    Kiekviena žymė keičiama tik kaip visas argumentas, shell nenaudojamas.
    """
    outs = output_paths(tool, workdir)
    argv = []
    for part in tool.command:
        if part.startswith("{out:") and part.endswith("}"):
            name = part[5:-1]
            if name not in outs:
                raise ToolRunError(f"Komandoje nežinoma išvestis: {name}")
            argv.append(str(outs[name]))
        elif part.startswith("{") and part.endswith("}"):
            name = part[1:-1]
            if name not in params:
                raise ToolRunError(f"Komandoje nežinomas parametras: {name}")
            argv.append(str(params[name]))
        else:
            argv.append(part)
    return argv, outs


def run_command(tool, params, workdir):
    argv, outs = build_command(tool, params, workdir)

    if shutil.which(argv[0]) is None:
        raise ToolRunError(
            f"Programa '{argv[0]}' nerasta. Įdiekite ją (žr. README) arba naudokite Docker."
        )

    try:
        completed = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            timeout=settings.BIOSEQ_COMMAND_TIMEOUT,
            cwd=workdir,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise ToolRunError(f"'{argv[0]}' neužbaigė darbo per {exc.timeout} s") from exc

    if completed.returncode != 0:
        message = (completed.stderr or completed.stdout).strip()[-500:]
        raise ToolRunError(f"'{argv[0]}' baigėsi klaida (kodas {completed.returncode}): {message}")

    if tool.stdout_to:
        outs[tool.stdout_to].write_text(completed.stdout, encoding="utf-8")

    missing = [name for name, path in outs.items() if not path.exists()]
    if missing:
        raise ToolRunError(f"Programa nesukūrė išvesčių: {', '.join(missing)}")

    return {name: str(path) for name, path in outs.items()}


RUNNERS = {
    "python": run_python,
    "command": run_command,
}


def execute(tool, params, workdir):
    """Paleidžia įrankį ir grąžina rezultatų žodyną."""
    runner = RUNNERS.get(tool.type)
    if runner is None:
        raise ToolRunError(f"Nepalaikomas įrankio tipas: {tool.type}")
    Path(workdir).mkdir(parents=True, exist_ok=True)
    return runner(tool, params, workdir)
