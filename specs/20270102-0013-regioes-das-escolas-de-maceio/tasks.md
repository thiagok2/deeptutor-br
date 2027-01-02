# Tarefas: regiões das escolas de Maceió

Status (02/01/2027): tarefas 1–16 e 18–23 feitas (push, banco de produção e base do gestor publicada); falta 17
(conferência do Thiago na tela) e 24 (deploy do sis2tea), cada um com ok. Design aprovado em 02/01 (localização em colunas
novas de `observatorio.instituicoes`). Tudo no banco local primeiro; produção só com ok; um deploy só no fim.

## Banco e carga

1. [x] DDL `scripts/observatorio/19_localizacao.sql` (idempotente, `IF NOT EXISTS`): as 10 colunas novas de
   `observatorio.instituicoes`, as tabelas `observatorio.regiao_apelido` (semeada com R1–R8 de Maceió), `observatorio.escola_bairro_variacao` e
   `observatorio.escola_bairro_correcao`
   (sem chave estrangeira), comentários de tabela e coluna, `SELECT` para `tutor_app`. Rodar no local.
   Feito 02/01: rodado 2x no local (10 colunas, 8 apelidos, 2 tabelas; a 2ª sem efeito). Nenhuma consulta usa `select *`
   em `instituicoes`.
2. [x] Script `scripts/observatorio/contexto/ibge_bairros.py <pasta> [UF...]`: baixa `AL_bairros_CD2022.zip` do IBGE,
   leitor curto de `.shp` (polígono) e `.dbf` sem biblioteca nova; grava `staging.ibge_bairro` (atributos + GeoJSON) e
   `observatorio.bairro` (nome, nome de busca, região com o nome do IBGE e o apelido de Maceió R1–R8, polígonos com 4 casas) pela função `gravar`.
3. [x] No mesmo script: `observatorio.regiao_contorno` pelas arestas não compartilhadas dentro da região; imprimir
   quantas arestas ficaram soltas (se a malha não bater vértice a vértice, a tela usa o plano B do design 3.2).
4. [x] No mesmo script: semear as 7 variações de 19/12 em `escola_bairro_variacao` (só as que faltam) e preencher as
   colunas de localização de `instituicoes` pela ordem do design 2.3 (correção → nome → variação → CEP → sem).
   Resumo impresso: escolas por caminho, por região, e a lista das sem bairro.
5. [x] Conferência no local: 50 bairros de Maceió em 8 regiões, iguais à imagem; as 158 escolas municipais do EduTrilha
   com região (1 pelo CEP, R4); todas as redes, perto de 515 de 517; listar para o Thiago as que ficarem sem bairro e
   as casadas por CEP.
   Feito 02/01 (2–5): `ibge_bairros.py` rodado no local em 13 s. AL: 125 bairros em 6 municípios, 8 regiões (só Maceió),
   cada região com 1 ou 2 linhas de borda e nenhuma ponta solta. Maceió: 516 de 517 escolas em funcionamento com bairro
   (sem: E. E. Profª Malba Lins Costa, "NOVO MUNDO", CEP 57045750, para o Thiago); os 50 bairros batem com a imagem;
   as 158 municipais do EduTrilha com região (11 por variação, 1 pelo começo do CEP: Tradutor João Sampaio → Petrópolis).
   Variações novas: Benedito Bentes 1/2, Clima Bom I/II/1/2. Regra do CEP ganhou o começo do CEP (design 2.3).
   169 escolas antigas (fora do Censo 2025) sem bairro no Censo: contadas, não listadas.
6. [x] Lembrete no fim de `06_carga.sql` e no README da carga: "depois de carga completa, rodar `ibge_bairros.py`". Dicionário
   (`dicionario_textos.py`) com as tabelas e colunas novas.
   Feito 02/01: lembrete no `06_carga.sql`, seção no `LEIAME.md`, `ibge_bairros` no `contexto/rodar_tudo.sh`. O
   `dicionario_textos.py` é só de indicadores: tabelas e colunas ficaram descritas em COMMENT no banco.

## Backend (`app/observatorio/`, só leitura)

7. [x] `regioes.py`: malha dos bairros e contornos projetados (mesma conta de `malha.py`), resumo por região (bairros,
   escolas municipais e todas, matrículas, Ideb AI/AF ponderado pelas matrículas, escolas com Ideb), escolas sem bairro.
8. [x] Rotas `GET /municipios/{ibge}/regioes` e `GET /municipios/{ibge}/regioes/{regiao}/escolas`; `disponivel: false`
   em município sem regiões; 404 em município ou região que não existe.
9. [x] `GET /instituicoes/{inep}` traz `endereco`, `cep`, `bairro`, `regiao`; rota nova `GET /instituicoes/{inep}/na-regiao`
    (escolas municipais da região com os indicadores do bloco R5, medianas da região e do município).
