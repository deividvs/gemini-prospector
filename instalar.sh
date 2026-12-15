#!/bin/sh
# Prospector de Sites — atalho para o instalador.
# Uso: ./instalar.sh [--pasta ~/Clientes] [--dry-run] [--desinstalar]
set -e
cd "$(dirname "$0")"
for PY in python3 python; do
  if command -v "$PY" >/dev/null 2>&1; then exec "$PY" instalar.py "$@"; fi
done
echo "Python 3 nao encontrado no PATH. Instale o Python e rode de novo." >&2
exit 1
