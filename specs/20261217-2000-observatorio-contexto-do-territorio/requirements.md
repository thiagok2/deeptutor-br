# Observatório: contexto do território (abas por município e estado) — Requisitos (rascunho v2)

Status: **requisitos aprovados em 18/12/2026** (quatro abas, 1ª entrega de três; gasto por aluno como no R9). Revisada em 18/12/2026: a base passou a ter séries de 2019 a 2025 em
rede, profissionais, trajetória e financiamento do Brasil inteiro, e já está em produção (spec 20261217-1700, tarefa 9).
Por isso a primeira entrega deixou de ser só "Demografia e Financiamento".

## 1. Pedido
Mostrar no Observatório (público, sem login) os dados de contexto carregados na spec 20261217-1700, por território:
município, estado (UF) e Brasil. Depois de ver as telas e ajustar, gerar o `.md` de conhecimento com mais maturidade
(dicionário e catálogo já existem em `conhecimento/`). Os dados que os planos de educação (PME e PEE) costumam citar
têm de estar acessíveis.

## 2. Requisitos

### R1. Quatro abas nas páginas do município e do estado
Decisão do usuário (17/12): áreas novas são **abas dentro de `/observatorio/municipio/:codigo` e `/observatorio/uf/:codigo`**,
ao lado da aba acadêmica que existe hoje. Poucas abas, com seções dentro (atalhos no topo da aba) para nenhuma ficar longa:

| Aba | Conteúdo | Entrega |
|---|---|---|
| **Resultados** | A tela atual (Ideb, Saeb, rendimento, escolas) e, em seções novas, **alfabetização** e **distorção idade-série**. | Alfabetização e distorção na 2ª entrega |
| **Rede e profissionais** | Matrículas, escolas, turmas e docentes por etapa e rede (2019–2025), **tempo integral**, **formação adequada** e vínculo dos docentes. | 1ª entrega |
| **Demografia** | População por idade e faixas da escola, nascidos vivos, cor ou raça, rural e urbana, renda, domicílios, escolaridade, deficiência e autismo, programas sociais, atendimento (matrículas sobre a população). | 1ª entrega |
| **Financiamento** | Despesa em educação, saúde e assistência, gasto por aluno, despesa sobre o PIB, limites legais, VAAR, PIB. | 1ª entrega |

Cada aba tem endereço próprio (`.../demografia`, `.../financiamento`, `.../rede`, `.../resultados`) para compartilhar. O Brasil
(`/observatorio`) mostra só as referências.

### R2. Comparar com o estado e o Brasil, e ver a série
Todo indicador do município mostra, quando existir, o valor do estado e do Brasil no mesmo ano e a série de anos disponível.
O valor do estado é o do estado (`contexto_uf`), nunca a média dos municípios. Contagens do estado e do Brasil são somas dos
municípios (conferidas contra a Sinopse: bate em 2019–2025).

### R3. Cada número explica a si mesmo
Regra de exibição: o texto curto aparece na tela; quando o texto do dicionário é longo, a tela mostra só o ícone de informação e o texto inteiro abre nele. Hipóteses entram sempre rotuladas como hipótese.
Botão de informação com nome, unidade, fonte, anos, como se calcula e cuidado, lidos de `observatorio.dicionario`. Dinheiro
vem rotulado "R$ do ano, sem correção pela inflação" e tem um seletor para ver em R$ de 2025 (campo `_corrigido_ipca`, tarefa 8 da spec 1700, já pronto).

### R4. Vazio nunca vira zero
Sem dado, a tela diz "sem dado" e por quê quando se sabe (suprimido, município sem declaração ao Tesouro, ano não publicado).
Nenhum status depende só de cor.

### R5. Sem ranking e sem juízo
Nenhuma lista ordenada de municípios ou escolas e nenhum selo de bom ou ruim. Posição relativa só como o resto do
Observatório já faz (faixa em relação a parecidos).

### R6. Funciona bem no celular
Mesmo padrão da spec 067: carrega rápido, gráficos legíveis em tela pequena, sem depender de passar o mouse.

### R7. Mesmo dado, mesma conta nas telas e no `.md`
Quais indicadores aparecem em cada seção fica numa configuração única, usada pelas telas e depois pelo gerador de `.md`.
Falha se um indicador configurado não existir no dicionário.

