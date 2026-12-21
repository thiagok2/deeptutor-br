# TODO: demandas do Thiago (base de achados, Alagoas)

Data: 2026-12-20

## Prioridade 1: receita e potencial de ganho de receita (decisão de 20/12/2026)

Quem decide a compra é o prefeito e os secretários: o argumento é **quanto a rede pode ganhar de receita**. Toda atividade dessa linha vem antes das outras, para o Claude e para o Thiago. Os pedidos ao Thiago ficam no topo.

### Só o Thiago pode fazer (em ordem; cada item destrava o trabalho do Claude)
1. **URGENTE, até cerca de 30/12/2026: contestação do índice do ICMS de 2027.** Avisar as Secretarias de Maceió, Palmeira e Murici que a Portaria Sefaz 2.099/2026 (Diário Oficial de 30/11/2026) abriu 30 dias corridos. Maceió é o 99º de 102. Confirmar a data final com a Sefaz.
2. **Pedir à Seplag ou à Seduc a memória de cálculo do IQEAL por componente** (IQA, IQF, IQAP, IG, FSE e P) dos três municípios. Só o índice final é público. Destrava: dizer onde cada município perde dinheiro, e não só quanto.
3. **Pedir às Secretarias a tela de resultados do VAAR no Simec**: parcelas ganhas e valor dos indicadores de atendimento, aprendizagem e equidade. Destrava: trocar a estimativa de 2027 por uma conta mais próxima da oficial.
4. **FNDE: repasses de PNAE, PNATE e PDDE por município e ano.** Ver se há CSV por município no dados.gov.br ou no SIGPC. Se não, é pedido por LAI (o Claude redige).
5. **Confirmar as 7 correspondências de bairro** listadas em `conhecimento/gestor/maceio/2704302-maceio-censo-bairros-vagas.md` (ex.: "Tabuleiro" → Tabuleiro do Martins).
6. **Corte de "adequado" das metas do PNE 2026:** confirmar se é o mesmo do VAAR. Menos urgente: o corte do VAAR já está na base.

Resolvidos: Fundeb por ente (Portaria MEC/MF 11/2026 carregada); cortes do Saeb para o VAAR (Nota Técnica 2/2026 do Inep); "setor" = Região Administrativa do IBGE; CNEFE fica para depois.

### Revisão do Thiago (depois das rodadas)
- [ ] Ler `AL-receitas-por-desempenho-regras.md` e os 4 arquivos `receita-por-desempenho`: são o argumento de venda.
- [ ] Decidir como apresentar a **queda provável do VAAR de Murici** (4,7 milhões em 2026 para 1,3 a 2,1 em 2027).
- [ ] Aprovar o commit (nada foi commitado) e a nova carga nos parceiros do DeepTutor.

### Do Claude, nesta ordem
- [x] Receita realizada (Siconfi), 2019 a 2025, e arquivos de potencial de receita.
- [x] Receitas ligadas ao desempenho: IQEAL, VAAR e matrícula do Fundeb, por município e Estado, com simulação.
- [x] Percentual de alunos no nível adequado (corte do VAAR), conferido contra as decisões do FNDE.
- [x] Regras, metodologia, índice por papel e 28 perguntas-teste (`perguntas-teste-receita-desempenho.md`).
- [ ] Rodar as perguntas-teste nos parceiros depois da nova carga.
- [ ] Refazer as simulações quando sair a portaria do Fundeb de 2027 ou se o Projeto de Lei 2.247/2026 virar lei.
- [ ] Repasses do FNDE, MUNIC, IDHM e Gini.

## Outros (podem esperar)

1. Carregar os arquivos de Maceió no DeepTutor e rodar as 30 perguntas.
2. Preencher e enviar a mensagem à Semed (`mensagens-semed-maceio.md`).

## Para fazer

### Testar a base no DeepTutor
- [ ] Carregar os arquivos de `conhecimento/gestor/` no DeepTutor (começar por Maceió: síntese integrada, escolas, rankings, série, metas, agregações, desvios, coortes; depois o índice `AL-indice-por-papel.md` e a metodologia).
- [ ] Rodar as 30 perguntas de `perguntas-teste-maceio.md` e anotar onde a resposta falha (recuperação de arquivos grandes de escolas, números errados, falta de ressalva).
- [ ] Depois, pedir a Claude perguntas-teste para Murici, Palmeira dos Índios e Estado.

