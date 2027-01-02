# Design: livros do 5º ano e livretos dos anos sem prova

Status: aprovado pelo Thiago em 02/01/2027 com os tamanhos e as duas propostas. Requisitos aprovados em [requirements.md](requirements.md).

## O que já existe (conferido em 02/01)

- O script `livros/scripts/questoes_para_livros.py` monta livros sem IA, mas só os de questões. Ao montar de novo, ele apaga
  o livro e cria outro com **id novo**. A capa, a ficha e a publicação são ligadas ao livro e não passam para o novo.
- O leitor aceita texto, seção, destaque e figura (SVG ou Mermaid) já prontos. É o formato do LP 9º.
- A ficha aceita três tipos: série, questões e gestor. Não há "livreto".
- As bases têm a matéria-prima: no 5º, estações, descritores, como ensinar e quatro sequências; do 3º ao 8º, habilidades,
  erros comuns, ponte para a prova, níveis e quinzenas; no 1º e no 2º, habilidades, atividades e quinzenas.

## D1. Os textos ficam em arquivos (R6.1)

```
livros/
  comuns/        oficina-5ano.md, aula-3niveis.md, aula-1e2.md, neurodivergencia.md
  5ano/lp-serie/ livro.yaml, 01-….md, 02-….md …
  5ano/mt-serie/ idem
  5ano/lp-questoes/esqueleto.md, mt-questoes/esqueleto.md
  livretos/lp-3ano/ livro.yaml, 01-….md … (um por ano e componente)
```

- Um `.md` por capítulo. `#` é o título, `##` abre uma seção, `> **Atenção:**` vira destaque, e um bloco `svg` ou `mermaid`
  vira figura.
- `{{comum: neurodivergencia}}` inclui a parte comum. O `livro.yaml` guarda título, descrição, ano, componente, tipo, ordem
  dos capítulos e o id do livro.

## D2. Montador (R6.2, R6.3)

`livros/scripts/montar_livro.py <pasta>`, sem IA:

1. lê o `livro.yaml` e os capítulos, e troca as partes comuns;
2. roda a conferência da D5 e para se algo falhar;
3. grava o livro no espaço do administrador **sempre com o mesmo id**, trocando só o texto. Capa, ficha e publicação ficam.

Sem `--aplicar`, só mostra o que faria. O montador recusa um id que não tenha a marca dele, para nunca tocar nos livros do
9º. O script de questões ganha o mesmo cuidado com o id, só para os livros do 5º.

## D3. Estrutura dos livros

**Série do 5º ano**

| Capítulo | LP (~12 mil palavras) | MT (~14 mil palavras) |
|---|---|---|
| 1 | Estações e a oficina (comum) | Estações e a oficina (comum) |
| 2 | Procedimentos de leitura: D1, D3, D4, D6, D11 | Números naturais: D13 a D20 |
| 3 | Coerência e coesão: D2, D7, D8, D12 | Frações, decimais e porcentagem: D21 a D26 |
| 4 | Gênero e relação entre textos: D5, D9, D15 | Espaço e forma: D1 a D5 |
| 5 | Efeitos de sentido e variação: D10, D13, D14 | Grandezas e medidas: D6 a D12 |
| 6 | Neurodivergência (comum, com exemplos de LP) | Tratamento da informação: D27 e D28 |
| 7 | Fechamento: mini-simulado e erros por estação | Neurodivergência (comum, com exemplos de MT) |
| 8 | – | Fechamento: mini-simulado e erros por estação |

Cada descritor ocupa um bloco curto: o que é, o erro mais comum, a atividade por estação e a linha "Adaptação:". São cerca
de 500 palavras em LP e 300 em MT. No máximo uma figura por capítulo.

**Livreto (~4 mil palavras)**

| Capítulo | 3º, 4º, 6º, 7º e 8º | 1º e 2º |
|---|---|---|
| 1 | A aula em 3 níveis (comum) | Como é uma aula (comum) |
| 2 | O que ensinar no ano | O que ensinar no ano |
| 3 | Erros comuns e como agir | Erros comuns e como agir |
| 4 | Atividades simples por nível | Atividades com ajuda e desafio |
| 5 | O ano em quinzenas, adaptações e ponte para a prova | O ano em quinzenas e adaptações |

Nenhum deles tem quiz nem cartões, para ficarem simples.

## D4. Tipo "Livreto" na ficha

Entra um quarto tipo, `livreto`, em `deeptutor/edutrilha/livros/ficha.py`, `capa.py` e `web/features/edutrilha/livros/ficha.ts`.
Assim a estante não chama de "Série" um livro de 12 páginas. Essa mudança precisa de **um deploy** antes de os livretos
irem para a produção. Os livros do 5º não dependem dele.

## D5. Conferência automática (R7.2)

O teste `tests/multi_user/test_edutrilha_livros_montar.py` e o próprio montador conferem:

- tamanho dentro da tolerância de 20%;
- todos os descritores do 5º presentes, cada um com erro, atividade e "Adaptação:";
- as habilidades citadas existem na base do ano;
- nenhuma sobra de "9º ano" nem marca interna, como `{{` ou nome de arquivo;
- aviso de versão preliminar presente;
- estações só no 5º; 3 níveis só do 3º ao 8º, menos no 5º;
- montar duas vezes não cria outro livro, e a capa e a ficha ficam.

## D6. Questões do 5º ano (R2)

Dois esqueletos com os blocos da D3 e a entrada "5º ano" em `selecao.json`. O script e as regras são os mesmos do 9º. Pelo
banco local, todos os descritores têm pelo menos 8 questões antes do filtro de qualidade; a quantidade final sai do
relatório do script.

## D7. Ordem e paradas

1. Montador, conferência e partes comuns.
2. **LP 5º completo → parada: Thiago confere no local.**
3. MT 5º e os dois livros de questões.
4. **LP 3º completo → parada: Thiago confere no local.**
5. Os outros 13 livretos.
6. Capas pelo botão da ficha.
7. Commit, um deploy e envio à produção com `levar_livros_prod.py`, cada um com ok. Os livros chegam escondidos.

## Propostas aprovadas (02/01)

1. **Autor e revisor na ficha:** repetir "Autor: Igor Belo · Revisão: Thiago Oliveira", como no LP 9º, só **depois** que os
   dois tiverem revisado cada livro. Até lá, a ficha fica sem nomes.
2. **Tipo "Livreto":** criar, com o deploy que ele exige.
