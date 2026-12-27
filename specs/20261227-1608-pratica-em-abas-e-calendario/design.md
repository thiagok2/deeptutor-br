# Design: Prática em abas, atalho da Home e atividades no calendário

Status: aprovado em 27/12/2026 com as recomendações (prática some fora do 9º ano, evento no calendário de quem fez a ação, fuso America/Maceio). Requisitos aprovados em 27/12 com as recomendações:
1. a aba padrão é "Estações e alunos";
2. a aba da prática aparece só no 9º ano;
3. "abrir a prática" é liberar assuntos;
4. o quiz ocupa a faixa da abertura até o prazo;
5. sem lembrete.

## Visão geral

```
Home (ContextoDaConversa) ── "🎯 Quizzes da turma" ──► /turma/{id}?aba=pratica&ver=quizzes
                                                          │
TurmaPage ── abas: [Estações e alunos] [Prática no Tutor · 1 quiz aberto]
                     (padrão)            ├─ PraticaDaTurma (código, liberação, endereço)
                                         └─ Acompanhamento (geral | quizzes | questoes ← ?ver=)

api_professor: criar quiz / encerrar / reabrir / apagar / liberar
      └─► calendario_do_professor.py (adaptador, falha só no log)
               ├─ CalendarStore do DeepTutor da conta atual (get_calendar_store)
               └─ tutor.pratica_eventos (o mapa: conta, chave, dia → evento_id)
```

Nenhum arquivo do upstream muda. Não há DDL novo: `tutor.pratica_eventos` já existe (`pratica_ddl.sql`, spec
20261227-0037).

## D1. Abas da página da turma (R1)

- **Estado no endereço.** `useSearchParams` lê os parâmetros:
  - `aba`: `pratica`, ou nada para "Estações e alunos";
  - `ver`: `geral` | `quizzes` | `questoes`;
  - `novo_quiz=1`: continua aceito.

  Trocar de aba usa `router.replace` com `scroll: false`, para não somar uma entrada no histórico a cada clique. Um
  link (Home, ou `novo_quiz`) entra com `push`, como qualquer link, e por isso o botão voltar leva de volta à Home.
- **`novo_quiz=1`** equivale a `aba=pratica&ver=quizzes` com o formulário aberto (R1.7).
- **Abas acessíveis:** `role="tablist"`, e cada aba é um `role="tab"` com `aria-selected` e `aria-controls`. As setas
  ←/→ trocam de aba. Cada painel é um `role="tabpanel"`.
- **Posição:** as abas ficam logo depois do `<header>` da turma. O cartão "Escola e período letivo" vai para dentro de
  "Estações e alunos", junto das estações e dos alunos.
- **Rótulo com resumo (R1.3):** "Prática no Tutor" seguido de um chip:
  - "N quizzes abertos", quando houver;
  - senão "pronta", quando a prática estiver pronta;
  - senão nada.

  O chip vem de `professor.resumo(turmaId)`, a rota que já existe. Ela é pedida uma vez ao abrir a página, mesmo com a
  aba fechada: é barata e não carrega nada pesado.
