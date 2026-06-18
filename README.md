# BioSeq Project

Bioinformatinis **modulių integravimo karkasas** (framework), sukurtas naudojant Django. Sistema priima naudotojo užklausą, validuoja biologines sekas, per modulių registrą ir vykdymo sluoksnį paleidžia analizės modulius bei pateikia rezultatus vieningoje naudotojo sąsajoje.

---

# Funkcijos

* Modulių registras su formalia specifikacija (`type`, `entry_point`, įvesties ir išvesties formatai).
* Vieningas modulių paleidimas per `run_module(slug, payload)`.
* Palaikomi **Python** moduliai.
* Paruošta **išorinių programų** integracija (`command` tipas – C, Shell ir kt.).
* DNR, RNR ir baltymų sekų validacija.
* Integruoti analizės moduliai:

  * **Basic Sequence Analysis** – sekos ilgis, simbolių dažniai, GC procentas.
  * **Needleman–Wunsch Alignment** – globalus sekų lygiavimas, balų matrica ir traceback kelias.

---

# Architektūra

```text
Užklausa (sequence_input view)
        ↓
Validacija + vieningas payload
        ↓
run_module()
(module_runner.py)
        ↓
Modulių registras
(modules.py)
        ↓
Python arba Command modulis
        ↓
Rezultatai → UI
```

---

# Naudota aplinka

| Komponentas       | Versija         |
| ----------------- | --------------- |
| Python            | 3.10 – 3.13     |
| Django            | 6.0.x           |
| Duomenų bazė      | SQLite          |
| Testavimo sistema | Django unittest |
| Virtuali aplinka  | venv            |

Visos priklausomybės aprašytos `requirements.txt` faile.

---

# Reikalavimai

Prieš paleidžiant projektą reikia turėti:

* Python 3.10 arba naujesnę versiją
* Git

Python versiją galima patikrinti:

```bash
python3 --version
```

---

# Diegimas ir paleidimas

## Linux / macOS

Klonuokite repozitoriją:

```bash
git clone <repo-url>
cd first-assigment
```

Suteikite vykdymo teises skriptams:

```bash
chmod +x setup.sh run.sh
```

Paleiskite paruošimo skriptą:

```bash
./setup.sh
```

Skriptas automatiškai:

* patikrina Python versiją;
* sukuria virtualią aplinką;
* įdiegia visas priklausomybes;
* įdiegia Django;
* paleidžia duomenų bazės migracijas;
* atlieka Django sistemos patikrą.

Paleiskite serverį:

```bash
./run.sh
```

Sistema bus pasiekiama adresu:

```text
http://127.0.0.1:8000/
```

---

## Windows

Projektas buvo kuriamas ir testuojamas Linux/macOS aplinkoje.

Windows naudotojams rekomenduojama naudoti **WSL (Windows Subsystem for Linux)**.

WSL diegimo instrukcija:

https://learn.microsoft.com/en-us/windows/wsl/install

Įdiegus WSL, vykdykite tas pačias Linux instrukcijas.

---

# Testai

Visi testai:

```bash
make test
```

Needleman–Wunsch modulio testai:

```bash
make test-nw
```

Django sistemos patikra:

```bash
make check
```

Laikinų failų išvalymas:

```bash
make clean
```

Be Makefile:

```bash
python manage.py test tests --verbosity=2
```

Formalūs testavimo scenarijai pateikti:

```text
docs/TESTAVIMO_SCENARIJAI.md
```

---

# Projekto struktūra

```text
first-assigment/
├── setup.sh
├── run.sh
├── setup.bat
├── run.bat
├── Makefile
├── README.md
├── docs/
│   ├── SISTEMOS_ARCHITEKTURA.md
│   └── TESTAVIMO_SCENARIJAI.md
└── bioseq_project/
    ├── manage.py
    ├── requirements.txt
    ├── tests/
    ├── config/
    ├── core/
    ├── sequences/
    │   ├── modules.py
    │   ├── module_runner.py
    │   ├── validators.py
    │   ├── forms.py
    │   ├── views.py
    │   └── utils.py
    ├── alignment/
    │   └── algorithms.py
    ├── tools/
    ├── static/
    └── templates/
```

---

# Sistemos puslapiai

| URL                 | Aprašymas                    |
| ------------------- | ---------------------------- |
| `/`                 | Pagrindinis puslapis         |
| `/modules/`         | Integruotų modulių katalogas |
| `/sequences/input/` | Sekų analizės forma          |
| `/about/`           | Informacija apie projektą    |

---

# Naujo modulio pridėjimas

## Python modulis

1. Sukurkite funkciją, kuri vykdys analizę.
2. Užregistruokite modulį `sequences/modules.py`.

Pavyzdys:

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

3. Paleiskite modulį:

```python
run_module("mano-modulis", payload)
```

## Išorinė programa

1. Sukurkite vykdomą failą kataloge:

```text
bioseq_project/tools/
```

2. Programa turi priimti JSON failo kelią kaip argumentą.
3. Rezultatą turi grąžinti JSON formatu į `stdout`.
4. Modulių registre naudokite:

```python
"type": "command"
```

---

# Technologijos

* Python 3
* Django 6
* HTML
* CSS
* SQLite
* Modulinė architektūra

---

# Licencija

Projektas sukurtas kaip kursinio darbo dalis. Naudojimas ir platinimas priklauso nuo institucijos reikalavimų.
