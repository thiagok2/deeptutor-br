# Requirements: Painel do administrador

## Introdução

Hoje o administrador entra direto no chat (`/` leva a `/chat`), como qualquer pessoa. Ele precisa de uma tela inicial própria: um painel com números do uso do EduTrilha Tutor e botões grandes para as ações que só ele tem. O painel é uma página nova do fork, separada do núcleo do DeepTutor, fácil de atualizar e manter.

## Glossário

- **Painel**: a página inicial do administrador, com widgets e botões de ação.
- **Widget**: um quadro com um número e um rótulo curto (ex.: "Usuários: 42").
- **Ação**: um botão grande que leva a um fluxo (ex.: acessar como gestor de uma rede).
- **Especialista de mercado**: o parceiro interno que conhece as compras de educação dos estados (base `conhecimento/mercado/<UF>.md`). Ainda não criado; espera o AL v2.
- **Home de hoje**: a tela atual de início de conversa (`/chat`).

## Requisitos

### R1. O administrador entra no painel

**User story:** como administrador, quero cair num painel ao entrar, para ver como o Tutor está sendo usado e escolher o que fazer.

1. QUANDO um administrador faz login ou clica em "Início" no menu lateral, o sistema DEVE mostrar o Painel. "Nova conversa" continua abrindo uma conversa nova.
2. QUANDO quem entra não é administrador, o sistema DEVE manter o comportamento de hoje (ir para `/chat`).
3. QUANDO o administrador está "vendo como" uma pessoa ou "como gestor de uma rede", o sistema DEVE manter o comportamento de hoje (a tela daquele papel), sem passar pelo Painel.
4. O Painel DEVE ter um caminho fixo (ex.: `/painel`) e um item no menu do usuário para voltar a ele.

### R2. Widgets de números

**User story:** como administrador, quero ver em números quem usa o Tutor e o que ele tem.

1. O Painel DEVE mostrar, cada um num widget:
   - usuários cadastrados (total e por perfil: professor, gestor escolar, gestor da rede);
   - usuários ativos (com uso nos últimos 7 dias e nos últimos 30 dias);
   - bases de conhecimento (quantidade) e questões do banco de questões (quantidade);
   - parceiros (quantidade, separando parceiros de gestor e especialistas).
2. QUANDO um número não puder ser lido, o widget DEVE mostrar "—" e o resto do Painel DEVE carregar normalmente.
3. O Painel NÃO DEVE mostrar nome de pessoa; só contagens.
4. Os números DEVEM ser lidos de uma vez, rápido (menos de 1 s na base local), com cache curto.

### R3. Botões de ação

**User story:** como administrador, quero botões grandes para o que eu faço com frequência.

1. O Painel DEVE ter os botões:
   - **Acessar como gestor de uma rede**: leva à escolha da rede (`/como-gestor`).
   - **Conversar com o especialista de mercado**: abre uma conversa com esse parceiro já ligado.
   - **Iniciar conversa**: leva à home de hoje (`/chat`).
2. QUANDO o especialista de mercado ainda não existir, o botão DEVE aparecer desabilitado com "em breve".
3. Os botões "Ver como professor sorteado" e "Ver como gestor sorteado" e a "Administração" DEVEM continuar no menu do usuário como hoje (o Painel pode repeti-los como botões menores).

### R4. Separado do núcleo e fácil de manter

1. Todo o código do Painel DEVE ficar em `deeptutor/edutrilha/` e `web/features/edutrilha/` (mais a página em `web/app/`).
2. Arquivos do upstream só podem receber uma chamada ou uma linha, listada em `specs/docs/como-estender-o-fork.md` com teste de guarda, e só com ok do Thiago.
3. Widgets e ações DEVEM ser declarados numa lista única (um item por widget ou botão), para que adicionar ou tirar um seja mudar uma linha da lista e, se preciso, uma função de contagem.
4. A rota do servidor DEVE aceitar só administrador (403 para os outros).

## Respostas do Thiago (26/12)

1. Os dois: banco de questões **e** bases de conhecimento.
2. Ativo = uso nos últimos 7 e 30 dias: ok.
3. Especialista de mercado: botão "em breve" até o parceiro existir.
4. O Painel **substitui** a entrada do administrador: login e "Início" levam ao Painel; "Nova conversa" e "Iniciar conversa" levam ao chat.