10. [x] Testes `tests/test_observatorio_regioes.py`: Maceió (8 regiões, soma das escolas = total com bairro, Ideb
    ponderado conferido à mão numa região), município sem regiões, 404, escola com bairro e região.

   Feito 02/01 (7–10): `app/observatorio/regioes.py` + 3 rotas; `/instituicoes/{inep}` com endereço, CEP, bairro e
   região. Rota da região pelo código do IBGE (`/regioes/{codigo}/escolas`), não pela sigla. Desenho em pixels inteiros
   da caixa de 1000 e sem pontos em linha reta: 114 KB (32 KB comprimido; o repositório não liga compressão). Testes:
   `test_observatorio_regioes.py` 7 passam; `test_observatorio.py`, `_escola_extra`, `_municipios_do_estado` 48 passam.

## Frontend (`src/observatorio/`)

11. [x] Tipos e chaves em `api.ts`/`chaves.ts`; rota `municipio/:codigo/regioes` → `paginas/Regioes.tsx`.
12. [x] `MapaDasRegioes.tsx`: um caminho por bairro, contorno da região por cima, pintura por região (8 cores claras,
    tons da imagem) ou pelo Ideb (AI/AF, `FAIXAS_DA_MEDIA`), dica de bairro, legenda que filtra, rodapé com as fontes.
13. [x] `Regioes.tsx`: mapa, tabela por região, lista das escolas da região ao clicar (link para `escola/:inep`); cartão
    "Regiões" no Início do município só quando `disponivel`.
    Ajuste de 02/01 (pedido do Thiago): sem página própria; o bloco `RegioesDoMunicipio` fica no Início do município,
    depois do quadro das abas; `/municipio/{ibge}/regioes` redireciona para o Início em `#regioes`. No mesmo pedido, a
    ordem do Início: "A rede municipal" na largura toda, "Aprendizado" e "Fluxo" lado a lado, "Dinheiro" na largura
    toda (vale também para a UF). Testes: 35 arquivos, 121 passam; lint, tsc e build ok.
14. [x] Página da escola: linha com bairro e região (e endereço); bloco `NaRegiao.tsx` (R5): tabela das escolas
    municipais da região, a da página destacada, ordenação por coluna, medianas no rodapé, cartões no celular;
    "Comparar com esta" só depois da spec 20270102-0039.
    Feito 02/01: a lista começa pelo nome, não pelo Ideb (regra do sis2tea: sem ranking; R5.3 ajustado); no celular a
    tabela rola de lado (`ListaNoCliente`), sem cartões; as contas e as cores ficaram em `contasDasRegioes.ts` (lint).
15. [x] Testes: `Regioes.test.tsx` (mapa, troca de pintura, filtro da legenda, tabela, lista, axe) e caso do cartão em
    `InicioDoLugar.test.tsx`; `isolamento.test.ts` continua passando.
    Feito 02/01: 5 testes em `Regioes.test.tsx` (contas, página inteira com axe e `nadaExtrapola`, município sem regiões,
    cartão do Início, bloco da escola); o cartão do Início ficou nesse arquivo e `InicioDoLugar.test.tsx` não mudou.
16. [x] Verificação: lint sem aviso nos arquivos novos, build ok, testes do Observatório passam.
    Feito 02/01: oxlint limpo nos novos (o aviso de `Escola.tsx:29` já existia), `tsc -b` e `npm run build` ok (aviso de
    tamanho do pedaço do Observatório, 503 KB), vitest do Observatório + invariantes: 35 arquivos, 121 passam, 3 pulados.
17. [ ] Conferir à mão (`observatorio/rodar_local.sh`): /observatorio/municipio/2704302/regioes em 360 px e no desktop;
    outra capital sem regiões não mostra o cartão.

## Base do gestor de Maceió

18. [x] Script `specs/20270102-0013-regioes-das-escolas-de-maceio/scripts/md_regioes.py 2704302 Maceió SAIDA` gera `conhecimento/gestor/maceio/2704302-maceio-regioes.md`
    (design 4): como ler, regiões em números, o que difere entre as regiões (permutação, limite corrigido, só o que passa
    vira frase), destaques dentro de cada região, bairros de cada região. Conferir contra a prévia de 02/01.
    Feito 02/01: 18 indicadores testados, passam só apoio pedagógico por 100 alunos (p < 0,001) e infraestrutura básica
    (p = 0,002), como na prévia; Ideb, INSE e índice geral de infraestrutura sem diferença; formação AI e porte como
    sinais. Tabela igual à da API. Entrou na lista `so` de Maceió no `bases.yaml`.
