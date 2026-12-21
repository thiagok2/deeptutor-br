# Design: fontes de financiamento, assistência da União e gestão

Data: 20/12/2026. Atende a `requirements.md`.

## Decisões

| Tema | Decisão | Motivo |
|---|---|---|
| Receita municipal | DCA anexo I-C pela API do Siconfi | Sem captcha; dispensa o download do Finbra 2019 a 2022 |
| VAAF, VAAT e VAAR | Portaria MEC/MF 11/2026 (PDF) | Traz as três separadas, por ente |
| IQEAL e parte do ICMS | Portarias no Diário Oficial de Alagoas (PDF) | Única fonte por município |
| Onde guardar | `staging.*` por enquanto | Os `.md` leem direto; tabela em `observatorio` só quando o aplicativo precisar consultar |
| Adequado no Saeb | Cortes da Nota Técnica 2/2026 sobre os níveis já carregados | Os cortes caem em divisas de nível; conferido com a média e com as decisões do FNDE |
| Estimativa do VAAR 2027 | Fórmula da Nota Técnica 3/2026 com os indicadores oficiais do Inep (`inep_vaar_carga.py`, `vaar_oficial.py`), margem de 10% | Substitui a divisão por matrículas com margem de 25%; o teste com 2026 erra menos de 10% em 97% dos municípios |

## Fluxo

1. `siconfi_receitas.py` e `receita_desempenho_carga.py` leem as fontes e geram os dados de `staging`.
2. `financiamento_potencial.py`, `receita_por_desempenho.py` e `saeb_niveis.py` geram os `.md`, com o código IBGE conferido pelo nome.
3. `adequado_vaar.py validar` compara o cálculo com as decisões do FNDE.

Os scripts ficam em `specs/20261219-1100-base-de-achados/scripts/`.

## Conferências

| Conferência | Resultado em 20/12/2026 |
|---|---|
| Soma do IQEAL de 2027 contra o total oficial | 52,9423, igual |
| Parte do ICMS pelo índice, 2026 e 2027 | soma 18,0 |
| VAAF de Alagoas contra a portaria | diferença de 2 centavos |
| Limite dos níveis do Saeb | erro mediano de até 3 pontos em cerca de 147 mil resultados |
| Estimativa do VAAR aplicada a 2026 (21/12/2026) | mesmas 3.038 redes; erro típico de 3% nos municípios; rede estadual de Alagoas, 16% abaixo |
| Adequado contra decisões do FNDE | subiu em 85% das redes com as duas parcelas e em 8% das que ficaram só com atendimento |

## Limites conhecidos

- VAAF incompleto fora de Alagoas (extração do PDF).
- Nota por componente do IQEAL e participação no Saeb de 2025 por série não são públicas.
- O Projeto de Lei 2.247/2026 pode mudar o método do IQEAL a partir de 2028.

## Repasses do FNDE (R2)

- Fontes abertas: consulta Liberação de Recursos (prefeituras e Seduc) e Portal da Transparência (PDDE). O pedido por LAI não foi necessário.
- Merenda: mediana do recebido ÷ esperado nos 102 municípios entre 97% e 100% de 2022 a 2026.
- Na consulta do FNDE, a Seduc aparece dentro de Maceió (tipo 10): excluída para não somar duas vezes. No Portal, PDDE sem município é da rede estadual.
