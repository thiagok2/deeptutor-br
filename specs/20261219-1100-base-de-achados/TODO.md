# TODO: demandas do Thiago (base de achados, Alagoas)

Data: 2026-12-20

## Retomar daqui (parada em 21/12/2026, nada commitado)

Pedido em curso: base só com as regras de financiamento, e as bases locais aplicando as regras (retrospectiva e perspectivas).

- [x] 6 arquivos de regras em `conhecimento/gestor/financiamento/`; o antigo `AL-receitas-por-desempenho-regras.md` foi dividido neles e removido.
- [x] 4 arquivos locais `…-financiamento-retrospectiva-perspectivas.md`, gerados por `scripts/financiamento_retro_perspectiva.py`; respostas diretas atualizadas.
- [x] Base separada `gestor-financiamento` no manifesto, em `publicar_bases.py`, `criar_parceiros.py`, `rodar_perguntas.py` e nas almas. Só o plano e a montagem dos arquivos foram testados.
- [ ] Indexar no ambiente local: `.venv/bin/python specs/20261220-1500-parceiros-gestor/rodar_perguntas.py atualizar` (o novo `atualizar` ainda não foi executado).
- [ ] Criar perguntas-teste de financiamento e rodar com uma amostra das antigas.
- [ ] Atualizar o checklist de produção (`tasks.md`: agora são cinco bases), `design.md` e as fontes em `AL-metodologia-fontes-e-limites.md`.
- [ ] Commit, com o ok do Thiago.
- [ ] Depois: cruzamento de infraestrutura e acessibilidade com o novo programa federal, por rede (Censo 2025).

## Prioridade 1: receita e potencial de ganho de receita (decisão de 20/12/2026)

Quem decide a compra é o prefeito e os secretários: o argumento é **quanto a rede pode ganhar de receita**. Toda atividade dessa linha vem antes das outras, para o Claude e para o Thiago. Os pedidos ao Thiago ficam no topo.

### Só o Thiago pode fazer (sem depender das Secretarias)
1. **Confirmar as 7 correspondências de bairro** listadas em `conhecimento/gestor/maceio/2704302-maceio-censo-bairros-vagas.md` (ex.: "Tabuleiro" → Tabuleiro do Martins).

Resolvidos: repasses do FNDE (dados abertos, sem pedido por LAI); Fundeb por ente (Portaria MEC/MF 11/2026 carregada); cortes do Saeb para o VAAR (Nota Técnica 2/2026 do Inep); "setor" = Região Administrativa do IBGE; CNEFE fica para depois.

### Revisão do Thiago (depois das rodadas)
- [x] Escolher o modelo dos parceiros do gestor: gpt-4.1-mini (21/12/2026), aplicado no ambiente local. Repetir em produção (checklist).
- [ ] Ler `conhecimento/gestor/financiamento/guia-geral-do-dinheiro-da-educacao.md`, os 4 arquivos `financiamento-retrospectiva-perspectivas` e os 4 arquivos `receita-por-desempenho`: são o argumento de venda.
- [ ] Decidir como apresentar a **queda provável do VAAR de Murici** (4,7 milhões em 2026 para 2,0 a 2,6 em 2027).
- [ ] Ler os 4 arquivos `repasses-fnde`.
- [ ] Ler os 4 arquivos `participacao-saeb-vaar`: explicam **por que** Maceió e Palmeira ficaram sem VAAR e quanto Maceió deixou de receber em 2026. É o argumento mais forte da base.
- [x] Aprovar o commit da participação no Saeb.

