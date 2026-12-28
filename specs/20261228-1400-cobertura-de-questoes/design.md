# Design: cobertura de questões por descritor

Status: aprovado pelo Thiago em 28/12/2026. Requisitos aprovados em 28/12/2026.

## Visão geral

O trabalho tem quatro peças:

1. um **relatório de cobertura** (D1), que diz o que falta por descritor e por nível;
2. um **mapa de níveis por descritor** (D2), que diz quais níveis da escala cada descritor deve cobrir;
3. o **caminho de escrita** já usado nos anos leves (D4), com um ajuste: a questão nova é comparada com todas as questões do
   descritor, não só com as do lote;
4. o **levantamento de itens públicos** (D6), antes de escrever MT 9º.

Não há chamada de API em nenhuma etapa. Não há arquivo do upstream alterado.

## D1. Relatório de cobertura (R1)

Script novo `scripts/cobertura_questoes.py`:

```
.venv/bin/python scripts/cobertura_questoes.py --ano "9º ano" --componente MT
.venv/bin/python scripts/cobertura_questoes.py --todos
```

- **Lista de descritores:** sai da base, não do banco.
  - Anos de prova: as linhas `**Dnn**:` da parte 02 (`MAT9-02`, `MAT5-02`, `LP5-02`, `LP9-02`).
  - Anos leves: os códigos BNCC da parte 01 (`MT4-01-habilidades-bncc.md` etc.). As habilidades das 20 quinzenas vêm da
    parte 05 (`*-05-quinzenas.md`).
- **Questões:** linhas ativas de `tutor.questoes` (`removido_em` nulo) do ano e componente. Toda linha ativa conta como
  **boa**: hoje todas entraram por um portão (sementes do EduTrilha, variantes do multiplicador com portão por API, questões
  da sessão com `portao.modo = "sessao"`). Questões externas aprovadas (D6) também entram na conta, lidas de
  `livros/questoes-externas/`.
- **Distintas:** dentro do descritor, agrupa as questões com `multiplicador.similaridade() > 0.8` (o mesmo limite do portão,
  `SIMILARIDADE_MAXIMA`), sobre o mesmo corpo que o portão compara. Cada grupo conta como 1. A variante que passou no
  portão conta como distinta (decisão de 28/12; a regra antiga do D5b fica como opção `variante_com_semente`). O relatório lista os grupos com mais de uma questão (assim aparecem
  as sementes repetidas, como MT9-2F1FD3 e MT9-1B90C8).
- **Saída:** `especialistas/questoes/cobertura/<comp>-<ano>.md` (tabela para leitura) e `.json` (para a escrita dos lotes),
  com, por descritor: total, distintas, níveis cobertos, níveis que faltam (D2), quantas faltam para a meta (D3) e se pede
  figura.
- **Banco:** o script lê o banco do `.env` e **recusa** se o host não for local (`localhost`, `127.0.0.1` ou o nome do
  contêiner local). Só leitura.

## D2. Mapa de níveis por descritor (R2.2)

A base descreve a escala por nível (parte 01: "Nível 3: o aluno provavelmente...") mas não liga cada descritor aos níveis.
Esse vínculo vira um arquivo revisável:

`especialistas/questoes/cobertura/niveis.json`:

```json
{"MT|9º ano": {"D3": {"niveis": [4, 5, 6, 7], "comum": 5, "figura": true}, "...": {}}}
```

- Escrito por mim na sessão, lendo a parte 01 de cada base (o que o aluno faz em cada nível) e os níveis das sementes que
  já existem no descritor. Os descritores sem nenhuma questão (14 de MT 9º, 4 de MT 5º) dependem só da escala.
- `comum` é o nível mais frequente das sementes; sem semente, o nível do meio da faixa.
- `figura` marca descritor de geometria, gráfico, tabela ou mapa.
- **Regra de distribuição** (resposta 2): as 8 questões vão do nível mais baixo ao mais alto da faixa, com pelo menos uma no
  `comum`. Se a faixa tem menos de 8 níveis, as que sobram vão para o `comum` e os vizinhos. Se tem mais de 8, os níveis
  são escolhidos com saltos regulares, sempre com o primeiro, o último e o `comum`.
