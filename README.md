# BioSeq Project

Modulinė bioinformatinė žiniatinklio platforma, sukurta su Django. Bioinformatikos įrankiai
prijungiami **YAML aprašu** (panašiai kaip [Galaxy](https://galaxyproject.org) XML wrapper'iai):
karkasas pats sugeneruoja formą, patikrina įvestį, paleidžia įrankį, išsaugo rezultatą
istorijoje ir jį atvaizduoja. Naujam įrankiui branduolio keisti nereikia.

---

# Funkcijos

* **Įrankių aprašai** `tools/<id>/tool.yaml`: įvestys, išvestys, paleidimo būdas.
* Du įrankių tipai: **python** (funkcija) ir **command** (išorinė programa, pvz. MAFFT, HMMER).
* **Duomenų rinkiniai su formatais** (fasta, alignment, hmm, ...) – įrankiai priima tik tinkamo
  formato duomenis, todėl juos galima jungti į grandinę.
* **Istorija**: kiekvienas paleidimas (Job) ir rezultatas (Dataset) išsaugomas.
* FASTA įkėlimas ir **importas iš UniProt** pagal accession numerius.
* **AlphaFold DB** integracija su **sava struktūrų baze**: kartą gauta struktūra kitą kartą imama
  iš savos DB, o ne iš išorinio serviso.
* Užduotys vykdomos per **Django 6 užduočių sistemą** (`django.tasks`).

Integruoti įrankiai:

| Kategorija | Įrankis | Tipas |
| --- | --- | --- |
| Sekų analizė | Bazinė analizė (ilgis, dažniai, GC %) | python |
| Sekų analizė | Atvirkštinė komplementari seka | python |
| Lygiavimas | Needleman–Wunsch | python |
| Lygiavimas | Daugybinis lygiavimas (MAFFT) | command |
| Profiliai ir HMM | Lygiavimo profilis (konsensusas, entropija) | python |
| Profiliai ir HMM | hmmbuild, hmmsearch (HMMER3) | command |
| Struktūros | AlphaFold DB + sava struktūrų DB | python |

---

# Architektūra

```mermaid
flowchart TB
    U([Naudotojas]) --> V[toolkit/views.py<br/>vienas view visiems įrankiams]
    Y[(tools/*/tool.yaml)] --> REG[registry.py]
    V --> REG & F[forms.py<br/>forma iš aprašo] & T[tasks.py<br/>Job]
    T --> R[runner.py]
    R -->|python| P[Python funkcijos]
    R -->|command| C[MAFFT, HMMER]
    R -->|python| S[structures/services.py]
    S --> AF[[AlphaFold DB API]]
    T & S --> DB[(SQLite + failai)]
```

Daugiau diagramų (duomenų modelis, įrankio vykdymas, struktūros gavimas): [docs/ARCHITEKTURA.md](docs/ARCHITEKTURA.md).

Pavyzdinė analizės grandinė:

```mermaid
flowchart LR
    A[(FASTA / UniProt)] -->|fasta| M[MAFFT]
    M -->|alignment| P[Profilis]
    M -->|alignment| HB[hmmbuild]
    HB -->|hmm| HS[hmmsearch]
    HS -->|rasti homologai| AF[AlphaFold DB]
```

---

# Naudota aplinka

| Komponentas | Versija |
| --- | --- |
| Python | 3.12+ |
| Django | 6.0.x |
| Biopython | 1.89 |
| Duomenų bazė | SQLite |
| MAFFT / HMMER | 7.x / 3.x (išorinės programos) |
| Testai | Django unittest, GitHub Actions |

---

# Diegimas ir paleidimas

## Linux / macOS / WSL

```bash
git clone <repo-url>
cd first-assigment

sudo apt install mafft hmmer      # macOS: brew install mafft hmmer
./setup.sh
./run.sh
```

Demonstraciniai duomenys (globinai iš UniProt):

```bash
make load-demo
```

Sistema pasiekiama adresu http://127.0.0.1:8000/

## Windows

MAFFT ir HMMER Windows aplinkoje tiesiogiai neveikia, todėl rekomenduojama:

* **WSL** – https://learn.microsoft.com/en-us/windows/wsl/install, toliau kaip Linux; arba
* **Docker** – `docker compose up --build`, tada http://localhost:8000/

Be MAFFT ir HMMER veikia visi Python įrankiai, o command tipo įrankiai parodo aiškią klaidą.

---

# Testai

```bash
make test        # visi testai
make test-nw     # tik Needleman–Wunsch
make lint        # ruff kodo patikra
```

Integracinis testas (`tests/test_pipeline.py`) paleidžia tikrus MAFFT ir HMMER visai grandinei;
jei programos neįdiegtos, jis praleidžiamas. AlphaFold DB testuose tinklas nenaudojamas (mock).
Testai automatiškai paleidžiami GitHub Actions kiekvieno `push` metu.

---

# Projekto struktūra

```text
first-assigment/
├── Dockerfile, compose.yaml       # paleidimas su MAFFT ir HMMER
├── .github/workflows/tests.yml    # CI
├── docs/
│   ├── ARCHITEKTURA.md            # diagramos
│   ├── diagrams/*.mmd             # Mermaid šaltiniai
│   └── figures/*.png              # diagramos darbui (Overleaf)
└── bioseq_project/
    ├── tools/<id>/tool.yaml       # įrankių aprašai
    ├── toolkit/                   # branduolys: registras, formos, runner, užduotys
    ├── datasets/                  # Dataset, Job, įkėlimas, istorija, UniProt
    ├── structures/                # AlphaFold DB klientas, sava struktūrų DB
    ├── sequences/                 # validacija, bazinė analizė
    ├── alignment/                 # Needleman–Wunsch, profilis
    ├── core/                      # pagrindinis puslapis
    ├── templates/, static/
    └── tests/
```

---

# Sistemos puslapiai

| URL | Aprašymas |
| --- | --- |
| `/tools/` | Įrankių katalogas (iš tool.yaml) |
| `/tools/<id>/` | Įrankio forma ir paleidimas |
| `/tools/jobs/<id>/` | Užduoties rezultatai |
| `/data/upload/` | FASTA įkėlimas, importas iš UniProt |
| `/data/` | Istorija: duomenų rinkiniai ir užduotys |
| `/structures/` | Sava struktūrų DB ir statistika |

---

# Naujo įrankio pridėjimas

Užtenka sukurti aplanką `bioseq_project/tools/<id>/` su `tool.yaml`. Branduolio keisti nereikia.

**Išorinė programa** (pvz. Clustal Omega):

```yaml
id: clustalo
name: Daugybinis lygiavimas (Clustal Omega)
category: Lygiavimas
type: command
command: [clustalo, -i, "{sequences}", -o, "{out:alignment}", --outfmt=fa]

inputs:
  - name: sequences
    type: dataset
    format: fasta
    label: Sekos

outputs:
  - name: alignment
    type: dataset
    format: alignment
    label: Clustal Omega lygiavimas
```

`{vardas}` pakeičiamas parametro reikšme arba įvesties failo keliu, `{out:vardas}` – išvesties
failo keliu. Programa paleidžiama be shell, todėl naudotojo įvestis negali tapti komanda.

**Python funkcija:** `type: python`, `entry_point: paketas.modulis.funkcija`. Funkcija gauna
įvestis kaip keyword argumentus ir grąžina žodyną, kurio raktai sutampa su `outputs` vardais.

Įvesčių tipai: `sequence`, `text`, `integer`, `float`, `choice`, `boolean`, `dataset`.
Išvesčių tipai: `number`, `text`, `sequence`, `table`, `pairwise_alignment`, `matrix`,
`profile`, `structure`, `dataset`.