### Semed de Maceió
- [ ] Ler `mensagens-semed-maceio.md`, preencher os campos entre colchetes (nome, cargo, instituição, prazo, contato) e decidir se mantém os quatro números do Ideb no e-mail.
- [ ] Enviar o WhatsApp à diretora e o e-mail formal com `pedido-de-dados-semed-maceio.md` em anexo.

### Murici
- [ ] Perguntar à Secretaria e ao Inep o que mudou entre 2023 e 2025 (Ideb, alfabetização, distorção, educação profissional, despesa e regra de participação no Saeb). Perguntas em `conhecimento/gestor/murici/2705507-murici-sintese-integrada.md`.

### Buscas na web (palavras-chave)
- [x] Percentual de alunos por nível do Saeb, por município e rede: já está na base.
- [ ] Parte final do PNE 2026 (estratégias 19.4 em diante, anexos III e IV): "Lei 15.388 anexo III indicadores"; "PNE 2026 anexo IV".
- [ ] Projeções do Inep por município (art. 28, prazo de 180 dias): "Inep projeções metas PNE 2026 por município".
- [ ] Tabela de Ideb da meta 7 do PEE de Alagoas: "Lei 7.795/2016 anexo meta 7 Ideb Alagoas"; "PEE Alagoas metas Ideb 2015 2021".
- [ ] Novo PEE de Alagoas: "projeto de lei PEE Alagoas 2026 Assembleia Legislativa"; "plano estadual de educação Alagoas 2026".
- [ ] Lei do PME de Maceió: "Lei municipal Maceió Plano Municipal de Educação 2015 número"; "PME Maceió sancionado".
- [ ] Lista do Gigantinhos: "Gigantinhos Maceió unidades lista CMEI inauguração 2024".

### Perguntas a outras secretarias e ao Inep
- [ ] **Seduc-AL:** (a) o que são as 19 unidades estaduais sem matrículas de escolarização no Censo 2025 (apoio, atendimento especializado ou falta de preenchimento); (b) qual a definição de educação profissional no Censo para a alta de 5.552 para 41.507 matrículas; (c) por que as matrículas dos anos finais estaduais caíram 30% (transferência para municípios?).
- [ ] **Palmeira dos Índios (Secretaria ou Inep):** (a) por que o tempo integral dos anos iniciais caiu de 32,8% (2023) para 4,5% (2024); (b) conferir o Ideb 8,3 da Escola Municipal Professora Vera Lúcia Gama Moura (a segunda maior nota é 6,7).

### Decisões
- [x] "Setor" = Região Administrativa do IBGE, por ora. Se houver mapa escola → setor, passar o CSV `codigo_inep,setor`.
- [ ] Revisar e aprovar (ou pedir mudanças em) `design.md`; sem isso não se cria a tabela `observatorio.achado_destaque` nem os scripts finais.
- [ ] Confirmar o significado de "superset" (ponto em aberto desde o início).
- [ ] Ler as quatro sínteses integradas e conferir os números antes de carregar no DeepTutor (sobretudo a de Maceió).

## Pendências do lado do Claude (para acompanhar)

- [ ] Perguntas-teste para Murici, Palmeira, Estado e para as análises novas.
- [ ] Revisão por amostra mais ampla dos blocos de escola (municipais e estaduais).
- [ ] Incorporar os dados que chegarem (Semed, Inep, buscas acima) e atualizar as sínteses.
- [ ] Ler a parte final do PNE 2026 quando houver o texto ou a fonte indicada.
- [ ] Esclarecer por que o cálculo próprio de creche e pré-escola (matrículas ÷ população do Censo 2022) difere do indicador do Observatório (Maceió: 22% e 66% contra 20,0% e 59,5%) e padronizar nos arquivos.
- [ ] Confirmar a data-limite exata do art. 34 do PNE 2026 (hoje calculada: cerca de abril e julho de 2027).

## Estado do repositório

- Branch `develop`. **Trabalho de 20/12/2026 sobre receita, Saeb por nível, profissionais e bairros ainda não commitado**, à espera do seu ok.
