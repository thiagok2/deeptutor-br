# Design Document: contexto da conversa (turmas e estações em widgets)

> Versão 3 (11/12/2026): §10 **página da turma**. v2 abaixo.
> Versão 2 (11/12/2026), rascunho para aprovação. **Nada foi alterado no código.**
> Requisitos: `requirements.md` v3. v2 do design: **ao selecionar a estação, o bloco traz a avaliação de cada aluno** (score, nível, descritores com dificuldade), lida de `trilhas.resultados`; as competências deixam de ficar ocultas, porque vêm dos descritores da própria avaliação. Faixa vazia continua sem widget.

## 1. Visão geral

Três peças pequenas, todas no módulo do fork (nível 3 de `como-estender-o-fork.md`):

```
 Home (web)                         Servidor (fork)                     Modelo
 ┌──────────────┐  ids da seleção   ┌────────────────────────┐   bloco   ┌───────┐
 │ Widgets      │ ───────────────▶  │ apply_learning_policy  │ ───────▶  │ chat  │
 │ turma/estação│  (turma_id,       │  → contexto_da_conversa│  curto    └───────┘
 │ + selo       │   estacao)        │  lê a Ficha em cache   │
 └──────────────┘                   └────────────────────────┘
```

**Princípio central: o navegador manda só identificadores; o servidor monta o texto.**
O cliente nunca envia o conteúdo do contexto. Assim ninguém forja contexto, e o
vazamento de dado só precisa ser vigiado em um lugar (`montar_bloco`).

## 2. Dados: o que a Ficha já dá e o que vem da avaliação

**Da Ficha** (`ficha/modelos.py`, já pronta): turma, faixas (`componente`, `faixa`, `nome`, `nivel_complexidade`, `quantidade`). Basta para os widgets e para o nível da turma.

**Da avaliação** (novo, só quando a estação é selecionada). Conferido no banco em 11/12/2026:

| Dado | Origem |
|---|---|
| Alunos da estação | `trilhas.grupos.estudantes_ids` (turma, componente, faixa) |
| Score e nível | `trilhas.resultados.proficiencia`, `.nivel` |
| Acertos | `.acertos`, `.itens_validos`, `.acertos_por_nivel` |
| Deficiências por aluno | `.acertos_por_descritor` (`{"D15": {"itens":1,"acertos":0}, ...}`) |
| Texto do descritor | `trilhas.descritores` (`codigo`, `tema`, `descricao`, por componente e `ano_avaliado`) |
| Qual avaliação | `trilhas.avaliacoes_diagnosticas` mais recente (`rodada`, `publicada_em`) do componente; `demonstracao` |

| Conceito | Regra |
|---|---|
| Estação | uma `Faixa` da turma com `quantidade > 0` e **`faixa` numerada (1 a 4)**; o grupo "Sem resultado nesta rodada" tem `faixa` nula e fica de fora. A ordem e a "próxima" usam esse número |
| Chave da estação | `(turma_id, componente, faixa)` |
| Próxima estação | faixa do **mesmo componente** com o menor número de `faixa` acima da atual (pula faixas vazias); a última não tem próxima |
| Descritor frágil (aluno) | taxa de acerto < 50% com ao menos 1 item; ordem pela menor taxa, depois pelo código |
| Descritor frágil (grupo) | soma de acertos/itens dos alunos da estação; os 5 menores, com ao menos 2 alunos com item nele |
| Aluno sem resultado | omitido do detalhamento e contado ("N sem resultado") |

**Views escritas em 11/12/2026** ([`views_estacao.sql`](views_estacao.sql), pedido 14): `tutor_leitura.estacao_resultados` (uma linha por aluno e grupo de estação, **sem nome**, com a avaliação do grupo) e `tutor_leitura.descritores`. Conferidas por leitura no banco de desenvolvimento: 12.120 linhas, 11.716 com resultado, 37 descritores casados por componente e ano avaliado. **Não foram aplicadas**: a equipe do EduTrilha revisa e aplica. Como o grupo já aponta a sua `avaliacao_id`, "a avaliação mais recente" é a do grupo atual; o Tutor não escolhe rodada. Para teste local, a consulta lê as mesmas views em um banco de desenvolvimento onde elas tenham sido criadas, ou o SQL equivalente apenas em leitura.

## 3. Servidor: `deeptutor/edutrilha/contexto/`

Módulo novo, sem tocar no upstream além de uma chamada.

