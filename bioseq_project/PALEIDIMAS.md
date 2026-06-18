# Greitas paleidimas (esate bioseq_project/ aplanke)

## Mac / Linux

```bash
chmod +x setup.sh run.sh    # tik pirmą kartą
./setup.sh
./run.sh
```

## Be skriptų

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Makefile ir pilnas README

Jie yra **vienas aplankas aukščiau** (`first-assigment/`):

```bash
cd ..
ls          # matysite: Makefile  setup.sh  run.sh  README.md
./setup.sh
```

> Jei gavote tik `bioseq_project/` aplanką — naudokite `./setup.sh` čia, šiame aplanke.
