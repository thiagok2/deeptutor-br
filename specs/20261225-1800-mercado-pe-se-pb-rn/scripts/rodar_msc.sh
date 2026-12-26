#!/bin/bash
# MSC leve (tarefa 4 da spec 20261225-1800): 2023 a 2025, só educação e receita; capitais e governos primeiro, depois o recorte.
set -u
BACK=/Users/thiagooliveira/desenv/workspace/deeptutor-br/edutrilha-web/sis2tea/repos/sis2tea-backend
PASTA=/Users/thiagooliveira/desenv/workspace/deeptutor-br/fontes
PY=$BACK/.venv/bin/python
export DESTINO=${DESTINO:-postgresql://thiagooliveira@localhost:5432/edutrilha}
cd $BACK/scripts/observatorio/contexto
echo "== $(date '+%d/%m %H:%M') capitais e governos"
$PY siconfi_msc.py $PASTA --municipios 2611606,26,2507507,25,2408102,24,2800308,28 --anos 2023-2025 --so-educacao
for uf in PE PB RN SE; do
  echo "== $(date '+%d/%m %H:%M') $uf"
  $PY siconfi_msc.py $PASTA --recorte $uf --anos 2023-2025 --so-educacao
done
echo "== $(date '+%d/%m %H:%M') fim"
