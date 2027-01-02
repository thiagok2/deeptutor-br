# Tasks: Prática do aluno sem IA, ligada ao EduTrilha

v3.1 (27/12/2026): caminho "misto" (aproveitar o DeepTutor sem abrir o chat ao aluno), escala de POC (várias escolas, 100
alunos simultâneos, radar em `specs/docs/radar-de-escala.md`) e merge com o upstream.
Tarefas da v2 aprovadas; as mudanças da v3 aguardam ok.

Status (27/12, fim do dia): **entrada e resolução de questões prontas** — feitas 1, 3, 4–9, 12–16 (sem `/calendario`,
"Revisar" e "Meus erros"), 21–23, 25 e 27; 24 em parte (código e liberações; falta a tabela de 30 dias e "Trazer para
meu banco"). DDL aplicado só no banco **local** `edutrilha` (prod: tarefa 2, com ok). Ponta a ponta local ok (entrar,
escolher, próxima, responder, pular, sair, 401 após desativar). pytest 453, vitest 216, tsc limpo. Nada commitado.
Faltam: 2, 10, 11, 17–20, 24 (resto), 26, 28, 29 e 34 (carga com a sessão única). v4 feita: sessão única + aviso (30, 32, 33; tabela só no banco local; pytest 458, vitest 218); 31 PIN adiada. Decidido: chave da sessão derivada do segredo do DeepTutor (sem
`EDUTRILHA_ALUNO_SEGREDO`); sem sync com o upstream agora; sem "ver como aluno"; sem CPF na tela.

## Regras de caminho (POC, merge com o upstream)

- **Aluno não é conta do DeepTutor:** sessão própria do fork (`et_aluno`), dados só no Postgres. Nada no `users.json`,
  nada no disco por aluno.
- **Banco:** esquema `tutor` do Postgres do EduTrilha: `pratica_codigos`, `pratica_liberacoes`, `pratica_tentativas`,
  `pratica_revisoes`, `pratica_eventos`. Leitura do EduTrilha só por `tutor_leitura.*`. **Desenvolvimento = produção.**
- **DeepTutor usado por import, nunca copiado nem alterado:** agendador, calendário, importação e componentes de tela,
  cada um atrás de um adaptador do fork com teste de contrato.
- **Arquivos do upstream tocados (só 2)**, cada um com teste e linha em `specs/docs/como-estender-o-fork.md`:
  1. `deeptutor/modules/manifests/server.json`: rotas `/api/edutrilha/aluno` e `/api/edutrilha/pratica`
     (`router_index.json` regerado pelo script).
  2. `web/lib/proxy-policy.ts`: `/aluno` sem login do DeepTutor, na linha do fork que já existe.
- Texto de tela em `web/overlays/pt-BR.json` quando passar por `t()`.

## Banco

- [x] 1. `pratica_ddl.sql`: cinco tabelas (D3, D11, D12), idempotente, só `estudante_id` (sem nome).
  - _Requirements: 2.2, 2.4, 5.1, 6.1, 6.2, 9.3, 10.5_
- [x] 2. (27/12: feito; deploy sha-67cf1b9) **Aplicar o DDL** no banco do EduTrilha (= produção), com ok no momento; conferir as 5 tabelas vazias. Aplicar
  também no `edutrilha_test` local (testes e carga).
  - _Requirements: 5.1_

## Servidor: base

- [x] 3. Perfil ALUNO como defesa extra (`papel.py`, `politica_docente.py`; `allowed_surfaces: ["pratica"]`). 22 testes.
  - _Requirements: 1.5_
- [x] 4. `pratica/banco.py`: pool do fork com limite (padrão 8, `EDUTRILHA_PRATICA_CONEXOES`), espera de 2 s e descarte de
  conexão quebrada, sem dependência nova; `pratica/questoes.py`: banco em memória com recarga a cada 10 min (D14).
  - _Requirements: 12.2_
- [x] 5. `pratica/sessao.py`: cookie `et_aluno` assinado (HMAC com chave derivada do segredo do DeepTutor, 8 h), conferência com cache de
  60 s do código; dependência FastAPI `aluno_da_sessao` (D1).
  - _Requirements: 1.1, 2.4_
