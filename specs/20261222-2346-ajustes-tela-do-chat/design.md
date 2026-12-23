# Design: ajustes na tela do chat (22/12/2026)

## Requisito 1 — resposta do parceiro presa em "chamadas de ferramentas"
`extractMessageSegments` (`web/components/chat/home/AskUserOptions.tsx`) monta a mensagem em trechos, na ordem dos
eventos. A resposta é o último bloco de texto, depois do último bloco de passos. Na consulta ao parceiro, o texto
(`llm_final_response`) chega antes do `call_status complete` e do `tool_result` da chamada `consult_subagent`; esses
dois abriam um bloco de passos novo **abaixo** do texto, e o texto deixava de ser o último.

Correção: um mapa `regionByCall` guarda em que bloco cada chamada abriu. Quando chega o resultado ou o status de uma
chamada que já tem bloco, e não há bloco aberto agora (texto entrou no meio), o evento vai para o bloco da própria
chamada. Vale para qualquer capacidade, mas só muda algo quando o fim de uma chamada chega depois de texto, o que não
acontece no chat comum (cada rodada fecha antes do texto da seguinte).

## Requisito 2 — espera do parceiro do gestor
`web/features/edutrilha/EsperaDoGestor.tsx`: `respondidaPeloGestor(events)` procura `partner_id`/`delegate_id` com
prefixo `parceiro-do-gestor-` ou nome "Parceiro do Gestor"; `EsperaDoGestor` mostra o livro que folheia
(`LivroCarregando`, já da marca, com a regra de movimento reduzido do `livro.css`) e quatro frases que trocam a cada
4,5 s. Ligado em `ChatMessageList.tsx` logo abaixo do cabeçalho da mensagem, enquanto `isStreaming` e sem texto.

## Requisito 3 — menu lateral compacto
`web/features/edutrilha/menu-lateral.ts`: `menuComecaCompacto()` é `true` quando não há escolha gravada
(`deeptutor.sidebarCollapsed`) e a conta autenticada não é administrador. `AppShellContext` chama na hidratação e só
compacta se ainda não houver escolha gravada; não grava nada, então a escolha da pessoa continua mandando.

## Requisito 4 — sem "Ideias para você"
`ChatWorkspace.tsx` deixa de montar `StarterSuggestions` na tela inicial (lá ele só mostrava a ideia, porque os
atalhos genéricos já estavam desligados no fork). O componente continua no código, coberto pelos testes dele.

## Requisito 5 — CPF na lista do administrador
- `edutrilha.link_account(person, cpf)` grava `record["cpf"]` (11 dígitos) no login; `identity` preserva o campo nas
  regravações.
- Só `GET /api/auth/users` (já `require_admin`) devolve o CPF: a rota monta o mapa a partir de `load_users()`.
  `list_user_info`/`public_user_info` não levam o CPF, porque alimentam outras telas (responsáveis, perfil).
- A tela de usuários mostra "CPF 000.000.000-00" embaixo do nome.
- O CPF nunca vai para a IA (decisão do Thiago, 23/12): teste de alarme falha se algum arquivo além de
  `edutrilha/auth.py`, `multi_user/identity.py` e `api/routers/auth.py` ler o campo `cpf` da conta.
- Contas antigas só ganham o CPF no próximo login.

## Defeito extra (achado no teste) — "R$" virando fórmula
Respostas com dois "R$" na mesma linha (`**R$ 24,3 mi a R$ 32,9 mi**`) eram lidas como fórmula do primeiro cifrão
ao segundo (`3miaR` em itálico). `normalizeMarkdownForDisplay` (`web/lib/markdown-display.ts`) passa a escapar o
cifrão de "R$" fora de código (`R\$`), antes de tudo. Fórmula de verdade (`$\frac{1}{4}$`, usada pelo parceiro de
Matemática) continua desenhada.

## Requisito 7 — tela limpa no celular
- Rodapé: `AppShell` embrulha o `<Footer brand />` em `max-md:hidden` (login e Sobre continuam com rodapé).
- `CabecalhoIdentidade`: primeiro nome (`nome.split(/\s+/)[0]`); o logo grande ganha `max-md:hidden`.
- `SaudacaoDoProfessor` e o título de `ContextoDaConversa` ganham `max-md:hidden`.
- `NomeDoTutor` (`features/edutrilha/brand/NomeDoTutor.tsx`) escreve "EduTrilha Tutor" em texto, no lugar da imagem
  cortada, na barra do celular (`AppShell`) e no menu lateral (`ClassicSidebarShell`).
- `ChatWorkspace`, tela inicial: no celular o bloco de saudação e turmas deixa de ser área de rolagem própria
  (`max-md:flex-none`) e quem rola é a coluna inteira (`max-md:overflow-y-auto`, só sem mensagens). No computador
  continua como antes.

## Requisito 8 — folha da conversa
Uma camada `.et-folha-da-conversa` (`features/edutrilha/theme.css`) dentro do invólucro da área que rola, em
`ChatWorkspace`: absoluta, centrada, `min(1120px, 100% - 32px)` de largura, cantos de cima arredondados, branco a
62%, borda azul a 6% e duas sombras azuladas leves. `z-index: -1` dentro do `isolate` da área do chat: fica atrás
das mensagens e na frente do `FundoEducacional` (-z-10). Só existe a partir de 1024 px.

## Requisito 6 — adiado
O painel "Janela de contexto" mede o chat principal, e o professor não vê o nome do modelo. Mostrar o modelo do
parceiro ali exige buscar a configuração do parceiro; fica para outra rodada.
