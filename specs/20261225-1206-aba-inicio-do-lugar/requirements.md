# Requisitos: aba inicial do lugar (resumo e mapa das abas)

Status: aprovado pelo Thiago em 25/12/2026 ("pode seguir").

## Problema

As abas ficaram densas e completas (Resultados, Rede e profissionais, Demografia, Financiamento, Panorama da rede). Quem chega a um
município não sabe por onde começar nem o que há em cada aba. Falta uma porta de entrada curta: os números principais
do último ano e um mapa das abas, com o que cada uma mostra e o link.

## Pedido (Thiago, 25/12/2026)

"Uma aba inicial com widgets descrevendo cada aba, e um cabeçalho com os widgets dos indicadores principais: Ideb, notas de
português e matemática, taxa de aprovação, quanto recebeu, quanto deixou de receber, quantidade de professores, matrículas nas
etapas inicial e final, quantidade de técnicos. Bem resumido, só números do último ano. Embaixo, o mapa de widgets com a
descrição e os links. No fim, as fontes."

## Requisitos

- **R1. Aba nova, a primeira.** "Início" é a primeira aba do município e da rede estadual, e o endereço do lugar
  (`/municipio/{ibge}`) passa a abrir nela. A aba Resultados continua igual, num endereço próprio (`/resultados`).
  Os links antigos para Resultados não quebram.
- **R2. Cabeçalho de números, só o último ano.** Rede municipal no município; rede estadual na UF. Cada número com o ano ao lado.
  Sem gráfico, sem série. Ordem:
  1. Ideb dos anos iniciais e dos anos finais (2025);
  2. Saeb: língua portuguesa e matemática, 5º e 9º ano (média, 2025);
  3. Taxa de aprovação dos anos iniciais e dos anos finais (2025);
  4. VAAR: quanto recebeu (2025 e 2026) e quanto deixou de receber (estimativa);
  5. Professores (docentes da rede, 2025);
  6. Matrículas dos anos iniciais e dos anos finais (2025);
  7. Técnicos: profissionais de apoio por 100 alunos (corpo técnico, Censo).
  Agrupados em faixas por assunto (aprendizado, fluxo, dinheiro, rede), não um card solto por número. Número que falta mostra "—"
  e diz por quê no balão, sem esconder o quadro.
- **R3. Mapa das abas.** Abaixo do cabeçalho, um cartão por aba (Panorama da rede, Resultados, Rede e profissionais,
  Demografia, Financiamento; na UF, também a Governança). Cada cartão tem o nome da aba, uma frase do que ela responde,
  três a cinco itens do que há dentro e o link (o cartão inteiro clica). Abas de teste aparecem com "(teste)".
- **R4. Fontes no fim.** Depois do mapa, a lista das fontes dos números do cabeçalho e das abas (Inep: Ideb, Saeb, Censo
  Escolar e taxas de rendimento; FNDE: VAAR, Fundeb, PDDE; Tesouro: Siconfi e SIOPE; IBGE; PNCP), cada uma com o link e o ano.
- **R5. Leve.** A aba faz poucas consultas (de preferência uma rota nova que junta os números) e abre rápido no celular (360px).
- **R6. Regras de sempre.** Sem ranking, cor nunca sozinha, sem "matéria", número com fonte, nomes de pessoa nunca.

## Fora desta spec

Comparar com o estado e o Brasil no cabeçalho (fica nas abas). Brasil e estados de fora de Alagoas: a aba aparece, com o que houver.
