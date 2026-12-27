# Design: Acompanhamento da prática e banco de questões à vista

Status: v1 (27/12/2026), aguardando ok. Requirements v1 aprovados em 27/12 com as três propostas:

- o gabarito e a resolução aparecem logo depois de cada questão do quiz;
- o sorteio do quiz prefere questões que a turma ainda não fez;
- a entrega segue a ordem banco → visões → aluno → quiz.

## Visão geral

Tudo no código do fork. O servidor só lê e soma: nada chama modelo.

```
deeptutor/edutrilha/pratica/
  banco_de_questoes.py   lista e filtro do banco em memória (já carregado por questoes.BANCO) + estatísticas de uso
  painel.py              consultas consolidadas (SQL de contagem) da turma, das questões, do aluno e do quiz
  quizzes.py             criar, sortear, trocar, encerrar/reabrir, estado; respostas do quiz
  api_professor.py       + rotas das visões, do banco e do quiz (prefixo /api/edutrilha/pratica, já registrado)
  api_aluno.py           + rotas do quiz do aluno (prefixo /api/edutrilha/aluno, já registrado)
web/features/edutrilha/pratica/
  acompanhamento/        VisaoGeral, VisaoDasQuestoes, ListaDeQuizzes, QuizDoProfessor, PaginaDoAluno, Barras
  banco/                 BancoDeQuestoes, CartaoDaQuestao
  QuizDoAluno.tsx        o quiz na tela do aluno
web/app/(utility)/turma/[id]/aluno/[codigo]/page.tsx    página do aluno
web/app/(utility)/turma/[id]/quiz/[quiz]/page.tsx       visão de um quiz
web/app/(utility)/banco-de-questoes/page.tsx            banco de questões
```

Os prefixos de rota já estão no `server.json`, e as páginas novas ficam em pastas do fork. Nenhum arquivo do upstream
muda.

## D1. Tabelas (esquema `tutor`, DDL em `acompanhamento_ddl.sql`)

**Validates: Requirements 1.1–1.6, 2.2, 2.6, 9.3**

```sql
create table if not exists tutor.pratica_quizzes (
  id uuid primary key default gen_random_uuid(),
  turma_id uuid not null,
  nome text not null check (length(nome) between 1 and 80),
  componente text not null check (componente in ('LP','MT')),
  descritores text[] not null default '{}',          -- vazio = todos do componente
  abre_em timestamptz not null default now(),
  fecha_em timestamptz not null,
  encerrado_em timestamptz,                           -- encerrado antes do prazo (null = segue o prazo)
  criado_por text not null,
  criado_em timestamptz not null default now(),
  removido_em timestamptz,
  constraint pratica_quizzes_prazo_ck check (fecha_em > abre_em)
);
create index if not exists pratica_quizzes_turma_idx on tutor.pratica_quizzes (turma_id, abre_em desc) where removido_em is null;

create table if not exists tutor.pratica_quiz_questoes (
  quiz_id uuid not null references tutor.pratica_quizzes(id),
  posicao smallint not null check (posicao between 1 and 30),
  questao_id text not null references tutor.questoes(id),
  primary key (quiz_id, posicao),
  unique (quiz_id, questao_id)
);

alter table tutor.pratica_tentativas add column if not exists quiz_id uuid references tutor.pratica_quizzes(id);
-- Uma resposta por aluno e questão dentro do quiz (R2.2), mesmo com dois cliques.
create unique index if not exists pratica_tentativas_quiz_uq
  on tutor.pratica_tentativas (quiz_id, estudante_id, questao_id) where quiz_id is not null;
create index if not exists pratica_tentativas_questao_idx on tutor.pratica_tentativas (questao_id, criado_em);
```

- **Origem da tentativa:** `quiz_id` nulo indica prática livre; preenchido, o quiz. As tentativas antigas ficam como
  prática livre.
- **`primeira`** continua valendo por aluno e questão em qualquer origem. As estatísticas de "acerto na primeira" (R4,
  R5, R6) usam `primeira`. As do quiz (R3) usam a resposta do quiz.
