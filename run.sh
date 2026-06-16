#!/usr/bin/env bash
# =============================================================================
# BioSeq Project — paleisti Django serverį (Mac / Linux)
# =============================================================================
# Pirmiausia paleiskite: ./setup.sh
# =============================================================================

set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
PROJECT="$ROOT/bioseq_project"
VENV="$PROJECT/.venv"

if [ ! -f "$VENV/bin/python" ]; then
  echo "KLAIDA: Virtuali aplinka nerasta."
  echo "Pirmiausia paleiskite: ./setup.sh"
  exit 1
fi

echo "=== BioSeq Project — serveris ==="
echo "Adresas: http://127.0.0.1:8000/"
echo "Sustabdyti: Ctrl+C"
echo ""

exec "$VENV/bin/python" "$PROJECT/manage.py" runserver
