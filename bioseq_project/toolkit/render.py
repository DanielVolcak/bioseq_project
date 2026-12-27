"""
Rezultatų atvaizdavimas pagal išvesties TIPĄ, o ne pagal įrankį.

Kiekvienam tipui yra šablonas templates/toolkit/outputs/<tipas>.html.
Naujas įrankis, naudojantis esamus tipus, šablonų keitimo nereikalauja.
"""

from datasets.previews import build_preview

MAX_MATRIX_SIZE = 30


def _value_for(spec, result):
    """
    Paprastai reikšmė = result[name]. Jei apraše nurodyta 'keys',
    paimami keli laukai (pvz. aligned_seq1 ir aligned_seq2).
    """
    if "keys" in spec:
        return {key: result.get(key) for key in spec["keys"]}
    if spec["type"] == "matrix":
        return {
            "rows": result.get(spec["name"]),
            "highlight": {tuple(p) for p in result.get(spec.get("highlight", ""), [])},
        }
    return result.get(spec["name"])


def prepare_outputs(tool, job):
    items = []
    for spec in tool.value_outputs:
        value = _value_for(spec, job.result)
        if spec["type"] == "matrix" and value["rows"] and len(value["rows"]) > MAX_MATRIX_SIZE:
            value = {"too_large": True}
        items.append({
            "spec": spec,
            "value": value,
            "template": f"toolkit/outputs/{spec['type']}.html",
        })

    for dataset in job.outputs.all():
        items.append({
            "spec": {"name": dataset.name, "label": dataset.name, "type": "dataset"},
            "value": dataset,
            "preview": build_preview(dataset),
            "template": "toolkit/outputs/dataset.html",
        })
    return items
