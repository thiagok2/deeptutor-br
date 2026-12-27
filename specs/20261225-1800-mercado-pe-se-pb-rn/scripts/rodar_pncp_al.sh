#!/bin/bash
# Nova coleta do PNCP de AL com o classificador ampliado de 26/12 ("assessoria, mentoria e cursos"), depois dos 4 estados.
# A lista antiga de AL foi enxugada com o filtro velho: vai para lista_AL_antiga (não é apagada) e a lista é baixada de novo.
# Os detalhes de compra já baixados (cache/compras) são reaproveitados. Saída nova em compras_educacao_AL_v2.jsonl.
set -u
BACK=/Users/thiagooliveira/desenv/workspace/deeptutor-br/edutrilha-web/sis2tea/repos/sis2tea-backend
F=/Users/thiagooliveira/desenv/workspace/deeptutor-br/fontes/pncp
PY=$BACK/.venv/bin/python
[ -n "${ESPERAR:-}" ] && while kill -0 $ESPERAR 2>/dev/null; do sleep 300; done
echo "== $(date '+%d/%m %H:%M') AL: começo"
mkdir -p $F/lista_AL_antiga && find $F/cache/lista -maxdepth 1 -name 'AL_*' -exec mv {} $F/lista_AL_antiga/ \;
cd $BACK/scripts/observatorio/contexto
t=0
until $PY pncp_compras_educacao.py $F/cache $F/compras_educacao_AL_v2.jsonl --uf AL --de 2023 --ate 2026; do
  t=$((t+1)); [ $t -ge 12 ] && { echo "== AL: 12 tentativas sem sucesso, desisto"; exit 1; }
  echo "== $(date '+%H:%M') AL parou; nova tentativa em 10 minutos"; sleep 600
done
echo "== $(date '+%d/%m %H:%M') AL: fim"
