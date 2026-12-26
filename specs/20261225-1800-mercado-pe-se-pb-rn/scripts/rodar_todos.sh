#!/bin/bash
# D1 ampliado em 25/12 ("troca pra todos os 649"): balanço anual (DCA) e MSC leve dos municípios que faltavam.
# O que já foi baixado sai do cache (MSC) ou fica de fora da lista (DCA).
set -u
BACK=/Users/thiagooliveira/desenv/workspace/deeptutor-br/edutrilha-web/sis2tea/repos/sis2tea-backend
PASTA=/Users/thiagooliveira/desenv/workspace/deeptutor-br/fontes
PY=$BACK/.venv/bin/python
SPEC=/Users/thiagooliveira/desenv/workspace/deeptutor-br/deeptutor-br/specs
export DESTINO=${DESTINO:-postgresql://thiagooliveira@localhost:5432/edutrilha}
cd $BACK/scripts/observatorio/contexto
echo "== $(date '+%d/%m %H:%M') balanço anual dos que faltam"
psql -d edutrilha -At -c "SELECT codigo_ibge FROM observatorio.recorte_de_carga r WHERE spec='20261225-1800' AND esfera='municipal'
  AND NOT EXISTS (SELECT 1 FROM staging.tesouro_receita_dca d WHERE d.codigo_ibge=r.codigo_ibge AND d.ano_referencia=2025) ORDER BY ordem" > $PASTA/dca_faltam.txt
wc -l < $PASTA/dca_faltam.txt
xargs $PY $SPEC/20261219-1100-base-de-achados/scripts/siconfi_receitas.py $PASTA/dca_resto_4ufs.csv 2023 2025 < $PASTA/dca_faltam.txt || exit 1
psql -d edutrilha -v ON_ERROR_STOP=1 <<SQL
BEGIN;
CREATE TEMP TABLE t (codigo_ibge int, ano_referencia int, cod_conta text, conta text, coluna text, valor numeric, populacao int);
\copy t FROM '$PASTA/dca_resto_4ufs.csv' CSV HEADER
DELETE FROM staging.tesouro_receita_dca d USING (SELECT DISTINCT codigo_ibge, ano_referencia FROM t) x
 WHERE d.codigo_ibge = x.codigo_ibge AND d.ano_referencia = x.ano_referencia;
INSERT INTO staging.tesouro_receita_dca (codigo_ibge, ano_referencia, cod_conta, conta, coluna, valor, populacao, fonte)
SELECT *, 'Tesouro Nacional, Siconfi, DCA Anexo I-C' FROM t;
SELECT count(DISTINCT codigo_ibge)||' municípios, '||count(*)||' linhas' FROM t;
COMMIT;
SQL
for uf in PE PB RN SE; do
  echo "== $(date '+%d/%m %H:%M') MSC $uf"
  $PY siconfi_msc.py $PASTA --recorte $uf --anos 2023-2025 --so-educacao
done
echo "== $(date '+%d/%m %H:%M') fim"
