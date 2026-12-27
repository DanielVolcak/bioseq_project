"""
Duomenų formatai (panašiai kaip Galaxy datatypes).

Kiekvienas duomenų rinkinys turi formatą. Įrankio įvestis priima tik
nurodyto formato rinkinius, todėl įrankius galima saugiai jungti į grandinę:
fasta -> MAFFT -> alignment -> hmmbuild -> hmm -> hmmsearch -> hmmer_tblout
"""

FORMATS = {
    "fasta": {"label": "FASTA sekos", "extension": ".fasta"},
    "alignment": {"label": "Lygiavimas (aligned FASTA)", "extension": ".afa"},
    "hmm": {"label": "Profilinis HMM (HMMER3)", "extension": ".hmm"},
    "hmmer_tblout": {"label": "HMMER paieškos rezultatai", "extension": ".tbl"},
    "pdb": {"label": "Baltymo struktūra (PDB)", "extension": ".pdb"},
    "text": {"label": "Tekstas", "extension": ".txt"},
}

FORMAT_CHOICES = [(key, value["label"]) for key, value in FORMATS.items()]


def extension_for(fmt):
    return FORMATS.get(fmt, FORMATS["text"])["extension"]


def label_for(fmt):
    return FORMATS.get(fmt, {"label": fmt})["label"]