- `selecao.py`: `Selecao(turma_id: str | None, componente: str | None, faixa: str | None)`. Validação estrita (UUID e códigos curtos); estação sem turma é descartada (req. 4.3).
- `bloco.py`: `montar_bloco(ficha, selecao) -> str`. Função **pura**, sem rede. Monta:
  1. **Contexto implícito** (sempre): perfil, escola principal, cargo/especialidade, componentes e etapas em que atua (req. 1).
  2. **Turma** (se selecionada): nome, etapa/ano, componente, distribuição de alunos por estação (contagens).
  3. **Estação** (se selecionada): nome, quantidade, próxima estação, os descritores mais frágeis do grupo (código, tema e descrição curta) e **uma linha por aluno**.
  4. **Instrução de uso** (fixa, curta): usar o contexto sem repeti-lo; não inventar o que não está nele; tratar os códigos de aluno como identificadores, não como nomes (req. 5.5).
- Formato da linha de aluno (compacto, ~45 caracteres): `ALUNO_7F3A9C21B4 · prof. 274 · nível 6 · 21/26 · fracos: D15, D7, D12` (~60 caracteres; com 40 alunos o bloco chega perto do limite de 3.000, e o corte pelos de menor proficiência cuida do resto).
- Identificador de aluno (`ALUNO_` + 10 caracteres de um hash do id, `codigos.py`): **o mesmo aluno tem sempre o mesmo identificador**, em qualquer turma, estação, turno ou conversa. Não revela o desempenho nem o id, vale para qualquer tipo de id, e **a troca por nome na tela não precisa saber a estação da mensagem** (proposta do Thiago em 11/12/2026, que substituiu os códigos `A01…` por estação). O servidor resolve o nome só entre os alunos das turmas da Ficha (`GET /contexto/nomes`); identificador ambíguo ou desconhecido não é resolvido.
- Limites (req. 5.3), constantes testadas: **sem estação, 800 caracteres**; **com estação, 3.000 caracteres**. Se passar, entram os alunos de menor proficiência primeiro e o resto vira "e mais N alunos (resumo: proficiência média X, descritores frágeis Y)".
- `avaliacao.py`: `ler_estacao(turma_id, componente, faixa) -> DadosDaEstacao` (consulta de leitura, cache de 10 min, mesma conexão e papel `tutor_app` da Ficha; falha ou ausência = `None`). Busca só quando há estação na seleção.
- `ligacao.py`: `aplicar(policy, payload)` (chamada por `apply_learning_policy`) guarda só a seleção validada (`edutrilha_selecao`, ids) e descarta qualquer bloco vindo do cliente; `juntar(atual, payload)` (chamada pelo `executor`, em `asyncio.to_thread`) monta o texto na hora e o junta a `learner_profile_prompt`. O texto não é gravado com o turno. Original do rascunho:  Lê `edutrilha_contexto` do payload, busca a Ficha **em cache** (`ficha_do_professor`), monta o bloco e o entrega ao modelo pelo ponto de extensão descrito em §3.1. Qualquer erro: devolve o payload intacto (falha aberta, como a cota).
- **Sem interruptor** (decisão de 11/12/2026): só o perfil Docente recebe o contexto (`ligacao.e_docente`).

### 3.1 Onde o bloco entra no modelo (resolvido na tarefa 0.2, 11/12/2026)

- **Entrada:** o `TurnRequest` usa `extra="forbid"`, então um campo novo no topo seria recusado. O caminho existente é o `config` (já há precedente: `linked_task_ids`, `_resource_reuse`). O cliente envia `config.edutrilha_contexto = {turma_id, componente, faixa}` e `request_preparer.py` o retira de `raw_config` antes da validação do esquema da capacidade (uma linha, ao lado das três que já existem). A chave segue em `payload["config"]` até `apply_learning_policy`, que a lê.
- **Saída:** o upstream já tem um espaço de contexto por turno para a conta: `context.metadata["learner_profile_prompt"]`, montado em `executor.py` (~linha 633) e renderizado como bloco `learner_profile` em `prompt_blocks.py`. Esse bloco está em `RUNTIME_BLOCK_NAMES`: é reposto no lugar do histórico e **só ganha novo registro quando o texto muda**. É o comportamento certo: trocar de turma ou estação cria um novo registro; repetir a mesma seleção não custa nada a mais. Usamos esse espaço; **não** mexemos em `prompt_blocks.py`.
- Para a conta de professor (que não é do molde "learner"), `learner_profile_prompt` hoje é vazio; o bloco do fork o preenche. Se um dia houver os dois, o do fork vem depois, separado por linha em branco.
- `ligacao.aplicar` (chamada por `apply_learning_policy`) monta o bloco e o grava em `payload["edutrilha_contexto_bloco"]`; o `executor.py` acrescenta uma chamada que junta esse texto a `learner_profile_prompt`.
- **Administrador sem política de aprendiz** não passa por `apply_learning_policy`; portanto a prévia "ver como professor" mostra widgets, mas não envia bloco. Aceito: a prévia serve para ver a tela.
- O bloco **não** vira mensagem do professor (R1.2): não aparece no histórico visível nem é editável.

