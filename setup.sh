#!/usr/bin/env bash
# =============================================================================
# BioSeq Project — vienkartinis paruošimas (Mac / Linux)
# =============================================================================
# Naudojimas:
#
#   git clone <repo-url>
#   cd first-assigment
#   chmod +x setup.sh run.sh
#   ./setup.sh
#   ./run.sh
#
# =============================================================================

set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
PROJECT="$ROOT/bioseq_project"
VENV="$PROJECT/.venv"

echo "===================================================="
echo "BioSeq Project — Setup"
echo "===================================================="
echo "Projekto aplankas: $ROOT"
echo ""

# -----------------------------------------------------------------------------
# Python tikrinimas
# -----------------------------------------------------------------------------

if ! command -v python3 >/dev/null 2>&1; then
    echo "KLAIDA: Python nerastas."
    echo "Įdiekite Python 3.12 arba naujesnę versiją."
    exit 1
fi

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}')")

echo "Rasta Python versija: $PYTHON_VERSION"

python3 - <<EOF
import sys

required = (3, 12)

if sys.version_info < required:
    print("")
    print("KLAIDA: Reikalingas Python 3.12 arba naujesnis.")
    print(f"Dabartinė versija: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    print("")
    sys.exit(1)
EOF

echo "Python versija tinkama."
echo ""

# -----------------------------------------------------------------------------
# Virtualios aplinkos tikrinimas
# -----------------------------------------------------------------------------

if [ -d "$VENV" ]; then
    echo "→ Virtuali aplinka jau egzistuoja."

    if [ ! -f "$VENV/bin/python" ]; then
        echo "KLAIDA: .venv aplinka sugadinta — nerastas Python."
        echo "→ Šalinama sena .venv aplinka..."
        rm -rf "$VENV"
    elif ! "$VENV/bin/python" -m pip --version >/dev/null 2>&1; then
        echo "KLAIDA: .venv aplinka sugadinta — nerastas pip."
        echo "→ Šalinama sena .venv aplinka..."
        rm -rf "$VENV"
    fi
fi

# -----------------------------------------------------------------------------
# Virtualios aplinkos kūrimas
# -----------------------------------------------------------------------------

if [ ! -d "$VENV" ]; then
    echo "→ Kuriama nauja virtuali aplinka..."
    python3 -m venv "$VENV"
fi

echo ""

# -----------------------------------------------------------------------------
# pip tikrinimas
# -----------------------------------------------------------------------------

if ! "$VENV/bin/python" -m pip --version >/dev/null 2>&1; then
    echo "KLAIDA: virtualioje aplinkoje nepavyko rasti pip."
    echo ""
    echo "Linux sistemoje gali reikėti įdiegti python3-venv paketą:"
    echo "  sudo apt install python3-venv"
    echo ""
    echo "Tada paleiskite iš naujo:"
    echo "  ./setup.sh"
    exit 1
fi

# -----------------------------------------------------------------------------
# pip atnaujinimas
# -----------------------------------------------------------------------------

echo "→ Atnaujinamas pip..."
"$VENV/bin/python" -m pip install --upgrade pip

echo ""

# -----------------------------------------------------------------------------
# Priklausomybių diegimas
# -----------------------------------------------------------------------------

echo "→ Diegiamos priklausomybės iš requirements.txt..."
"$VENV/bin/python" -m pip install -r "$PROJECT/requirements.txt"

echo ""

# -----------------------------------------------------------------------------
# Django patikrinimas
# -----------------------------------------------------------------------------

echo "→ Tikrinama Django instaliacija..."
DJANGO_VERSION=$("$VENV/bin/python" -m django --version)
echo "Django versija: $DJANGO_VERSION"

echo ""

# -----------------------------------------------------------------------------
# Migracijos
# -----------------------------------------------------------------------------

echo "→ Paleidžiamos migracijos..."
"$VENV/bin/python" "$PROJECT/manage.py" migrate --noinput

echo ""

# -----------------------------------------------------------------------------
# Django sistemos patikra
# -----------------------------------------------------------------------------

echo "→ Atliekama Django sistemos patikra..."
"$VENV/bin/python" "$PROJECT/manage.py" check

echo ""

# -----------------------------------------------------------------------------
# Baigta
# -----------------------------------------------------------------------------

echo "===================================================="
echo "Setup baigtas sėkmingai"
echo "===================================================="
echo ""
echo "Paleisti serverį:"
echo ""
echo "    ./run.sh"
echo ""
echo "Arba rankiniu būdu:"
echo ""
echo "    source bioseq_project/.venv/bin/activate"
echo "    cd bioseq_project"
echo "    python manage.py runserver"
echo ""
echo "Sistema bus pasiekiama:"
echo ""
echo "    http://127.0.0.1:8000/"
echo ""