### Do Claude, nesta ordem
- [x] Receita realizada (Siconfi), 2019 a 2025, e arquivos de potencial de receita.
- [x] Receitas ligadas ao desempenho: IQEAL, VAAR e matrícula do Fundeb, por município e Estado, com simulação.
- [x] Percentual de alunos no nível adequado (corte do VAAR), conferido contra as decisões do FNDE.
- [x] Regras, metodologia, índice por papel e 52 perguntas-teste (`perguntas-teste-receita-desempenho.md`).
- [x] Rodar as perguntas-teste nos parceiros do ambiente local (21/12/2026). Resultado em `specs/20261220-1500-parceiros-gestor/resultados-perguntas-teste.md`.
- [ ] **Levar para produção**, com o ok do Thiago: bases indexadas e quatro parceiros. O que está no ambiente local não vai sozinho. Checklist em `specs/20261220-1500-parceiros-gestor/tasks.md`.
- [ ] A partir de janeiro de 2027: tirar da base e das respostas diretas os avisos de prazo já vencidos (contestação do ICMS em 30/12 e saldo da merenda em 31/12/2026), para o MVP não mostrar prazo velho.
- [ ] Refazer as simulações quando sair a portaria do Fundeb de 2027 ou se o Projeto de Lei 2.247/2026 virar lei.
- [x] Repasses do FNDE: merenda esperada e recebida, salário-educação, transporte, PDDE e valor da vaga somando tudo.
- [x] MUNIC, IDHM, Gini, renda das crianças e IPTU por imóvel.
- [x] Participação no Saeb de 2025 e indicadores oficiais do VAAR (Inep), com a estimativa de 2027 refeita pela fórmula oficial.

## Para fazer

### Buscas na web (palavras-chave)
- [x] Percentual de alunos por nível do Saeb, por município e rede: já está na base.
- [x] PNE 2026 lido por inteiro (21/12/2026): `conhecimento/gestor/comum/pne-2026-2036-lei-e-prazos.md`. O corte de "adequado" do PNE ainda não foi definido pelo Inep; nada a confirmar por ora.
- [ ] Projeções do Inep por município (prazo vencido em 12/10/2026) e regras do Programa Nacional de Infraestrutura Escolar: não encontradas em 21/12/2026. O Claude refaz a busca em fevereiro de 2027.
- [ ] Tabela de Ideb da meta 7 do PEE de Alagoas: "Lei 7.795/2016 anexo meta 7 Ideb Alagoas"; "PEE Alagoas metas Ideb 2015 2021".
- [ ] Novo PEE de Alagoas: "projeto de lei PEE Alagoas 2026 Assembleia Legislativa"; "plano estadual de educação Alagoas 2026".
- [ ] Lei do PME de Maceió: a prefeitura declarou ao IBGE a **Lei 6.493/2015**; falta conferir no Diário Oficial. Busca: "Lei municipal Maceió Plano Municipal de Educação 2015 número"; "PME Maceió sancionado".
- [ ] Lista do Gigantinhos: "Gigantinhos Maceió unidades lista CMEI inauguração 2024".

### Decisões
- [x] "Setor" = Região Administrativa do IBGE, por ora. Se houver mapa escola → setor, passar o CSV `codigo_inep,setor`.
- [ ] Revisar e aprovar (ou pedir mudanças em) `design.md`; sem isso não se cria a tabela `observatorio.achado_destaque` nem os scripts finais.
- [ ] Confirmar o significado de "superset" (ponto em aberto desde o início).
- [ ] Ler as quatro sínteses integradas e conferir os números antes de levar para produção (sobretudo a de Maceió).

## Pendências do lado do Claude (para acompanhar)

- [ ] Revisão por amostra mais ampla dos blocos de escola (municipais e estaduais).
- [ ] Incorporar os dados que chegarem (Semed, Inep, buscas acima) e atualizar as sínteses.
- [x] (21/12/2026) Resolvido: a conta maior usava todas as matrículas da etapa; a certa conta só crianças na idade. A base usa a segunda em toda cobertura, inclusive por bairro. Era: esclarecer por que o cálculo próprio de creche e pré-escola (matrículas ÷ população do Censo 2022) difere do indicador do Observatório (Maceió: 22% e 66% contra 20,0% e 59,5%) e padronizar nos arquivos.
- [x] Prazos do art. 34 calculados pela publicação (15/04/2026): cerca de 15/04/2027 para o Estado e 15/07/2027 para municípios.

## Estado do repositório

- Branch `develop`. Receita, Saeb por nível, profissionais e bairros commitados em 20/12/2026 (`4ce9ada76`). Repasses do FNDE commitados em 21/12/2026 (`fbc05aaf7`). Gestão, IPTU e desigualdade commitados em 21/12/2026 (`480ed3a13`). Participação no Saeb e VAAR oficial commitados em 21/12/2026.