Arquivos do upstream tocados (substitui a tabela do §5): `request_preparer.py` (uma linha), `learning_access.py` (uma chamada), `executor.py` (uma chamada), e no front os pontos do §5. **`turn_request.py` e `prompt_blocks.py` não mudam.**

### 3.2 Seleção por turno

A seleção vale **por mensagem** (vem em todo turno enviado). Trocar ou remover
o contexto é só mandar outra seleção na próxima mensagem (req. 4.4). O servidor
não guarda estado de seleção; a conversa registra a mudança como um
**marcador discreto** no histórico ("Contexto: 7º A · Matemática") gravado
pelo cliente junto com a mensagem, só para leitura.

## 4. Front: `web/features/edutrilha/contexto/`

- `useSelecao.ts`: estado `{turma?, estacao?}` no cliente (memória + `sessionStorage`, para sobreviver a recarregar). Trocar a turma limpa a estação.
- `WidgetsDeTurma.tsx` (topo) e `WidgetsDeEstacao.tsx` (logo abaixo, só com turma selecionada, só as da turma, req. 3.1-3.2).
  - Turma: nome, etapa/ano, componente, total de alunos, marca de demonstração.
  - Estação: nome, componente, "N alunos", "próxima: X" e os 2 ou 3 descritores mais frágeis do grupo (da `GET /api/edutrilha/contexto/estacao`, que só devolve o resumo do grupo, sem alunos). Os widgets de turma e a lista de estações não buscam avaliação; só o resumo da estação aberta.
  - Muitas turmas: agrupadas por escola e recolhidas depois de 6, com "ver todas" (req. 2.5).
  - Metáfora visual das estações (atual → próxima), sem "fio" nem "nível".
- `SeloDeContexto.tsx`: "Conversando sobre: 7º A · Matemática · estação Básico" com "x" para remover, acima da caixa de mensagem; presente durante toda a conversa.
- `useFicha` (já existe) fornece turmas e faixas; **nenhuma chamada nova** para montar os widgets.
- Tela do professor: `GET /api/edutrilha/contexto/alunos?turma&componente&faixa` devolve a tabela código ↔ nome para exibir o nome onde o Edu escrever o código (req. 6.5); nunca vai ao modelo.
- Envio: o cliente acrescenta `edutrilha_contexto: {turma_id, componente, faixa}` ao turno (somente ids).
- Atalhos (req. 4.6): `pedidoDaEstacao` ganha uma versão que parte da seleção (com estação, foca nos descritores frágeis do grupo e nos alunos dela; só com turma, nível amplo; sem seleção, os exemplos de hoje). `obterEstacoes`/`ESTACOES_EXEMPLO` ficam **só** como reserva sem seleção; a `SaudacaoDoProfessor` deixa de usá-los quando houver seleção.
- Sem turmas: nada dos widgets aparece; a Home é a de hoje (req. 2.3).
- Cópia de reserva (`atual === false`): um aviso discreto sob os widgets (req. 5.6).
- Perfil fora da lista de liberação (não Docente): some tudo, e o turno vai sem `edutrilha_contexto`.
- `ListaDeLiberacao` ganha `contexto: boolean` (padrão `true` para os três perfis), uma linha em `home-guiada.ts` (req. 7.3).

Textos de tela vão para `web/overlays/pt-BR.json`.

## 5. Arquivos do upstream tocados (a registrar em `como-estender-o-fork.md`)

| Arquivo | Alteração |
|---|---|
| `deeptutor/multi_user/learning_access.py` (`apply_learning_policy`) | uma chamada protegida a `edutrilha/contexto/ligacao.aplicar` (mesmo padrão da cota) |
| `deeptutor/services/session/turns/request_preparer.py` | retirar `edutrilha_contexto` de `raw_config` antes da validação (uma linha) |
| `deeptutor/services/session/turns/executor.py` | juntar o bloco do fork a `learner_profile_prompt` (uma chamada) |
| `web/features/chat/components/ChatWorkspace.tsx` | montar os widgets e o selo ao lado da `SaudacaoDoProfessor` |
| `web/components/chat/home/ChatComposer.tsx` ou o ponto de envio | acrescentar `edutrilha_contexto` ao turno |

