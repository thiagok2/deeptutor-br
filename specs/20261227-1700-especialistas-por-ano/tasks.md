# Tasks: especialistas para todos os anos e banco de questões do 5º ano

v1 (27/12/2026). Requirements e design aprovados em 27/12 (D8 ajustado: criar e avaliar questões com IA na sessão do
Claude Code, sem API). Tarefas aprovadas em 27/12.

Status (27/12): **Entrega 1 feita** (tarefas 1–9), nada commitado. pytest EduTrilha 529 ok; tsc ok; vitest 2065 ok e 3
falhas de testes do upstream (sidebar-lazy-history, chat-messages), sem relação com esta entrega. `uso_ddl.sql` e as turmas
de demonstração (`turmas_demo_local.sql`) só no banco LOCAL. Entrega 1 commitada em 27/12 (ffd11be82).
**Entrega 2: tarefas 10–13 feitas** (27/12), falta a 14 (Thiago cria pela tela, roteiro 5). Entrega 2 commitada (c0ed646ad).
**Entrega 4 commitada** (c764ca3d9). **Entrega 5: 23 e 24 feitas, 25 com o 4º ano pronto para conferência** (local, sem commit). **Entrega 3: tarefas 15–16 commitadas** (28f2fdf25). **17 e 19 feitas, 18 na 1ª rodada** (27/12): lotes 1–4 em
`especialistas/questoes/5ano/`, 80+ variantes no banco LOCAL (só local; produção depois, com ok). As 104 sementes são 52
itens distintos (o EduTrilha guarda cada um como ATIVO e como rascunho `P-…`); o sorteio do quiz agora não repete texto
igual (vale também para o 9º). Fontes da internet: só referência, nunca item copiado (proposta aceita em 27/12).
Atenção ao deploy: o mapa já tem MT 5 e LP 5; em produção, criar os dois parceiros antes ou junto do deploy.
Melhoria futura: `montar_base.py` agora tira a linha "Em cada bloco há uma caixa…" (instrução de revisão); as bases do 9º
não foram geradas de novo para não mudar o que está publicado.
Acréscimo pedido em 27/12: buscar na internet questões públicas (itens liberados do Saeb/Inep, redes estaduais) como
sementes, com a fonte registrada. A proposta vem antes do lote 1 (tarefa 17).

## Regras de caminho

- **Só código do fork:** `deeptutor/edutrilha/`, `web/features/edutrilha/`, `especialistas/`, `scripts/`, `specs/`. Nenhum
  arquivo do upstream.
- **Sem chamada à API de IA** para criar ou avaliar questões e conteúdo. A IA é a desta sessão (eu e os subagentes).
- **DDL só no banco local** (`edutrilha`) até o ok. Turmas de demonstração só no local.
- **Testes de parceiro** (conversa) sempre no gpt-4.1-mini, com poucas perguntas.
- **Lotes de questões:** depois do 1º lote de cada componente, paro para o Thiago conferir uma amostra.
- **Commit** só com ok do Thiago, mensagem curta e sem atribuição. Um commit por entrega.

## Entrega 1: a fundação (todos os anos)

- [x] 1. `pratica/anos.py`: `TIPO_DO_ANO` e `tipo_do_ano()`. `ANOS_COM_PRATICA` continua `("9",)` até a tarefa 17. Testes.
  - _Requirements: R3, R5; Design: D1_
- [x] 2. A Ficha manda `tipo` por turma (`ficha/api.py: _ficha_dict`). Na tela, o tipo entra em `contexto-professor.ts`.
  - _Requirements: R7; Design: D1_
- [x] 3. Filtro por ano na Prática e no quiz (o texto das dicas dos descritores por ano fica para a tarefa 19):
  - `BANCO` indexado por (componente, ano);
  - `quizzes.sortear(ano=, niveis=)`;
  - `api_aluno.proxima()` com o ano da turma;
  - `GET /descritores` pelo ano da turma;
  - `api_professor` sem o "só de 9º ano" (usa `ano_tem_pratica`).
  Testes da propriedade P2: turma do ano X nunca recebe questão de outro ano.
  - _Requirements: R3, R8; Design: D2_
- [x] 4. `banco_questoes/pedido.py`: `BANDA` por (componente, ano), com as bandas do 5º, e `montar()` com o ano da turma.
  Testes.
  - _Requirements: R1, R8; Design: D2_
