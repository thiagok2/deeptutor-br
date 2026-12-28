# Design: vitrine dos livros em "Toda a aprendizagem"

Status: aprovado pelo Thiago em 28/12/2026. Requisitos aprovados em [requirements.md](requirements.md).

Premissa (resposta 1): continuar alinhado ao upstream. Toda a lógica mora no fork (`deeptutor/edutrilha/livros/` e
`web/features/edutrilha/livros/`). Nos arquivos do upstream entra só a chamada, e cada um vai para a lista de
`specs/docs/como-estender-o-fork.md`, com um teste que falha se um sync apagar a chamada.

## D1. Onde ficam os campos novos: no `metadata` do livro

O livro (`deeptutor/book/models.py`, classe `Book`) já tem um `metadata` livre, gravado no `manifest.json` e devolvido
por `GET /api/v1/books` e `GET /api/v1/books/{id}`, inclusive para quem lê o livro compartilhado do admin. Os campos vão
numa chave só:

```json
"metadata": {
  "edutrilha_ficha": {
    "autor": "Fulana de Tal",
    "revisor": "Igor Souza, Beltrano",
    "tipo": "questoes",
    "componente": "MT",
    "ano": "9º"
  }
}
```

- Sem mudança no modelo, no banco nem nas rotas do upstream. Livro sem a chave segue igual (R4.1).
- `tipo`: `serie`, `questoes` ou `gestor`. `componente`: `LP` ou `MT`. `ano`: texto curto (`9º`, `3º–4º`, `1ª–2ª EM`).
- `autor` e `revisor`: texto livre, nomes de pessoa, mais de um separado por vírgula (R3.7). Até 160 caracteres cada.
- Campo vazio some da chave; a ficha toda vazia apaga a chave.

## D2. Rota do fork para gravar a ficha

Módulo novo `deeptutor/edutrilha/livros/` (`ficha.py` com a regra e `api.py` com a rota):

- `PUT /api/edutrilha/livros/{book_id}/ficha`, corpo com os cinco campos, resposta com a ficha gravada.
- Só administrador (`get_current_user().is_admin`, como no Painel); os outros recebem 403 (R3.5).
- Lê e grava no acervo do admin (`BookStorage(path_service=get_admin_path_service())`), onde ficam os livros
  publicados. Ler, mudar e gravar sem `await` no meio, como pede a nota de `storage.py` (escrita atômica, processo
  único).
- Não mexe em `updated_at` nem em `revision`: a ficha não é conteúdo, e o "há 20 minutos" do cartão e a ordem da lista
  continuam valendo para o conteúdo (R3.4).
- **Livro gerando:** o compilador carrega o livro, trabalha e grava de novo; uma ficha gravada no meio seria apagada.
  Por isso a rota recusa com 409 ("Espere o livro terminar de gerar") quando o status é `compiling`.
- Registro: uma entrada no `deeptutor/modules/manifests/server.json` (`/api/edutrilha/livros`, auth `authenticated`) e
  `router_index.json` refeito pelo script, como nas outras rotas do fork.

## D3. Tipo, componente e ano deduzidos dos livros montados

Os livros de questões já montados (marca `edutrilha_livro_montado`, ex.: `questoes-mt-9ano`) ganham capa sem ninguém
preencher: quando a ficha não diz o tipo, a tela deduz tipo `questoes`, componente e ano da marca. A ficha preenchida
sempre vence a dedução.

O script `livros/scripts/questoes_para_livros.py` (do fork) passa a gravar `edutrilha_ficha` com tipo, componente e
ano, e aceita `--autor` e `--revisor` (R3.6). Sem as opções, os dois ficam vazios e entram depois pela tela.

## D4. Tela: componentes do fork

Pasta nova `web/features/edutrilha/livros/`:

