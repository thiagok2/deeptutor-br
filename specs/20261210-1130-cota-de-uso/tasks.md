# Implementation Plan: cota de uso do professor

> Status em 10/12/2026: **rascunho para aprovação** (requirements v2, design v1). Nada foi alterado no código.
> - Decisões de 10/12/2026: janela desde a primeira mensagem; semana renova segunda 00:00; valores iniciais largos e medidos por uma semana; gestor de rede vê tudo; lote local publicado antes (a confirmar).
- Antes de começar: decidir se o lote "Edu / contexto simples / diagramas" (hoje só na máquina local, sem commit) é publicado antes.
> - **Regra de ouro (10/12/2026, pedido do Thiago): na dúvida, deixa usar.** Falha de medição, estado ou configuração nunca bloqueia; é melhor deixar uso sem registro do que impedir a ferramenta. `ativa` começa `false`.
> - Progresso 10/12/2026: tarefas 0.2 e 1.x prontas (núcleo em `deeptutor/edutrilha/cota/`, testes em `tests/multi_user/test_edutrilha_cota_regras.py`); estado em JSON atrás de interface, para trocar pelo `tutor.cota_estado`. Tarefas 2.1, 2.2 e 2.4 prontas (bloqueio com falha aberta, cota desligada por padrão). 2.3 pronta (rotas classificadas, teste que só avisa sobre rota nova, nunca falha), 3.1 a 3.4 prontas (API em `server.json`, gestor escolar só quando a Ficha existir). Falta 2.5 e 3.0 (gravar `tutor.uso`, depende do banco `tutor`; a cota lê o `usage.sqlite3` enquanto isso). Tela da equipe pronta (5.1, 5.2 com Zerar; "Dar mais" existe na API e falta na tela). Nada publicado.
> - Tela do professor pronta (4.1 a 4.4: `useCota`, `MedidorDeCota`, modal, ligação de uma linha no `ChatComposer`). Decisão: a caixa de mensagem NÃO é desativada pela tela (o servidor barra com texto amigável); assim um erro do medidor nunca impede escrever.
> - Publicação só com confirmação do Thiago. Branch sugerida: `custom/cota-de-uso`.

## Overview

Primeiro **entender e medir** (Fase 0), depois o **núcleo puro e testado**, o
**bloqueio no servidor**, e só então as telas. O servidor vem antes da tela:
um medidor bonito sem bloqueio não protege o custo. Os recursos guardados
(Criar, ideias do modelo, voz) só voltam no fim, com a cota ativa e medida.

## Tasks

- [ ] 0. Preparação e mapa de gasto
  - [ ] 0.1 Branch `custom/cota-de-uso` a partir da `develop`; rodar os testes do multiusuário e da web e anotar a partida (falha antiga: `sidebar-lazy-history`)
  - [x] 0.2 Mapear **todas** as entradas que chamam o modelo e classificar cada uma: passa por `apply_learning_policy`, é inalcançável ao professor (`allowed_surfaces`), ou precisa de `verificar_turno`
    - Co-Writer, leitura, quizzes, vídeo, áudio, sugestões do dashboard, resumo/título automáticos, memória
  - Achados da 0.2 (10/12/2026): (a) os WebSockets do upstream (`/ws/questions/generate|mimic`, livros, parceiros, progresso de bases) **não passavam pela trava de superfície**; hoje a conta guiada só abre `WS_DA_CONTA_GUIADA` (`politica_docente.py`). (b) Gastam fora do chat: `mastery_path.generate_from_notebook` (`complete()`), resumos de caderno (`/api/notebooks/actions/add-record*`), geração de questões. (c) Recursos hoje desligados ao professor **voltam sob a cota**: cada um entra pela lista de superfícies/WebSockets e por `verificar_turno`, um por vez (tarefa 8).
  - [ ] 0.3 Ver se a camada de chamada ao modelo (`usage_frame`/fábrica de LLM) oferece **um** ponto para a segunda trava
  - [ ] 0.4 Ler um manifesto de `deeptutor/modules/manifests/` e confirmar que um `edutrilha.json` novo basta para montar as rotas
  - [ ] 0.4b Decidido: tudo em `tutor.*` (design §12). Achar o ponto onde o upstream grava o registro de uso, para gravar `tutor.uso` junto
  - [ ] 0.5 Medir o uso real de hoje (conversa curta, longa, com anexo) no registro de uso e anotar os números que embasam os limites iniciais

- [ ] 1. Núcleo puro (`deeptutor/edutrilha/cota/`)
  - [x] 1.1 `config.py`: ler `cota.json` com padrões de exemplo, validação e cache de 30 s; `ativa: false` vira "tudo livre"
  - [x] 1.2 `regras.py`: função `estado(...)` (janela, semana, extra, bloqueio, motivo, renovação, perguntas estimadas) sem acesso a disco
    - Testes: abrir janela, fim da janela, virada da semana (segunda 00:00 Maceió), extra com prazo, bloqueio por um e por dois limites, admin livre
  - [x] 1.3 `medicao.py`: soma de UU do registro de uso entre dois instantes, com os pesos; estimativa por caracteres quando faltar token
    - Testes com um registro de uso criado no teste; chamada sem token nunca conta zero
  - [x] 1.4 `estado.py`: estado por conta em JSON, escrita atômica com trava; leitura tolerante (arquivo ausente ou quebrado cria vazio e registra)
  - [x] 1.5 Zerar sem apagar: `zerar(conta, alvo, por_quem)` grava o marcador e a auditoria; teste prova que o registro de uso fica intacto