- [x] 6. Testes: cookie adulterado/vencido/de código desativado → 401; sem segredo, entrada desligada.
  - _Requirements: 1.1, 2.4_

## Servidor: entrada

- [x] 7. `pratica/codigos.py` e rotas do professor `/turmas/{id}/codigo` (gerar, ver, desativar; alcance; 9º ano) (D4).
  - _Requirements: 2.2, 2.4_
- [x] 8. Rotas do aluno `POST /entrar`, `/entrar/escolher`, `/sair`, com `Throttle` e resposta genérica (D4).
  - _Requirements: 2.1–2.3_
- [x] 9. Duas entradas no manifesto (`api_aluno` public, `api_professor` authenticated), `router_index.json` regerado,
  linha em `como-estender-o-fork.md`; **teste de varredura** só com `et_aluno` (D2).
  - _Requirements: 1.1, 1.3, 8.1, 8.4_

## Servidor: prática

- [ ] 10. `pratica/estacao.py` (estação, próxima, níveis; cache 5 min) (D5).
  - _Requirements: 3.1, 3.2, 3.4, 3.5_
- [ ] 11. `pratica/revisao.py`: adaptador do agendador do DeepTutor (`schedule`), nota pela resposta; teste de contrato
  (D12).
  - _Requirements: 10.1, 10.2, 8.1a_
- [x] 12. `pratica/ordem.py` (função pura, com revisões vencidas antes) e testes (D5).
  - _Requirements: 3.3, 3.4, 4.4, 10.4_
- [x] 13. `pratica/resolucao.py` + conferência nas 1.856 questões (lista das estranhas nesta pasta) (D6).
  - _Requirements: 4.3_
- [x] 14. `pratica/repositorio.py`: liberações, tentativa + revisão numa transação, "Revisar", "Meus erros", resumos do
  aluno e da turma (30 dias), calendário do mês do aluno (D3, D6, D7, D11, D12).
  - _Requirements: 4.1, 5.1–5.3, 6.1–6.3, 9.1, 9.2, 10.3, 10.5_
- [x] 15. Rotas do aluno (`/inicio`, `/proxima` com `modo`, `/descritores`, `/responder`, `/calendario`) e do professor
  (`/liberacoes`, `/resumo`) (D6, D7).
  - _Requirements: 3.2, 4.1–4.5, 5.2, 5.3, 6.1, 6.2, 9.2, 10.3_
- [x] 16. Testes da API: nada de gabarito/resolução/nível/id antes de responder; turma só da sessão; A não vê B;
  `primeira`; revisão volta antes quando erra; resumo de 30 dias.
  - _Requirements: 4.2, 4.4, 5.1–5.4, 6.3, 10.1–10.4, 8.4_

## Servidor: professor e parceiro

- [ ] 17. Ação `pratica` em `banco_questoes/ferramenta.py` e resumo opcional no bloco do contexto; testes (sem nome,
  alcance, sem inventar, limite) (D8).
  - _Requirements: 7.1–7.5_
- [ ] 18. Linha nas almas dos parceiros do professor, local (publicar em prod: à parte, com ok).
  - _Requirements: 7.5_
- [ ] 19. `pratica/calendario.py`: adaptador do `CalendarStore` só para o professor, agrupado a cada 60 s, mapa em
  `pratica_eventos`; testes de contrato e de agrupamento (D11).
  - _Requirements: 9.3–9.5, 8.1a_
- [ ] 20. `pratica/meu_banco.py` + `POST /meu-banco`: adaptador da importação do DeepTutor (`normalize_question`,
  `stage_import`, `commit_import`), sem duplicar, figura avisada; testes de contrato (D13).
  - _Requirements: 11.1–11.5, 8.1a_

## Web

- [x] 21. `proxy-policy.ts`: `/aluno` sem login do DeepTutor (linha do fork existente) + teste; registrar em
  `como-estender-o-fork.md`.
  - _Requirements: 1.2, 8.1_