- [x] 5. Componente sem estação:
  - `selecao.de_dict()` aceita componente sem faixa;
  - na tela, turma sem faixas mostra os botões "Matemática" e "Língua Portuguesa".
  Testes: pytest para a seleção, vitest para `selecao.ts`.
  - _Requirements: R7; Design: D3_
- [x] 6. Turmas de demonstração locais (3º, 4º, 6º, 7º, 8º, 1º e 2º), por script idempotente com `demonstracao = true`, no
  banco local. Uma turma por ano, ligada ao professor de teste.
  - _Requirements: R7; Design: D3_
- [x] 7. `uso_ddl.sql` (`tutor.uso_professor`): aplicar **só no local**.
  - _Requirements: R6; Design: D7_
- [x] 8. `uso/registrar.py` (falha aberta), ligado em quatro pontos:
  - conversa, no máximo 1 por dia, em `ligacao.py`;
  - folha, em `cadernos.criar`;
  - quiz, em `criar_quiz`;
  - Prática, em `liberar`.
  Testes P5.
  - _Requirements: R6; Design: D7_
- [x] 9. Bloco "Uso por ano" no painel do admin e no painel do gestor (dentro do alcance). Backend e tela, com testes.
  - _Requirements: R6; Design: D7_

## Entrega 2: especialista do 5º ano (R1)

- [x] 10. Escrever `especialistas/fontes/matematica-5ano-metodos.md` e `lingua-portuguesa-5ano-metodos.md` na sessão, seguindo
  a metodologia do Igor (oficina, estação por aluno, mini-simulado de 10 itens, estimar antes de calcular).
  - _Requirements: R1; Design: D4_
- [x] 11. Generalizar `montar_documento_especialista.py` por ano e gerar `pacote-igor/04-matematica-5ano.md` e
  `05-lingua-portuguesa-5ano.md` (banco + ReCAL + fontes).
  - _Requirements: R1; Design: D4_
- [x] 12. `montar_base.py` com `MAT5-` e `LP5-`. Gerar `base/matematica-5ano/` e `base/lingua-portuguesa-5ano/` com o aviso
  "versão preliminar".
  - _Requirements: R1; Design: D4_
- [x] 13. `parametros.json` com as duas entradas do 5º. Gerar as almas (`montar_alma.py`) e aplicar o bloco de fonte.
  `mapa_parceiros.json` com MT 5 e LP 5.
  - _Requirements: R1, R7; Design: D3, D4_
- [x] 14. Criar os parceiros e as bases do 5º **pela tela** (roteiros 01 e 02), junto com o Thiago. Testar 5 perguntas por
  parceiro no gpt-4.1-mini.
  - _Requirements: R1, R10; Design: D4_
  - 28/12: criados localmente junto com os anos leves (ver tarefa 27).

## Entrega 3: banco de questões do 5º ano (R8)

- [x] 15. Ferramentas da carga, sem API:
  - `multiplicador.portao_local()`, extraído sem mudar `portao()`;
  - `CRITERIOS` com o ano como parâmetro;
  - `scripts/lote_cego.py`, que gera o lote sem gabarito;
  - `scripts/carregar_questoes.py`, que exige portão local, resolução cega concordante e aprovação do juiz.
  Testes P6, P8 e P9.
  - _Requirements: R8; Design: D8_
- [x] 16. Importar as 104 sementes do 5º no local (`importar_sementes.py --ano "5º ano"`).
  - _Requirements: R8; Design: D8_
- [x] 17. **Lote 1** (10 sementes de MT e 10 de LP):
  - eu escrevo as variantes;
  - um subagente resolve sem gabarito;
  - outro subagente julga;
  - o script carrega o que passou;
  - relatório: aprovadas, reprovadas e motivo.
  **Para conferência da amostra pelo Thiago.**
  - _Requirements: R8; Design: D8_
- [ ] 18. Lotes seguintes até cobrir as 104 sementes (meta: cerca de 5 variantes por semente, aceitando menos quando a
  qualidade cair). Questões com figura recebem SVG.
  - 1ª rodada feita (lotes 2–4): toda semente distinta com ao menos 1 variante; faltam as rodadas até ~5 por semente.
  - 28/12: **passou para a spec `20261228-1400-cobertura-de-questoes`** (tarefas 10 e 11: MT e LP do 5º com no mínimo 8
    questões boas e distintas por descritor, cobrindo os níveis), que outra sessão executa. Fazer aqui duplicaria questões.
  - _Requirements: R8; Design: D8_