- Anos leves: a faixa é sempre 1–3 (os 3 níveis da base); não precisam de entrada no mapa.
- O `niveis.json` vai para você junto com o primeiro relatório (tarefa de conferência), antes da escrita.

## D3. Metas (R2, R5, resposta 1)

| Onde | Meta por descritor ou habilidade | Níveis |
| --- | --- | --- |
| MT 9º, MT 5º, LP 5º, LP 9º | 8 distintas | faixa do `niveis.json` (D2) |
| Anos leves, habilidade de alguma das 20 quinzenas | 8 distintas | 1, 2 e 3, pelo menos 2 em cada |
| Anos leves, demais habilidades da base | 5 distintas | 1, 2 e 3, pelo menos 1 em cada |

As metas ficam no topo do script (constantes), e as dos anos de prova batem com o `livros/selecao.json` do acervo (8).

## D4. Escrita e carga das questões novas (R3)

O fluxo é o da tarefa 26 dos anos leves (spec `20261227-1700`, D8), sem mudar o que já funciona:

1. **Escrita:** eu escrevo o lote a partir do `.json` do relatório (D1): só os descritores e níveis que faltam.
   Lotes de 15 a 20 questões, de um ano e componente.
   - Pasta: `especialistas/questoes/<n>ano/cob-NN-<mt|lp>/variantes.json`. Os requisitos falam em `<ano>/<MT|LP>/`, mas a
     pasta real dos lotes é `<n>ano/lote-NN-...`; o prefixo `cob-` separa estes lotes dos anteriores.
   - Esquema da questão nova: `id`, `componente`, `ano_avaliado`, `descritor_codigo` (o `Dnn` do Saeb nos anos de prova, o
     código BNCC nos anos leves), `nivel` (da escala do Saeb nos anos de prova; 1–3 nos anos leves), `bloom`, `texto_base`,
     `enunciado`, 4 alternativas (A–D, como todas as sementes do 5º e do 9º), `gabarito`, `nota_pedagogica` (com o descritor, o
     nível e o erro que cada distrator revela), `figura_svg` e `figura_descricao` quando houver.
   - Ids: `N<ano>-<COMP>-<nnn>`, continuando a numeração de cada ano e componente (no 9º e no 5º começa em 001).
   - `scripts/embaralhar_lote.py` sorteia a posição da certa.
2. **Resolução cega:** `scripts/lote_cego.py` gera `cego.json` e o PNG de cada figura; um subagente resolve sem gabarito e
   grava `resolucao.json`.
3. **Juiz:** outro subagente, com gabarito, confere os critérios do multiplicador para questão nova (sem
   `dificuldade_parecida`) e recebe também a descrição do nível (parte 01 da base) para confirmar se o nível escrito é
   coerente. Grava `juiz.json`.
4. **Carga:** `scripts/carregar_questoes.py --so-conferir` e depois sem a opção. Grava `TUTOR_NOVO`, `REVISADO_IA`,
   `portao.modo = "sessao"`.
5. **Reprovada:** reescrita e volta ao passo 2, até 2 vezes; depois fica de fora e entra no relatório como lacuna.
6. **Relatório de novo** (D1) depois de cada carga.

**Ajuste no código (R3.4):** hoje, em `banco_questoes/sessao.avaliar`, a questão nova (sem semente) só é comparada com as
aceitas do mesmo lote (`anteriores = []` no começo). Passa a ser comparada com **todas** as questões ativas do mesmo
componente, ano e descritor no banco, mais as aceitas do lote. Novo parâmetro `questoes_do_descritor` (callable, como
`variantes_da_semente`), ligado à consulta no `carregar()`. Vale também para os anos leves, o que só deixa o controle mais
rígido.

**Anos de prova pela primeira vez com `TUTOR_NOVO`:** o carregador já aceita (o caminho é por `semente` vazia). O juiz
grava `adequado_<ano>ano`, derivado do ano, como no 3º.

## D5. Figuras (R4)

- SVG simples escrito à mão: viewBox fixo, só linhas, polígonos, círculos, texto e rótulos; sem imagem embutida, sem script.
  O portão local já valida o SVG e renderiza.
