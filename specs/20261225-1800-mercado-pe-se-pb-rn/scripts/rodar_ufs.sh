#!/bin/bash
# Novas UFs (26/12, "BA, MA, PI e outro estado do NE... e se tiver disponibilidade o Brasil todo"): recorte com todos os
# municípios, balanço anual (DCA, Fundeb e receita) e MSC leve (só educação), UF por UF, depois consolida.
# Uso: rodar_ufs.sh BA CE MA PI      Retoma pelo cache (MSC) e pula quem já tem DCA de 2025.
set -u
BACK=/Users/thiagooliveira/desenv/workspace/deeptutor-br/edutrilha-web/sis2tea/repos/sis2tea-backend
PASTA=/Users/thiagooliveira/desenv/workspace/deeptutor-br/fontes
PY=$BACK/.venv/bin/python
SPEC=/Users/thiagooliveira/desenv/workspace/deeptutor-br/deeptutor-br/specs
export DESTINO=${DESTINO:-postgresql://thiagooliveira@localhost:5432/edutrilha}
cd $BACK/scripts/observatorio/contexto
for uf in "$@"; do
  echo "== $(date '+%d/%m %H:%M') $uf: recorte"
  $PY recorte.py --ufs $uf --populacao 0 || exit 1
  psql -d edutrilha -At -c "SELECT codigo_ibge FROM observatorio.recorte_de_carga r WHERE uf='$uf' AND esfera='municipal'
    AND NOT EXISTS (SELECT 1 FROM staging.tesouro_receita_dca d WHERE d.codigo_ibge=r.codigo_ibge AND d.ano_referencia=2025) ORDER BY ordem" > $PASTA/dca_faltam_$uf.txt
  echo "== $(date '+%d/%m %H:%M') $uf: balanço anual de $(wc -l < $PASTA/dca_faltam_$uf.txt) municípios"
  if [ -s $PASTA/dca_faltam_$uf.txt ]; then
    xargs $PY $SPEC/20261219-1100-base-de-achados/scripts/siconfi_receitas.py $PASTA/dca_$uf.csv 2023 2025 < $PASTA/dca_faltam_$uf.txt || exit 1
    psql -d edutrilha -v ON_ERROR_STOP=1 <<SQL || exit 1
BEGIN;
CREATE TEMP TABLE t (codigo_ibge int, ano_referencia int, cod_conta text, conta text, coluna text, valor numeric, populacao int);
\copy t FROM '$PASTA/dca_$uf.csv' CSV HEADER
DELETE FROM staging.tesouro_receita_dca d USING (SELECT DISTINCT codigo_ibge, ano_referencia FROM t) x
 WHERE d.codigo_ibge = x.codigo_ibge AND d.ano_referencia = x.ano_referencia;
INSERT INTO staging.tesouro_receita_dca (codigo_ibge, ano_referencia, cod_conta, conta, coluna, valor, populacao, fonte)
SELECT *, 'Tesouro Nacional, Siconfi, DCA Anexo I-C' FROM t;
SELECT count(DISTINCT codigo_ibge)||' municípios, '||count(*)||' linhas' FROM t;
COMMIT;
SQL
  fi
  echo "== $(date '+%d/%m %H:%M') $uf: MSC"
  $PY siconfi_msc.py $PASTA --recorte $uf --anos 2023-2025 --so-educacao || echo "== $uf: MSC com falha, segue"
  df -h / | tail -1
done
echo "== $(date '+%d/%m %H:%M') consolidação"
$PY msc_educacao.py && $PY msc_receita.py && $PY financas_educacao.py && $PY publicar.py /Users/thiagooliveira/desenv/workspace/deeptutor-br/deeptutor-br/conhecimento/dicionario.md || exit 1
echo "== $(date '+%d/%m %H:%M') fim"