Cada um com um teste que falha se um sync apagar a ligação.

## 6. Privacidade

- `montar_bloco` lê só campos de uma **lista permitida**; campo novo na Ficha ou na avaliação não entra sem ser acrescentado à lista.
- O que vai ao modelo sobre o aluno: **código**, proficiência, nível, acertos, descritores. **Nunca**: nome, CPF, matrícula, data de nascimento, laudo, CID, saúde, anamnese, PEI. (O PEI entra em outra frente, pela view `tutor_leitura.pei_pedagogico`.)
- O nome do professor também não entra; o bloco diz "docente".
- Os dados por aluno só são buscados com a estação selecionada e **só da turma do professor** (a turma da seleção é conferida contra a Ficha dele; id de outra turma é ignorado).
- A máscara de nomes só vive na tela: o texto guardado e o enviado continuam com o código.

## 7. Propriedades de corretude

- **P1 (só ids do cliente):** o texto do bloco depende apenas da Ficha do servidor e de `Selecao` validada; mudar qualquer outro campo do payload não altera o bloco. *Valida: 5.4, 1.2.*
- **P2 (sem vazamento):** para qualquer Ficha, avaliação e Seleção, o bloco não contém nome, `estudante_id`, CPF, matrícula, e-mail ou telefone de aluno, nem o nome do professor, nem dado protegido. *Valida: 1.4, 6.6, 6.10.*
- **P2b (dado de aluno só com estação):** sem estação selecionada, o bloco não contém nenhuma linha por aluno. *Valida: 6.3.*
- **P2c (só a turma dele):** a estação de uma turma que não está na Ficha do professor é ignorada, sem consulta de avaliação. *Valida: 6.4.*
- **P2d (nada inventado):** todo número do bloco (proficiência, acertos, descritores) existe no resultado lido; aluno sem resultado nunca ganha valor. *Valida: 6.1, 6.7.*
- **P3 (estação pertence à turma):** toda estação do bloco ou do widget pertence à turma selecionada; sem turma, não há estação. *Valida: 3.1, 3.2, 4.3.*
- **P4 (falha aberta):** com Ficha ausente, banco fora do ar, seleção inválida ou erro no módulo, o turno segue sem bloco e sem exceção. *Valida: 1.3.*
- **P5 (tamanho):** `len(bloco) ≤ 800` sem estação e `≤ 3.000` com estação, para qualquer Ficha e avaliação, inclusive estação com 40 alunos. *Valida: 5.3.*
- **P6 (próxima estação):** a próxima é sempre do mesmo componente e de complexidade maior; a mais avançada não tem próxima. *Valida: 3.3.*
- **P7 (sem custo ao navegar):** abrir a Home e trocar widgets não faz chamada ao modelo, e a avaliação por aluno só é lida ao selecionar a estação. *Valida: 5.4, 6.4.*
- **P9 (identificador estável):** o mesmo aluno tem sempre o mesmo identificador, em qualquer grupo ou conversa, e alunos diferentes têm identificadores diferentes. *Valida: 6.5.*
- **P8 (só o docente):** conta que não é Docente (gestor, administrador, sem perfil) ⇒ turno idêntico ao de hoje. *Valida: 7.2.*

## 8. Testes

- Python (`tests/multi_user/test_edutrilha_contexto.py`): P1 a P6 com Fichas de teste (inclusive turma sem faixas, só "sem resultado", faixa sem nível, 30 faixas), falha aberta, perfil, avaliação por aluno (P2 a P2d, P9) com resultados de teste sintéticos (incluindo aluno sem resultado e `acertos_por_descritor` vazio), e a chamada em `apply_learning_policy` (teste que falha se um sync a apagar).
- Web (`web/tests/edutrilha-contexto.spec.tsx`): turma antes de estação; trocar turma limpa a estação; só estações da turma; selo e remoção; Home sem turmas igual à de hoje; envio com ids e sem texto; aviso de reserva; P7 (nenhuma chamada de modelo).
- Teste ponta a ponta local com uma conta de professor de demonstração antes de qualquer publicação.

## 9. Fora desta entrega (encaixes deixados)