18b. [x] `.anotacao.yaml` do arquivo novo (hash, leitura crítica, link para a página de Regiões); uma linha em
    `2704302-maceio-escolas-municipais.md` apontando para ele.
    Feito 02/01: anotação com 3 alertas e fontes do Inep; `gerar_fontes.py --situacao` diz ok. A linha no
    `escolas-municipais.md` não foi posta: o arquivo sai de `gerar_municipio.py` e a linha sumiria; o .md novo já lista
    cada escola municipal com a região. Falta em `links-oficiais.yaml` a malha de bairros do IBGE (o endereço não
    respondeu daqui).
18c. [ ] (vinda da spec 20270102-0053, D3 aprovada pelo Thiago em 02/01) No `md_regioes.py`, seção curta "As regiões no PME de
    2015": o PME 2015–2025 (Lei 6.493/2015), texto de agosto de 2015, já usava estas 8 regiões como "Regiões Administrativas de
    Ensino" da SEMED, com os mesmos bairros (tabela 22, p. 51); escolas municipais com EJA por região em 2015 (p. 51: R1 2, R2 5,
    R3 3, R4 5, R5 10, R6 4, R7 11, R8 1); maior déficit de educação infantil em 2013 na Sétima e na Quinta Região (p. 29–32, só
    ordem de grandeza); o mapa da p. 8 mostra uma divisão antiga em 7 regiões (a R1 incluía o litoral norte, hoje R8). Texto
    pronto em `conhecimento/gestor/maceio/2704302-maceio-pme-2015-2025-texto.md`, seção 6. Fixo no script (não vem do banco).
19. [x] `2704302-maceio-censo-bairros-vagas.md`: as correspondências "a confirmar" passam a "conferidas com a lista de
    regiões (02/01/2027)".
    Feito 02/01: texto trocado no .md e em `bairros_censo.py` do mesmo jeito (os CSVs do IBGE para gerar de novo não estão
    na máquina); hash da anotação atualizado. Diz também que no Observatório a E. M. Tradutor João Sampaio fica em
    Petrópolis pelo CEP. Cuidado: a spec 20270102-0053 (PME 2015) também mexe neste .md.
20. [x] Teste do parceiro gestor de Maceió no gpt-4.1-mini: 5 perguntas por região ("como está a R5?", "qual região
    tem o menor Ideb nos anos finais?", "em que região fica a escola X?"), número e fonte na resposta.
    Feito 02/01 (`scripts/teste_parceiro.py`, build/gestor-testes/regioes.json). 1ª rodada: 2 certas, 1 errada (menor Ideb
    AF = R5) e 2 incompletas, porque cada pedaço da busca trazia só parte da resposta. O .md passou a repetir os números
    da região em cada linha e ganhou frases diretas de maior e menor e um resumo de "O que difere". 3ª rodada: 5 certas,
    nenhum número errado (a do Ideb por região não cita os dois indicadores que diferem).

## Produção e fechamento (cada passo só com ok)

21. [x] Commits separados (backend e frontend), só com as linhas desta spec; tasks.md atualizado.
    Feito 02/01: um commit por repositório (sis2tea-backend e sis2tea-frontend em feat/entrada-pelo-tutor, deeptutor-br
    em develop), junto com a spec 20270102-0039; sem push. Do bases.yaml e do .md de vagas entraram só as linhas desta
    spec (as da spec 20270102-0053 ficaram no disco). Rotas novas nas listas de rotas abertas (test_lista_de_permissao,
    test_autorizacao).
22. [x] Produção, antes do deploy: rodar `19_localizacao.sql` e `ibge_bairros.py` no banco de produção, conferir as
    mesmas contagens da tarefa 5.
    Feito 02/01 (com ok): `19_localizacao.sql` numa transação (10 colunas, 8 apelidos, SELECT do tutor_app) e
    `ibge_bairros.py ... AL` (40 s). Igual ao local, com hash: 799 escolas com região, 125 bairros, 8 contornos, Maceió
    516/517 ativas. Rollback: apagar `observatorio.bairro`, `regiao_contorno`, `regiao_apelido`, `escola_bairro_variacao`,
    `escola_bairro_correcao`, `staging.ibge_bairro` e as 10 colunas (o app antigo não as lê). Push dos três repositórios
    feito 02/01.
23. [x] Publicar as bases do gestor de Maceió em produção (tarefas 18–19). Feito em 02/01/2027, com ok do Thiago:
    `publicar_producao.py --executar`, plano conferido antes (só `gestor-maceio`); 11 arquivos, com `2704302-maceio-regioes.md`
    e o texto do PME (spec 20270102-0053). O rascunho `neurodivergencia-na-sala.md` ficou fora da pasta durante a publicação.
24. [ ] Deploy do sis2tea (imagem no Docker Hub, troca no Coolify, com o Carlos) e conferência em edutrilha.com.br.
