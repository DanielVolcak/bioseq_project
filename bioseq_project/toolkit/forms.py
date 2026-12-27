"""
Formos generavimas iš įrankio aprašo.

Kiekvienam įvesties tipui (sequence, integer, dataset, ...) – viena funkcija,
kuri sukuria Django formos lauką. Formos ranka rašyti nereikia.
"""

from django import forms
from django.core.validators import RegexValidator

from datasets.models import Dataset
from sequences.validators import clean_sequence, invalid_symbols


def _common(spec):
    return {
        "label": spec.get("label", spec["name"]),
        "help_text": spec.get("help", ""),
        "required": spec.get("required", True),
        "initial": spec.get("default"),
    }


def sequence_field(spec):
    return forms.CharField(
        widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Įklijuokite seką arba FASTA"}),
        **_common(spec),
    )


def text_field(spec):
    validators = []
    if spec.get("pattern"):
        validators.append(RegexValidator(spec["pattern"], "Netinkamas formatas."))
    return forms.CharField(validators=validators, max_length=200, **_common(spec))


def integer_field(spec):
    return forms.IntegerField(min_value=spec.get("min"), max_value=spec.get("max"), **_common(spec))


def float_field(spec):
    return forms.FloatField(min_value=spec.get("min"), max_value=spec.get("max"), **_common(spec))


def boolean_field(spec):
    options = _common(spec)
    options["required"] = False
    return forms.BooleanField(**options)


def choice_field(spec):
    choices = [(str(o), str(o)) for o in spec["options"]]
    return forms.ChoiceField(choices=choices, **_common(spec))


def dataset_field(spec):
    formats = spec["format"] if isinstance(spec["format"], list) else [spec["format"]]
    return forms.ModelChoiceField(
        queryset=Dataset.objects.filter(format__in=formats),
        empty_label="– pasirinkite duomenų rinkinį –",
        **_common(spec),
    )


FIELD_BUILDERS = {
    "sequence": sequence_field,
    "text": text_field,
    "integer": integer_field,
    "float": float_field,
    "boolean": boolean_field,
    "choice": choice_field,
    "dataset": dataset_field,
}


class ToolForm(forms.Form):
    """Bazinė forma: laukai pridedami dinamiškai pagal įrankio aprašą."""

    def __init__(self, tool, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.tool = tool
        for spec in tool.inputs:
            self.fields[spec["name"]] = FIELD_BUILDERS[spec["type"]](spec)

    def clean(self):
        data = super().clean()
        for spec in self.tool.inputs:
            if spec["type"] != "sequence" or spec["name"] not in data:
                continue
            sequence = clean_sequence(data[spec["name"]])
            data[spec["name"]] = sequence
            if not sequence:
                self.add_error(spec["name"], "Seka negali būti tuščia.")
                continue

            # alphabet: DNA  arba  alphabet: $sequence_type (paimti iš kito lauko)
            alphabet = spec.get("alphabet")
            if alphabet and alphabet.startswith("$"):
                alphabet = data.get(alphabet[1:])
            if alphabet:
                bad = invalid_symbols(sequence, alphabet, allow_iupac=spec.get("iupac", False))
                if bad:
                    self.add_error(
                        spec["name"],
                        f"Seka neatitinka tipo {alphabet}, netinkami simboliai: {', '.join(bad)}",
                    )
        return data

    def job_params(self):
        """Parametrai JSON formatu (duomenų rinkiniai – kaip id)."""
        params = {}
        for name, value in self.cleaned_data.items():
            params[name] = value.pk if isinstance(value, Dataset) else value
        return params
