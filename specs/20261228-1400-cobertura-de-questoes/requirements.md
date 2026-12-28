# Requisitos: cobertura de questões por descritor

Status: aprovado pelo Thiago em 28/12/2026, com as propostas das quatro perguntas (ver Respostas).

## Problema

Os livros de questões do professor (spec `20261228-0851-acervo-dos-livros`, design D5a e D5b) escolhem até 8 questões por
descritor. Hoje muitos descritores dos anos de prova têm poucas questões ou nenhuma. O livro então sai com páginas vazias ou
com 2 ou 3 questões, e o professor não tem como trabalhar o descritor com a turma.

Situação em `tutor.questoes`, banco local, 28/12/2026 (contando só questões distintas):

| Ano e componente | Descritores com questão | Sem questão | Com poucas |
| --- | --- | --- | --- |
| MT 9º | 23 de 37 | D3 D4 D5 D8 D11 D12 D17 D18 D19 D25 D26 D27 D34 D35 | D6 D9 D10 D14 D22 D32 (3 a 6) |
| MT 5º | 24 de 28 | D15 D16 D19 D25 | quase todos (2 a 4) |
| LP 5º | 15 de 15 | nenhum | D3 D6 D10 D13 D15 (4) |
| LP 9º | 21 de 21 | nenhum | nenhum (ok) |

Anos leves (3º, 4º, 6º, 7º e 8º), consultado agora: **nenhuma habilidade chega a 8**. São cerca de 233 habilidades BNCC
com questão, com 1 a 5 questões distintas cada; 52 delas não cobrem os 3 níveis.

Há sementes repetidas no banco (ex.: MT9-2F1FD3 e MT9-1B90C8, mesmo enunciado e figura). Elas contam como uma só.

## Pedido (Thiago, 28/12/2026)

"Todo descritor dos anos de prova com pelo menos 8 questões boas e diferentes entre si, sem repetidas, cobrindo os níveis
da escala." Ordem: MT 9º, MT 5º, LP 5º. Depois, conferir 3º, 4º, 6º, 7º e 8º contra as bases de cada ano.

## Glossário

- **Questão distinta:** questão que não é cópia nem quase cópia de outra do mesmo descritor (mesmo texto-base e enunciado,
  ou similaridade acima do limite do portão). A variante que passou no portão conta como distinta da semente
  (decisão de 28/12, depois do relatório; antes valia a regra do D5b, que só contava as duas com nível diferente).
- **Questão boa:** semente do EduTrilha; ou questão do Tutor com portão local aprovado, resolução cega concordante e sem
  ambiguidade, e aprovação do juiz; ou questão externa com fonte e licença anotadas e aceitas (R6).
- **Níveis da escala:** os níveis do Saeb em que o descritor aparece, conforme a base do componente e ano
  (`especialistas/base/<componente>-<ano>/`, parte 01). Nos anos leves, os 3 níveis ("precisa de apoio", "no caminho",
  "avançando").
- **Descritor coberto:** descritor com pelo menos 8 questões boas e distintas que cobrem os níveis da escala dele (R2).

## Requisitos

### R1. Contagem confiável da cobertura

**User story:** Como Thiago, eu quero um relatório de cobertura por descritor, para saber o que falta antes e depois de
cada lote.

1. THE relatório SHALL listar, por ano, componente e descritor (ou habilidade BNCC nos anos leves): total de questões,
   questões distintas, questões boas, níveis cobertos e níveis da escala que faltam.
2. THE relatório SHALL contar as sementes repetidas uma só vez e listar os pares repetidos achados.
3. THE relatório SHALL partir dos descritores da base do ano, não só dos que já têm questão, para mostrar os que têm zero.
4. THE relatório SHALL ler só o banco local, sem chamada de API.

### R2. Meta por descritor nos anos de prova

**User story:** Como professor do 5º ou do 9º ano, eu quero ao menos 8 questões diferentes por descritor, do nível mais
simples ao mais difícil, para trabalhar o descritor com toda a turma.

1. THE banco SHALL ter, para cada descritor de MT 9º, MT 5º e LP 5º, pelo menos 8 questões boas e distintas.
2. THE conjunto de cada descritor SHALL cobrir todos os níveis da escala em que o descritor aparece na base; IF o descritor
   aparece em mais de 8 níveis, THEN cobre os níveis do mais baixo ao mais alto com saltos regulares (regra no design).
3. WHEN o descritor pede figura (geometria, gráfico, tabela, mapa), THE conjunto SHALL ter questões com figura, e a figura
   SHALL ser coerente com o enunciado e o gabarito.
4. THE ordem de trabalho SHALL ser MT 9º, depois MT 5º, depois LP 5º. LP 9º só é conferido (R1).

### R3. Questões novas pelo caminho dos anos leves

**User story:** Como Thiago, eu quero que as questões novas passem pelo mesmo controle já usado, para confiar no que entra
no livro.

