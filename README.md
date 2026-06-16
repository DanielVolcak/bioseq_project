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
├── setup.sh                  # Mac/Linux: vienkartinis paruošimas
├── run.sh                    # Mac/Linux: paleisti serverį
├── setup.bat                 # Windows: vienkartinis paruošimas
├── run.bat                   # Windows: paleisti serverį
├── Makefile                  # install, migrate, run, test, setup, ...
├── README.md                 # Šis failas
├── docs/
│   ├── SISTEMOS_ARCHITEKTURA.md
│   └── TESTAVIMO_SCENARIJAI.md   # Formalūs testavimo scenarijai (LaTeX)
├── .gitignore
└── bioseq_project/           # Django projektas
    ├── manage.py
    ├── requirements.txt
    ├── tests/                # Unit testai (Django unittest)
    │   ├── test_validators.py
    │   ├── test_basic_analysis.py
    │   ├── test_needleman_wunsch.py
    │   └── test_module_runner.py
    ├── config/               # Projekto nustatymai, URL
    ├── core/                 # Pagrindinis puslapis, modulių katalogas
    ├── sequences/            # Framework sluoksnis
    │   ├── modules.py        # Modulių registras
    │   ├── module_runner.py  # Modulių paleidimo adapteris
    │   ├── views.py          # Integracijos taškas (request handler)
    │   ├── utils.py          # Basic analysis modulis
    │   ├── validators.py
    │   └── forms.py
    ├── alignment/              # NW lygiavimo modulis
    │   └── algorithms.py
    ├── tools/                  # Išorinių modulių vykdomi failai (.gitkeep)
    ├── static/css/
    └── templates/
```

## Naudota aplinka / Used environment

| Komponentas | Versija / reikalavimas |
|-------------|------------------------|
| **Python** | 3.10 – 3.13 (rekomenduojama 3.11+) |
| **Django** | 6.0.x (`requirements.txt`: `Django>=6.0,<7`) |
| **Duomenų bazė** | SQLite (numatyta, `db.sqlite3` sukuria `migrate`) |
| **Testai** | Django built-in `unittest` (`manage.py test`) |
| **Papildomi paketai** | `asgiref`, `sqlparse` (Django priklausomybės, įdiegiamos automatiškai) |

> Versijos fiksuojamos `requirements.txt` ir šiame README. Paleidimui pakanka `pip install -r requirements.txt`.

## Reikalavimai

- Python 3.10+
- pip
- make (neprivaloma, bet rekomenduojama — žr. Makefile)

## Greitas paleidimas kitame kompiuteryje (rekomenduojama)

**Reikalavimas:** Python 3.10+ ([python.org](https://www.python.org/downloads/))

### Mac / Linux — 2 komandos

```bash
git clone <repo-url> first-assigment   # arba nukopijuokite aplanką
cd first-assigment
chmod +x setup.sh run.sh
./setup.sh      # vienkartinis paruošimas (venv + install + migrate)
./run.sh        # paleidžia serverį
```

Naršyklėje: **http://127.0.0.1:8000/**

### Windows — 2 komandos

```cmd
cd first-assigment
setup.bat
run.bat
```

### Alternatyva: Makefile

```bash
cd first-assigment
make setup      # venv + install + migrate + check (vienas žingsnis)
make run
```

> **Pastaba:** `.venv/` ir `db.sqlite3` nereikia siųsti — sukuriami automatiškai paleidus `setup.sh` / `setup.bat`.

## Paleidimas (Makefile — detaliau)

```bash
cd first-assigment

make venv                              # sukurti .venv (vieną kartą)
source bioseq_project/.venv/bin/activate   # Windows: bioseq_project\.venv\Scripts\activate
make install
make migrate
make run
```

Naršyklėje: **http://127.0.0.1:8000/**

Greita instrukcija terminale: `make demo`

## Paleidimas (be Makefile)

```bash
cd first-assigment/bioseq_project

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py runserver
```

> Jei matote `No module named 'django'`, aktyvuokite virtualią aplinką: `source .venv/bin/activate`

## Testai

```bash
cd first-assigment

make test        # visi testai
make test-nw     # tik Needleman–Wunsch testai
make check       # Django sistemos patikra (manage.py check)
make clean       # išvalo __pycache__
```

Be Makefile (iš `bioseq_project/` su aktyvuota `.venv`):

```bash
python manage.py test tests --verbosity=2
python manage.py test tests.test_needleman_wunsch --verbosity=2
```

Formalūs testavimo scenarijai kursiniui: **`docs/TESTAVIMO_SCENARIJAI.md`**

## Paleidimas kitame kompiuteryje (checklist)

1. Nukopijuokite / išarchyvuokite projektą
2. Įsitikinkite, kad įdiegtas **Python 3.10+** (`python3 --version`)
3. `cd first-assigment && make venv && source bioseq_project/.venv/bin/activate`
4. `make install`
5. `make migrate`
6. `make test` — patikrinti, kad viskas veikia
7. `make run` — atidaryti http://127.0.0.1:8000/

> `.venv/` ir `db.sqlite3` nebūtina siųsti — sukuriami lokaliai.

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
