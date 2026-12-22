# Base do gestor: pendências e reprodução

Saiu de `conhecimento/gestor/comum/AL-metodologia-fontes-e-limites.md` em 22/12/2026: é lista interna e instrução técnica, e na base ocupava a busca do parceiro sem ajudar o gestor.

## 4. Pendências e hipóteses não testadas

- Confirmar com as Secretarias e o Inep as rupturas de Murici (item 2).
- Obter a lista das unidades do Gigantinhos para medir o efeito na creche de Maceió.
- Extrair a tabela de Ideb da meta 7 do PEE-AL.
- PNE 2026–2036: acompanhar a publicação das projeções por município, do corte oficial de "adequado" e das regras do Programa Nacional de Infraestrutura Escolar. Nenhum dos três foi encontrado até 21/12/2026.
- Verificar se há novo PEE enviado à Assembleia.
- Mapa escola → setor/regional para agregação territorial (os scripts já aceitam o CSV).
- Pedido de dados à Semed de Maceió (10 itens) ainda não enviado.
- Custo de uma vaga: a base traz só uma aproximação, o gasto declarado com creche por criança (Murici e Palmeira). Faltam o custo da jornada integral no fundamental, a administração, o transporte e a obra. Em Maceió, o dado declarado não permite a conta.
- Obter da Seplag ou da Seduc a nota de cada componente do IQEAL por município e do Simec os indicadores do VAAR de cada rede.
- Acompanhar a sanção do Projeto de Lei 2.247/2026, aprovado em 2º turno em 16/12/2026 (método do IQEAL a partir de 2028), e a portaria do VAAR de 2027; refazer as simulações quando saírem.
- Confirmar com a Semed de Maceió, a Seduc e o FNDE por que parcelas da merenda não vieram em 2022 e 2023 (saldo de 31/12 de cada ano).

## 5. Reprodução

Todos os arquivos foram gerados por scripts em `specs/20261219-1100-base-de-achados/scripts/` sobre o banco do Observatório (esquema `observatorio`, leitura apenas): `escrever_escolas_maceio.py` e `gerar_municipio.py` (escolas municipais e rankings), `rankings_estado.py`, `serie_estado.py`, `escolas_estado.py` (rede estadual), `agregados_rede.py` (quartis, bairros) e `analises_rede.py` (desvios do INSE, pós-pandemia, projeção). Os dados por escola usados nas agregações estão em CSV na pasta `dados/` da spec.

Receita e desempenho: `financiamento_potencial.py`, `receita_por_desempenho.py`, `adequado_vaar.py` (percentual no adequado; `validar` refaz a conferência com o FNDE) e `saeb_niveis.py` geram os arquivos; `siconfi_receitas.py` e `receita_desempenho_carga.py` extraem as fontes. Repasses do FNDE: `fnde_liberacoes_carga.py` e `fnde_repasses_carga.py` baixam os dados (`staging.fnde_liberacao` e `staging.fnde_repasse`) e `fnde_repasses.py` gera os arquivos. Gestão, IPTU, renda, Gini e IDHM: `munic_idhm_carga.py` (`staging.ibge_munic`, `staging.ipea_adh`, `staging.ibge_renda_2022`) e `gestao_desigualdade.py`. Tabelas de origem: `staging.tesouro_receita_dca`, `staging.seplag_iqeal`, `staging.sefaz_ipm`, `staging.fnde_fundeb_complementacao`, `staging.fnde_vaar` e `staging.fnde_vaar_valor`. Profissionais e bairros: `profissionais.py` e `bairros_censo.py`.
