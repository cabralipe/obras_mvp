#!/usr/bin/env bash
set -euo pipefail

if [[ -z "${OBRAS_DATABASE_URL:-}" ]]; then
  echo "Erro: OBRAS_DATABASE_URL não definida." >&2
  exit 1
fi

echo "Usando banco: $OBRAS_DATABASE_URL"

# Ensure migrations directory initialized
if [[ ! -d "migrations" || ! -f "migrations/env.py" ]]; then
  echo "Inicializando migrations Alembic (flask db init)";
  flask db init
fi

# Generate initial migration if versions empty
if [[ ! -d "migrations/versions" || -z "$(ls -A migrations/versions 2>/dev/null || true)" ]]; then
  echo "Gerando migration inicial";
  flask db migrate -m "initial"
fi

echo "Aplicando migrations"
flask db upgrade

echo "Executando seed"
python seed.py

echo "Pronto."