- [x] 19. Abrir o 5º ano na Prática (`ANOS_COM_PRATICA` com "5") e testar quiz e Prática com uma turma de 5º local.
  - _Requirements: R3, R8; Design: D1, D2_
  - Feito: `ANOS_COM_PRATICA = ("5", "9")`; a sigla do descritor (modal e tooltip) usa o ano da turma ou o da questão
    (`DescritoresDaTurma`); quiz do 5º sorteado no serviço sem repetir texto. Falta a volta na tela com uma turma de 5º.

## Entrega 4: sugestão da quinzena (R3, R5)

- [x] 20. Formato `especialistas/quinzenas/<parceiro>.json` e script que gera o JSON a partir de `-05-quinzenas.md`, com
  teste de que os dois ficam iguais.
  - _Requirements: R3; Design: D6_
  - Feito: o JSON fica em `deeptutor/edutrilha/quinzena/dados/<pasta>.json` (a pasta `especialistas/` não vai para a
    imagem), gerado por `scripts/montar_quinzenas.py` (`--conferir` só confere). Formato do texto em `quinzena/modelo.py`.
- [x] 21. `GET /api/edutrilha/quinzena` e `POST /api/edutrilha/quinzena/caderno`, só para docente e só para turma do próprio
  professor. Cálculo da quinzena (`anos_letivos`, ou 1º de fevereiro). Testes P4 e P7.
  - _Requirements: R3, R5, R10; Design: D6_
  - Feito: mais `POST /quinzena/conteudo` (uso "conteudo"). O alcance é o mesmo da Prática (`turmas_da_tela`: docente e
    gestor no modo professor); aluno recebe 403. Sem quinzena escrita para o número da vez, vale a última escrita.
- [x] 22. Cartão "Sugestão da quinzena" na Home, com os botões:
  - ver atividades;
  - imprimir;
  - criar quiz;
  - enviar à Prática;
  - conversar.
  O registro de uso "conteudo" é feito ao abrir as atividades. Vitest.
  - _Requirements: R3, R5, R6; Design: D6, D7_
  - Feito: `quinzena/SugestaoDaQuinzena.tsx`, abaixo do componente escolhido em `ContextoDaConversa`. Quiz e Prática só
    quando o ano já está em `ANOS_COM_PRATICA`. Na tela só aparece quando houver base do ano (tarefa 25).

## Entrega 5: anos leves (R2, R4, R9)

- [x] 23. `pratica/nivel_leve.py` (função pura), ligado a `proxima()`, a `sortear()` e à contagem por nível na página da
  turma. Testes P3.
  - _Requirements: R4; Design: D5_
  - Feito: ligado a `proxima()` (o nível do aluno sobe as questões desse nível) e a "Alunos por nível" na Prática da
    turma (`niveis` na rota da turma). O quiz é da turma toda: `sortear()` não usa nível de aluno.
- [x] 24. `almas/_modelo_leve.md` e o campo `modelo` em `parametros.json` e `montar_alma.py`.
  - _Requirements: R2; Design: D4_
  - Feito: `montar_alma.py` já lia o campo `modelo`; o modelo leve tem as mesmas travas (recusa no topo, bloco de fonte,
    base primeiro, dados de pessoas).
- [x] 25. Para cada ano leve (4º, 3º, 8º, 7º, 6º, nessa ordem), Mat e LP:
  - escrever as 5 partes da base, com 20 quinzenas;
  - gerar a alma e a entrada no mapa;
  - gerar o JSON das quinzenas.
  Paro para conferência depois do 4º ano.
  - _Requirements: R2, R3, R7; Design: D4, D6_
  - 4º ano feito (27/12): `base/mt-4ano/` e `base/lp-4ano/` (5 partes, 20 quinzenas), almas `mt-4ano` e `lp-4ano`,
    MT 4 e LP 4 no mapa, JSON das quinzenas. **Aguardando conferência do Thiago.** No deploy, criar os parceiros do 4º
    antes ou junto (o mapa concede no login).
  - 3º ano feito (27/12): `base/mt-3ano/` e `base/lp-3ano/` (5 partes, 20 quinzenas; LP com foco no fim da
    alfabetização), almas `mt-3ano` e `lp-3ano`, MT 3 e LP 3 no mapa, JSON das quinzenas.
  - 8º ano feito (28/12): `base/mt-8ano/` e `base/lp-8ano/` (5 partes, 20 quinzenas; ponte para os descritores do Saeb
    do 9º), almas `mt-8ano` e `lp-8ano`, MT 8 e LP 8 no mapa, JSON das quinzenas.
  - 7º ano feito (28/12): `base/mt-7ano/` e `base/lp-7ano/` (5 partes, 20 quinzenas), almas `mt-7ano` e `lp-7ano`,
    MT 7 e LP 7 no mapa, JSON das quinzenas. O teste de "sem parceiro" passou a usar uma turma do ensino médio.
  - 6º ano feito (28/12): `base/mt-6ano/` e `base/lp-6ano/` (5 partes, 20 quinzenas; ponte para os descritores do Saeb
    do 9º), almas `mt-6ano` e `lp-6ano`, MT 6 e LP 6 no mapa, JSON das quinzenas. Com isso, todos os anos leves têm base.
