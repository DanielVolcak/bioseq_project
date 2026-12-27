import re

from django import forms

SEQUENCE_TYPES = [("PROTEIN", "Baltymas"), ("DNA", "DNR"), ("RNA", "RNR")]

UNIPROT_ACCESSION = re.compile(r"^[A-Z0-9]{6,10}$")


class FastaUploadForm(forms.Form):
    name = forms.CharField(label="Pavadinimas", max_length=200)
    sequence_type = forms.ChoiceField(label="Sekų tipas", choices=SEQUENCE_TYPES)
    file = forms.FileField(label="FASTA failas", required=False)
    text = forms.CharField(
        label="arba įklijuokite FASTA tekstą",
        required=False,
        widget=forms.Textarea(attrs={"rows": 6, "placeholder": ">seka1\nMVLSPADKTNV..."}),
    )

    def clean(self):
        data = super().clean()
        uploaded = data.get("file")
        if uploaded:
            data["content"] = uploaded.read().decode("utf-8", errors="replace")
        elif data.get("text", "").strip():
            data["content"] = data["text"]
        else:
            raise forms.ValidationError("Įkelkite failą arba įklijuokite sekas.")
        return data


class UniProtImportForm(forms.Form):
    accessions = forms.CharField(
        label="UniProt accession numeriai",
        help_text="Atskirkite tarpais arba kableliais, pvz.: P69905 P68871 P02144",
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    name = forms.CharField(label="Pavadinimas (nebūtina)", required=False, max_length=200)

    def clean_accessions(self):
        raw = self.cleaned_data["accessions"]
        items = [a.strip().upper() for a in re.split(r"[\s,;]+", raw) if a.strip()]
        bad = [a for a in items if not UNIPROT_ACCESSION.match(a)]
        if bad:
            raise forms.ValidationError(f"Netinkami numeriai: {', '.join(bad)}")
        if len(items) > 50:
            raise forms.ValidationError("Vienu kartu galima importuoti iki 50 sekų.")
        return items
