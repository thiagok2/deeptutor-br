# Design: capa do livro gerada por IA e estante digital

Status: aprovado pelo Thiago em 28/12/2026. Requisitos aprovados em [requirements.md](requirements.md).

Premissas:

- **A vitrine vem primeiro** (resposta 3). Esta spec usa o que a `20261228-1540-vitrine-dos-livros` cria: o módulo
  `deeptutor/edutrilha/livros/`, a ficha em `metadata.edutrilha_ficha` e o modal `FichaDoLivro.tsx`. Se alguma peça da
  vitrine mudar de nome no caminho, o ajuste é aqui.
- **Regra do fork:** a lógica fica em `deeptutor/edutrilha/livros/` e `web/features/edutrilha/livros/`. Nos arquivos do
  upstream entra só a chamada, registrada em `specs/docs/como-estender-o-fork.md`, com teste de guarda.

## D1. Onde a capa fica guardada

- A imagem vai como **arquivo na pasta do livro**, ao lado do `manifest.json`: `book_<id>/capa.webp`. Assim ela
  acompanha o livro quando ele for copiado ou publicado (spec 0008), sem banco e sem DDL.
- O `metadata` do livro ganha uma chave própria, separada da ficha:

```json
"metadata": {
  "edutrilha_capa": {
    "arquivo": "capa.webp",
    "versao": 3,
    "gerada_em": 1798480000.0,
    "modelo": "gpt-image-1-mini",
    "estilo": "plano-v1"
  }
}
```

- `versao` sobe a cada nova geração e entra na URL da imagem (`?v=3`), para o navegador não mostrar a capa antiga.
- Gravar a capa **não mexe** em `updated_at` nem em `revision`: capa não é conteúdo (mesma regra da ficha na vitrine).
- Apagar a capa remove o arquivo e a chave. O livro volta à capa desenhada (R2.5, R5.1).
- A imagem é convertida para WebP com 768 × 1024 px (3:4) antes de gravar, para pesar perto de 100 KB.

## D2. Rotas do fork

No `deeptutor/edutrilha/livros/api.py` da vitrine, três rotas novas (código em `capa.py`):

| Rota | Quem | O que faz |
| --- | --- | --- |
| `GET /api/edutrilha/livros/{book_id}/capa` | quem pode abrir o livro | devolve a imagem, com cache longo (a URL já carrega `?v=`). 404 sem capa |
| `POST /api/edutrilha/livros/{book_id}/capa` | só admin | gera a capa (D3 e D4), grava (D1) e devolve a chave `edutrilha_capa` |
| `DELETE /api/edutrilha/livros/{book_id}/capa` | só admin | apaga arquivo e chave |

- O acesso de leitura usa `resolve_book` (`deeptutor/multi_user/book_access.py`): o livro do próprio usuário ou o
  livro compartilhado pelo admin. Ninguém vê capa de livro que não pode abrir.
- `POST` recusa com 409 quando o livro está gerando (`compiling`), pelo mesmo motivo da ficha: o compilador regravaria
  o manifesto por cima.
- `POST` responde em até ~30 s (o tempo do modelo). A tela mostra "Gerando a capa…" e não deixa clicar de novo.
- Registro das rotas no `deeptutor/modules/manifests/server.json`, já feito pela vitrine para `/api/edutrilha/livros`.

## D3. Modelo de imagem e custo

- Serviço `imagegen` do próprio Tutor (`deeptutor/services/imagegen/`), adaptador `openai_compat`, com a chave da
  OpenAI que já existe.
- Um perfil novo no catálogo de modelos (`model_catalog.json`, serviço `imagegen`), feito **pela tela de configurações**
  como os outros, com o modelo `gpt-image-2`, tamanho `1024x1536` (retrato) e qualidade `medium` (trocado na tarefa 4:
  o `gpt-image-1-mini` está em descontinuação e o `gpt-image-1` foi desligado em 23/10/2026).
- A geração chama `generate_image` com esse perfil, **só pela rota da capa**. Não liga a ferramenta `imagegen` no chat
  de ninguém.
- **Custo (conferido em 28/12 na página oficial de geração de imagem da OpenAI):** `gpt-image-2` em 1024×1536 custa
  US$ 0,041 por imagem na qualidade `medium` e US$ 0,005 na `low`. Para 26 livros com uma refação cada (52 imagens):
  ~US$ 2,15 em `medium` e ~US$ 0,25 em `low`. A meta do requisito R3.2 é ficar abaixo de US$ 5 para os 26 livros, contando refações. Se o preço do modelo
  escolhido não couber, a tarefa para e eu volto com a troca (qualidade `low` ou outro modelo).
- Cada geração é registrada no log do livro (`log.md`, op `capa`), com modelo e versão. Assim o gasto aparece por livro.

## D4. O pedido à IA (prompt)

Montado em `deeptutor/edutrilha/livros/capa.py`, sempre igual no estilo e variando só o assunto:

- **Estilo fixo (`plano-v1`):** ilustração plana e suave, formas simples, sem contorno pesado, fundo em degradê azul
  claro, paleta azul do Tutor com um toque de cor de destaque por componente. Composição vertical, com espaço livre no
  terço de cima (onde a tela desenha o selo do ano).
