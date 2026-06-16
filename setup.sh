#!/usr/bin/env bash
# =============================================================================
# BioSeq Project — vienkartinis paruošimas (Mac / Linux)
# =============================================================================
# Naudojimas (nukopijavus repo):
#   cd first-assigment
#   chmod +x setup.sh run.sh
#   ./setup.sh
#   ./run.sh
# =============================================================================

set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
PROJECT="$ROOT/bioseq_project"
VENV="$PROJECT/.venv"

echo "=== BioSeq Project — setup ==="
echo "Projekto aplankas: $ROOT"
echo ""

# Python tikrinimas
if ! command -v python3 >/dev/null 2>&1; then
  echo "KLAIDA: python3 nerastas. Įdiekite Python 3.10 ar naujesnį."
  exit 1
fi

PYTHON_VERSION="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
echo "Python versija: $PYTHON_VERSION"

# Virtuali aplinka
if [ ! -d "$VENV" ]; then
  echo "→ Kuriama virtuali aplinka: $VENV"
  python3 -m venv "$VENV"
else
  echo "→ Virtuali aplinka jau egzistuoja: $VENV"
fi

# Priklausomybės
echo "→ Įdiegiamos priklausomybės..."
"$VENV/bin/pip" install --upgrade pip -q
"$VENV/bin/pip" install -r "$PROJECT/requirements.txt" -q

# Migracijos
echo "→ Paleidžiamos migracijos..."
"$VENV/bin/python" "$PROJECT/manage.py" migrate --noinput

# Patikra
echo "→ Django patikra..."
"$VENV/bin/python" "$PROJECT/manage.py" check

echo ""
echo "=== Setup baigtas sėkmingai ==="
echo ""
echo "Paleisti serverį:"
echo "  ./run.sh"
echo ""
echo "Arba:"
echo "  source bioseq_project/.venv/bin/activate"
echo "  cd bioseq_project && python manage.py runserver"
echo ""
echo "Naršyklėje: http://127.0.0.1:8000/"
echo ""
