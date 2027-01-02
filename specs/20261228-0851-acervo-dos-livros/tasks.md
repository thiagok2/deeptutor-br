# Tarefas: acervo para gerar os livros do professor (9º ano primeiro)

Status: aguardando aprovação do Thiago. Design aprovado em 28/12.

Regras desta rodada:
- Só ambiente local.
- Postgres só leitura.
- Nenhum arquivo do upstream alterado.
- Bases criadas pela tela, pelo Thiago.
- Nada commitado sem ok.
- Chamada à API paga só com ok de custo; testes no `gpt-4.1-mini`.

A cobertura dos descritores é de outra spec (conversa à parte, em andamento em 28/12).
- **Esperam essa conversa terminar:** subir as bases de questões (12) e a montagem final dos livros de questões (14, 16),
  sempre rodando `base` e `livro` de novo antes.
- **Não esperam:** testes (10), roteiro (11) e o livro da série (13, 15). Eles não dependem das questões; só a parte de
  questões da base é que muda.
- **Aviso da spec 20261228-1400 (cobertura), 28/12:** banco local novo pronto para recarregar os livros de questões.
  Anos leves (3º, 4º, 6º, 7º, 8º) com faltam 0 em MT e LP; MT 9º, MT 5º e LP 5º com 8 ou mais questões distintas em
  todos os descritores, mas ainda faltam 26 por nível (10 + 7 + 9). LP 9º ainda cobre níveis na tarefa 11a de lá (113).
  Antes de 12b, 14 e 16: rodar `base` e `livro` de novo para pegar as questões novas. Os livros do 9º podem ser
  remontados de novo quando sair a 11a. Resumo em `especialistas/questoes/cobertura/relatorio-final.md`. Só banco
  local: produção depende de ok, em outra rodada.

## Tarefas

**Decisão de 28/12 (custo):** por ora só se geram com IA os dois livros de série do 9º ano (MT e LP, US$ 5–10 cada no Sonnet 5.5). Os livros de questões e resoluções, montados sem IA, seguem livres. Os demais livros de série e os do gestor ficam para depois (a decisão vale para hoje) (previsão da cobertura completa: US$ 70–130).

### Bloco A: provar a montagem antes de escrever o resto

- [ ] 1. Spike do livro montado (D5a)
  - Script mínimo que cria, no espaço do admin local e pelo `BookStorage`, um livro com 1 capítulo e 1 página de um descritor
    de MT com figura (ex.: D1). A página tem:
    - texto de abertura;
    - figura com o SVG original;
    - quiz;
    - destaque com a resolução.
  - Conferir na tela: o livro abre, a figura aparece igual à do banco, o quiz responde e registra a tentativa sem IA.
  - Rodar o validador de figura do livro nas 111 figuras de MT 9º e listar as recusadas.
  - Descobrir se PNG embutido em SVG passa.
  - **Parar e mostrar ao Thiago** antes de seguir. Se a montagem não funcionar, o design volta para revisão.
  - _Requirements: R2, R8 · Design: D5a, A4_
  - **Feito em 28/12 (falta a conferência na tela):**
    - `livros/scripts/spike_livro_montado.py` criou o livro `bk_316218a2af`, "[Teste] Questões de Matemática 9º ano · D1",
      com 4 questões e 13 blocos (texto, depois figura, quiz e destaque por questão), lido pelo `BookEngine`. Não chamou IA.
    - Figuras: as 119 de MT 9º (111 sementes e 8 variantes) passam no validador do livro.
    - PNG: o saneamento do visualizador mantém `href` em `data:image/…`, então PNG embutido em SVG passa.
    - Achado: há sementes repetidas (ex.: MT9-2F1FD3 e MT9-1B90C8, mesmo enunciado e figura). A seleção (D5b) tira as
      repetidas pelo enunciado.

### Bloco B: conteúdo em arquivos

- [x] 2. `livros/catalogo.md`
  - Tabela completa: 1º; 2º; 3º–4º; 5º; 6º–8º; 9º; 1ª–2ª EM; 3ª EM; gestor. Para cada livro: tipo, componente, situação e
    bases.
  - Detalhe só dos 4 livros do 9º.
  - _Requirements: R1_
  - Feito em 28/12: 26 livros (18 de série, 6 de questões, 1 do gestor), com bases e questões de hoje por grupo e o que falta.
- [x] 3. Modelos de esqueleto em `livros/modelos/`
  - `esqueleto-serie.md`, `esqueleto-questoes.md`, `esqueleto-gestor.md`, cada um com no máximo 3.500 caracteres.
  - _Requirements: R2, R4 · Design: D2_
  - Feito em 28/12: série 1.614, questões 1.320, gestor 1.423 caracteres; marcadores `{COMPONENTE}`, `{ANOS}`,
    `{LISTA_DE_CAPITULOS_DA_MATRIZ}`, `{HABITO_DO_COMPONENTE}` e `{REDE}` preenchidos no esqueleto de cada livro.
