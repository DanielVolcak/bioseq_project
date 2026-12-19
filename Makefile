# =============================================================================
# BioSeq Project — Makefile (kursinis darbas)
# =============================================================================
# Naudojimas (iš projekto šaknies first-assigment/):
#   make install    # priklausomybės
#   make migrate    # DB migracijos
#   make run        # Django serveris
#   make test       # visi testai
#   make test-nw    # tik Needleman–Wunsch testai
#   make demo       # trumpa paleidimo instrukcija
#   make check      # Django sistemos patikra
#   make clean      # cache valymas
# =============================================================================

# Django projekto aplankas (manage.py vieta)
PROJECT_DIR := bioseq_project

# Virtuali aplinka (rekomenduojama)
VENV_DIR := $(PROJECT_DIR)/.venv
PYTHON   := $(VENV_DIR)/bin/python
PIP      := $(VENV_DIR)/bin/pip

# Jei .venv neegzistuoja, naudokite sisteminį python3 (mažiau patikima)
ifeq ($(wildcard $(PYTHON)),)
  PYTHON := python3
  PIP    := python3 -m pip
endif

MANAGE := $(PYTHON) $(PROJECT_DIR)/manage.py

.PHONY: help venv install migrate run test test-nw demo check clean setup lint load-demo docker diagrams

help:
	@echo "BioSeq Project — galimos komandos:"
	@echo "  make setup     Vienas žingsnis: venv + install + migrate + check"
	@echo "  make venv      Sukurti virtualią aplinką ($(VENV_DIR))"
	@echo "  make install   Įdiegti priklausomybes (requirements.txt)"
	@echo "  make migrate   Paleisti Django migracijas"
	@echo "  make run       Paleisti development serverį (127.0.0.1:8000)"
	@echo "  make test      Paleisti visus testus"
	@echo "  make test-nw    Paleisti tik NW (Needleman–Wunsch) testus"
	@echo "  make demo      Parodyti paleidimo instrukciją"
	@echo "  make check     Django manage.py check"
	@echo "  make clean     Išvalyti __pycache__ ir .pyc failus"
	@echo "  make lint      Kodo patikra (ruff)"
	@echo "  make load-demo Demonstraciniai duomenys (globinai iš UniProt)"
	@echo "  make docker    Paleisti per Docker (su MAFFT ir HMMER)"
	@echo "  make diagrams  Sugeneruoti diagramų PNG (reikia mmdc)"

# --- Aplinka -------------------------------------------------
setup: venv install migrate check
	@echo ""
	@echo "=== Setup baigtas. Paleiskite: make run arba ./run.sh ==="

venv:
	python3 -m venv $(VENV_DIR)
	@echo "Virtuali aplinka sukurta. Aktyvuokite: source $(VENV_DIR)/bin/activate"

install:
	$(PIP) install --upgrade pip
	$(PIP) install -r $(PROJECT_DIR)/requirements.txt

# --- Django --------------------------------------------------
migrate:
	$(MANAGE) migrate

run:
	$(MANAGE) runserver

check:
	$(MANAGE) check

# --- Testai (Django unittest) --------------------------------
test:
	$(MANAGE) test tests --verbosity=2

test-nw:
	$(MANAGE) test tests.test_needleman_wunsch --verbosity=2

lint:
	ruff check $(PROJECT_DIR)

load-demo:
	$(MANAGE) load_demo

docker:
	docker compose up --build

diagrams:
	for f in docs/diagrams/*.mmd; do mmdc -i $$f -o docs/figures/$$(basename $$f .mmd).png -s 2 -b white; done

# --- Demonstracija -------------------------------------------
demo:
	@echo ""
	@echo "=== BioSeq Project — greitas paleidimas ==="
	@echo ""
	@echo "1) cd first-assigment"
	@echo "2) make venv && source $(VENV_DIR)/bin/activate"
	@echo "3) make install"
	@echo "4) make migrate"
	@echo "5) make run"
	@echo ""
	@echo "Naršyklėje: http://127.0.0.1:8000/tools/"
	@echo ""
	@echo "Testai:"
	@echo "  make test      — visi testai"
	@echo "  make test-nw   — tik Needleman–Wunsch"
	@echo ""

# --- Valymas -------------------------------------------------
clean:
	find $(PROJECT_DIR) -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find $(PROJECT_DIR) -type f -name '*.pyc' -delete 2>/dev/null || true
	@echo "Cache išvalytas."