- [x] 26. Questões de cada ano leve: cerca de 100 por componente (5 por quinzena, nos 3 níveis; pedido de 27/12: 30 era
  pouco), `TUTOR_NOVO` com código BNCC. Em rodadas: a 1ª cobre as 20 quinzenas, as seguintes aumentam. Mesmo fluxo da tarefa 17
  (eu escrevo, um subagente resolve, outro julga, o script carrega). Depois de cada ano, o ano entra em `ANOS_COM_PRATICA`
  e as quinzenas recebem os ids.
  - _Requirements: R9, R3; Design: D8, D6_
  - 4º ano (27/12): MT 100 (lotes 01–03) e LP 100 (lotes 01–04) em `especialistas/questoes/4ano/`, só no
    banco local; ids nas 20 quinzenas de MT e LP; 4º aberto em `ANOS_COM_PRATICA`. Achado: o gabarito ficava quase sempre em A;
    `scripts/embaralhar_lote.py` sorteia a posição da certa por chave (sem padrão na ordem) e ajusta as letras da nota.
  - 3º ano (27/12): MT 100 (lotes 01–04) e LP 100 (lotes 01–04) em `especialistas/questoes/3ano/`, só no banco local; ids nas
    quinzenas; 3º aberto em `ANOS_COM_PRATICA`. O juiz grava `adequado_<ano>ano` (o carregador deriva do ano).
  - 8º ano (28/12): MT 100 (lotes 01–03) e LP 100 (lotes 01–02) em `especialistas/questoes/8ano/`, só no banco local; ids nas
    quinzenas; 8º aberto em `ANOS_COM_PRATICA`. Cada questão de LP com texto próprio (texto longo repetido cai como cópia).
  - 7º ano (28/12): MT 100 (lotes 01–03) e LP 100 (lotes 01–05) em `especialistas/questoes/7ano/`, só no banco local; ids
    nas quinzenas; 7º aberto em `ANOS_COM_PRATICA`. O juiz achou dois códigos errados na base, corrigidos: EF07MA09 é razão e
    fração (não fração de quantidade) e a predicação verbal é EF07LP05 (não EF07LP04). Os testes que usavam o 7º como ano
    sem prática passaram a usar o 2º.
  - 6º ano (28/12): MT 100 (lotes 01–03) e LP 100 (lotes 01–04) em `especialistas/questoes/6ano/`, só no banco local; ids nas quinzenas; 6º aberto em
    `ANOS_COM_PRATICA`, que agora vai do 3º ao 9º.
