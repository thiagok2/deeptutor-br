# Requisitos: ajustes de layout e UX (painel como início, celular, títulos, leitura do livro)

Status: aprovado pelo Thiago em 31/12/2026, com as respostas às 4 perguntas (ver o fim).

## Problema

Conferência na tela em 31/12 (três capturas: painel do gestor no computador, livro no computador e livro no celular):

1. **Início.** O painel já é o início do admin, do gestor e do professor (spec 20261229-0144, D6), mas ainda há
   caminhos que caem no chat (achados de 31/12, só leitura de código):
   - quem abre o endereço raiz (`/`) já logado vai ao chat: o `next.config.js` do upstream redireciona `/` → `/chat`
     antes da tela, e `app/(workspace)/page.tsx` faz o mesmo;
   - o admin "vendo como" uma pessoa **gestora** vai ao chat (`inicioDaConta` só manda ao painel o admin "como gestor
     da rede", sem pessoa, e o admin vendo um docente);
   - a conta sem perfil do EduTrilha vai ao chat.
2. **Painel do gestor.** Os cartões "Leitura imersiva" e "Escrita com IA" têm explicação, aviso e 5 exemplos cada. Com
   isso a linha de ferramentas ficou com cerca de 390 px de altura, e os números e os parceiros só aparecem com
   rolagem. "Livros" ficou com um cartão alto e quase vazio.
3. **Títulos.** Nas telas novas, o principal não salta aos olhos. No painel do gestor, "Painel" (24 px) disputa com a
   etiqueta da rede (17 px) e com os títulos dos cartões (17 px).
4. **Leitura do livro.** O texto tem pouco espaço. No computador, acima da primeira linha há cerca de 470 px de
   cabeçalhos: o caminho "Início › Livros", a barra "Esboçar o plano · 22/22 capítulos" (do gerador de livros, sem uso
   para quem só lê), o aviso "Livro compartilhado (somente leitura)", o título do capítulo com folga grande e a margem
   da folha. A folha fica em `78ch + 8rem` e a lista de capítulos ocupa cerca de 390 px à esquerda. No celular, a barra
   da marca, a faixa "Como gestor da rede", o caminho, a barra do plano e o aviso tomam cerca de 40% da altura; a
   coluna de números dos capítulos (1, 2, 3…) fica sempre aberta, e o botão "Chat" cobre o rodapé da página.

## Cuidado com o upstream

A tela do livro (`BooksRoute.tsx`, `PageReader.tsx`, `BookSidebar.tsx`) e o `next.config.js` são do upstream. Pela
regra do fork ([como estender](../docs/como-estender-o-fork.md)): a lógica fica em `web/features/edutrilha/`, no
arquivo do upstream entra só a chamada, cada alteração entra na lista com um teste que falha se o sync a apagar, e o
que der para resolver só com CSS do fork (folha própria, sem mexer na marcação) vem antes de editar componentes.

## Glossário

- **Painel:** a página inicial de cada perfil: `/painel` (admin), `/painel-do-gestor` (gestor escolar ou da rede, e
  admin "como gestor da rede"), `/painel-do-professor` (docente e gestor no modo professor).
- **Área central:** o que a pessoa veio fazer na tela: o texto do livro, os cartões do painel, a conversa.
- **Celular:** largura até 640 px. **Tablet:** de 641 a 1024 px.
- **Dica (tooltip):** texto que aparece ao passar o mouse ou tocar no ícone "i", como já existe nos números do painel.

## Requisitos

### R1. O painel é o início de todo perfil

**User story:** Como qualquer pessoa com conta, eu quero sempre começar no meu painel, para ver o que tenho à mão
antes de abrir uma conversa.

1. WHEN a pessoa entra (login, entrada já logada ou endereço raiz `/` com sessão aberta), THE Tutor SHALL levá-la ao
   painel do perfil dela.
2. WHEN a pessoa clica em "Início" ou na marca, THE Tutor SHALL levá-la ao mesmo painel.
3. WHEN o admin "vê como" uma pessoa gestora, THE início SHALL ser o painel do gestor; vendo um docente, o painel do
   professor (já é assim).
4. IF a conta não tem perfil do EduTrilha, THEN THE Tutor SHALL começar no chat, como hoje (resposta 1).
5. THE `next` pedido (um link direto, por exemplo para um livro) SHALL continuar valendo: só o destino padrão vira o
   painel.
6. Enquanto o perfil não chega, THE Tutor SHALL mostrar a tela de carregamento, sem piscar o chat antes do painel.

### R2. Celular e tablet: a área central primeiro

**User story:** Como professor ou gestor no celular, eu quero que a tela use o espaço para o que eu vim fazer, para
não precisar rolar por cabeçalhos.

1. THE telas do fork (painéis, livro, equipe, prática) SHALL funcionar sem rolagem lateral de 360 px a 1024 px.
2. WHILE a largura é de celular, THE Tutor SHALL esconder ou recolher os elementos decorativos e secundários: a trilha
   de estações do fundo, o "EDUTRILHA TUTOR" vertical da borda, a coluna de números dos capítulos (vira um botão que
   abre a lista por cima do texto, resposta 3) e repetições da marca.
3. WHILE a largura é de celular, THE faixa "Como gestor da rede · … · Trocar a rede · Voltar à minha tela" SHALL caber
   em uma linha: nome curto da rede, ícone para trocar e ícone para voltar, com dica (resposta 4).
4. THE botão flutuante "Chat" SHALL não cobrir o rodapé da página do livro (navegação e progresso).
5. Thiago testa no celular e no tablet e pode pedir mais cortes; cada corte novo entra em `tasks.md` antes de ser
   feito.

### R3. Um padrão único de tela: títulos claros e pouco espaço desperdiçado

**User story:** Como pessoa que abre qualquer tela, eu quero ver logo o que é a tela e encontrar o conteúdo sem
espaço perdido, para saber onde estou e não rolar à toa, principalmente no celular.

Decisão do Thiago (31/12): é uma **uniformidade da aplicação**, não um ajuste tela a tela, com olhar especial para as
telas menores. As telas que faltam são avaliadas quando entrarem (ao serem mexidas ou conferidas).

1. THE fork SHALL ter um padrão único de tela num lugar só (classes ou variáveis do fork): escala de títulos (página,
   seção, cartão, etiqueta), margens e folgas da página, cabeçalho da página e cartão compacto.
2. THE título da página SHALL ser claramente maior que tudo abaixo dele (por exemplo, 28 a 32 px no computador e 22 a
   24 px no celular); os títulos de seção e de cartão um degrau abaixo; as etiquetas (rede, período, "PRONTO") menores
   que o título dos cartões.
3. WHILE a largura é de celular ou tablet, THE padrão SHALL reduzir margens, folgas e cabeçalhos para dar a altura à
   área central.
4. THE telas desta spec (os três painéis e o livro) SHALL usar o padrão. As outras telas do fork SHALL passar a usá-lo
   quando forem mexidas ou conferidas; cada uma entra em `tasks.md` antes de ser feita.

### R4. Painel do gestor: tudo à vista na primeira tela

**User story:** Como gestor, eu quero ver as ferramentas, os números e os parceiros sem rolar, para entender o painel
de relance.

1. THE cartões de ferramenta (Livros, Leitura imersiva, Escrita com IA) SHALL ter a mesma altura baixa (cerca de
   110 px no computador): ícone, título e uma linha de explicação.
2. THE exemplos SHALL sair do cartão e ir para uma dica (ícone "i") no cartão. O aviso "Não envie documentos com dados
   de alunos" SHALL continuar visível no cartão, em forma curta, com a frase inteira na dica. (Correção de 31/12, no
   design: o aviso não aparece na tela da Leitura imersiva; existe só no cartão.)
