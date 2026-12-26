#!/bin/bash
# Foto das respostas da API do Observatório para Alagoas (tarefa 1 e 14 da spec 20261225-1800).
# Uso: foto_api.sh <pasta_saida> [base_url]   (base padrão: http://localhost:8001)
set -u
OUT=$1; BASE=${2:-http://localhost:8001}/api/observatorio/v1
mkdir -p "$OUT"
MUN="2704302 2705606 2706307"
ROTAS_MUN="municipios/{} municipios/{}/plano municipios/{}/vaar municipios/{}/inicio municipios/{}/compras municipios/{}/visoes contexto/municipios/{}?aba=demografia contexto/municipios/{}?aba=financiamento contexto/municipios/{}?aba=rede contexto/municipios/{}?aba=resultados contexto/municipios/{}/dinheiro contexto/municipios/{}/oferta contexto/municipios/{}/saeb"
ROTAS_UF="ufs/AL ufs/AL/plano ufs/AL/plano/municipais ufs/AL/governanca ufs/AL/compras ufs/AL/inicio ufs/AL/municipios ufs/AL/vaar contexto/ufs/AL?aba=financiamento contexto/ufs/AL?aba=rede contexto/ufs/AL/oferta"
falhas=0
salvar() { f="$OUT/$(echo "$1" | tr '/?=' '___').json"; code=$(curl -s --max-time 120 -o "$f" -w '%{http_code}' "$BASE/$1"); [ "$code" = 200 ] || { echo "falhou $code $1"; falhas=$((falhas+1)); }; }
for m in $MUN; do for r in $ROTAS_MUN; do salvar "${r//\{\}/$m}"; done; done
for r in $ROTAS_UF; do salvar "$r"; done
echo "$(ls "$OUT" | wc -l | tr -d ' ') arquivos, $falhas falhas"