- **Anos com prática (R1.4), decididos num ponto só, no servidor** (ajuste de 27/12: "em breve vou ampliar para mais
  anos"):
  - `repositorio.e_nono_ano` vira `repositorio.tem_pratica(turma)`, que lê a lista `ANOS_COM_PRATICA = ("9",)`. Hoje
    a lista tem só o 9º ano. As 5 chamadas de hoje (aluno e professor) passam a usar essa função.
  - A tela nunca testa o ano por conta própria. A TurmaPage usa `tem_pratica` do resumo (que hoje se chama
    `nono_ano`; o nome antigo fica junto por compatibilidade). A Home usa um campo `pratica` na turma do contexto.
  - Abrir para outro ano é mudar essa lista. Antes disso, outra spec tem de filtrar por ano o sorteio, a próxima
    questão e os descritores, porque hoje o banco tem só o 9º ano e nada filtra por ano.
  - Fora da lista, a página fica como hoje, sem abas e sem a prática. Hoje a `PraticaDaTurma` aparece em toda turma e,
    fora do 9º, só avisa que não há questões; agora ela some.
- **Painéis montados só quando abertos.** O acompanhamento não busca nada enquanto a aba das estações está aberta.
- **Sai (R1.5):** `PraticaNoTutor.tsx`, a chave `et_turma_pratica_aberta` e os testes deles. A chave que sobrar no
  navegador é ignorada.
- **Acompanhamento:** passa a receber `ver` e `aoTrocar(ver)` por props, em vez de guardar a sub-aba no próprio estado.
  A TurmaPage é quem escreve `ver` no endereço.

## D2. Atalho da Home (R2)

- Na linha da turma escolhida (`ContextoDaConversa`, nível 2: turma › estação), depois do ícone de detalhes, entra um
  `Link` "🎯 Quizzes da turma" para `/turma/{id}?aba=pratica&ver=quizzes`, com `prefetch={false}`.
- A turma tem de ter a prática (`turma.pratica`, vindo do servidor, D1).
- É só um link: nenhuma busca e nada que gaste cota.

## D3. Adaptador do calendário (R3)

Fica num arquivo novo, `deeptutor/edutrilha/pratica/calendario_do_professor.py`.

- **Qual calendário.** `get_calendar_store()` já abre o calendário da conta que está fazendo o pedido.
  - As rotas do professor rodam em `asyncio.to_thread`, que copia o contexto, e assim a conta continua a do professor.
  - Não é preciso trocar de usuário.
- **Calendário próprio.** "Prática no Tutor", na cor `#2563eb`.
  - O id dele vai em `pratica_eventos` com a chave `calendario` e o dia fixo `2000-01-01`.
  - Se o professor apagar esse calendário, a próxima atividade cria outro e troca o id guardado.
- **Chaves no mapa** (`conta`, `chave`, `dia`, `evento_id`):
  - quiz: `quiz:{quiz_id}`, com o dia da abertura;
  - liberação: `liberacao:{turma_id}`, com o dia de hoje no fuso `America/Maceio`.
- **Funções.** Cada uma engole qualquer erro com `logger.warning("calendario: …")`, sem nome e sem conteúdo (R3.6).
  - `quiz_criado(quiz, turma_nome, n_questoes)` cria um evento com hora, de `abre_em` até `fecha_em`, em UTC:
    - título `Quiz: {nome} · {turma}` (até 200 caracteres);
    - notas: o componente, "N questões", o prazo e o link `/turma/{id}/quiz/{qid}`;
    - `tzid="America/Maceio"` e `reminders=[]`.
  - `quiz_mudou(quiz)` serve para encerrar e reabrir. Ela muda `end` para `encerrado_em` ou para o novo `fecha_em`.
    Se o fim ficar antes do início, como num quiz encerrado antes de abrir, `end` vira `start + 1 min`.
  - `quiz_apagado(quiz_id)` apaga o evento e a linha do mapa.
  - `liberado(turma_id, turma_nome, texto)`:
    - no primeiro registro do dia, cria um evento de dia inteiro (`start=dia`, `end=dia+1`), com o título
      `Prática liberada · {turma}` e o texto nas notas;
    - nos seguintes, junta uma linha às notas, sem repetir linha igual (R3.4).
- **Evento apagado pelo professor (R3.5).** O `update` e o `delete` do store levantam `KeyError`. Nesse caso:
  - a linha do mapa fica, com um marcador: `evento_id = 'apagado:<id antigo>'`;
  - nada é recriado, nem no mesmo dia (liberação) nem no mesmo quiz.
- **Só a conta atual.** O evento fica no calendário de quem criou o quiz ou liberou.
  - Se outro professor da mesma turma encerra ou apaga o quiz, o mapa não tem linha com a conta dele, e o evento do
    primeiro professor fica como estava.
  - Isto vai para `radar-de-escala.md` como limite conhecido. Turma com dois professores é rara hoje.
- **Quem chama** (`api_professor.py`, dentro do `montar`/`criar`, depois da gravação no banco ter dado certo):
  - `criar_quiz` chama `quiz_criado`;
  - `encerrar` e `reabrir` chamam `quiz_mudou`, com o quiz relido;
  - `apagar` chama `quiz_apagado`;
  - `liberar` chama `liberado` só quando algo foi de fato liberado (`liberados` não vazio, ou o "todos" novo).
- **Texto da liberação.** Usa `COMPONENTES`:
  - "Matemática: D28, D30";
  - "Matemática: todos os assuntos";
  - "por estação" quando a liberação for por estação.
- **Custo.** É uma gravação SQLite local de poucos ms, mais uma consulta ao mapa, na mesma thread da rota. O aluno não
  passa por aqui (R3.8).

## D4. Correção das pílulas (R4)

Em `PraticaDaTurma`, com `todosLiberados`:
- cada pílula aparece com ✓, `aria-pressed` verdadeiro, desabilitada e com o título "Já incluído em todos os assuntos";
- `marcados` é ignorado;
- o botão "Liberar N assuntos" dá lugar à frase do R4.2.

## D5. Privacidade e falhas

- No calendário vão só o nome da turma, o nome do quiz, o componente, os descritores e os links. Nenhum aluno.
- O calendário fora do ar, sem disco ou com dados que não validam não impede o quiz nem a liberação (R3.6). O teste
  cobre isso com um store que levanta exceção.
- Nada vai ao modelo.

## D6. Testes

- **pytest** (`tests/multi_user/test_edutrilha_calendario_professor.py`), com o `CalendarStore` de verdade num
  diretório temporário e o mapa falso em memória:
  - criar o quiz cria o calendário e o evento com as horas certas;
  - encerrar encurta o evento, e reabrir estende;
  - apagar o quiz apaga o evento;
  - duas liberações no dia dão um evento só, com as duas linhas;
  - evento apagado pelo professor não é recriado;
  - calendário apagado: o próximo é criado de novo;
  - o store com erro não muda a resposta da rota (200);
  - nenhum nome de aluno nas notas.
- **vitest:**
  - as abas e o `?aba` / `?ver` (lidos e escritos);
  - `novo_quiz=1`;
  - fora do 9º ano não há abas;
  - o chip do resumo;
  - o botão da Home, que aparece só no 9º ano;
  - as pílulas com "todos" liberado.
- **Contrato com o upstream:** o teste do adaptador quebra se `CalendarStore`, `EventInput` ou `EventPatchRequest`
  mudarem num sync.

## Ordem de entrega

1. **Abas na turma e atalho da Home** (D1, D2), com a correção das pílulas (D4).
2. **Calendário** (D3).

Commits por entrega, com ok.

## Pontos que pedem ok

1. **Fora dos anos com prática, a prática some da página da turma** (D1). A lista de anos fica no servidor; hoje é só
   o 9º. Hoje ela aparece e só avisa que não há questões.
2. **O evento fica no calendário de quem fez a ação** (D3). Com dois professores na turma, o encerramento feito pelo
   outro não muda o evento do primeiro.
3. **O fuso dos eventos é `America/Maceio`** (D3), porque o servidor não sabe o fuso do navegador. Isso só pesa em
   evento que se repete, e estes não se repetem.