- **Estado do quiz** (calculado, não guardado):
  - *agendado*: antes de `abre_em`;
  - *aberto*: entre `abre_em` e `fecha_em`, sem `encerrado_em`;
  - *encerrado*: depois do prazo ou com `encerrado_em`.
- **Reabrir** limpa `encerrado_em`. Se o prazo já passou, reabrir pede um prazo novo.
- **Apagar o quiz** marca `removido_em` e só é permitido sem respostas. Com respostas, o quiz só se encerra.
- O DDL é idempotente. Aplica-se no banco local primeiro; em produção, com ok (tarefa própria).

## D2. Banco de questões à vista (R7)

**Validates: Requirements 7.1–7.6, 8.4**

- `questoes.BANCO` já tem as 1.856 questões em memória, recarregadas a cada 10 min. `banco_de_questoes.listar(filtro)`
  filtra ali mesmo: componente, ano, descritor, nível, origem (`EDUTRILHA` ou `TUTOR_VARIANTE`) e busca por texto
  (sem acento, no enunciado, no texto-base e nas alternativas). A lista sai paginada (30 por página), sem ida ao banco.
- **Rota do professor:** `GET /questoes?componente&ano&descritor&nivel&origem&busca&pagina`. Devolve as questões
  resumidas (id, descritor, nível, origem, começo do enunciado), as contagens por descritor e o total.
- **Rota de uma questão:** `GET /questoes/{id}`. Devolve a questão inteira: texto-base, enunciado, figura (pela rota
  de figura do professor, com as mesmas proteções do SVG), alternativas, gabarito e resolução. Também traz as
  estatísticas de uso nas turmas do alcance (D3, por questão).
- **Só professor:** as rotas são `authenticated` e passam por `turmas_da_tela()`. Sem turma no alcance, a resposta é
  403. O aluno não tem rota para isso: a API do aluno não muda, e o gabarito continua só depois de responder.
- **Tela** `/banco-de-questoes`:
  - filtros no alto e lista à esquerda; a questão aberta à direita (empilhadas em tela estreita);
  - caixas de seleção para "Montar quiz com as marcadas" (abre a criação do quiz, D4, já com as questões);
  - "Liberar este descritor" para uma turma.
- **Entradas da tela:** um link "Banco de questões" no bloco da prática da turma e no menu da página da turma. O menu
  lateral não muda (é do upstream).

## D3. Consultas consolidadas (`painel.py`)

**Validates: Requirements 3.1–3.5, 4.1–4.4, 5.1–5.4, 6.2–6.4, 9.1**

Funções puras de leitura, uma consulta SQL de agregação cada, pelo pool da prática. Recebem `turma_ids` (já
conferidos com o alcance) e um período (`7`, `30`, `90` dias ou tudo; padrão 30).

| Função | O que soma | Usada em |
|---|---|---|
| `resumo_da_turma` | alunos que praticaram, respondidas, acerto na primeira, por componente | R5.1 |
| `por_descritor` | respondidas e acerto na primeira por descritor, do mais fraco ao mais forte | R5.2, R6.2 |
| `por_semana` | acerto na primeira por semana (`date_trunc('week')`) | R5.3, R6.3 |
| `alunos_da_turma` | por aluno: última prática, respondidas, acerto | R5.4 |
| `questoes` | por questão: vezes que caiu, alunos, acerto na primeira, contagem por alternativa | R4.1–4.3, R7.4 |
| `do_aluno` | o mesmo do aluno, as tentativas (com origem) e as notas por quiz | R6 |
| `do_quiz` | participação, notas, por questão e alternativa, por descritor | R3 |
| `quizzes_da_turma` | média e participação por quiz, em ordem de data | R3.5, R6.3 |

- **Por estação (R5.2):** as estações atuais dos alunos já vêm da página da turma (`contexto.turma`). O servidor junta
  aluno → estação em Python e soma o acerto por estação. Não há consulta nova no EduTrilha.
