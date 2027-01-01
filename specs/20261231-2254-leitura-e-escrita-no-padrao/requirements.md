# Requisitos: Leitura imersiva e Escrita com IA no padrão de tela do fork

Status: aprovado pelo Thiago em 31/12/2026, com as três propostas (ver o fim).

## Problema

Pedido do Thiago (31/12): "a leitura imersiva e escrita por IA não estavam ainda com a identidade visual revisada para
dar mais destaque e ajustar layouts... as letras às vezes estão muito pequenas... áreas livres e os títulos que
poderiam ter destaque não estão... larguras garantir que estejam sendo usadas... ajustes de itens de altura para uso em
telas de smartphones".

Conferência local em 31/12, entrando como o secretário demo, com uma coleção de exemplo (um texto `.md` e um PDF) e
uma página de exemplo na escrita. As capturas foram feitas a 1440, 768 e 390 px, e as medidas saíram do navegador.

**Leitura imersiva (`/learning/reading`)**

1. **Sem título no computador.** No celular a página abre com ícone, "Leitura imersiva" (27 px), descrição e botão. No
   computador esse cabeçalho não aparece (o título existe na página, mas fica escondido). A tela começa direto nas abas.
2. **Letras pequenas.** As abas "Coleções" e "Biblioteca de materiais" e o caminho no topo têm 12,5 px. "1 coleção",
   "Recente", "Nome" e "2 arquivos · este minuto" têm 11 px, e os números das abas têm 10,5 px. "Seção 1 / 14" tem
   11,5 px. No Companheiro, o título tem 13 px e a explicação 12,5 px.
3. **Coleções sem destaque.** Cada coleção é uma pasta cinza genérica, com o nome em 13 px, numa grade com muito espaço
   livre. Os cartões não seguem o padrão do fork (cartão claro, título forte, azul suave).
4. **Nomes cortados com espaço sobrando.** Na barra do leitor, "Ideb e avalia…" e "Ideb para o pr…" são cortados no
   computador, mesmo com espaço livre na barra.
5. **PDF transparente (defeito).** A página do PDF deixa ver o desenho da trilha do fundo por cima do conteúdo (a onda
   passa por dentro da página). A página deveria ser branca e opaca.
6. **Celular: altura e largura.** Antes do texto há a barra da marca, duas barras de ícones e a margem da folha. A
   primeira linha começa a cerca de 224 px (27% da tela). A folha tem margem externa e interna, e a coluna de texto fica
   com 302 de 390 px. No PDF, a página encolhe para caber, e o texto fica com cerca de 9 px. O nome do material some e
   "Seção 1 …" é cortado.
7. **Fontes misturadas.** O estado vazio ("Nenhuma coleção ainda", "Leia e pergunte enquanto avança") usa fonte com
   serifa, e o resto da tela não.

**Escrita com IA (`/co-writer`)**

8. **Nome trocado.** O painel do gestor chama a ferramenta de "Escrita com IA". A tela diz "Caderno", e o menu lateral
   muda para "Início", saindo de "Aprendizagem". Pela spec 20261229-0144 (R5.2), a página do Caderno manteve o nome.
   Fica a pergunta 1.
9. **Letras pequenas e sem hierarquia na barra.** O nome da página na barra tem 14 px, "Salvo" 12 px em cinza muito
   claro, "Nesta página" 11,5 px, e "Adicionar ícone" e "Adicionar capa" 13 px.
10. **Títulos do texto.** Dentro da página, os títulos usam fonte com serifa (38, 28 e 23 px) e o corpo usa fonte sem
    serifa (15 px), diferente do livro do fork. O corpo em 15 px fica menor que o da Leitura imersiva (16 px).
11. **Largura.** No computador a coluna de texto tem cerca de 580 a 700 px numa área de 1170 px. O índice "Nesta
    página" fica como tracinhos soltos à esquerda.
12. **Celular.** O nome da página na barra é cortado ("Plano de for…"). O título principal (30 px) e o primeiro
    subtítulo (28 px) quase não se distinguem, e ocupam boa parte da primeira tela.

## Cuidado com o upstream

As duas telas são do upstream (`components/reading/*`, `app/(workspace)/learning/reading/*`, `app/(workspace)/co-writer/*`
e componentes do editor). Vale a regra do fork ([como estender](../docs/como-estender-o-fork.md)):

- primeiro CSS do fork, com ganchos `data-et` ou seletores na folha própria;
- só depois, se preciso, uma chamada ou atributo no arquivo do upstream, marcado "fork (EduTrilha)", listado no guia
  e com teste de guarda.

O defeito do PDF transparente pode vir do fundo do fork (`BrandBackdrop`), e não do upstream. O design confirma.

## Glossário