## Quando houver acesso às Secretarias (não fazer agora)

Decisão do Thiago em 21/12/2026: isto é um MVP, a ser apresentado no futuro. Hoje não há contato próximo com as Secretarias, então contestações e pedidos de dados a elas são inviáveis. Nada aqui é urgente, e a base segue só com dados públicos. Os prazos de dezembro de 2026 vão passar; no próximo ciclo, valem as datas novas.

- [ ] **Contestação do índice do ICMS de 2027.** Avisar as Secretarias de Maceió, Palmeira e Murici que a Portaria Sefaz 2.099/2026 (Diário Oficial de 30/11/2026) abriu 30 dias corridos. Maceió é o 99º de 102. Confirmar a data final com a Sefaz.
- [ ] **Pedir à Seplag ou à Seduc a memória de cálculo do IQEAL por componente** (IQA, IQF, IQAP, IG, FSE e P) dos três municípios. Só o índice final é público. Destrava: dizer onde cada município perde dinheiro, e não só quanto.
- [ ] **Pedir às Secretarias, no Simec, a participação no Saeb de 2025 por série** (5º, 9º e ensino médio) e por escola. O resto da tela não é mais necessário: os indicadores oficiais são públicos e já estão na base. Destrava: dizer a folga real até os 80% em cada série.
- [ ] **Saldo da conta da merenda.** Avisar Maceió, Murici, Palmeira e Seduc: saldo acima de 30% em 31 de dezembro gera desconto em 2027. Pedir junto o extrato de 31/12 de 2021 e 2022 a Maceió (cerca de 6,5 milhões que não entraram em 2022 e 2023) e à Seduc (cerca de 20 milhões em 2022). Destrava: trocar a hipótese por causa confirmada.
- [ ] Pedir às três prefeituras a norma atual de escolha de diretores (Murici e Palmeira declararam indicação em 2021; conta no VAAR e no ICMS).
- [ ] Conferir com a Semed a lista de 22 escolas de Maceió sem PDDE encontrado.

### Semed de Maceió
- [ ] Ler `mensagens-semed-maceio.md`, preencher os campos entre colchetes (nome, cargo, instituição, prazo, contato) e decidir se mantém os quatro números do Ideb no e-mail.
- [ ] Enviar o WhatsApp à diretora e o e-mail formal com `pedido-de-dados-semed-maceio.md` em anexo.

### Murici
- [ ] Perguntar à Secretaria e ao Inep o que mudou entre 2023 e 2025 (Ideb, alfabetização, distorção, educação profissional, despesa e regra de participação no Saeb). Perguntas em `conhecimento/gestor/murici/2705507-murici-sintese-integrada.md`.

### Perguntas a outras secretarias e ao Inep
- [ ] **Seduc-AL:** (a) o que são as 19 unidades estaduais sem matrículas de escolarização no Censo 2025 (apoio, atendimento especializado ou falta de preenchimento); (b) qual a definição de educação profissional no Censo para a alta de 5.552 para 41.507 matrículas; (c) por que as matrículas dos anos finais estaduais caíram 30% (transferência para municípios?).
- [ ] **Palmeira dos Índios (Secretaria ou Inep):** (a) por que o tempo integral dos anos iniciais caiu de 32,8% (2023) para 4,5% (2024); (b) conferir o Ideb 8,3 da Escola Municipal Professora Vera Lúcia Gama Moura (a segunda maior nota é 6,7).

## No final do desenvolvimento (não é urgente)

Decisão do Thiago em 21/12/2026: os testes da base no DeepTutor saem das tarefas dele durante o desenvolvimento. O Claude os roda sozinho no ambiente local a cada mudança da base (`specs/20261220-1500-parceiros-gestor/rodar_perguntas.py`).

- [ ] Thiago conversa com os quatro parceiros e confere as respostas, uma vez, antes de levar para produção.
- [ ] Rodar uma amostra das perguntas-teste em produção (passo P7 do checklist).