- [x] 4. Esqueletos e intenções dos 4 livros do 9º (`livros/9ano/*/esqueleto.md` e `intencao.md`)
  - MT série com 9 capítulos.
  - LP série com os grupos de descritores conferidos na base `lingua-portuguesa-9ano`.
  - Os livros de questões listam por tema só os descritores que têm questão e fecham com "descritores sem questões no banco".
  - Contar caracteres (no máximo 3.500).
  - _Requirements: R3, R4 · Design: D2_
  - Feito em 28/12:
    - MT série: 9 capítulos, 2.251 caracteres.
    - LP série: 8 capítulos, 2.411 caracteres. Grupos tirados do LP9-02: procedimentos; coerência e coesão em duas
      partes; gênero, suporte e relação entre textos; variação e efeitos de sentido.
    - MT questões: 1.306 caracteres, 23 descritores mais o capítulo dos 14 sem questão.
    - LP questões: 1.290 caracteres, os 21 descritores.
    - Intenções: 637 (MT) e 662 (LP) caracteres. Os livros de questões não têm intenção, porque são montados.
- [x] 5. `especialistas/base/comum/neurodivergencia-na-sala.md`
  - TEA, TDAH, dislexia e discalculia: como apresentar, adaptar e avaliar, mais um bloco de LP e um de MT.
  - Só pedagogia; referências públicas citadas no arquivo; marcado "para revisão do Igor".
  - _Requirements: R6 · Design: D3_
  - Feito em 28/12, com cerca de 8 mil caracteres.
    - O cabeçalho concilia o arquivo com o cardápio DUA validado pelo Igor ("pela tarefa, nunca pelo diagnóstico"): o
      arquivo é formação do professor; ao falar de um aluno concreto, vale a necessidade da tarefa, e o PEI vem
      primeiro.
    - Referências: Leis 12.764/2012, 13.146/2015 e 14.254/2021; PNEEPEI 2008; NT MEC/SECADI 4/2014; CAST/DUA.
- [x] 6. `livros/selecao.json`
  - Até 8 questões por descritor, ordem de critérios do D5b, origens aceitas e pasta de externas.
  - _Design: D5b_
  - Feito em 28/12:
    - Questão do Tutor só entra com o portão aprovado (sem ambiguidade, resposta igual ao gabarito, mesmo descritor,
      distratores ok).
    - Repetidas são descartadas por similaridade ≥ 0,9; variante junto da semente só com nível diferente ou
      `sim_semente` < 0,6.
    - Ordem de escolha: níveis, figura, origem, menos usadas, id.
    - Pastas `livros/figuras/` e `livros/questoes-externas/` criadas, com LEIAME do formato.

### Bloco C: script das questões

- [x] 7. `livros/scripts/questoes_para_livros.py`, parte comum
  - Lê `tutor.questoes` (só leitura) e `livros/questoes-externas/`.
  - Aplica o `selecao.json` (D5b).
  - Aplica as figuras de `livros/figuras/` por id, sem nunca pedir figura à IA.
  - Relatório: por descritor, escolhidas, origem, com e sem figura.
  - _Design: D5b, A4_
  - Feito em 28/12. O subcomando `relatorio` grava `livros/gerado/selecao-<comp>-9ano.md` e leva uns 45 s para os dois
    componentes.
    - Repetida = mesma pergunta (enunciado e alternativas) sobre o mesmo texto-base. Em LP, várias questões diferentes usam
      o mesmo texto-base, então o texto-base sozinho não basta.
    - Laço com guarda: se a meta de figura não pode ser cumprida, segue sem ela.
    - **Achado:** cada semente do EduTrilha está **3 vezes** no banco (mesmo conteúdo, `item_edutrilha_id` diferente). As
      sementes distintas são **MT 77** (não 231) e **LP 80** (não 240). Na maioria dos descritores, as sementes são de um
      nível só.
    - Resultado: MT 9º com 128 questões em 23 descritores. D6, D9, D10, D14 e D22 ficam com 1 questão; D16 com 3; D1, D2,
      D13 e D32 com 4. LP 9º com 168 questões, 8 em cada um dos 21 descritores.
- [x] 8. Subcomando `base`: gera `livros/gerado/questoes-<comp>-9ano/Dxx.md`
  - Cabeçalho do descritor e as questões escolhidas, com id, texto-base, alternativas, gabarito, nota pedagógica e descrição
    da figura.
  - _Requirements: R8 · Design: D5_
  - Feito em 28/12: MT com 23 arquivos (176 KB) e LP com 21 (348 KB), em `livros/gerado/questoes-<comp>-9ano/`.
    - O texto de cada descritor vem da base do componente; todos foram encontrados.
    - Refazer apaga os .md antigos da pasta.