- **"Poucas respostas" (R4.4):** questão com menos de 5 alunos distintos vem com `poucas: true`.
- **Distrator (R4.1):** a alternativa errada com mais marcações.
- **Índices:** `(turma_id, criado_em)` já existe; `(questao_id, criado_em)` e o índice único do quiz entram no DDL.
- **Desempenho:** uma turma de 40 alunos com 30 dias de prática gera poucos milhares de linhas, e as somas ficam bem
  abaixo dos 500 ms. A tarefa de medição confere, com dados sintéticos no banco local. Sem cache por enquanto: o
  professor quer ver a resposta que acabou de acontecer.
- **Visão das questões no alcance todo (R4.1):** a mesma consulta com `turma_id = any(%s)` sobre todas as turmas do
  alcance.

## D4. Quiz do professor (`quizzes.py`)

**Validates: Requirements 1.1–1.6, 2.1–2.6**

- **Criar**: `POST /turmas/{id}/quizzes {nome, componente, descritores[], quantidade, abre_em, fecha_em, questoes?}`.
  - Sem `questoes`, o sorteio pega do banco em memória as do componente e dos descritores, em três grupos:
    1. primeiro as que **ninguém da turma fez**;
    2. depois as menos feitas;
    3. empate por sorteio.

    Os assuntos ficam equilibrados: a quantidade é dividida em partes iguais entre os descritores pedidos.
  - Com `questoes` (vindas do banco de questões), usa essas questões, na ordem dada.
  - Tudo numa transação: o quiz e as linhas de `pratica_quiz_questoes`.
- **Trocar uma questão**: `POST /quizzes/{id}/trocar {posicao}` sorteia outra do mesmo descritor.
  **Sortear de novo**: `POST /quizzes/{id}/sortear`. Os dois respondem 409 se já há resposta no quiz (R1.4).
- **Encerrar, reabrir, apagar**: `POST /quizzes/{id}/encerrar`, `POST /quizzes/{id}/reabrir {fecha_em?}`,
  `DELETE /quizzes/{id}` (só sem respostas).
- **Alcance**: toda rota de quiz confere a turma do quiz contra `turmas_da_tela()`.
- **Aluno** (`api_aluno`, com a sessão `et_aluno`; a turma vem SÓ da sessão):
  - `GET /quizzes`: os abertos e os encerrados dos últimos 30 dias, com o progresso ("3 de 10") e a nota quando
    terminado.
  - `GET /quizzes/{id}/proxima`: a próxima questão não respondida, em ordem embaralhada por aluno (hash do aluno e do
    quiz, estável), no mesmo formato público da prática (sem id nem gabarito).
  - `POST /quizzes/{id}/responder {questao, alternativa}`: confere e grava a tentativa com `quiz_id`. Responde com o
    gabarito e a resolução (decisão 1). Se a questão já foi respondida, devolve 409. Fora do prazo, também 409, com a
    mensagem "Este quiz já foi encerrado.".
  - `GET /quizzes/{id}/resultado`: acertos de N e, por questão, a alternativa marcada, a certa e a resolução. Vale com
    o quiz aberto (o que já respondeu) e depois de encerrado (R2.4, R2.5).
  - Quiz de outra turma: 404.
- **A questão do quiz não depende de liberação** (R1.6): estar em `pratica_quiz_questoes` basta.

## D5. Telas do professor

**Validates: Requirements 3, 4, 5, 6, 1 (tela)**

- **Página da turma, abaixo do passo a passo:** um cartão "Acompanhamento" com três abas.
  - **Visão geral** (R5):
    - números do período: praticaram, não praticaram, respondidas, acerto;
    - barras de acerto por descritor e por estação;
    - linha da evolução semanal;
    - tabela de alunos com link para a página de cada um.
  - **Quizzes** (R1, R3.5): a lista com estado, prazo, participação e média; o botão "Novo quiz"; a comparação em
    barras.
  - **Questões** (R4): a tabela ordenável, os filtros e a questão aberta ao lado, com a contagem por alternativa.

  O seletor de período (7/30/90/tudo) vale para as abas.
- **`/turma/[id]/quiz/[quiz]`** (R3): cabeçalho com estado e prazo, os números (terminaram, em andamento, não
  começaram, média), a distribuição das notas, o acerto por questão e por descritor, e a lista de alunos. Clicar num
  aluno abre, na mesma tela, cada questão com a alternativa marcada, a certa e a resolução.
