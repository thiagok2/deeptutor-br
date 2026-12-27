#!/bin/bash
# Carga do PNCP para outras UFs (padrão BA, CE, MA, PI; 26/12), depois de ESPERAR (PID) terminar. Duas passadas:
#   1) capitais e secretarias estaduais dos 4 estados (a lista do estado inteiro vai para o cache);
#   2) o recorte inteiro, descendo pela população (a lista sai do cache).
# Para e retoma pelo cache: rodar de novo continua de onde parou.
set -u
BACK=/Users/thiagooliveira/desenv/workspace/deeptutor-br/edutrilha-web/sis2tea/repos/sis2tea-backend
F=/Users/thiagooliveira/desenv/workspace/deeptutor-br/fontes/pncp
PY=$BACK/.venv/bin/python
export DESTINO=${DESTINO:-postgresql://thiagooliveira@localhost:5432/edutrilha}
cd $BACK/scripts/observatorio/contexto
UFS=${UFS:-"BA CE MA PI"}  # PASSOS="todos" pula a passada das capitais
[ -n "${ESPERAR:-}" ] && while kill -0 $ESPERAR 2>/dev/null; do sleep 300; done
for uf in $UFS; do $PY recorte.py --listar $uf > $F/recorte_$uf.txt; head -2 $F/recorte_$uf.txt > $F/recorte_${uf}_capital.txt; done
for passo in ${PASSOS:-capital todos}; do
  for uf in $UFS; do
    ordem=$F/recorte_$uf.txt; [ $passo = capital ] && ordem=$F/recorte_${uf}_capital.txt
    echo "== $(date '+%d/%m %H:%M') $uf ($passo)"
    t=0
    until $PY pncp_compras_educacao.py $F/cache $F/compras_educacao_$uf.jsonl --uf $uf --ordem $ordem --de 2023 --ate 2026; do
      t=$((t+1)); [ $t -ge 12 ] && { echo "== $uf: 12 tentativas sem sucesso, desisto"; exit 1; }
      echo "== $(date '+%H:%M') $uf parou; nova tentativa em 10 minutos"; sleep 600
    done
  done
done
echo "== $(date '+%d/%m %H:%M') fim"
