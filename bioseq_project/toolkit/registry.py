"""
Įrankių registras.

Kiekvienas įrankis aprašomas atskiru failu tools/<id>/tool.yaml (panašiai kaip
Galaxy XML wrapper'is). Karkasas pats suranda visus aprašus – naujam įrankiui
nereikia keisti nė vienos branduolio eilutės.
"""

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import yaml
from django.conf import settings

TOOL_TYPES = {"python", "command"}

INPUT_TYPES = {"sequence", "text", "integer", "float", "choice", "boolean", "dataset"}

OUTPUT_TYPES = {
    "number",
    "text",
    "sequence",
    "table",
    "pairwise_alignment",
    "matrix",
    "profile",
    "structure",
    "dataset",
}


class ToolConfigError(Exception):
    """Neteisingas tool.yaml aprašas."""


@dataclass
class Tool:
    id: str
    name: str
    type: str
    version: str = "1.0"
    category: str = "Kita"
    description: str = ""
    entry_point: str = ""
    command: list = field(default_factory=list)
    stdout_to: str = ""
    inputs: list = field(default_factory=list)
    outputs: list = field(default_factory=list)
    path: Path | None = None

    @property
    def file_outputs(self):
        """Išvestys, kurios yra failai (išsaugomi kaip Dataset)."""
        return [o for o in self.outputs if o["type"] == "dataset"]

    @property
    def value_outputs(self):
        """Išvestys, kurios saugomos kaip JSON reikšmės."""
        return [o for o in self.outputs if o["type"] != "dataset"]

    @property
    def dataset_inputs(self):
        return [i for i in self.inputs if i["type"] == "dataset"]


def _require(data, key, source):
    if key not in data or data[key] in (None, ""):
        raise ToolConfigError(f"{source}: trūksta lauko '{key}'")
    return data[key]


def parse_tool(data, source="tool.yaml"):
    """Patikrina aprašo struktūrą ir sukuria Tool objektą."""
    if not isinstance(data, dict):
        raise ToolConfigError(f"{source}: aprašas turi būti YAML žodynas")

    tool_id = _require(data, "id", source)
    tool_type = _require(data, "type", source)
    if tool_type not in TOOL_TYPES:
        raise ToolConfigError(f"{source}: nežinomas tipas '{tool_type}'")

    if tool_type == "python":
        _require(data, "entry_point", source)
    if tool_type == "command":
        command = _require(data, "command", source)
        if not isinstance(command, list):
            raise ToolConfigError(f"{source}: 'command' turi būti sąrašas")

    inputs = data.get("inputs") or []
    outputs = data.get("outputs") or []
    names = set()

    for item in inputs:
        name = _require(item, "name", source)
        if item.get("type") not in INPUT_TYPES:
            raise ToolConfigError(f"{source}: įvestis '{name}' turi nežinomą tipą")
        if item["type"] == "dataset" and not item.get("format"):
            raise ToolConfigError(f"{source}: įvestis '{name}' turi nurodyti 'format'")
        if item["type"] == "choice" and not item.get("options"):
            raise ToolConfigError(f"{source}: įvestis '{name}' neturi 'options'")
        names.add(name)

    for item in outputs:
        name = _require(item, "name", source)
        if item.get("type") not in OUTPUT_TYPES:
            raise ToolConfigError(f"{source}: išvestis '{name}' turi nežinomą tipą")
        if item["type"] == "dataset" and not item.get("format"):
            raise ToolConfigError(f"{source}: išvestis '{name}' turi nurodyti 'format'")

    stdout_to = data.get("stdout_to", "")
    if stdout_to and stdout_to not in {o["name"] for o in outputs}:
        raise ToolConfigError(f"{source}: stdout_to='{stdout_to}' nėra tarp išvesčių")

    return Tool(
        id=tool_id,
        name=data.get("name", tool_id),
        type=tool_type,
        version=str(data.get("version", "1.0")),
        category=data.get("category", "Kita"),
        description=data.get("description", ""),
        entry_point=data.get("entry_point", ""),
        command=[str(part) for part in data.get("command", [])],
        stdout_to=stdout_to,
        inputs=inputs,
        outputs=outputs,
    )


def load_tool_file(path):
    path = Path(path)
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    tool = parse_tool(data, source=str(path))
    tool.path = path.parent
    return tool


@lru_cache(maxsize=1)
def load_tools():
    """Nuskaito visus tools/*/tool.yaml. Rezultatas kešuojamas."""
    tools = {}
    tools_dir = Path(settings.BIOSEQ_TOOLS_DIR)
    for path in sorted(tools_dir.glob("*/tool.yaml")):
        tool = load_tool_file(path)
        if tool.id in tools:
            raise ToolConfigError(f"Pasikartojantis įrankio id: {tool.id}")
        tools[tool.id] = tool
    return tools


def get_tool(tool_id):
    return load_tools().get(tool_id)


# Kategorijos rodomos analizės eigos tvarka; nežinomos – gale
CATEGORY_ORDER = ["Sekų analizė", "Lygiavimas", "Profiliai ir HMM", "Struktūros"]


def tools_by_category():
    groups = {}
    for tool in load_tools().values():
        groups.setdefault(tool.category, []).append(tool)

    def order(category):
        return CATEGORY_ORDER.index(category) if category in CATEGORY_ORDER else len(CATEGORY_ORDER)

    return {category: groups[category] for category in sorted(groups, key=order)}