- [x] 9. Subcomando `livro`: monta o livro de questões (do spike para a versão completa)
  - Capítulo por tema, página por descritor e, por questão, figura, quiz e destaque.
  - Marcado nos metadados; refazer apaga e recria só ele.
  - _Requirements: R2, R10 · Design: D5a_
  - Feito em 28/12, no admin local (falta a conferência na tela):
    - **MT:** `bk_0f2cc0676a`, 6 capítulos, 25 páginas, 128 questões (40 com figura), mais a página dos 14 descritores sem
      questão.
    - **LP:** `bk_4fb293c557`, 7 capítulos, 22 páginas, 168 questões.
    - A ordem dos capítulos vem do `esqueleto.md`. Descritor que ganhar questão e não estiver no esqueleto vai ao
      capítulo de nome mais parecido com o tema dele na base.
    - A lista "sem questões" é calculada da base, não do esqueleto.
    - A abertura de cada página traz o texto do descritor e a faixa de níveis, sem IA.
- [x] 10. Testes do script (pytest, sem rede e sem LLM)
  - A seleção respeita o limite, os níveis e a regra das quase iguais.
  - A figura vem só do banco ou de `livros/figuras/`, e o teste confere que o script não importa cliente de LLM.
  - Refazer não toca outros livros.
  - _Design: D5a, D5b_
  - Feito em 28/12: `tests/multi_user/test_edutrilha_livros_questoes.py`, 11 testes passando, sem banco, rede ou LLM.
    Cobrem: máximo, rodízio de níveis, repetidas, mesmo texto-base, portão, variante e semente, meta de figura,
    resultado estável, figura da pasta e PNG, nenhum import de LLM, refazer só o próprio livro com a figura original.

### Bloco D: pela tela, com o Thiago

- [x] 11. `livros/roteiro.md`
  - Passo a passo com cliques, conforme o D7: criar base e subir arquivos, criar livro da série, rodar o script do livro de
    questões.
  - _Requirements: R9 · Design: D7_
  - Feito em 28/12, com os nomes reais da tela.
    - Partes: bases (esqueletos e neurodivergência já; questões depois da outra conversa); livro da série; livro de
      questões; revisão.
    - Cópias dos esqueletos com nome pronto para subir em `livros/gerado/esqueletos/`.
- [ ] 12. Thiago cria as bases pelo roteiro (parte a feita; parte b espera as questões)
  - Bases novas: `livros-esqueletos`, `livros-questoes-mt-9ano` e `livros-questoes-lp-9ano`.
  - Sobe o arquivo de neurodivergência na `comum` e reindexa.
  - Eu confiro a indexação.
  - _Requirements: R5, R6 · Design: D3_
  - **12a, feita em 28/12 pelo Claude a pedido do Thiago:** pela linha de comando do próprio DeepTutor
    (`python -m deeptutor kb create/add`), no ambiente local.
    - `livros-esqueletos` criada com os 2 esqueletos da série.
    - `neurodivergencia-na-sala.md` indexado na `comum` (agora 5 documentos); a busca já devolve o arquivo.
  - O Thiago tinha tentado pela tela; não chegou ao local, talvez tenha ido à produção. **Pendente:** conferir em produção
    e, se estiver lá, apagar (só com ok).
  - **12b**, as bases de questões, espera a outra conversa.

### Bloco E: os quatro livros

- [ ] 13. MT 9º, livro da série
  - Estimativa no `gpt-4.1` e no `claude-sonnet-5-5`; **Thiago escolhe**.
  - Conferir o sumário contra o esqueleto antes de confirmar.
  - Gerar e anotar o gasto no catálogo.
  - _Requirements: R10 · Design: D6, D7_
- [ ] 14. MT 9º, livro de questões (montado)
  - Rodar o script e conferir na tela as figuras e os gabaritos por amostra.
  - Se houver texto de abertura pela IA, só com ok de custo.
  - _Requirements: R10 · Design: D5a_
- [ ] 15. LP 9º, livro da série (como na tarefa 13)
  - _Requirements: R10_
- [ ] 16. LP 9º, livro de questões (como na tarefa 14)
  - _Requirements: R10_
- [ ] 17. Fechamento
  - Catálogo atualizado com estimativas, gastos e situação.
  - Lista de descritores ainda sem questão.
  - Revisão pedagógica entregue ao Thiago para a conversa com o Igor.
  - Commit só com ok.
  - _Requirements: critérios de aceite 1–5_
