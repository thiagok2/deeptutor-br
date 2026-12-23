# Requirements: ajustes na tela do chat (22/12/2026)

## Introduction
Thiago testou o parceiro do gestor de Maceió em produção, pelo chat principal ("Perguntar ao parceiro"), e pediu
ajustes na tela. Um é defeito: a resposta não aparece no fim do processamento; só aparece ao abrir "chamadas de
ferramentas". Os outros deixam a tela mais limpa e explicam a espera, que no gestor (gpt-5.4 com conferência de
números) passa de 10 s e chega a 40 s.

Causa do defeito, achada no histórico da sessão `unified_1797992552938_dd4fbcdb`, mensagem 50: o texto do parceiro
chega como resposta (`llm_final_response`) **antes** do fim da consulta (`call_status complete` e `tool_result` da
chamada `consult_subagent`). A tela trata como resposta só o texto que vem por último, depois do último passo; o fim
da consulta, chegando depois do texto, abre um bloco de passos novo abaixo dele, e o texto vira "processo" e fica
dentro de "1 chamadas de ferramentas". Com a conferência, o texto do parceiro chega de uma vez no fim da rodada dele,
colado ao fim da consulta, o que torna o caso o padrão.

## Glossary
- **Usuário comum:** conta com papel `user` (professor, gestor); não inclui administrador.
- **Menu lateral compacto:** a barra da esquerda só com ícones (estado "collapsed" que já existe).
- **Ideias para você:** o cartão da tela inicial com uma sugestão de pedido ("Escreva um bilhete para as famílias...").

## Requirements

### Requisito 1 (defeito): a resposta do parceiro aparece no fim, sem abrir nada
**User Story:** Como gestor, eu quero ler a resposta assim que ela termina, sem precisar abrir as chamadas de ferramentas.
1. QUANDO o chat principal consultar um parceiro e o parceiro responder, ENTÃO a resposta SHALL aparecer como a
   resposta da mensagem, fora do bloco recolhido de passos, durante e depois do processamento.
2. QUANDO a página for recarregada, ENTÃO a mesma resposta SHALL continuar fora do bloco de passos.
3. O passo "Perguntar ao parceiro" SHALL continuar no bloco de passos, com o fim da consulta junto dele.
4. As outras capacidades (chat com ferramentas, pesquisa, quiz) SHALL continuar com o mesmo layout de hoje.

### Requisito 2: espera com animação no parceiro do gestor
**User Story:** Como gestor, eu quero ver que o parceiro está trabalhando, para não achar que travou.
1. ENQUANTO um parceiro do gestor estiver respondendo e nenhum texto da resposta tiver chegado, a tela SHALL mostrar
   uma animação e uma frase curta, por exemplo "O parceiro do gestor pensa com calma: está conferindo os números na
   base…", trocando de frase a cada poucos segundos.
2. QUANDO o primeiro texto da resposta chegar, ENTÃO a animação SHALL sumir.
3. A animação SHALL respeitar "reduzir movimento" do sistema (fica parada, só a frase).
4. Nos outros parceiros e no chat comum, a tela SHALL continuar como hoje.

### Requisito 3: menu lateral compacto para o usuário comum
**User Story:** Como professor ou gestor, eu quero a tela com mais espaço para a conversa.
1. QUANDO um usuário comum abrir o Tutor sem ter escolhido antes, ENTÃO o menu lateral SHALL vir compacto.
2. QUANDO ele abrir ou fechar o menu, ENTÃO a escolha SHALL ser lembrada, como hoje.
3. Para o administrador, o padrão SHALL continuar expandido.

### Requisito 4: tirar "Ideias para você" da tela inicial
1. A tela inicial SHALL deixar de mostrar o cartão "Ideias para você" para todos os usuários.
2. O resto da tela inicial (caixa de mensagem, menus de modo e parceiros) SHALL ficar igual.

### Requisito 5: CPF na lista de usuários (depende de decisão do Thiago)
**User Story:** Como administrador, eu quero ver o CPF de cada conta na lista de usuários, para saber com que CPF entrar.
1. Na tela de usuários do administrador, cada conta vinculada ao EduTrilha SHALL mostrar o CPF.
2. O CPF SHALL aparecer só para administrador, nunca em tela de usuário comum, e nunca SHALL ir ao modelo de IA.

Conflito com regra atual: `deeptutor/edutrilha/auth.py` diz que CPF, senha e token não são guardados no Tutor; hoje a
conta guarda só nome, `edutrilha_id` e perfil. Mostrar o CPF exige guardá-lo no login (só contas que entrarem depois da
mudança) ou buscá-lo no banco do EduTrilha pelo `edutrilha_id`. Alternativa sem guardar CPF: botão "entrar como este
usuário" para o administrador, que não precisa do CPF nem da senha da pessoa.

### Requisito 6: o modelo mostrado é o de quem respondeu
Em produção, o painel "Janela de contexto" mostrou gpt-5.4-mini numa conversa com o parceiro de Maceió. Conferido no
histórico do parceiro: as respostas de 02:33, 02:35 e 02:42 (UTC) saíram do **gpt-5.4**. O gpt-5.4-mini é o modelo do
chat principal, que só encaminha a pergunta e publica a resposta do parceiro sem reescrever.
1. QUANDO a mensagem for respondida por um parceiro, ENTÃO o painel SHALL mostrar também o modelo do parceiro
   ("Respondido por Parceiro do Gestor · Maceió — gpt-5.4").

### Requisito 7: tela limpa no celular (pedido de 23/12, prints de produção no Android e no iPhone)
**User Story:** Como professor no celular, eu quero ver as turmas e a caixa de texto sem poluição, para começar rápido.
"Celular" = tela abaixo de 768 px (`max-md`).
1. No celular, o rodapé azul SHALL sumir.
2. No cabeçalho de identidade, o nome SHALL ser só o primeiro nome, em qualquer tela; no celular, o logo grande
   "EDUTRILHA" sobreposto SHALL sumir.
3. "Explicar / Praticar / Planejar" e "Ideias para você" SHALL sair de qualquer tela (já feito no requisito 4).
4. No celular, a saudação "Helena, que tal…" e a pergunta "Sobre qual turma vamos conversar?" SHALL sumir.
5. O nome na barra do alto SHALL ser "EduTrilha Tutor" inteiro (a imagem `color-word.png` tem o fim cortado).
6. No celular, a lista de turmas SHALL aparecer inteira, sem rolagem própria, e a caixa de texto SHALL vir logo
   abaixo dela; se não couber, a tela inicial inteira rola.

### Requisito 8: a conversa numa folha levemente elevada (tela larga)
1. Em tela a partir de 1024 px, a coluna das mensagens SHALL ficar sobre uma superfície um pouco mais clara que o
   fundo, com sombra leve, como um relevo próximo; sutil, sem moldura forte.
2. A superfície SHALL ficar parada enquanto a conversa rola e SHALL ter a largura da coluna.
3. Abaixo de 1024 px (celular e tela estreita), nada muda.

## Fora do escopo
- Mudar o texto das respostas (respostas mais curtas no gestor ficam para outra rodada).
- Item 5 da mensagem do Thiago veio vazio.