- [ ] 2. Bloqueio no servidor
  - [x] 2.1 `verificar_turno(payload)`: usa 1.2 a 1.4, abre janela quando preciso, aplica o teto por mensagem, levanta `PermissionError` com texto amigável (qual limite, quando renova, o que ainda funciona)
  - [x] 2.2 Ligação de uma linha em `apply_learning_policy` (`learning_access.py`), registrada em `como-estender-o-fork.md` com teste que falha se um sync a apagar
  - [x] 2.3 Rotas classificadas em 0.2 que precisem: chamar `verificar_turno`; teste que percorre as rotas e **avisa** (não falha: não pode travar o sync do upstream) sobre rota nova não classificada (Req. 5.3)
  - [x] 2.4 Falha aberta: erro inesperado na cota registra e deixa passar (nunca derruba o chat); teste simulando disco quebrado
  - [ ] 2.5 Teste de ponta a ponta: professor com limite pequeno envia mensagens até bloquear; a resposta em andamento termina; admin nunca bloqueia

- [ ] 3. API
  - [ ] 3.0 Gravar `tutor.uso` ao fim de cada chamada (em segundo plano, com fila local se o banco cair)
  - [x] 3.1 `api.py` + `edutrilha.json` no catálogo de módulos: `GET /api/edutrilha/cota` (própria conta, com consumo da última resposta e avisos pendentes)
  - [x] 3.2 `GET /equipe`, `POST /{id}/zerar`, `POST /{id}/extra`, `GET /historico` com permissão no servidor (admin e gestor de rede veem tudo; gestor escolar só a própria escola; sem Ficha só o admin)
  - [x] 3.3 Zerar e extra gravam no log de auditoria do multiusuário
  - [x] 3.4 Regerar `router_index.json` e contratos (`build_router_index.py`, `contracts:generate`); testes de permissão: professor não lista nem zera

- [ ] 4. Tela do professor
  - [x] 4.1 `web/features/edutrilha/cota/`: hook `useCota()` (atualiza ao fim de cada resposta e a cada 60 s; status desconhecido não dispara nada que gaste)
  - [x] 4.2 `MedidorDeCota`: resumo no compositor e painel aberto com os dois limites, perguntas estimadas, renovação, consumo da última resposta e as duas frases de ajuda (design §8)
  - [ ] 4.3 Aviso de 80% (uma vez por período) e estado bloqueado: caixa desativada com motivo e hora; histórico continua legível
  - [x] 4.3b Modal "Como usar melhor" com as dicas do design §8, a linha "esta resposta pesou por…" e abertura pelo aviso, pela tela de limite e pelo medidor; contagem de aberturas para o admin
  - [x] 4.4 Uma linha no `ChatComposer.tsx`; renomear o rótulo do medidor de contexto para "Memória da conversa"; textos no overlay
  - [x] 4.5 Testes: sem tokens e sem modelo na tela; 80%; 100%; admin não vê o medidor (e vê na prévia, sem limite)

- [ ] 5. Tela da equipe
  - [x] 5.1 Rota nova `/equipe` e item de menu para admin e gestores; tabela com uso, última atividade e estado; ordenar e filtrar
  - [x] 5.2 Ações **Zerar** (janela, semana, ambas, com confirmação em duas etapas) e **Dar mais** (admin); histórico para o admin
  - [ ] 5.3 Filtro por escola quando a Ficha existir (spec `20261210-1200-ficha-do-professor`); até lá, só o admin
  - [x] 5.4 Testes de tela e de permissão (gestor escolar não alcança outra escola)

- [ ] 6. Conferência local e medição
  - [ ] 6.1 Rodar tudo (backend multiusuário, web, `tsc`, `architecture:check`, contratos) e anotar
  - [ ] 6.2 Ensaio com modelo real e limites pequenos: bloqueio, renovação, zerar, extra
  - [ ] 6.3 Registrar os arquivos do upstream tocados em `como-estender-o-fork.md`

- [ ] 7. Publicação e medição de uma semana
  - [ ] 7.1 Com confirmação do Thiago: commit, push, imagem, reinício no Coolify; criar `cota.json` no volume a partir de `cota.exemplo.json` (desta pasta: `ativa: true`, janela 1.000.000 UU e semana 8.000.000 UU, ~80 perguntas por janela)
  - [ ] 7.2 Conferir na nuvem com uma conta de professor: medidor, bloqueio com limite temporário, zerar pelo admin
  - [ ] 7.3 Uma semana de uso real; com os números, fixar os limites (Pergunta 3)

- [ ] 8. Devolver recursos sob a cota (um por vez, cada um com seu teste e sua conferência)
  - [ ] 8.1 **Criar** (diagramas) para o professor, com o teto por mensagem e a cota
  - [ ] 8.2 Ideias do modelo na Home (hoje 30 frases fixas)
  - [ ] 8.3 Voz, só para professores com necessidade (depende de um sinal de acessibilidade vindo do EduTrilha ou de um marcador do admin)
  - [ ] 8.4 Cada liberação: atualizar `home-guiada.ts`, `politica_docente.py`, a tabela do design da home guiada e o teste da lista

## Dependências entre tarefas

0 → 1 → 2 → 3 → (4, 5 em paralelo) → 6 → 7 → 8. A tarefa 5.3 espera a spec da Ficha;
todo o resto não depende dela.