- **`/turma/[id]/aluno/[codigo]`** (R6): o `codigo` é o `ALUNO_…` que a página da turma já usa; o servidor acha o aluno
  entre os da turma. A página mostra:
  - o topo com a estação por componente;
  - os números;
  - o acerto por componente e por descritor;
  - "Por quiz" (nota em cada quiz, em ordem de data, com barras);
  - "Prática livre por semana";
  - a lista de tudo o que respondeu (data, questão, alternativa marcada, a certa, origem), paginada.
- **Gráficos sem biblioteca nova:** barras e a linha semanal em CSS/SVG simples (`acompanhamento/Barras.tsx`). A cor do
  acerto segue faixas fixas, sempre com o número escrito (a cor só reforça):
  - abaixo de 50%: vermelho;
  - de 50% a 70%: amarelo;
  - acima de 70%: verde.
- **Visual:** o mesmo da página da turma repaginada (painel sólido, cartões brancos, títulos com linha de cor).

## D6. Tela do aluno

**Validates: Requirements 2.1–2.5**

- No alto da Prática, antes das abas de componente, ficam os cartões dos quizzes abertos. Cada cartão traz o nome, o
  prazo, o progresso e o botão "Fazer" ou "Continuar"; o quiz terminado mostra "Ver resultado".
- `QuizDoAluno.tsx` reaproveita o cartão da questão da prática (enunciado, figura, alternativas, confirmar,
  resultado e resolução). No fim, aparece o resultado com a lista por questão.
- Quiz encerrado no meio do caminho: a resposta devolve 409 e a tela mostra "Este quiz já foi encerrado." com o link
  para o resultado.

## D7. Privacidade e alcance

**Validates: Requirements 8.1–8.4, 6.5**

- Todas as rotas novas do professor passam por `_turma_do_alcance` (ou pelo conjunto do alcance, nas visões
  agregadas). O aluno só alcança os quizzes da turma da sessão.
- Os nomes saem de `repositorio.alunos_da_turma` só nas respostas das rotas do professor. CPF e dado protegido não
  entram em nenhuma consulta.
- Nenhuma rota nova é ferramenta do parceiro, e nada disso entra no bloco do modelo.
- O teste de varredura da spec anterior continua: o cookie do aluno não abre nenhuma rota do professor (401/403).

## D8. Testes

**Validates: Requirements 9.1**

- **pytest, banco falso** (como `test_edutrilha_pratica.py`):
  - filtros e busca do banco de questões;
  - o aluno não alcança o banco;
  - sorteio sem repetir e preferindo as não feitas;
  - trocar e sortear de novo recusados depois da primeira resposta;
  - resposta repetida no quiz devolve 409, e o quiz encerrado também;
  - quiz de outra turma devolve 404;
  - alcance do professor nas visões (403).
- **pytest contra o banco local** (marcado, opcional na bateria): as consultas de `painel.py` com tentativas
  sintéticas, conferindo as somas e o tempo (< 500 ms com 40 alunos × 30 dias).
- **vitest:** abas do acompanhamento, barras com número escrito, quiz do aluno (progresso, 409, resultado), banco
  (filtro, abrir questão, montar quiz).

## D9. Entregas (ordem aprovada)

1. Banco de questões (D2): sem tabela nova.
2. Visões da turma e das questões com a prática livre (D3, D5 abas 1 e 3). Precisa só do índice novo em
   `pratica_tentativas`.
3. Página do aluno (D5).
4. Quiz (D1, D4, D5 aba 2 e página do quiz, D6).

Cada entrega fecha com os testes verdes e a conferência na tela, e o commit sai com o seu ok.

## Pontos que pedem ok

1. O DDL novo (2 tabelas, 1 coluna, 2 índices) no banco local agora; em produção, junto do DDL da prática, com ok.
2. Gráficos em CSS/SVG simples, sem biblioteca nova (a `chart.js` existe no projeto, mas é do upstream e mais pesada
   do que precisamos).
3. Página do banco em `/banco-de-questoes` (o upstream já tem `/space/questions`, que é o caderno de questões do
   DeepTutor; o nosso é outro).
