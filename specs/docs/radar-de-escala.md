# Radar de escala: acesso de alunos e professores

Aberto em 27/12/2026, a partir da spec `20261227-0037-pratica-do-aluno`. Hoje o Tutor é uma **prova de conceito** de
várias escolas: meta de 100 alunos praticando ao mesmo tempo e dezenas de professores. Nada aqui é para fazer agora.
É a lista do que olhar **antes** de abrir para uma rede inteira, e do que medir quando o uso crescer.

Cada item: o ponto, quem ele afeta, o sinal de que virou problema e o caminho provável.

| # | Ponto de atenção | Afeta | Sinal | Caminho provável |
|---|---|---|---|---|
| 1 | **Contas num só arquivo** (`data/system/auth/users.json`, do upstream). É lido a cada requisição autenticada (`decode_token → current_role → load_users`) e regravado inteiro a cada cadastro/login. `get_user_by_id` percorre a lista toda, e o fork o chama várias vezes por requisição (`perfil_da_conta`, `papel_da_tela`, `alcance`). | Professores e gestores (alunos da Prática ficam fora, D1) | Tempo de `/api/auth/status` subindo com o número de contas; disputa no lock de escrita em horário de pico de login | Medir com N contas sintéticas; cache em memória por `stat` do arquivo; índice id→conta; em último caso, propor ao upstream um store em SQLite |
| 2 | **Conexão nova ao Postgres a cada consulta** do fork (`psycopg.connect` em `ficha/fonte`, `banco_questoes/repositorio`, `contexto/*`). O Postgres do EduTrilha aceita **100 conexões no total** (27/12: 14 em uso), divididas com o EduTrilha: esgotar derruba os dois sistemas. A Prática já nasce com pool (spec 20261227-0037, D14). | Professores e gestores | Erro "too many connections"; latência de conexão dominando as rotas | Levar o resto do fork para o pool da Prática; pedir ao EduTrilha um limite por papel (`alter role tutor_app connection limit N`) |
| 3 | **Caches por processo** (Ficha, alcance, estação, liberações, sessão do aluno). | Todos | Mais de um processo/réplica do backend: leituras repetidas, invalidação demorada | Aceitável enquanto for 1 processo; depois, cache compartilhado ou TTL menor |
| 4 | **Um SQLite por conta** (conversas, prática, calendário do DeepTutor) e `usage.sqlite3` compartilhado. | Professores | Disco e backup crescendo por conta; travas no `usage.sqlite3` com muitos turnos simultâneos | Medir; rotação/arquivamento de conversas antigas |
| 5 | **Custo de IA por professor** (o limite real de escala do professor, não a máquina). | Professores e gestores | Cota estourando; custo mensal | Já existe a cota por professor; acompanhar no painel do administrador |
| 6 | **Gravação no calendário do professor** a cada resposta de aluno (Prática, D11). | Professores (com turmas grandes praticando) | Muitas escritas no SQLite do professor | Já agrupado a cada 60 s na Prática (D11); revisar se as turmas crescerem |
| 7 | **Banco de questões lido do Postgres a cada pedido** (hoje ~1.900 questões). | Alunos | Rotas da Prática lentas com muitas turmas | Na Prática já fica em memória (D14); o parceiro (`banco_questoes`) ainda lê do banco |
| 8 | **Entrada do aluno por código + escolha do nome**. | Alunos | Turmas grandes, nomes repetidos, código vazado | Login de aluno do EduTrilha (R2.5 da spec da Prática) |
| 9 | **Teste de carga só da Prática** (100 alunos, tarefa 26 da spec). Professores (chat, Ficha, painel) sem teste. | Professores e gestores | Abertura para muitas escolas ao mesmo tempo | Script de carga com contas sintéticas de professores contra `edutrilha_test`, metas definidas na hora |
| 10 | **Agregações do acompanhamento** (spec 20261227-0954): visão geral, questões, aluno e quiz somam `pratica_tentativas` por turma a cada abertura, sem cache. Medido em 27/12 no banco local: 40 alunos × 30 dias (~15 mil respostas) → tudo abaixo de 15 ms, exceto a visão das questões (33 ms; 171 ms na primeira, com o cache frio). | Professores | Visão das questões ou do alcance (`/alcance/questoes`, várias turmas) passando de ~300 ms | Índice por (turma_id, questao_id) já existe; depois, cache de 1–5 min por turma ou tabela de resumo diária |
| 11 | **Quiz gamificado** (spec 20261227-1343): cada resposta de quiz com modo jogo faz 3–4 leituras a mais (sequência, acerto dos colegas na questão, histórico) antes de gravar; a posição soma os pontos do quiz com cache de 10 s por processo. Medido em 27/12 (local, 40 alunos × 10 questões): responder 0,4 ms em média (máx. 7 ms); posição 2 ms com cache frio. | Alunos | Turmas grandes respondendo juntas (modo ao vivo, se vier) ou o histórico da questão ficando lento | Índice `(quiz_id, questao_id)` se preciso; cache compartilhado com mais de um processo |
| 12 | **Atividades no calendário do professor** (spec 20261227-1608): quiz e liberação viram eventos no calendário de **quem fez a ação**. Encerrar, reabrir ou apagar feito por outro professor da mesma turma não mexe no evento do primeiro. Uma gravação SQLite local por ação do professor (não do aluno). | Professores (turma com mais de um professor) | Turmas com co-docência: evento com prazo desatualizado no calendário de um deles | Mapa por (quiz → contas) e atualizar o evento de cada conta que tem a linha |

## Quando revisitar

- Antes de passar de 100 alunos praticando ao mesmo tempo, ou de ~100 professores ativos.
- Se `/api/auth/status` ou as rotas da Prática passarem de ~300 ms com frequência.
- A cada sync grande com o upstream (o item 1 é do upstream e pode mudar).