| Arquivo | O que faz |
| --- | --- |
| `ficha.ts` | lê a ficha do `metadata`, aplica a dedução do D3 e monta a etiqueta ("MT · 9º") e a linha "Autor: … · Revisão: …" |
| `CapaDoLivro.tsx` | quadrado de 48 px com ícone e cor do tipo e a etiqueta embaixo (R2) |
| `CartaoDaAprendizagem.tsx` | o cartão no padrão claro do Painel, para livros (com capa e linha da ficha) e para os outros itens (ícone em quadradinho azul-claro); título em até 2 linhas, mesma altura na linha (R1.1, R1.3) |
| `NumerosDosLivros.tsx` | três quadros no estilo do Painel: disponíveis, em leitura (progresso entre 0 e 100) e concluídos (100) (R1.2) |
| `FichaDoLivro.tsx` | botão "Ficha do livro" (só admin, dentro de `SoAdmin`) que abre um modal com os cinco campos e grava pela rota do D2 |
| `FichaNoLivro.tsx` | no topo do livro: a linha da ficha e, para o admin, o botão; guarda a ficha salva no próprio estado, sem recarregar a página |

Capas (cores suaves da paleta, R2.4):

| Tipo | Ícone | Cor |
| --- | --- | --- |
| Série | livro aberto | azul-claro (`#dbe7fd` com ícone `#1d4ed8`) |
| Questões e resoluções | lista com marcas | azul-céu (`#e0f2fe` com `#0369a1`) |
| Gestor | gráfico de barras | lilás claro (`#ede9fe` com `#6d28d9`) |
| Sem tipo | livro aberto | o cinza-azulado de hoje |

LP e MT aparecem na etiqueta; a cor fica pelo tipo, para o conjunto não virar arco-íris.

No cartão, o botão da ficha fica fora do link (canto do cartão), para o clique nele não abrir o livro.

## D5. Chamadas nos arquivos do upstream

| Arquivo | Mudança |
| --- | --- |
| `web/components/learning/LearningDashboard.tsx` | `<NumerosDosLivros livros={sources.books} />` antes dos filtros; nas duas listas, `CartaoDaAprendizagem` no lugar de `LearningCard`, com as mesmas props e `livros={sources.books}` |
| `app/(workspace)/learning/books/components/BookSidebar.tsx` | `<FichaNoLivro book={book} />` logo abaixo do título (R3.3) |
| ~~`app/(workspace)/learning/books/components/BookLibrary.tsx`~~ | passou à spec `20261228-1625-capa-por-ia` (estante), que já lê a ficha (28/12) |
| `deeptutor/modules/manifests/server.json` | a rota do D2 (e `router_index.json` refeito) |

`LearningCard.tsx` não muda: Trilha de Domínio, Prática e Leitura imersiva continuam com o mesmo componente em
outras telas (R4.2).

## D6. Testes

- Backend `tests/multi_user/test_edutrilha_livros_ficha.py`: admin grava e lê de volta; professor recebe 403; valores
  inválidos (tipo, componente, tamanho) dão 422; campo vazio some; livro gerando dá 409; `updated_at` e conteúdo não
  mudam; a rota está no manifesto.
- Front `web/tests/edutrilha-livros-vitrine.spec.tsx`: capa por tipo e por dedução; linha da ficha com um, dois ou
  nenhum campo; números do topo; o painel usa `CartaoDaAprendizagem` e `NumerosDosLivros` (guarda de sync); topo do
  livro mostra a ficha; o botão só aparece para admin.

## D7. Produção

Sem DDL. Depois do deploy, a ficha dos livros de produção é preenchida pela própria tela (admin). Os livros de questões
montados já aparecem com capa pela dedução do D3.

## Riscos

- O upstream pode mudar o `LearningDashboard` ou o `BookSidebar`; os testes de guarda avisam no próximo sync.
- Se um dia o upstream gravar algo em `metadata.edutrilha_ficha` (improvável pelo prefixo), haveria conflito; o
  prefixo `edutrilha_` segue o padrão da marca dos livros montados.
