# TODO_FINANÇAS: dados de finanças públicas que faltam na base do gestor

Data: 21/12/2026. Lista separada para ser delegada. As demais pendências estão em `TODO.md`, na mesma pasta.

## Para quem está recebendo esta lista

**O que é a base.** Arquivos de texto (`.md`) que alimentam um assistente para prefeitos, governador e secretários. Cobre quatro redes públicas de ensino: Maceió (IBGE 2704302), Murici (2705507), Palmeira dos Índios (2706307) e a rede estadual de Alagoas (Seduc, UF 27).

**Para que servem as finanças.** O argumento do produto é mostrar quanto a rede já ganhou ou deixou de ganhar e quanto pode ganhar se a educação melhorar. Cada número precisa aguentar a conferência de um secretário de Finanças.

**O que já existe** (leia antes, nesta ordem):

1. `conhecimento/gestor/financiamento/AL-guia-geral-do-dinheiro-da-educacao.md`: visão geral.
2. Os outros cinco arquivos da mesma pasta. `BR-` no nome é regra do Brasil; `AL-` é regra ou exemplo de Alagoas.
3. Em cada rede (`maceio/`, `murici/`, `palmeira/`, `alagoas/`): `financiamento-retrospectiva-perspectivas`, `receita-por-desempenho` e `repasses-fnde`.

**Onde os dados ficam.** Finanças têm base estruturada no banco `edutrilha` (PostgreSQL), e os `.md` são gerados a partir dela:

| Camada | O que é |
|---|---|
| Tabelas `staging.fnde_siope_*`, `staging.tesouro_receita_dca`, `staging.fnde_*` | dado bruto, como a fonte publica |
| Visão `staging.v_financas_educacao` | uma linha por rede, ano e indicador: Fundeb, complementação, precatório, mínimos legais, gasto por etapa e matrículas. Cobre os 102 municípios de Alagoas e o Estado, 2019 a 2025 |
| `scripts/financas_carga.py UF PASTA` | carrega o Siope de todos os municípios e do Estado, e o balanço do Estado. Aceita qualquer UF |
| `scripts/siconfi_receitas.py` | baixa o balanço dos municípios para um CSV |
| `scripts/gerar_financas.py PASTA IBGE… \| todos` | gera os sete `.md` de finanças de qualquer município de Alagoas. Com `--conferir`, compara com os publicados |

Dado novo que se repete por ano e por município deve entrar primeiro no banco, não direto no `.md`.

**Os sete geradores de finanças** (em `scripts/`)

| Gerador | Arquivo que produz | Responde |
|---|---|---|
| `financiamento_potencial.py` | `…-financiamento-potencial-receita` | De onde vem o dinheiro da prefeitura e quanto o Fundeb devolve |
| `receita_por_desempenho.py` | `…-receita-por-desempenho` | Quanto rende melhorar o resultado (ICMS educacional e VAAR) |
| `vaar_oficial.py` | `…-participacao-saeb-vaar` | Por que a rede recebeu ou não o VAAR |
| `fnde_repasses.py` | `…-repasses-fnde` | Merenda, salário-educação, transporte e PDDE: esperado e recebido |
| `financiamento_retro_perspectiva.py` | `…-financiamento-retrospectiva-perspectivas` | O que ganhou, o que perdeu e o que pode ganhar |
| `gastos_educacao.py` | `…-gastos-educacao` | Quanto declarou gastar, mínimos legais e custo por criança |
| `gestao_desigualdade.py` | `…-gestao-desigualdade` | Estrutura da prefeitura, IPTU e desigualdade |

Testados nos 102 municípios de Alagoas em 21/12/2026. Só os das nossas redes estão publicados: gerar não substitui a leitura de uma pessoa antes de publicar um município novo.

**O que muda em outro Estado**

| Peça | Situação |
|---|---|
| Matrículas, Saeb, complementação do Fundeb e VAAR | já no banco para o país |
| Siope (`financas_carga.py UF PASTA`) | o programa aceita qualquer UF; falta carregar |
| Balanço das prefeituras (`siconfi_receitas.py`) | só Alagoas e capitais do Nordeste; falta baixar |
| Valor do Fundeb por matrícula | muda por Estado; hoje está escrito no programa só para Alagoas |
| ICMS educacional | cada Estado tem lei e índice próprios: exige estudar a regra e refazer esse cálculo. É a parte mais trabalhosa |
| Textos | citam a lei, a Secretaria e as comparações de Alagoas; precisam ser separados por Estado |

**Regras do trabalho**

- Só dado público. Não há contato com as Secretarias por enquanto.
- Todo número leva fonte, link, ano de referência e data da consulta. Se for conta nossa, escrever "leitura nossa" e mostrar a conta.
- Estimativa não é promessa. Não somar as receitas como se fossem um total garantido.
- Se não achar, registrar onde procurou e em que data. "Não encontrado" também é resultado.
- O repositório é público: não colocar senha, dump de banco nem nome de aluno ou servidor.