1. THE questão nova SHALL ser escrita na sessão do Claude Code, em JSON no esquema `Questao`, em
   `especialistas/questoes/<ano>/<MT|LP>/`, com `origem = TUTOR_NOVO`, sem semente, com o descritor do Saeb e o nível da
   escala da base.
2. THE carga SHALL ser feita por `scripts/carregar_questoes.py`, que só grava a questão com portão local aprovado, resolução
   cega concordante e sem ambiguidade (subagente sem gabarito) e aprovação do juiz (subagente com gabarito).
3. IF a questão é reprovada, THEN ela é reescrita e volta à resolução cega, no máximo 2 vezes; depois disso fica de fora.
4. THE questão nova SHALL ser distinta das questões já existentes no descritor (R1, glossário).
5. THE questão nova SHALL ser marcada como "revisado pela própria IA" até a revisão humana existir.

### R4. Figuras

1. THE figura de questão nova SHALL ser um SVG simples, escrito à mão, coerente com o enunciado e o gabarito.
2. THE resolução cega SHALL receber a figura, e a questão com figura SHALL ser reprovada se o resolvedor não chegar ao
   gabarito a partir dela.
3. THE trabalho SHALL NOT refazer nem alterar a figura de questão que já existe no banco.

### R5. Anos leves conferidos contra a base

**User story:** Como professor do 3º, 4º, 6º, 7º ou 8º ano, eu quero questões suficientes em cada habilidade da quinzena.

1. WHEN MT 9º, MT 5º e LP 5º estiverem cobertos, THE relatório (R1) SHALL ser rodado para os anos leves, contra as
   habilidades das bases `especialistas/base/<mt|lp>-<ano>ano/`.
2. THE meta dos anos leves SHALL ser decidida depois desse relatório (pergunta 1), porque hoje nenhuma habilidade chega a 8.
3. 2º ano e ensino médio ficam fora até haver base.

### R6. Itens públicos avaliados com fonte e licença

**User story:** Como Thiago, eu quero aproveitar itens públicos do INEP/Saeb e do Saveal quando a licença permitir, para
ter itens no estilo real da prova.

1. THE trabalho SHALL levantar itens públicos do INEP/Saeb e do Saveal para os descritores sem cobertura, anotando fonte
   (documento, página, ano), licença ou termo de uso e data da consulta.
2. IF a licença ou o termo permite reprodução, THEN o item entra em `livros/questoes-externas/` com fonte e licença, e passa
   pela resolução cega e pelo juiz como as questões novas.
3. IF a licença não permite ou não é clara, THEN o item não é copiado; serve só de referência de estilo, anotada.
4. THE decisão de usar cada fonte SHALL ser levada ao Thiago antes da carga.

### R7. Regras de sempre

1. THE trabalho SHALL usar só o banco local; nada em produção e nenhum commit sem ok do Thiago.
2. THE resolução cega e o juiz SHALL rodar como subagentes da sessão, sem chamada de API. IF alguma etapa precisar da API,
   THEN ela usa só o gpt-4.1-mini e o custo é avisado antes.
3. THE trabalho SHALL NOT enviar dado de aluno a nenhuma IA (só questões).
4. THE trabalho SHALL NOT mudar arquivo do upstream.

## Fora do escopo

- Montar os livros (é a spec `20261228-0851-acervo-dos-livros`; esta só abastece o banco).
- 2º ano e ensino médio.
- Revisão humana das questões (pacote para o Igor fica para depois).
- Publicação em produção.

## Volume estimado

- MT 9º: cerca de 140 questões novas (14 descritores × 8 e 6 com 2 a 5 a mais).
- MT 5º: cerca de 150 (4 × 8 e ~24 com 4 a 6 a mais).
- LP 5º: cerca de 20 (5 × 4).
- Anos de prova: **cerca de 310 questões**, em lotes de 10 a 20, com amostra conferida por você depois do primeiro lote.
- Anos leves, se a meta for 8: cerca de 860 a mais (pergunta 1).

## Respostas (Thiago, 28/12/2026: "siga suas propostas")

1. **Meta dos anos leves:** 8 por habilidade nas habilidades das 20 quinzenas, cobrindo os 3 níveis; 5 nas demais
   habilidades da base.
2. **Descritor com muitos níveis:** as 8 questões vão do nível mais baixo ao mais alto em que o descritor aparece, com pelo
   menos uma no nível mais comum do descritor.
3. **Sementes repetidas:** só contar uma vez, como está. Nada é marcado como removido no banco.
4. **Itens públicos:** o levantamento (R6) vem antes da escrita das questões novas de MT 9º.
5. **Variantes contam (28/12, depois do relatório da tarefa 2):** a variante que passou no portão (similaridade até 0,8
   com a semente e com as outras) conta como questão distinta. As sementes repetidas (triplicadas no 9º, duplicadas no 5º)
   continuam contando uma vez.