### R11. Cartões sob o gráfico e a cor do Brasil (pedido de 19/12/2026)
Sob todo gráfico de série: três cartões pequenos (território, estado, Brasil) com o **último ano** e o **crescimento dos últimos 3 anos** em destaque; o território aparece em relação ao estado e ao Brasil (% acima ou abaixo; em contagens, a fatia do total). Em dinheiro, a taxa é em R$ de 2025. Sem os dois pontos, o cartão diz "sem 3 anos de série". O **Brasil é sempre amarelo** (`--cor-brasil`) nas linhas e nos cartões, em todo o sistema. Nos indicadores da RAIS, a janela de 3 anos atravessa a quebra de 2022 a 2023: o aviso da seção cobre isso.
**Vale para todo gráfico de série do Observatório** (decisão de 19/12/2026): o componente `Historico` desenha os cartões sozinho (`CartoesDaSerie`), com a primeira série como território e as outras comparadas a ela; metas e séries só de tabela ficam de fora. Em série bienal (Ideb) a janela usa a edição mais próxima com 3 anos ou mais ("+20% em 4 anos"). Percentuais mostram a variação em pontos percentuais. Exceções: as páginas de contexto usam o `UltimoAno` (que sabe de R$ de 2025, fatia do total e estado), e `HistoricoDoCenso` mantém o seu bloco de número com julgamento (acima/abaixo em azul e vermelho). Fora do Observatório (painéis das escolas e redes) o padrão não se aplica: não há estado nem Brasil, e as séries são por bimestre ou rodada.

### R12. Termos técnicos explicados e a seção "Evolução ano a ano" (pedido de 19/12/2026)
Todo termo que o público leigo não conhece (nível socioeconômico, formação adequada, permanência dos professores, distorção idade-série, complexidade de gestão e os indicadores do contexto) tem um botão (?) clicável que abre uma janela com a explicação em linguagem simples; o texto vem do glossário (`glossario.ts`) ou do dicionário (`observatorio.dicionario`). Escolhi a janela, e não o tooltip de passar o mouse, porque o tooltip não funciona no toque. A antiga dobra "Ver infraestrutura, corpo técnico e indicadores ano a ano" virou uma seção sempre visível, com título, descrição, seletor de assunto (infraestrutura, corpo técnico, indicadores do Inep) e os gráficos do assunto, cada um desenhado só quando chega perto da tela.

### R8. Avisos obrigatórios (vêm do que a base mostrou)
Aparecem junto do número, não só no botão de informação:
- **Atendimento** (matrículas sobre população): passa de 100% em muitos municípios (população do Censo 2022, matrícula do ano). Nunca como cobertura exata.
- **Tempo integral 2021 e 2022**: a Sinopse traz quedas fortes; não ler como mudança de política sem checar.
- **Alfabetização**: no município é a rede municipal; no estado e no Brasil, a rede pública.
- **Formação e distorção**: percentual de docências (não de professores) e de matrículas da rede indicada.
- **Gasto por aluno**: ver R9. Município que não declarou ao Tesouro fica "sem dado".
- **Percentuais de grupos pequenos** (por cor, em município pequeno): aviso de oscilação.
- **Salário e vínculos (RAIS)**: o aviso curto fica junto do número (média da RAIS, rede pública e privada juntas; vínculos não são pessoas; o município é o do empregador, então a rede estadual tende a aparecer na capital e há prefeituras com pouca declaração; série com quebra em 2022). O texto inteiro, com as hipóteses e os números que as apoiam, fica no botão de informação (`cuidado` do dicionário). O salário de 25 h aparece ao lado do de 40 h, com "40 h × 25/40" explicado. Spec 20261218-1600.

### R9. Gasto por aluno
Uma medida em destaque (**Tesouro, liquidado**, disponível para todos os municípios de 2019 a 2025) e as outras (Tesouro empenhado,
SIOPE) atrás de "ver outras medidas", com a explicação de cada uma. Valores muito fora do comum (marcados como estranhos na base)
aparecem com aviso.

### R10. Fora do escopo desta spec
SIOPE de outros anos (spec 1700, segunda rodada); sexo, cor, faixa etária,
série, deficiência e escolaridade docente da Sinopse (estão na base compacta, viram indicador quando pedidos); Dockerfile, deploy ou
infra: não.

## 3. Pré-condição
Cumprida: as três tabelas estão em produção desde 18/12/2026. Publicar as telas (deploy do sis2tea) é outra etapa, só com confirmação.

## 4. Decisões
Resolvidas: lugar (abas); nomes das abas (confirmado em 17/12: "1. ok").
A confirmar ao aprovar:
1. **Quatro abas** como na tabela do R1, com a 1ª entrega = Rede e profissionais, Demografia e Financiamento (Resultados ganha alfabetização e distorção na 2ª).
2. **Gasto por aluno** como no R9 (recomendado) ou as três medidas lado a lado.
