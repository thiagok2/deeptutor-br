#!/bin/sh
# Sobe o Tutor local COM a conexão ao banco do EduTrilha (Ficha, turmas, estações, página da turma).
# Sem estas variáveis a Ficha fica desligada e a Home não mostra turmas nem estações.
# Lê o .env do workspace (EDUTRILHA_DB_* ou, na falta, POSTGRES_*), sem copiar a senha para nenhum arquivo e sem imprimi-la.
# Uso:  scripts/dev_com_edutrilha.sh        (da pasta deeptutor-br/deeptutor-br)
set -eu
ENVF="${EDUTRILHA_ENV_FILE:-$(dirname "$0")/../../.env}"
[ -f "$ENVF" ] || { echo "Não achei $ENVF (defina EDUTRILHA_ENV_FILE)"; exit 1; }
val() { grep -E "^$1=" "$ENVF" | head -1 | cut -d= -f2- | tr -d '\r' | sed -E "s/^\"(.*)\"$/\1/; s/^'(.*)'$/\1/"; }
# Prefere as EDUTRILHA_DB_* do .env (papel tutor_app, só as views); sem elas, cai nas POSTGRES_* (administrador do banco).
if [ -n "$(val EDUTRILHA_DB_HOST)" ]; then
  export EDUTRILHA_DB_HOST="$(val EDUTRILHA_DB_HOST)" EDUTRILHA_DB_PORT="$(val EDUTRILHA_DB_PORT)" \
         EDUTRILHA_DB_NAME="$(val EDUTRILHA_DB_NAME)" EDUTRILHA_DB_USER="$(val EDUTRILHA_DB_USER)" \
         EDUTRILHA_DB_PASSWORD="$(val EDUTRILHA_DB_PASSWORD)"
else
  export EDUTRILHA_DB_HOST="$(val POSTGRES_HOST)" EDUTRILHA_DB_PORT="$(val POSTGRES_PORT)" \
         EDUTRILHA_DB_NAME="$(val POSTGRES_DB)" EDUTRILHA_DB_USER="$(val POSTGRES_USER)" \
         EDUTRILHA_DB_PASSWORD="$(val POSTGRES_PASSWORD)"
fi
[ -n "$EDUTRILHA_DB_HOST" ] || { echo "POSTGRES_HOST vazio em $ENVF"; exit 1; }
echo "Tutor com o banco do EduTrilha em $EDUTRILHA_DB_HOST:$EDUTRILHA_DB_PORT como $EDUTRILHA_DB_USER (somente leitura)"
cd "$(dirname "$0")/.."
exec .venv/bin/deeptutor start --dev