Ligação formal habilidade ↔ faixa (hoje usamos os descritores da avaliação); histórico do aluno pelas estações anteriores e atividade individual (o bloco já tem a linha por aluno; falta o histórico e o pedido individual); especialista e base de conhecimento (entram como outro bloco no mesmo ponto); mais de uma turma/estação.

## 10. Página da turma (R8)

**Rota:** `GET /api/edutrilha/contexto/turma/{turma_id}` e página `web/app/(utility)/turma/[id]/page.tsx` (`TurmaPage`). Cada turma da lista tem um link "Detalhes" (separado do botão que seleciona a turma para a conversa).

**Acesso:** a turma tem de estar na Ficha da própria conta (`ficha_da_conta`); qualquer outra resposta é `{"disponivel": false}`. Falha do banco é `{"disponivel": false}` com `erro: true`; a página explica.

**Dados novos** (views em [`views_turma.sql`](views_turma.sql), pedido 15, conferidas por leitura; geradas de `contexto/consultas.py` e cobertas por teste de sincronia):

| Parte da página | View | Origem |
|---|---|---|
| Turma, turno, escola, rede | `tutor_leitura.turma_detalhes` | `pedagogico.turmas` + `identidade.escolas` + `redes` |
| Alunos (só nome) | `tutor_leitura.turma_estudantes` | `pedagogico.estudantes`, só ativos; `nome` = nome de exibição; quem usa nome social tem só o nome social (se faltar, "Estudante"); **sem** CPF, nascimento, matrícula, laudo, tags |
| Objetivo da estação | `tutor_leitura.estacao_objetivos` | `trilhas.niveis_da_escala.descricao` dos níveis entre `nivel_de` e `nivel_ate` da faixa, para a escala e o ano da avaliação do grupo |
| Período letivo | `tutor_leitura.turma_periodos` | `anos_letivos` + `periodos_letivos`; precedência: ano da turma, da escola (**se tiver períodos**; hoje a escola "segue a rede" e não tem), da rede da escola, base. O ano mais recente vence. O período atual é calculado na resposta, pela data de hoje |
| Aluno por estação | `tutor_leitura.estacao_resultados` (já existe, pedido 14) | filtrado só pela turma |

**Montagem** (`contexto/turma.py`, função pura `montar_pagina` + `ler_turma` que lê as 5 views): cada aluno une nome (turma_estudantes) e suas estações por componente (estacao_resultados). A resposta **não carrega `estudante_id`**: a página só precisa do nome, da estação e da proficiência. Ordem alfabética sem acento. Estações: as de `estacoes_da_turma` (faixa numerada e com alunos), mais o texto dos níveis e a lista dos alunos da estação.

**Nomes e o modelo:** `montar_bloco` não recebe nomes (P2 continua valendo) e a página não chama o modelo. A troca do identificador pelo nome no chat (R8.10) usa `GET /contexto/nomes?codigos=ALUNO_…`, que devolve `{nomes: {ALUNO_…: "Nome"}}` só para alunos das turmas da própria Ficha. No navegador, `useNomesDosAlunos` (em `nomes.ts`) acha os identificadores no texto e troca na exibição; o `MarkdownRenderer` do upstream chama o hook (uma linha).

**Rótulo do ano:** `ano_escolar` no banco vem como "5º ano"; o código que anexava " º ano" duplicava. Um helper único (`rotulo_ano`) aceita "5" e "5º ano".

**Propriedades novas:**
- **P10 (só a turma dele):** turma fora da Ficha da conta ⇒ nenhuma consulta de alunos e resposta vazia. *Valida: R8.6.*
- **P11 (sem dado protegido e sem id):** a resposta da página não contém `estudante_id`, CPF, matrícula, nascimento, laudo nem tags, para qualquer dado de teste. *Valida: R8.8.*
- **P12 (nome social):** aluno com nome social nunca aparece com o nome civil. *Valida: R8.4.*
- **P13 (parte faltando não quebra):** sem períodos, sem texto de estação ou sem alunos ⇒ a página omite a parte. *Valida: R8.9.*

## Decisões de 11/12/2026 (Thiago)

1. Código de aluno no modelo, nome só na tela.
2. Views de leitura escritas (`views_estacao.sql`, pedido 14).
3. Marcador discreto de troca de contexto no histórico.
4. Limites de 800 e 3.000 caracteres aceitos como ponto de partida (conferir o efeito na cota com blocos reais).

## Perguntas em aberto

Nenhuma. Próximo passo: `tasks.md`, para aprovação.