- **Assunto por tipo e componente:**
  - Matemática: régua, compasso, transferidor, formas geométricas e um gráfico simples.
  - Língua Portuguesa: livros abertos, balões de fala, uma pena e páginas de texto sem letras legíveis.
  - Questões e resoluções: uma prancheta com marcas de certo, junto dos objetos do componente.
  - Gestor: prédio público, gráfico de barras subindo e um mapa estilizado.
- **Proibições, sempre no fim do pedido:** sem texto, letras ou números legíveis; sem pessoas, rostos ou mãos; sem
  logotipos ou marcas (R2.3, R2.4).
- **Vai para a OpenAI só:** tipo, componente, ano e o título do livro. Nada de autor, revisor, professor ou aluno
  (R5.3).

## D5. Estante em prateleira (tela)

`web/features/edutrilha/livros/` ganha:

| Arquivo | O que faz |
| --- | --- |
| `CapaNaEstante.tsx` (já existe, local) | passa a receber a URL da capa. Com imagem: a imagem preenche a capa (`object-cover`), com a lombada e o selo do ano desenhados por cima. Sem imagem: a capa desenhada de hoje (R1.4) |
| `Estante.tsx` | a grade da página "Livros": capas em pé lado a lado (cerca de 170 px de largura, quantas couberem na linha) e, embaixo de cada fileira, uma tábua de prateleira em CSS (faixa clara com sombra), contínua de ponta a ponta |
| `LivroNaPrateleira.tsx` | um livro: capa, título inteiro embaixo (quebra em linhas, sem corte), etiqueta "MT · 9º", autor e revisor da ficha quando houver, percentual lido e o botão de abrir |
| `CapaNaFicha.tsx` | a seção "Capa" dentro do modal da ficha (vitrine): miniatura, botões "Gerar capa" / "Gerar de novo" / "Apagar capa", aviso "Isso gasta IA (centavos)" e o estado "Gerando a capa…" |
| `CapaNaAbertura.tsx` | a capa grande no alto da página "Como ler este livro" (R4.2) |

- As alturas das linhas da prateleira acompanham o livro de título mais longo da fileira, para as tábuas ficarem
  retas.
- O botão de apagar livro e as etiquetas de estado (rascunho, compilando) continuam, agora sobre a capa.
- Em tela estreita, a prateleira vira duas capas por linha.

## D6. Chamadas nos arquivos do upstream

| Arquivo | Mudança |
| --- | --- |
| `app/(workspace)/learning/books/components/BookLibrary.tsx` | a lista de cartões vira `<Estante livros={filtered} … />` (no lugar do `pageGridClass(3)` com cartões). O ajuste local de hoje (capa ao lado e título inteiro) é substituído por esta chamada |
| `app/(workspace)/learning/books/components/PageReader.tsx` | na página de abertura (`content_type === "overview"`), `<CapaNaAbertura book={book} />` antes dos blocos |
| `FichaDoLivro.tsx` (da vitrine, já é do fork) | inclui `<CapaNaFicha book={book} />` |
| `LearningDashboard.tsx` | nada além do que a vitrine já faz: o `CartaoDaAprendizagem` da vitrine passa a usar `CapaNaEstante` em miniatura, com a imagem quando houver (R4.1) |

**Atenção à vitrine:** o design da vitrine (aprovado em 28/12) também muda o `BookLibrary.tsx` (ícone vira
`CapaDoLivro`, quadrado de 48 px). Como a estante substitui a lista inteira, a mudança da vitrine nesse arquivo deixa
de ser necessária; a `CapaDoLivro` dela segue valendo nos cartões de "Toda a aprendizagem". O `BookLibrary.tsx` do
local já tem o ajuste desta conversa (capa ao lado e título inteiro, sem commit), e quem pegar o arquivo primeiro
precisa saber disso.

## D7. Testes

- Backend `tests/multi_user/test_edutrilha_livros_capa.py`, com o modelo de imagem simulado (sem gastar):
  - admin gera e a chave e o arquivo aparecem; `versao` sobe a cada geração;
  - professor recebe 403 no `POST` e no `DELETE`;
  - leitor com acesso ao livro compartilhado baixa a capa; sem acesso, 404;
  - livro gerando dá 409;
  - apagar remove arquivo e chave;
  - `updated_at` e conteúdo não mudam;
  - o pedido montado não contém autor, revisor nem e-mail, e sempre traz as proibições;
  - falha do modelo devolve erro claro e não deixa arquivo pela metade.
- Front `web/tests/edutrilha-livros-capa.spec.tsx`: estante com e sem imagem; título longo inteiro; tábua por fileira;
  botões da capa só para admin; abertura mostra a capa; guarda de sync nas chamadas do D6.

## D8. Produção

- Sem DDL. A configuração do perfil de imagem em produção é feita pela tela, com o seu ok, no deploy.
- As capas são geradas **no local**, junto com os livros, e vão para produção com a pasta do livro, pelo caminho da
  publicação (spec 0008). Não se gera capa direto em produção.

## Riscos

- **Texto na imagem:** modelos de imagem às vezes escrevem letras mesmo proibidas. Mitigação: o admin vê a capa e gera
  de novo; o título oficial está sempre fora da imagem.
- **Estilo desigual entre livros:** mitigado pelo estilo fixo (`plano-v1`). Se mudar o estilo um dia, sobe para
  `plano-v2` e as capas antigas podem ser refeitas aos poucos.
- **Dependência da vitrine:** se a vitrine atrasar, a estante (D5, sem a ficha) pode vir antes. Só a seção da capa no
  modal espera a vitrine.