**Como entregar.** Para cada item: valor por rede e por ano, em planilha ou CSV, mais uma nota curta com fonte, link, data da consulta e dúvidas. A inclusão nos `.md` e a reindexação ficam com a equipe do projeto.

## 1. Começar por aqui

Pistas conferidas em 21/12/2026. Os itens marcados como feitos ficam aqui para mostrar a fonte e o caminho.

- [ ] **F1. Quanto custa uma vaga** de creche e de tempo integral. A base só diz quanto ela **rende**. Dá para saber, por aproximação, de três jeitos:
  1. **Gasto declarado ÷ matrículas (feito).** Creche municipal, média de 2023 a 2025: Murici R$ 11.381 por criança; Palmeira R$ 9.718. Em Maceió a declaração não serve: daria R$ 2.563 em 2025, sinal de que o gasto foi lançado em outra conta. A conta junta creche parcial e integral e deixa de fora a administração, o transporte e talvez a merenda.
  2. **Custo de referência (delegar).** Quanto custaria uma vaga com qualidade. Fonte: SimCAQ (simcaq.ufg.br) e nota técnica da Fineduca sobre o CAQi. Palavras-chave: "SimCAQ creche tempo integral", "CAQi 2025 nota técnica Fineduca", "custo-aluno qualidade 2026".
  3. **Preço pago de verdade (delegar).** Quanto as prefeituras pagam por vaga em creche conveniada. Palavras-chave: "termo de colaboração creche valor per capita Maceió", "chamamento público organização da sociedade civil educação infantil valor por criança", "edital credenciamento creche Alagoas". Buscar no Diário Oficial de Maceió, da AMA (municípios de Alagoas) e no portal de transparência.
  - Para o tempo integral: comparar a folha de escolas parciais e integrais, ou usar a diferença entre as duas jornadas no SimCAQ. Palavras-chave: "custo adicional tempo integral por aluno", "guia Resolução CIF 23/2026 tempo integral".
  - Separar sempre o custo de **manter** a vaga (todo ano) do custo de **construir** (uma vez). Para construir: "Proinfância tipo 1 valor da obra", "Novo PAC creche valor por unidade".
  - Pronto quando: houver faixa anual por vaga, com fonte, comparável com a receita do Fundeb de 2026.
- [x] **F2. Siope: 25% em ensino, 70% do Fundeb em pessoal, 15% do VAAT em capital.** Carregado em 21/12/2026, de 2019 a 2025, para os 102 municípios e o Estado. Está nos arquivos `…-gastos-educacao.md`.
  - Serviço: `DADOS_ABERTOS_SIOPE`, recursos `Indicadores_Siope` e `Despesas_Funcao_Educacao_Siope`, UF AL, período 6 (ano fechado).
  - Conferência manual: site do Siope, em "Relatórios Municipais", ou o Anexo 8 do RREO (demonstrativo de despesas com ensino). Palavras-chave: "RREO Anexo 8 MDE Murici 2025", "demonstrativo aplicação Fundeb 70%".
  - Nos indicadores do Siope, zero pode significar "não informado".
  - Falta, para delegar: gasto declarado com tempo integral (Siope ou Plano de Expansão), que esses dois recursos não trazem.
- [x] **F3. Fundeb da rede estadual.** Carregado em 21/12/2026 e incluído na retrospectiva do Estado. Fonte: Siconfi (balanço anual, DCA, Anexo I-C, ente 27). Soma da cota do fundo e da complementação da União, em milhões: 707,7 (2020); 976,0 (2021); 1.097,1 (2022); 1.203,6 (2023); 1.333,9 (2024); 1.630,6 (2025). O total de 2024 bate com o RREO. Em 2019, a conta da complementação não apareceu na busca (só 724,8 da cota).
- [ ] **F16. Precatórios do antigo Fundef: já na base; falta saber o uso (delegar).** No Siconfi: Estado, 356,6 milhões em 2024 e 439,7 em 2025; Maceió, 300,9 milhões em 2020; Murici, 56,2 milhões em 2024. Palmeira não declarou entrada de 2019 a 2025, mas declarou ter gasto 7,3 milhões dessa fonte em 2019 e 2020. Ao todo, 49 municípios de Alagoas declararam entrada. É dinheiro que não se repete.
  - Delegar: há parcelas a receber? Como foi gasto (60% vai aos profissionais do magistério, conferir a regra)? Palavras-chave: "precatório Fundef Murici rateio 2024", "precatórios Fundef Alagoas parcela 2026 professores", "precatório Fundef Palmeira dos Índios".

## 2. Normas a acompanhar (sem pressa)

Decisão do Thiago em 21/12/2026: a base não precisa acompanhar cada publicação na hora. Ela vale com as regras e os valores de 2026, com a data escrita. Conferir estes itens de uma vez, a cada semestre ou antes de uma apresentação.