3. WHEN a tela do computador tem 1440 × 900 ou mais, THE ferramentas, os quatro números e a primeira linha de
   parceiros SHALL caber sem rolagem.
4. THE mesmo padrão de cartão baixo SHALL valer no painel do professor e no do admin, se lá houver cartões altos.

### R5. Leitura do livro: mais texto, menos moldura

**User story:** Como professor ou gestor lendo um livro publicado, eu quero que o texto ocupe a maior parte da tela,
para ler sem distração.

1. WHEN quem lê não pode editar o livro, THE barra "Esboçar o plano · N/N capítulos" SHALL sumir (é do gerador).
2. THE aviso "Livro compartilhado (somente leitura)" SHALL virar uma linha discreta (ou ícone com dica), sem caixa.
3. THE título do capítulo e a folha SHALL ter folga menor; a primeira linha do texto SHALL ficar a no máximo cerca de
   220 px do topo da janela no computador.
4. THE folha SHALL ganhar largura no computador (de `78ch + 8rem` para algo perto de `90ch`), sem passar de uma linha
   confortável para leitura.
5. THE lista de capítulos SHALL ser mais estreita e recolhível; no celular SHALL virar um botão "Capítulos" no topo,
   que abre a lista por cima do texto (resposta 3).
6. WHILE a largura é de celular, THE texto SHALL ocupar a largura toda menos uma margem pequena (cerca de 16 px), e a
   fonte e o espaçamento SHALL continuar legíveis.
7. THE mudanças SHALL valer só para os livros (não mexer na leitura do chat nem na Leitura imersiva).

### R6. Sync com o upstream

1. THE mudanças SHALL preferir CSS do fork e componentes em `web/features/edutrilha/`; cada arquivo do upstream tocado
   SHALL entrar na lista de [como estender](../docs/como-estender-o-fork.md), com um teste de guarda.
2. THE `next.config.js` SHALL não ser editado se der para resolver o endereço raiz de outro jeito (por exemplo, no
   próprio `/chat` vazio ou numa camada do fork).

## Fora do escopo

- Tema escuro (o tema é claro fixo).
- Mudar o conteúdo dos livros, o chat ou a Leitura imersiva por dentro.
- Telas do EduTrilha (sis2tea).

## Respostas (31/12/2026)

1. Conta sem perfil: começa no chat. **Ok.**
2. Telas do R3: faltam outras, mas é melhor avaliar cada uma quando entrar. O ajuste deve ser uma **uniformidade da
   aplicação**, para não gerar tanto desperdício de espaço, com olhar especial para telas menores (R3 reescrito).
3. Livro no celular: botão "Capítulos" que abre a lista por cima do texto. **Ok, parece melhor.**
4. Faixa "Como gestor da rede" no celular: "Maceió · ⇄ · ↩" com dica. **Ok.**
