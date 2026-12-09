# Implementation Plan: home guiada do EduTrilha Tutor

> Status em 09/12/2026: **publicado em produção** (commit `7c501a507`, imagem `sha-7c501a5`). Falta só a conferência na nuvem com uma conta de professor (7.3).
> - Backend: 542 testes do multiusuário passam. Web: 1840 passam e 1 falha antiga (`sidebar-lazy-history`, que não é nossa); `tsc`, contratos e `architecture:check` limpos; lint só com avisos de texto literal (o fork é só em português).
> - Nada commitado; branch `custom/home-guiada`. Publicação só com confirmação do Thiago.

## Overview

Primeiro o **risco** (a política docente no servidor e o anexo), depois a lista
única do fork, as ligações no upstream, a prévia e a conferência. O servidor
vem antes da tela: esconder um botão sem bloquear o custo não resolve o
Requisito 4. Cada tarefa de código leva os testes dela. Nada é commitado nem
publicado sem confirmação do Thiago.

## Tasks

- [x] 0. Preparação
  - [x] 0.1 Criar a branch `custom/home-guiada` a partir da `develop`
    - Confirmar antes de versionar as specs que hoje estão fora do git
  - [x] 0.2 Rodar os testes do chat, da personalização da página e do multiusuário e anotar o resultado de partida
    - Falhas que já existem (por exemplo `sidebar-lazy-history`) ficam anotadas e fora do escopo

- [x] 1. Provar a política docente (o risco) — feito em 09/12/2026, ver design §5
  - [x] 1.1 Ensaio no backend: conta com política docente
    - **Resultado:** o molde infantil do upstream não serve (sem Perguntas, persona socrática travada, validação ao ler). Caminho novo: política do fork + uma ligação de uma linha em `learning_access.py`. 4 testes passam; falta só o ensaio de ponta a ponta com modelo real (6.2)
    - Conferir que **anexar arquivo na conversa** continua funcionando (o modelo infantil só proíbe upload de material de leitura)
    - Conferir que o docente **tem um modelo** para responder: sem `models.llm` concedido na conta, o servidor não oferece nenhum (achado da revisão)
    - Conferir o efeito de **não travar a persona** (`locked_persona` vazio)
    - Conferir que **Perguntas** e **Trilha de domínio** rodam sem ferramentas e sem base de conhecimento
    - Se algum falhar, parar e voltar ao Thiago antes de seguir: muda a lista de modos
    - _Requirements: 1.2, 4.1_
  - [x] 1.2 Levantar a lista real de modos devolvida pelo servidor e fixar com o Thiago quais o Professor vê
    - Feito: `chat`, `deep_question` (gerar questões) e `mastery_path` (trilha); os outros 8 ficam guardados (design §Modos)
    - _Requirements: decisão aberta 2_

- [x] 2. Política docente no servidor (`deeptutor/edutrilha/politica_docente.py`)
  - [x] 2.0 Ligação no upstream: `learning_policy_for_user` consulta o fork para conta vinculada que não é administradora
    - Uma linha, registrada em `como-estender-o-fork.md`, com teste que falha se um sync a apagar
    - Partir de `tests/multi_user/test_edutrilha_politica_docente_ensaio.py`
  - [x] 2.1 Definir a política docente
    - `allowed_capabilities` = modos escolhidos (nomes internos: `chat`, `deep_question`, `mastery_path`; confirmar na 1.2), persona vazia, sem faixa etária; ferramentas, busca na web, base de conhecimento e parceiros vazios
    - Anexo permitido; persona livre; **concessão do modelo ativo do Administrador** (`models.llm`), refeita a cada login
    - Testes: o servidor recusa busca na web, modo fora da lista e escolha de modelo
    - _Requirements: 4.1, 4.2_
  - [x] 2.2 Bloquear voz (STT e TTS) para a conta docente
    - Rotas de voz ficam fora das liberadas para essa política; resposta de recusa clara (403), não erro
    - Teste: 403 para docente, 200 para Administrador
    - _Requirements: 4.1, 4.2_
  - [x] 2.3 Gravar a política ao vincular a conta
    - Em `deeptutor/edutrilha/auth.py`, ao criar ou atualizar `edu_<id>`, gravar o arquivo de permissões da conta
    - Contas vinculadas já existentes recebem a política no próximo login
    - Administrador do EduTrilha (que vira administrador do Tutor) **não** recebe política
    - Testes: criação, atualização no login, administrador sem política
    - _Requirements: 2.1, 4.1_
  - [x] 2.4 Registrar em `como-estender-o-fork.md` e rodar `tests/multi_user`

- [x] 2b. Guardar o perfil do EduTrilha (para docente e gestores poderem divergir depois)
  - [x] 2b.1 `Person` ganha `perfil`; `link_account` grava `edutrilha_role` e atualiza a cada login
    - Testes: os quatro papéis são gravados; troca de papel no EduTrilha reflete no login seguinte
  - [x] 2b.2 `politica_docente.py`: tabela `POLITICA_POR_PERFIL` (docente, gestor escolar e gestor da rede iguais hoje)
    - Conta sem perfil gravado usa a política do docente, nunca a do administrador
    - Teste: cada perfil recebe a política da tabela; mudar uma linha da tabela muda só aquele perfil
  - [x] 2b.3 `/api/auth/status` devolve `perfil` (contrato e `router_index.json` regenerados pelos scripts, não à mão)
  - _Requirements: 1.1, 3.1_