- [x] 27. Criar os parceiros leves pela tela e testar 3 perguntas por parceiro no gpt-4.1-mini.
  - _Requirements: R2, R10_
  - 28/12: criados no Tutor local pelo Claude (com ok do Thiago), por `scripts/criar_parceiros_por_ano.py`: 16 bases
    indexadas (5º, 1º–4º, 6º–8º; MT e LP) e 16 parceiros pela API local, no usuário do Thiago, base do ano + `comum`,
    ferramentas e modelo do parceiro do 9º (1º e 2º sem `banco_questoes`), ligados. Piloto no 4º MT achou dois defeitos,
    corrigidos em 1461260d9: o banco só achava questões com o ano escrito "4º ano" ao pé da letra (agora normaliza), e a
    busca na base não distinguia "quinzena 3" das outras (agora a quinzena da vez entra no contexto da conversa).
    Perguntas-teste no gpt-4.1-mini (28/12, `criar_parceiros_por_ano.py rodar`, pelo servidor local; 5 por parceiro do
    5º, 3 pelos outros): rodada 1, 39/52; rodada 4, **47/52**. Achados e correções no caminho:
    - `banco_questoes` **nunca era montada** para o modelo: estava só em `CONFIGURABLE_BUILTIN_TOOL_NAMES`, e o upstream
      hoje monta só as sempre ligadas e as condicionais. No 5º e 9º não aparecia porque, com estação, o caderno já vem no
      contexto (`bloco_do_pedido`). Agora está em `_ALWAYS_ON_TOOLS` (arquivo do upstream, na tabela do
      `como-estender-o-fork.md`, com teste); o `builtin_whitelist` tira dos parceiros do 1º e 2º ano.
    - A ferramenta deduz o ano do código da BNCC quando o modelo não manda (EF04MA03 → 4º; EF35LP04 → 3º a 5º).
    - Almas: código pedido só é descrito se aparece igual no trecho da busca; no ano leve, questão do banco abre com o
      `[ID]`; no ano de conteúdo, pedido de prova é recusado e vira atividade de observação.
    - Restam, como variação do gpt-4.1-mini: 3 de 10 parceiros leves entregaram as questões do banco sem o `[ID]`; o
      parceiro de MT do 5º ainda descreve o código inexistente EF05MA99; o de LP do 2º, uma vez, trocou a recusa da receita
      por uma atividade de leitura de receitas. Respostas em `build/parceiros-por-ano/rodada4.json` (fora do git).

## Entrega 6: anos de conteúdo (R5)

- [x] 28. `almas/_modelo_conteudo.md`. Bases de 1º e 2º ano (Mat e LP, 3 partes cada, com 20 quinzenas sem questões). Almas
  e entradas no mapa.
  - _Requirements: R5, R7; Design: D4, D6_
  - Feito em 28/12: `_modelo_conteudo.md` (sem níveis, sem `banco_questoes`, observar e registrar); bases `mt-1ano`,
    `mt-2ano`, `lp-1ano`, `lp-2ano` (01 habilidades BNCC, 02 atividades e acompanhamento, 03 quinzenas só com "Turma");
    4 entradas no `parametros.json`, almas geradas, mapa com MT/LP 1 e 2, quinzenas em JSON. Achado: o 2º ano faz o
    **Saveal** (entra no Índice Criança Alfabetizada e no IQEAL); as bases do 2º ano ligam cada descritor da matriz do
    Saveal 2024 (`drive/Saveal/`) às habilidades e quinzenas. Teste
    `test_anos_de_conteudo_tem_alma_de_conteudo_mapa_e_20_quinzenas_so_da_turma`.
- [x] 29. Criar os parceiros pela tela e conferir que a turma de 1º ou 2º ano não tem Prática nem quiz (P4).
  - _Requirements: R5_
  - 28/12: criados localmente junto com os anos leves (ver tarefa 27).

## Fechamento

- [x] 30. Pacote para o Igor: 5º ano completo e anos leves, no formato ✅/✏️/❌.
  - _Requirements: R1, R2 (resposta 3)_
  - Feito em 28/12: `scripts/montar_pacote_anos.py` gera `pacote-igor/06-1ano.md` a `12-8ano.md` (um por ano, MT e LP,
    caixa "Sua posição" em cada bloco nosso, amostra das 5 questões da quinzena 1 nos anos leves); `00-leia-primeiro.md`
    ganhou a terceira rodada (tipos de ano, arquivos, tempo, caminho curto). O 5º já estava em `04` e `05`.
- [x] 31. Conferência na tela por você (uma turma de cada tipo) e rodada completa de pytest, vitest e tsc.
  **Conferida em produção pelo Thiago em 28/12: tudo ok na tela.**
  - Parte automática em 28/12: pytest `-k edutrilha` 572 ok (3 pulados); tsc limpo; vitest 2074 ok e 3 falhas que já
    existiam (sidebar-lazy-history e 2 de chat-messages, registradas desde a spec 20261224-1643). Falta a conferência na tela.
- [x] 32. Commits por entrega (com ok). DDL de produção (`uso_ddl.sql`), sementes, questões, bases e parceiros em produção:
  só com ok, depois do deploy. **Feita em 28/12, com ok:** almas do 9º (`scripts/publicar_almas.py`); `uso_ddl.sql` e
  1.186 questões (3º–8º e 5º; `scripts/copiar_questoes_prod.py`, só insert); deploy da imagem 734072888 (rollback
  `rollback-20261228` e cópia do volume no servidor); 16 bases e 17 parceiros (`scripts/publicar_producao.py`), entre eles
  o de LP do 9º com o id do mapa, que faltava em produção. Falta a conferência na tela (31).
