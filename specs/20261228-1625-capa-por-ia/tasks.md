# Tarefas: capa do livro gerada por IA e estante digital

Status: aprovado pelo Thiago em 28/12/2026. Design aprovado em 28/12/2026.

Regras desta rodada:

- Lógica só no fork (`deeptutor/edutrilha/livros/`, `web/features/edutrilha/livros/`). Nos arquivos do upstream entra
  só a chamada, cada uma com teste de guarda e uma linha em `specs/docs/como-estender-o-fork.md`.
- **Depende da vitrine** (`20261228-1540-vitrine-dos-livros`): o Bloco A (estante) não depende e pode vir antes; os
  Blocos B e C usam o módulo `deeptutor/edutrilha/livros/` e o modal `FichaDoLivro.tsx` dela, e só começam depois que a
  vitrine tiver esses dois prontos.
- Testes nunca chamam o modelo de imagem de verdade (sempre simulado).
- Tudo local. Nada em produção, nenhuma configuração de modelo e nenhum commit sem ok.
- Pontos de parada para você: tarefas 3, 5, 8 e 10.

## Bloco A: estante em prateleira (não depende da vitrine)

- [x] 1. Peças da estante (D5)
  - `web/features/edutrilha/livros/Estante.tsx`: grade de capas em pé (~170 px, quantas couberem), tábua de
    prateleira em CSS embaixo de cada fileira, contínua de ponta a ponta; duas capas por linha em tela estreita.
  - `LivroNaPrateleira.tsx`: capa, título inteiro embaixo (sem corte), etiqueta "MT · 9º", percentual lido, botão de
    abrir, botão de apagar (como hoje) e etiqueta de estado (rascunho, compilando) sobre a capa.
  - `CapaNaEstante.tsx` (já existe, local): aceita a URL da imagem; sem ela, continua a capa desenhada.
  - Autor e revisor: o espaço fica pronto e lê `metadata.edutrilha_ficha` quando existir; sem ficha, a linha some.
  - _Requirements: R1.1–R1.5, R5.1 · Design: D5_

- [x] 2. Chamada no `BookLibrary.tsx` (D6)
  - Trocar a grade de cartões por `<Estante … />`, desfazendo o ajuste local de hoje (capa ao lado). Uma linha na
    lista de `como-estender-o-fork.md`.
  - Testes de front (`web/tests/edutrilha-livros-capa.spec.tsx`, parte da estante): título longo inteiro, capa
    desenhada sem imagem, capa com imagem quando houver, guarda de sync da chamada.
  - _Requirements: R1, R5.2 · Design: D5, D6_

  - Feito 28/12: `Estante.tsx`, `LivroNaPrateleira.tsx`, `CapaNaEstante.tsx` (aceita ficha e imagem); 7 testes em
    `web/tests/edutrilha-livros-capa.spec.tsx` passando; linha em `como-estender-o-fork.md`.

- [x] 3. **Parada:** você confere a prateleira na tela (localhost:8036, "Livros").
  - Conferida por Thiago em 28/12.

## Bloco B: capa no backend (depois do módulo da vitrine)

- [x] 4. Preço e perfil do modelo de imagem (D3)
  - Feito 28/12: `gpt-image-1-mini` em descontinuação; trocado por `gpt-image-2` (medium US$ 0,041, low US$ 0,005 por
    imagem 1024×1536). Acervo com uma refação por livro: ~US$ 2,15 (medium). Anotado no design (D3).
  - Conferir o preço por imagem do `gpt-image-1-mini` (1024×1536, qualidade `medium`) na página oficial da OpenAI e
    anotar no design, com a conta para 26 livros mais refações.
  - Se passar de US$ 5 no total, parar e trazer a alternativa (qualidade `low` ou outro modelo).
  - _Requirements: R3.1, R3.2 · Design: D3_

- [x] 5. **Parada:** você aprova o preço e cria o perfil de imagem pela tela de configurações (ou me dá o ok para eu
  criar no local). Até aqui, nada gastou.

- [x] 6. Regra da capa (D1, D4)
  - `deeptutor/edutrilha/livros/capa.py`:
    - pedido à IA com o estilo `plano-v1`, o assunto por tipo e componente e as proibições;
    - geração pelo `generate_image` do serviço `imagegen`, com o perfil do D3;
    - conversão para WebP 768×1024 e gravação atômica de `capa.webp`;
    - chave `edutrilha_capa` com versão, data, modelo e estilo;
    - linha no `log.md` do livro (op `capa`);
    - apagar a capa; recusa de livro em `compiling`.
  - Sem mexer em `updated_at`, `revision` e conteúdo.
  - Testes (modelo simulado): gera e grava; a versão sobe; apagar remove arquivo e chave; `compiling` recusado; o pedido
    não leva autor, revisor nem e-mail e sempre leva as proibições; falha do modelo não deixa arquivo pela metade.
  - _Requirements: R2.1–R2.6, R5.3 · Design: D1, D3, D4_