- [x] 3. Lista de liberação e ideias (frontend, módulo do fork)
  - [x] 3.1 `web/features/edutrilha/home-guiada.ts`
    - `LISTA_DE_LIBERACAO` (controles, atalhos, menu do **+**, modos, ideias), tabela `POR_PERFIL` (os três perfis iguais hoje) e `telaDoProfessor(base, { isAdmin, perfil, previa })`
    - Administrador sem prévia recebe `base` **idêntico**
    - Testes: Professor ignora o que salvou; Administrador inalterado; cada item da lista
    - _Requirements: 1.1, 2.1, 3.1, 3.3_
  - [x] 3.2 `web/features/edutrilha/ideias.ts`
    - As 30 frases do anexo da spec; sorteio sem repetir a anterior; nenhuma chamada de rede
    - Testes: não chama `fetch`; todas as frases são não vazias e em português
    - _Requirements: 5.2_
  - [x] 3.3 Pedidos prontos dos atalhos **Explicar, Planejar e Praticar** reescritos para professor
    - Pelo `starters` da personalização; o Thiago revisa o texto
    - _Requirements: 5.1_

- [x] 3b. Estações de exemplo (do que o Thiago pediu em 09/12/2026)
  - [x] 3b.1 `contexto-professor.ts`: 4 estações com habilidades oficiais das matrizes do Saeb (pasta `drive`) e `pedidoDaEstacao`
  - [x] 3b.2 Os atalhos Explicar, Planejar e Praticar partem das estações; sem estações, usam os exemplos
  - [x] 3b.2b Cada pedido cita o nível do aluno (insuficiente, básico, proficiente, avançado) e orienta de acordo; menu **Modo** escondido para o professor
  - [ ] 3b.3 (depois, fora desta entrega) Receber as turmas e estações do professor do EduTrilha: troca só `obterEstacoes`
  - _Requirements: 6_

- [x] 4. Ligações no upstream (uma linha cada, cada uma com teste)
  - [x] 4.1 `PageCustomizationContext.tsx`: entregar o valor por `telaDoProfessor`
  - [x] 4.2 `ChatComposer.tsx`: esconder o seletor de modelo e filtrar o menu do **+** pelos `menuMais`
  - [x] 4.3 `StarterSuggestions.tsx`: filtrar os grupos e trocar a fonte das Ideias pela lista fixa
  - [x] 4.4 Teste que confere as quatro ligações (falha se um sync com o upstream apagar uma)
  - [x] 4.5 Registrar as ligações em `como-estender-o-fork.md` e no `SYNC_UPSTREAM_BR.md`
  - _Requirements: 1.1, 1.3, 3.3, 5.3_

- [x] 5. Prévia para o Administrador
  - [x] 5.1 Item **"Ver como professor"** no menu do usuário (`ProfileLink.tsx`), só para `is_admin`
    - Chave `edutrilha:previa-professor` no navegador, desligada por padrão
  - [x] 5.2 Faixa discreta "Você está vendo como professor · Voltar" enquanto a prévia estiver ligada
    - A prévia só muda a apresentação; o servidor continua tratando a pessoa como Administrador
  - [x] 5.3 Testes: só aparece para Administrador; liga e desliga; a faixa some ao voltar
  - _Requirements: 2.2_

- [x] 6. Conferência
  - [x] 6.1 Rodar `tsc`, lint, testes do web e testes do backend; comparar com o resultado de partida (0.2)
  - [x] 6.2 Ensaio local com duas contas: Administrador (tudo como hoje) e uma conta docente (Home guiada)
    - Conferir: sem microfone, sem ícone de modelo, **+** só com anexar, três atalhos, ideias fixas, nada que leve a tela vazia
    - Conferir no servidor: voz, busca na web e modo guardado recusados para o docente
  - [x] 6.3 O Thiago confere a tela e aprova (ou pede ajustes, como na identidade visual)
  - _Requirements: 1.4, 2.1, 4.1_

- [ ] 7. Publicação (só com confirmação do Thiago)
  - **Passos que existem só na nuvem** (a lista que o Thiago pediu para lembrar):
    - O build do GitHub Actions precisa terminar antes do reinício (o serviço baixa o `latest`)
    - **Reiniciar** o serviço no Coolify; o `auth.json`, o catálogo de modelos e as contas ficam no volume
    - O modelo ativo do Administrador precisa estar **configurado e testado na nuvem** antes de qualquer professor entrar, porque a concessão copia esse modelo
    - A conta vinculada que já existe na nuvem recebe perfil e política **no próximo login**; conferir entrando com ela
    - Nada de variáveis de ambiente: configuração de login e modelos mora no volume, não no Coolify
    - Verificar de fora: sem login dá 401; docente sem microfone, sem seletor de modelo, sem busca; administrador igual a antes
  - [x] 7.1 Commit curto, sem linha de atribuição, depois do aval
  - [x] 7.2 Push na `develop`, esperar o build do GitHub Actions e reiniciar o serviço no Coolify
    - O `auth.json` e o catálogo de modelos ficam no volume e não são afetados
  - [ ] 7.3 Conferir na produção com uma conta docente e com o Administrador
  - [ ] 7.4 Atualizar a memória do projeto e as caixas deste arquivo

## Fora desta spec (anotado para depois)

- Receber turmas e estações do EduTrilha (3b.3); ampliar as estações com Língua Portuguesa e o Referencial de Alagoas; usar BNCC e Referencial de Alagoas como base de conhecimento do Tutor.
- As planilhas de simulado da pasta `drive` têm nomes de estudantes: só com anonimização e decisão própria.
- Barra lateral e demais páginas (cadernos, livros, painel): segunda etapa, depois de ver a Home pronta.
- Adequar as 30 frases ao material da pasta Drive e das atividades.
- Liberar os recursos guardados aos poucos (cada um com a sua tarefa).
- Limpeza automática de cache do navegador: só se aparecer um caso real.