- O resolvedor cego recebe o PNG da figura (já é assim no `lote_cego.py`). Se ele não chega ao gabarito por causa da figura,
  a questão é reprovada e a figura é refeita (só a da questão nova).
- **Nunca refazer figura existente:** o carregador só insere linhas novas (`INSERT`, id novo); não há caminho que faça
  `UPDATE` de `figura_svg`. Um teste confere (P5).

## D6. Itens públicos (R6, resposta 4)

Antes de escrever MT 9º:

1. **Levantamento** com pesquisa na web, nesta sessão (sem custo de API), das fontes:
   - INEP/Saeb: itens liberados, matrizes e escalas com exemplos, guias e cadernos antigos da Prova Brasil;
   - Saveal (Alagoas): revistas pedagógicas e boletins com exemplos de itens.
   Para cada fonte: título, URL, ano, página, descritores que cobre, texto da licença ou do termo de uso e data da consulta.
2. **Saída:** `livros/questoes-externas/levantamento.md`, com uma proposta por fonte: **usar** (licença permite reproduzir,
   com crédito), **só referência** (licença não permite ou não é clara) ou **descartar**.
3. **Decisão sua** sobre o levantamento antes de qualquer item externo entrar.
4. **Item aprovado:** `livros/questoes-externas/<comp>-<ano>/EXT-<fonte>-<nnn>.json`, no mesmo esquema, com `fonte` e
   `licenca`. Passa pela resolução cega e pelo juiz como as questões novas (em pasta de lote própria) e **não** entra em
   `tutor.questoes` nesta spec: o livro já lê a pasta (D5b do acervo), e o relatório (D1) conta.
5. **Só referência:** anotado no levantamento; o estilo do item pode orientar a escrita da questão nova, sem copiar texto,
   números ou figura.

## D7. Sementes repetidas (resposta 3)

Só no relatório (D1): os grupos aparecem listados e contam como 1. Nada muda no banco.

## D8. Ordem e ritmo

1. Ajuste do `sessao.avaliar` (D4) e relatório (D1), com testes.
2. Relatório dos anos de prova e `niveis.json` para você conferir.
3. Levantamento de itens públicos (D6) e sua decisão.
4. MT 9º: primeiro lote, amostra para você, depois o resto.
5. MT 5º, depois LP 5º.
6. Relatório dos anos leves e lotes por ano (3º, 4º, 6º, 7º, 8º).

## Volume e custo

- Anos de prova: cerca de 310 questões (a conta exata sai do relatório).
- Anos leves: a conta sai do relatório com as metas do D3. Hoje: cerca de 233 habilidades com 1 a 5 questões cada.
- **Custo de API: zero.** Escrita, resolução cega e juiz rodam na sessão. Se algo exigir API, aviso antes e uso só o
  gpt-4.1-mini.

## Propriedades de corretude

- P1 (R1): no relatório, distintas ≤ total em todo descritor; MT9-2F1FD3 e MT9-1B90C8 caem no mesmo grupo.
- P2 (R1.3): todo descritor da parte 02 da base aparece no relatório, inclusive com zero questões.
- P3 (R3.4): `carregar_questoes.py` reprova questão nova com similaridade > 0,8 contra qualquer questão ativa do mesmo
  descritor no banco.
- P4 (R7.1): `cobertura_questoes.py` e `carregar_questoes.py` recusam banco que não seja local.
- P5 (R4.3): nenhuma execução do carregador muda `figura_svg` de linha existente (teste com uma linha existente antes e
  depois).
- P6 (R7.2): nenhum dos scripts importa o cliente de LLM (teste de import, como o P6 dos anos leves).
- P7 (R2): no fim, o relatório mostra zero descritores abaixo da meta em MT 9º, MT 5º e LP 5º, salvo os que ficarem como
  lacuna declarada (questão reprovada 3 vezes).

## Arquivos

- Novos: `scripts/cobertura_questoes.py`, `especialistas/questoes/cobertura/`, lotes `cob-NN-*`,
  `livros/questoes-externas/`, testes.
- Alterado: `deeptutor/edutrilha/banco_questoes/sessao.py` (parâmetro `questoes_do_descritor`) e, se faltar, a recusa de
  banco não local no `carregar_questoes.py`.
- Upstream: nenhum.
