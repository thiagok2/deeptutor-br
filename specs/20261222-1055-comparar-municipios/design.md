# Design: comparar municípios

## Dados (todos já no banco, salvo a receita)

| Linha | Origem | Ano |
|---|---|---|
| População | `contexto_municipio.populacao` (Censo) | 2022 |
| Alunos da rede | `vaar_da_rede.alunos` | 2026 |
| Renda por habitante | `renda_domiciliar_per_capita_media_total` | 2022 |
| CadÚnico | `cadunico_pessoas_percentual_populacao` | último |
| VAAR | `vaar_da_rede`: valor 2025 + 2026 ÷ alunos 2026; situação 2026 pelos campos `ganhou_*` e `cumpriu_condicoes` | 2025–2026 |
| FNDE | `fnde_por_aluno_corrigido_ipca` | série 2019–2025 |
| Gasto por aluno | `gasto_aluno_tesouro_liquidado_corrigido_ipca`, ignorando o ano com `gasto_aluno_tesouro_valor_estranho` = 1 | série 2019–2025 |
| Ideb | `ideb_do_municipio`, rede municipal, anos iniciais e finais | 2019–2025 |
| Alfabetização | `alfabetizacao_alunos_percentual` | último |
| Distorção | `distorcao_idade_serie_fundamental_municipal_percentual` | último |
| Creche, pré-escola | `atendimento_creche_matriculas_percentual`, `atendimento_pre_escola_matriculas_percentual` | último |
| Tempo integral | `matriculas_tempo_integral_anos_iniciais_municipal_percentual` | último |
| Receita | `receita_corrente` (a carregar do Finbra I-C), corrigida pelo IPCA | 2019–2025 |

## Backend

- `GET /municipios/{ibge}/comparavel`: um município, com `porte`, `linhas` (chave, valor, ano), `series` (gasto, FNDE, receita por ano) e `ideb` (etapa, edição, valor). A página pede os dois; a prévia do modal usa a mesma rota.
- `GET /municipios/{ibge}/parecidos`: até 6 municípios do mesmo estado com população mais próxima.
- Público; entra nas listas de rotas públicas dos testes.

## Frontend

- **Link "Comparar"** (ícone de setas + texto) no extremo direito da barra de abas do município (`AbasDoTerritorio`), em todas as abas.
- **Modal** (`<dialog>`): campo de busca (rota `/busca`, só municípios), lista de parecidos antes de digitar; ao escolher, a prévia com o porte e os quatro números lado a lado; botões "Ver a comparação" e "Escolher outro".
- **Página `/comparar/:a/:b`**:
  - cabeçalho em duas colunas (A em azul, B em âmbar, as mesmas cores das linhas dos gráficos), com o porte e o contexto socioeconômico;
  - blocos em tabela de três colunas: indicador | A | B. Em quem está acima, um "▲" neutro (cinza) e a diferença ("+12 p.p.", "+R$ 340", "+0,8"). Sem cor de bom ou ruim;
  - gráficos de linhas paralelas: gasto por aluno (2019–2025) e Ideb (anos iniciais e finais, por edição), cada um com a legenda dos dois municípios;
  - link "Trocar" e "Inverter" no topo.
- Cores: A = `#1d4ed8` (azul da série principal), B = `#d97706` (âmbar). O texto não usa a cor; a cor marca a linha e o cabeçalho.

## Receita (quando o Thiago baixar o Finbra I-C)

Carga no estilo de `finbra.py`: `receita_corrente` e `receita_corrente_corrigido_ipca` em `contexto_municipio`, 2019–2025. A página já trata o dado ausente.
