# Tarefas: vitrine dos livros em "Toda a aprendizagem"

Status: aprovado pelo Thiago em 28/12/2026 (implementação liberada).

Regras desta rodada:
- Lógica só no fork (`deeptutor/edutrilha/livros/`, `web/features/edutrilha/livros/`). Nos arquivos do upstream entra
  só a chamada, cada uma com teste de guarda e uma linha na lista de `specs/docs/como-estender-o-fork.md`.
- Sem chamada de IA, sem DDL. Tudo local; nada em produção e nenhum commit sem ok.
- Pontos de parada para você: tarefas 5 e 9.

## Bloco A: ficha no backend

- [x] 1. Regra da ficha (D1)
  - `deeptutor/edutrilha/livros/ficha.py`: modelo da ficha (autor, revisor, tipo, componente, ano), validação (tipo
    `serie|questoes|gestor`, componente `LP|MT`, ano até 12 caracteres, nomes até 160), limpeza (campo vazio some,
    ficha vazia apaga a chave) e `gravar_ficha(book_id, ficha)` no acervo do admin, sem `await` entre ler e gravar,
    sem mexer em `updated_at`, `revision` e conteúdo; recusa livro em `compiling`.
  - Testes: grava e lê de volta; campos vazios somem; valores inválidos recusados; `updated_at`, páginas e `revision`
    intactos; livro em `compiling` recusado; livro inexistente dá erro próprio.
  - _Requirements: R3.1, R3.4, R3.7, R4.1 · Design: D1, D2_
  - Feito (28/12): `deeptutor/edutrilha/livros/ficha.py` (procura o livro no acervo próprio e, senão, no do admin).

- [x] 2. Rota `PUT /api/edutrilha/livros/{book_id}/ficha` (D2)
  - `deeptutor/edutrilha/livros/api.py`: só admin (403 para os outros), 404 para livro inexistente, 409 para
    `compiling`, 422 para valor inválido.
  - Entrada no `deeptutor/modules/manifests/server.json` e `router_index.json` refeito pelo script.
  - Testes: admin grava; professor recebe 403; 404, 409 e 422; a rota está no manifesto; `GET /api/v1/books` devolve a
    ficha no `metadata`, para o admin e para quem lê o livro compartilhado.
  - _Requirements: R3.4, R3.5 · Design: D2_
  - Feito (28/12): `api.py`, manifesto (order 854), `router_index.json` refeito; 10 testes em
    `tests/multi_user/test_edutrilha_livros_ficha.py`. O caso do leitor compartilhado fica coberto pelo `_book_payload` do
    upstream (copia o `metadata`); não ganhou teste próprio.

- [x] 3. Script dos livros montados grava a ficha (D3)
  - `livros/scripts/questoes_para_livros.py`: `edutrilha_ficha` com tipo `questoes`, componente e ano; opções
    `--autor` e `--revisor`.
  - Teste do trecho que monta o `metadata` (sem montar livro de verdade).
  - _Requirements: R3.6 · Design: D3_
  - Feito (28/12): `ficha_do_livro()` e as opções; teste em `test_edutrilha_livros_questoes.py` (12/12).

## Bloco B: tela

- [x] 4. Peças do fork (D4)
  - `web/features/edutrilha/livros/ficha.ts` (leitura, dedução pela marca `questoes-<comp>-<n>ano`, etiqueta, linha
    "Autor: … · Revisão: …"), `CapaDoLivro.tsx`, `CartaoDaAprendizagem.tsx`, `NumerosDosLivros.tsx`,
    `FichaDoLivro.tsx` (modal só admin) e `FichaNoLivro.tsx`.
  - Padrão claro do Painel; cores das capas da tabela do D4.
  - Testes: capa por tipo, por dedução e sem tipo; linha com autor só, revisor só, os dois e nenhum; números (disponíveis,
    em leitura, concluídos); botão da ficha só para admin; salvar chama a rota e atualiza o cartão sem recarregar.
  - _Requirements: R1, R2, R3.2, R3.5 · Design: D4_
  - Feito (28/12): as seis peças; no cartão, a linha da ficha e o subtítulo aparecem juntos (o "Compilando" de "O que
    precisa da sua atenção" não some). 13 testes em `web/tests/edutrilha-livros-vitrine.spec.tsx`.

- [ ] 5. Ligar no "Toda a aprendizagem" (D5) — **parada: você confere na tela**
  - `web/components/learning/LearningDashboard.tsx`: `NumerosDosLivros` antes dos filtros e `CartaoDaAprendizagem` nas
    duas listas.
  - Teste de guarda: o painel monta as duas peças do fork.
  - Conferência local: abrir `/learning` como admin e como professor (prévia), olhar capas, números e o botão da ficha.
  - _Requirements: R1, R2, R4.2 · Design: D5_
  - Ligado (28/12); falta a sua conferência na tela. O teste do upstream `learning-dashboard.spec.tsx` ganhou uma linha
    (`useListaGuiada` simulado), registrada na lista do fork.

- [x] 6. Ligar no topo do livro (D5); página "Livros" passou à spec `20261228-1625-capa-por-ia`
  - `BookSidebar.tsx`: `<FichaNoLivro book={book} />` abaixo do título.
  - `BookLibrary.tsx`: `CapaDoLivro` no lugar do ícone e linha da ficha antes da descrição.
  - Testes de guarda dos dois arquivos.
  - _Requirements: R2, R3.3 · Design: D5_
  - Feito (28/12): `BookSidebar.tsx` com guarda. O `BookLibrary.tsx` **não** foi tocado aqui: a spec
    `20261228-1625-capa-por-ia` (sessão paralela) trocou a grade pela `Estante`, que já lê `metadata.edutrilha_ficha`.

## Bloco C: fechamento

- [x] 7. Lista do fork
  - Uma linha por arquivo do upstream alterado (`LearningDashboard.tsx`, `BookSidebar.tsx`, `learning-dashboard.spec.tsx`,
    `server.json`) em `specs/docs/como-estender-o-fork.md`, com o motivo, o link desta spec e o teste de guarda.
  - _Design: D5, D6_

- [x] 8. Baterias
  - Testes novos do backend e do front; suíte do front inteira e `tests/multi_user` (comparar com as 3 falhas já
    conhecidas do front, que não são desta spec); checagem de tipos.
  - _Design: D6_
  - Feito (28/12): front 2.094 passaram, só as 3 falhas já conhecidas; `tests/multi_user` 1.090 passaram; tipos sem erro.

- [ ] 9. Preencher a ficha dos livros locais — **parada: você diz os nomes**
  - Pela tela, como admin: autor e revisor dos livros que existem hoje (você me passa os nomes, ou preenche direto).
  - Conferir de novo como professor: capas, linha da ficha no cartão e no topo do livro, sem botão de edição.
  - Depois: commit (com seu ok) e, no deploy, a mesma ficha em produção pela tela (D7).
  - _Requirements: R3 · Design: D7_
  - Feito local (28/12): os 4 livros do acervo do admin com Autor Igor Belo e Revisão Thiago Oliveira; questões MT/LP e
    série MT/LP, todos 9º. Gravado direto pela regra do fork (mesma validação da rota); `updated_at` intacto. Falta a
    conferência como professor e, em produção, preencher pela tela depois do deploy.
