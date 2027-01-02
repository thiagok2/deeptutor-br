# Tarefas: livros do 5º ano e livretos dos anos sem prova

Status: aprovadas em 02/01/2027. Tarefas 1 a 18 feitas, sem publicar; a 20 foi antecipada: os 18 livros estão em produção, escondidos. Falta a 19 (push e deploy, quando a outra frente terminar as telas) e a 21.
O Thiago pediu texto mais simples e objetivo; as metas de tamanho baixaram (LP e MT 5º, ~8 mil palavras; livretos, ~3 mil). Requisitos e design aprovados em 02/01.

Regras: textos escritos na sessão local, sem API paga. Commit, push, deploy e envio à produção só com ok, cada um no seu
momento.

## Bloco A: montador e partes comuns

- [x] 1. Montador `livros/scripts/montar_livro.py`
  - Lê `livro.yaml` e os capítulos, inclui as partes comuns e converte em blocos do livro.
  - Mantém o mesmo id ao montar de novo: capa, ficha e publicação ficam. Recusa livro sem a marca dele.
  - Sem `--aplicar`, só mostra o que faria.
  - _Requirements: R6.2, R6.3 · Design: D1, D2_
- [x] 2. Conferência automática e testes
  - Regras da D5 dentro do montador, e `tests/multi_user/test_edutrilha_livros_montar.py`, sem banco, rede ou IA.
  - Casos: montar duas vezes, capa e ficha preservadas, livro do 9º recusado, descritor faltando, sobra de "9º ano".
  - _Requirements: R4.4, R5.2, R7.2 · Design: D5_
- [x] 3. Partes comuns do 5º ano em `livros/comuns/`
  - `oficina-5ano.md` e `neurodivergencia.md`, condensadas do LP 9º e de `neurodivergencia-na-sala.md`.
  - _Requirements: R4.1 a R4.4 · Design: D1, D3_

## Bloco B: piloto, LP 5º

- [x] 4. Escrever os 7 capítulos em `livros/5ano/lp-serie/` (~8 mil palavras, 15 descritores)
  - _Requirements: R1, R5 · Design: D3_
- [x] 5. Montar no local, conferir na tela (computador e celular) e reler contra a base do 5º
  - _Requirements: R5.1, R7.2 · Design: D2, D5_
- [x] 6. **Parada:** Thiago confere tamanho, tom e atividades. Ajustes antes de seguir.
  - _Requirements: R7.1 · Design: D7_

## Bloco C: resto do 5º ano

- [x] 7. Escrever e montar o MT 5º em `livros/5ano/mt-serie/` (8 capítulos, ~8 mil palavras, 28 descritores)
  - Conferir de novo cada conta e cada resposta das atividades.
  - _Requirements: R1, R5 · Design: D3_
- [x] 8. Livros de questões do 5º (LP e MT)
  - Dois esqueletos, "5º ano" em `selecao.json` e id mantido ao montar de novo, sem mudar os livros do 9º.
  - Mostrar o relatório da seleção por descritor antes de montar.
  - _Requirements: R2 · Design: D2, D6_

## Bloco D: piloto dos livretos, LP 3º

- [x] 9. Tipo "Livreto" na ficha: `ficha.py`, `capa.py`, `ficha.ts` e testes
  - _Design: D4_
- [x] 10. Partes comuns `aula-3niveis.md` e `aula-1e2.md`
  - _Requirements: R3.4, R4.2 · Design: D1, D3_
- [x] 11. Escrever, montar e conferir o LP 3º em `livros/livretos/lp-3ano/` (5 capítulos, ~3 mil palavras)
  - _Requirements: R3, R5 · Design: D3, D5_
- [x] 12. **Parada:** Thiago confere o livreto.
  - _Requirements: R7.1 · Design: D7_

## Bloco E: os outros 13 livretos

- [x] 13. 4º ano (LP e MT) e MT 3º
- [x] 14. 1º e 2º anos (LP e MT)
- [x] 15. 6º, 7º e 8º anos (LP e MT)
  - Nas três: escrever, montar, passar na conferência automática e reler contra a base do ano.
  - _Requirements: R3, R5, R7.2 · Design: D3, D5_

## Bloco F: fechamento

- [x] 16. Capas dos 18 livros (~US$ 0,04 cada; 18 gerações no gpt-image-2, sem repetição)
  - _Requirements: R6.4_
- [x] 16a. Cada ano com a sua cor e cada livro do 1º ao 8º com a sua cena (pedido de 02/01): `capa.py` e `coresDoAno.ts`
- [x] 16b. Edição, lançamento e palavras-chave na ficha (pedido de 02/01)
  - Dica na estante e no "i" da linha do título; o clique no "i" abre os detalhes num modal.
  - A primeira publicação preenche o lançamento vazio com o dia.
  - `livros/fichas.yaml` + `aplicar_fichas.py`: todos na 1ª edição; Língua Portuguesa com Juliana Oliveira, sem revisor; Matemática com Igor Belo.
  - Fichas dos 4 livros do 9º atualizadas em produção em 02/01 (backup `~/backups/livros-20270102-130444.tgz`).
  - **Até o deploy:** não salvar ficha pela tela de produção (a versão de lá apaga edição, lançamento, palavras-chave e o tipo Livreto). Livro publicado antes do deploy fica sem lançamento: preencher depois.
- [x] 17. Atualizar `livros/catalogo.md` (situação, tamanho e gasto) e rodar as suítes do fork
- [x] 18. Commit, com ok
- [ ] 19. Push e deploy, com ok, depois de guardar a imagem atual e um backup
  - Leva também os commits de 02/01 que estão sem push.
  - _Design: D4, D7_
- [x] 20. Enviar os 18 livros à produção com `levar_livros_prod.py`, com ok. Chegam escondidos.
  - _Requirements: R7.3 · Design: D7_
- [ ] 21. **Parada:** Thiago publica pela ficha. Autor e revisor só entram depois da revisão dos dois em cada livro.
  - _Requirements: R7.3_
