#!/usr/bin/env bash
# Fork (EduTrilha): sobe o Tutor no modo de desenvolvimento com as variáveis do .env desta pasta (fora do Git):
# portas, banco do EduTrilha local e entrada já logada. Ver README do workspace, "Como rodar (sem Docker)".
#
#   ./scripts/subir_local.sh
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -f .env ]; then
  echo "Falta o .env nesta pasta (deeptutor-br/.env). Ver README do workspace, \"Como rodar (sem Docker)\"." >&2
  exit 1
fi
set -a
# shellcheck disable=SC1091
. ./.env
set +a
exec .venv/bin/deeptutor start --dev