- **Leitura imersiva:** `/learning/reading`, com a lista de coleções, a biblioteca de materiais e o leitor com o
  Companheiro ao lado.
- **Escrita com IA:** o Co-Writer do upstream (`/co-writer`), com a lista de páginas e o editor.
- **Padrão de tela:** o padrão do fork da spec 20261231-1253 (R3): `CabecalhoDaPagina`, escala de títulos, cartões
  claros em azul suave e folha com container queries.
- **Celular:** até 640 px. **Tablet:** de 641 a 1024 px.

## Requisitos

### R1. Letra mínima legível

1. THE textos de leitura e de ação nas duas telas (abas, filtros, botões, nomes de coleção e de página, explicações do
   Companheiro, "Salvo") SHALL ter no mínimo 13 px no computador e 14 px no celular.
2. THE contagens e datas (números das abas, "2 arquivos · este minuto", "Seção 1 / 14") SHALL ter no mínimo 12 px.
3. THE corpo do texto lido ou escrito SHALL ter 16 px ou mais nas duas telas, com o mesmo tamanho nas duas.

### R2. Títulos com destaque

1. THE lista da Leitura imersiva e a lista da Escrita com IA SHALL abrir com o cabeçalho do padrão (ícone, título e
   uma linha de descrição) também no computador, com o botão principal ("Nova coleção" ou "Nova página") ao lado.
2. THE nome do material (no leitor) e o nome da página (na escrita) SHALL aparecer inteiros na barra quando houver
   espaço. Sem espaço, SHALL ser cortados com o nome inteiro numa dica.
3. THE títulos dentro da página da escrita SHALL seguir a escala do livro do fork: título da página claramente maior que
   os subtítulos, com a mesma família de fonte do resto da tela (pergunta 2).
4. THE estados vazios SHALL usar a mesma família de fonte do padrão.

### R3. Cartões e áreas livres

1. THE coleções SHALL virar cartões do padrão: nome em destaque, número de materiais, data, cor da coleção se houver,
   numa grade que preenche a largura (2 a 4 por linha no computador, 1 no celular).
2. THE biblioteca de materiais SHALL seguir o mesmo cartão.
3. THE páginas da Escrita com IA SHALL seguir o mesmo cartão.

### R4. Largura usada

1. THE coluna de texto da escrita SHALL ficar perto da do livro do fork (cerca de 72 a 80 caracteres por linha) no
   computador, sem passar disso.
2. THE barra do leitor SHALL dar ao nome da coleção e do material o espaço livre que houver, antes de cortar.
3. WHILE a largura é de celular, THE folha do leitor SHALL ter margens menores (a coluna de texto com pelo menos 90% da
   largura da tela).

### R5. Altura no celular

1. WHILE a largura é de celular, THE primeira linha do texto SHALL começar a no máximo cerca de 160 px do topo, no
   leitor e na escrita (hoje 224 px no leitor).
2. THE duas barras de ícones do leitor SHALL virar uma só no celular. Os controles menos usados (tamanho da letra,
   modo, tema) SHALL ir para o menu "…".
3. THE PDF no celular SHALL abrir ajustado à largura, com as margens mínimas. O zoom de pinça ou os botões + e − SHALL
   continuar valendo.
4. THE Companheiro no celular SHALL abrir como painel por cima, sem reservar altura quando está fechado.

### R6. Defeito: página do PDF opaca

1. THE página do PDF SHALL ser branca e opaca. O desenho da trilha do fundo nunca SHALL aparecer sobre o conteúdo lido.

### R7. Guardas e testes

1. THE mudanças SHALL ter testes que falham se o CSS ou o gancho do fork sumir (por exemplo, num sync do upstream).
2. THE conferência SHALL ter capturas a 1440, 768 e 390 px das duas telas, antes e depois.
3. Nada muda no servidor, nas permissões (só gestor usa as duas ferramentas) nem na cota.

## Fora de escopo

- Mudar o que as ferramentas fazem (Companheiro, ações de IA da escrita, importar Word).
- Abrir a Leitura imersiva ou as ações de IA ao professor.
- Dark mode além de não quebrar.

## Perguntas

1. **Nome.** Na tela da escrita, "Caderno" vira "Escrita com IA" (igual ao painel do gestor)? Ou fica "Caderno", com o
   cartão do painel levando a "Caderno"? Proposta: "Escrita com IA", com a linha "Páginas para escrever e estudar com
   o Edu", e o menu lateral em "Aprendizagem".
2. **Fonte dos títulos.** Os títulos com serifa (na escrita e nos estados vazios) passam para a fonte sem serifa do
   padrão? Proposta: sim, para ficar igual ao livro do fork.
3. **Barra do leitor no celular.** Juntar as duas barras numa só, levando tamanho de letra, modo e tema para o "…"
   (R5.2)? Proposta: sim.