- [ ] **F4. Portaria do Fundeb de 2027.** Quando sair, traz receita por ente, valor por matrícula e VAAR de cada rede. Palavras-chave: "portaria interministerial Fundeb 2027 estimativa receita VAAR por ente".
- [ ] **F5. Projeto de Lei 2.247/2026 de Alagoas** (novo método do ICMS educacional). Aprovado em 2º turno em 16/12/2026; falta a sanção. Obter o texto final, o número da lei e a data em que passa a valer.
- [ ] **F6. Resolução CIF 26/2026** (pesos do Fundeb mantidos para 2027). Só lemos por notícia; falta o texto do Diário Oficial.
- [ ] **F7. Resolução CIF 27/2026** (uso do potencial de arrecadação no Fundeb). Ainda não lida. Dizer se muda o VAAT das quatro redes.
- [ ] **F8. Mínimo de tempo integral de 4% para 8% do Fundeb em 2027** (Emenda Constitucional 143/2026). Localizar a diretriz atualizada e responder: a rede que já passa de 35% de alunos em tempo integral também precisa gastar os 8%? Hoje isso é dúvida, não regra confirmada.
- [ ] **F9. Reforma tributária: parte da cota do IBS ligada à educação.** Acompanhar a lei de Alagoas que vai regular a divisão entre os municípios e a publicação dos índices de participação, esperada até 31/08/2027.
- [ ] **F10. Programa Nacional de Infraestrutura Escolar** (Lei 15.388/2026). Regra de adesão e valor não encontrados até 21/12/2026.

## 3. Dados que completam a retrospectiva de cada rede

- [ ] **F11. PDDE Básico de 2026** por escola nas quatro redes.
- [ ] **F12. Programa Escola em Tempo Integral e apoio a novas turmas:** quanto cada rede recebeu em 2025 e 2026, e quantas matrículas pactuou.
- [ ] **F13. VAAT de 2027:** Murici e Palmeira recebem hoje. Estão habilitadas para 2027? Conferir a lista do FNDE e o envio de Siconfi e Siope.
- [ ] **F14. Situação no CAUC** das três prefeituras e do Estado: pendência que impeça convênio ou transferência voluntária.
- [ ] **F15. Obras do PAR e do Simec:** obras em andamento, paradas ou canceladas em cada rede, com valor e situação.

## 4. Números que precisam de explicação

São dados oficiais que parecem estranhos. A base já os trata como "em confirmação". Procurar a causa em fonte pública: balanço, relatórios fiscais (RREO), Diário Oficial, Tribunal de Contas.

- [ ] **F17. Murici, cota do ICMS:** de 30,6 milhões em 2024 para 50,4 milhões em 2025.
- [ ] **F18. Murici, despesa com educação:** 141 milhões em 2024 contra 80 milhões em 2025. **Causa provável encontrada:** 56,2 milhões de precatório do Fundef entraram em 2024, quase toda a diferença de 61 milhões. Falta confirmar que foi gasto nesse ano.
- [ ] **F19. Murici, IPTU:** nada declarado em 2025.
- [ ] **F20. Merenda que não chegou:** Maceió em 2022 e 2023 (cerca de 6,5 milhões) e Seduc em 2022 (cerca de 20 milhões). Nossa hipótese é desconto por saldo parado em conta; falta prova.
- [ ] **F21. PDDE:** 22 escolas de Maceió sem repasse encontrado. Falta o motivo (sem conselho, prestação de contas pendente ou falha no cruzamento).

## 5. Contas nossas a validar por quem conhece finanças

- [ ] **F22. Quanto uma vaga nova rende de VAAT.** Usamos peso da matrícula × R$ 10.192,38 para Murici e Palmeira. É leitura nossa da lei. Confirmar com nota do FNDE ou refazer a conta.
- [ ] **F23. Estimativa do VAAR de 2027** (cerca de R$ 260 a R$ 360 por aluno para quem tem as duas parcelas). Revisar o método em `financiamento/BR-vaar-regras.md`; comparar com o valor oficial quando sair a F4.
- [ ] **F24. Lista do VAAR de 2027:** 127 linhas do PDF oficial não foram lidas pelo nosso programa. Nenhuma muda a situação das quatro redes; servem para comparações nacionais.
- [ ] **F25. Simulações do ICMS educacional** em `receita-por-desempenho`: revisar a fórmula contra a Instrução Normativa Conjunta Seplag/Seduc 01/2026.

## 6. Só com acesso às Secretarias (não fazer agora)

- Nota de cada componente do IQEAL por município (Seplag ou Seduc). Só o índice final é público.
- Contestação do índice do ICMS de 2027 na Sefaz: o prazo termina por volta de 30/12/2026 e não será usado.
- Saldo e extrato da conta da merenda em 31/12 de cada ano.

## Fora desta lista

Como apresentar ao prefeito a queda provável do VAAR de Murici (de 4,7 milhões em 2026 para 2,0 a 2,6 milhões em 2027) é decisão do Thiago.