- [x] 7. Rotas da capa (D2)
  - Em `deeptutor/edutrilha/livros/api.py`: `GET` (quem pode abrir o livro, via `resolve_book`, cache longo com `?v=`),
    `POST` e `DELETE` (só admin; 403 para os outros; 404 e 409).
  - Testes: admin gera e apaga; professor recebe 403; leitor com acesso baixa a capa; sem acesso, 404; `compiling`,
    409.
  - _Requirements: R2.5, R2.7 · Design: D2_

  - Feito 28/12: perfil `imagegen-profile-openai` (gpt-image-2, 1024x1536, medium) no catálogo local; `capa.py` e
    rotas no `api.py` da vitrine; 7 testes em `tests/multi_user/test_edutrilha_livros_capa.py` (16 com os da ficha).

- [x] 8. **Parada:** gero **uma** capa de verdade (o livro de MT 9º série) para você aprovar o estilo antes das
  outras. Custo: uma imagem.
  - Gerada 28/12: MT 9º série (`bk_ccbab3e27e`), 26 s, ~US$ 0,04, 22 KB, sem texto na imagem. Estilo aprovado por Thiago em 28/12.

## Bloco C: capa na tela (depois do modal da vitrine)

- [x] 9. Ficha e abertura (D5, D6)
  - `CapaNaFicha.tsx` dentro do `FichaDoLivro.tsx` da vitrine: miniatura, "Gerar capa" / "Gerar de novo" / "Apagar
    capa", aviso de que gasta IA, estado "Gerando a capa…" e mensagem de erro.
  - `CapaNaAbertura.tsx` e a chamada no `PageReader.tsx` para a página "Como ler este livro".
  - Cartões de "Toda a aprendizagem": a `CapaDoLivro` da vitrine passa a mostrar a imagem quando houver.
  - Testes de front: botões só para admin; abertura mostra a capa; guardas de sync das chamadas.
  - _Requirements: R2.5–R2.7, R3.3, R4.1, R4.2 · Design: D5, D6_
  - Feito 28/12 (estilo aprovado por Thiago): `capa.ts` (chamadas), `CapaNaFicha.tsx` no modal da ficha (o modal não
    fecha durante a geração), capa na `FichaNoLivro` e no `CartaoDaAprendizagem` (`CapaDoLivro` com `imagem`),
    `CapaNaAbertura.tsx`. O `PageReader` não recebia o livro: ganhou a prop `livroDaAbertura`, passada pelo
    `BooksRoute` (duas linhas do upstream, na lista do fork). 13 testes de front no `edutrilha-livros-capa.spec.tsx`;
    junto com os da vitrine, 35 passam. "Só admin" fica no `BotaoDaFicha`, que já some para os outros.

- [x] 10. **Parada:** com o estilo aprovado, gero as capas dos 4 livros do 9º e você confere na estante.
  - Geradas 28/12: LP série `bk_a44ca3d21c` (livros, balões, pena), MT questões `bk_2820b08601` (prancheta com
    instrumentos), LP questões `bk_6bc9cfabc9` (prancheta com livros e pena); ~26 s cada, ~US$ 0,16 as 4 com a de MT.
    Nenhuma com texto. Conferidas por Thiago na estante em 28/12.

## Bloco D: fechamento

- [x] 11. Fechamento
  - Rodar todos os testes novos e os da vitrine e do acervo.
  - Anotar no `livros/catalogo.md` o gasto real das capas.
  - Lista de arquivos do upstream tocados em `como-estender-o-fork.md`.
  - Commit só com o seu ok. Produção (perfil de imagem e capas via publicação, D8) fica para o deploy, com ok à parte.
  - _Requirements: R3.2, R5 · Design: D7, D8_
  - Feito 28/12: 28 testes de backend (capa, ficha, livros de questões) e 35 de front (capa, vitrine, ficha) passam;
    tsc sem erro. Gasto das capas no `livros/catalogo.md`. Lista do fork com BookLibrary, PageReader (folha e capa),
    BooksRoute e o bloco das fórmulas no globals.css. Perfil de imagem e chave ficam só no `data/` (ignorado pelo git).
    Falta: commit (com ok) e, no deploy, o perfil `imagegen` em produção.