- [x] 22. `web/app/(publico)/aluno/page.tsx` + `features/edutrilha/pratica/EntrarAluno.tsx` (código → nomes → entra).
  - _Requirements: 2.2, 2.3_
- [x] 23. `web/app/(publico)/aluno/pratica/page.tsx`: estações, abas Praticar / Revisar / Meus erros / Meu calendário /
  Meu resumo, questão com figura saneada, resolução, "Sair"; componentes do DeepTutor por import quando servirem.
  - _Requirements: 3.2, 4.1–4.5, 5.2, 9.2, 10.3_
- [ ] 24. Página da turma: bloco "Prática dos alunos" (código, liberações, tabela de 30 dias, "Trazer para meu banco").
  - _Requirements: 5.3, 6.1, 6.2, 11.1_
- [x] 25. Testes web: entrada, abas, nada de gabarito antes de confirmar, tela vazia, bloco do professor.
  - _Requirements: 1.2, 4.2, 4.5, 5.3_

## Escala e fechamento

- [ ] 26. `carga.py` nesta pasta, contra `edutrilha_test`: ~2.000 alunos sintéticos, **100 respondendo ao mesmo tempo**;
  p50/p95 das rotas do aluno, `/api/auth/status` de um professor durante a carga e máximo de conexões abertas (no limite
  do pool). Meta: p95 < 300 ms (D14).
  - _Requirements: 12.2_
- [x] 26a. Radar de escala para alunos e professores em `specs/docs/radar-de-escala.md` (fora do escopo, para crescer).
  - _Requirements: 12.3, 12.4_
- [x] 27. pytest (edutrilha), vitest (edutrilha), tsc.
- [ ] 28. Conferência local com aluno de demonstração (9º ano de Maceió): professor gera código e libera; aluno entra,
  pratica, revisa, vê erros e calendário; qualquer rota do DeepTutor recusa; parceiro responde "quem praticou";
  professor traz questões para o Praticar e vê o calendário; desativar código derruba o aluno.
- [x] 29. (27/12: feito; deploy sha-67cf1b9) Commit (com ok do Thiago).

## v4: sessão única e aviso de entrada duplicada (D15, R13.5–13.6) — feita 27/12 (30, 32, 33); PIN adiado

- [x] 30. DDL: `pratica_sessoes` em `pratica_ddl.sql`; aplicar no banco **local**; conferir as 6
  tabelas. (Produção continua na tarefa 2, com ok.)
  - _Requirements: 13.1, 13.4, 13.5_
- [ ] 31. **(adiada, fora do primeiro teste)** `pratica/pins.py` (gerar sem sequências óbvias, hash HMAC, conferir em tempo constante, trava 5 erros/15 min)
  e rotas do professor `POST /turmas/{id}/pins` e `/pins/{chave}`; `GET /turmas/{id}` com "tem PIN", "travado" e
  `duplicadas_7d`. Testes: PIN nunca aparece depois de gerado; refazer invalida o anterior; alcance do professor.
  - _Requirements: 13.1–13.4, 13.6_
- [x] 32. Sessão única: `abrir_sessao` (encerra a anterior e cria outra numa transação), campo `s` no cookie, conferência
  com cache de 15 s, `/sair` e desativar código encerram; 401 com `motivo`. Testes: segunda entrada derruba a primeira;
  cookie sem `s` → 401; concorrência de duas entradas ao mesmo tempo deixa uma só ativa.
  - _Requirements: 13.5, 13.7_
- [x] 33. Web: mensagem "outra entrada" ao aluno; no bloco da turma, selo de entrada duplicada (7 dias); `GET
  /turmas/{id}` com `duplicadas_7d`. Testes web. (PIN na entrada e "Gerar PINs": com a 31, adiados.)
  - _Requirements: 13.5, 13.6_
- [ ] 34. Carga (tarefa 26) passa a incluir a conferência da sessão; ponta a ponta local de novo (feito 27/12: dois aparelhos, 401 `outra_entrada`, desativar → `codigo`).
  - _Requirements: 12.2, 13.5_
