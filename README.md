# BioSeq Project

Bioinformatinis **modulių integravimo karkasas** (framework), sukurtas Django. Sistema priima naudotojo užklausą, validuoja duomenis, per modulių registrą ir runner sluoksnį paleidžia analizės modulius ir parodo rezultatus vienoje sąsajoje.

> **Kursinis darbas** — bioinformatinių algoritmų integracijos platforma, kur NW ir bazinė analizė yra **moduliai**, o ne visa sistema.

## Funkcijos

- Modulių registras su formalia specifikacija (`type`, `entry_point`, I/O formatas)
- Vieningas modulių paleidimas per `run_module(slug, payload)`
- Palaikomi **Python** moduliai ir paruošta **išorinių programų** integracija (`command` — C, shell ir kt.)
- Sekų validacija (DNR / RNR / baltymas)
- Integruoti moduliai:
  - **Basic Sequence Analysis** — ilgis, dažniai, GC %
  - **Needleman–Wunsch Alignment** — globalus lygiavimas, score matrica, traceback

## Architektūra

```
Užklausa (sequence_input view)
        ↓
Validacija + vieningas payload
        ↓
run_module()  ←  sequences/module_runner.py
        ↓
modules.py registras  →  type: python | command
        ↓
Modulio rezultatas  →  UI
```

## Projekto struktūra

```
first-assigment/
├── README.md                 # Šis failas
├── .gitignore
└── bioseq_project/           # Django projektas
    ├── manage.py
    ├── requirements.txt
    ├── config/               # Projekto nustatymai, URL
    ├── core/                 # Pagrindinis puslapis, modulių katalogas
    ├── sequences/            # Framework sluoksnis
    │   ├── modules.py        # Modulių registras
    │   ├── module_runner.py  # Modulių paleidimo adapteris
    │   ├── views.py          # Integracijos taškas (request handler)
    │   ├── utils.py          # Basic analysis modulis
    │   ├── validators.py
    │   └── forms.py
    ├── alignment/
    │   └── algorithms.py     # NW modulis
    ├── users/                # (ateityje)
    ├── results/              # (ateityje)
    ├── tools/                # Išorinių modulių vykdomi failai
    ├── static/css/
    └── templates/
```

## Reikalavimai

- Python 3.10+
- pip

## Paleidimas

```bash
git clone <repo-url>
cd first-assigment/bioseq_project

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py runserver
```

Naršyklėje: **http://127.0.0.1:8000/**

> Jei matote `No module named 'django'`, aktyvuokite virtualią aplinką: `source .venv/bin/activate`

## Puslapiai

| URL | Aprašymas |
|-----|-----------|
| `/` | Pagrindinis — apie karkasą |
| `/modules/` | Integruotų modulių katalogas |
| `/sequences/input/` | Analizės modulių paleidimas |
| `/about/` | Apie projektą |

## Kaip pridėti naują modulį

### 1. Python modulis

1. Implementuokite funkciją (pvz. `alignment/algorithms.py`).
2. Užregistruokite `sequences/modules.py`:

```python
{
    "name": "Mano modulis",
    "slug": "mano-modulis",
    "type": "python",
    "entry_point": "alignment.algorithms.mano_funkcija",
    "input_format": ["sequence_1", "sequence_2"],
    "output_format": ["rezultatas"],
    "enabled": True,
}
```

3. Paleiskite per view: `run_module("mano-modulis", payload)`.

### 2. Išorinė programa (C, shell)

1. Sukurkite vykdomą failą `bioseq_project/tools/mano_tool`.
2. Konvencija: gauna JSON failo kelią kaip argumentą, grąžina JSON į stdout.
3. Registre nurodykite `"type": "command"` ir `"entry_point": "tools/mano_tool"`.

## Technologijos

- Python 3, Django 6
- HTML / CSS
- Modulinė architektūra (`core`, `sequences`, `alignment`)

## Licencija

Kursinis darbas — naudokite pagal institucijos reikalavimus.
