# Tarefas: receitas e despesas completas e linha do tempo (Maceió primeiro)

> Requisitos aprovados em 24/12. Design e tarefas aguardando ok. Banco local apenas; produção, deploy e republicação
> das bases só com ok. Commit só com ok, mensagem de uma linha, sem coautoria.

## A. Dinheiro
- [x] 1. `siconfi_msc.py`: 2019 a 2025, Maceió; staging `tesouro_msc`; idempotente (D1)
      *Feito 24/12: só a classe 6 (execução); a 5 (orçamento) fica para depois. 3,4 a 4,7 mil linhas por ano; rodar de
      novo dá o mesmo resultado; troca só os municípios pedidos.*
- [x] 2. Conciliação MSC × Tesouro para Maceió 2019 a 2025; regra escrita no dicionário (D1)
      *Feito 24/12: liquidado pago (6.2.2.1.3.04) + liquidado a pagar em restos (6.2.2.1.3.07), sem a modalidade 91
      (intraorçamentária) = despesa liquidada do Tesouro, diferença 0,00% em todos os anos. Teste com banco.*
- [x] 3. Consolidar despesa por grupo, item e fonte em `contexto_municipio` + `dicionario` (D1)
      *Feito 24/12: `msc_educacao.py`, 19 indicadores; fonte só de 2022 em diante (antes, codificação de Alagoas não
      comparável); nomes das fontes pela tabela padrão do Tesouro (a 546 não está na tabela de 2022: vai como Fundeb).
      O teste "todo indicador tem lugar" só passa com a tarefa 8.*
- [x] 4. Base dos 25% e mínimo a aplicar, a partir da DCA já carregada; teste contra o Siope (D2)
      Feito com `mde_base.py`: o Siope já traz o mínimo exigido (8.1) e o aplicado (8.2); base = exigido × 4, que bate com a soma
      da DCA em até 0,1% de 2022 em diante (antes a DCA usava outro plano de contas). 103 municípios, 2020 a 2025.
- [x] 5. Liberações do FNDE por grupo de programa (D3)
      `fnde_liberacoes.py`: só a prefeitura (tipo 02); tempo integral, educação infantil, obras, alfabetização e outros, sem
      repetir merenda, PNATE, salário-educação e PDDE, que já têm indicador. 98 municípios.
- [x] 6. PDDE por escola: ligar caixa escolar → Inep em Maceió; só ligação certa (D3)
      `fnde_pdde_escola.py` lê o PDDE Info por escola e ano (158 escolas × 2019 a 2025), sem adivinhar ligação. Linha na
      ficha (`bloco_escola.pdde_txt`) e cartão na página da escola (`PddeDaEscola`). Carga: 156 escolas, 2019 a 2025.
      Achados na conferência: antes de 2021 o PDDE Info lista o devido mas não o pagamento (os repasses mostram que houve):
      pago fica "não informado"; o saldo em conta é o do dia da consulta (repetia em todo ano): fica só no último ano.
      Por rede (`pdde_rede.py`, pedido do Thiago 24/12): repasses do FNDE aos caixas escolares nos 102 municípios (redes
      juntas) e, em Maceió, a rede municipal separada pelo CNPJ do caixa escolar; bate com a soma do PDDE Info
      (2,73 × 2,76 mi em 2021; 2,05 × 2,05 em 2025). Seção "PDDE" na aba, linha no "quanto entra", explicação do programa
      e dos critérios na aba, na ficha e no dicionário.
- [x] 7. `maceio_transparencia.py`: despesa da Secretaria de Educação por elemento e credor PJ, receitas do Estado,
      servidores agregados, contratos e obras; sem nome nem CPF de pessoa física (D4)
      Feito o que vale: `maceio_contratos.py` (contratos da Secretaria de Educação; pessoa física como veio só na staging,
      resumo sem nome nem CPF em `observatorio.contratos_resumo_da_rede`). Deixados de lado, com motivo em `fontes-maceio.md`:
      despesa por credor (coluna vazia), receitas do Estado (zero linhas; a MSC mostrou que não há verba estadual carimbada),
      servidores agregados (só amostra; fica para depois).
- [x] 8. Aba Financiamento: seções novas; "quanto entra e onde vai" com as linhas novas (D6)
      Seções "Receita da prefeitura", "Despesa por tipo e por item" e "Com que dinheiro a educação foi paga"; o cartão ganhou
      "por tipo" e "com que dinheiro". Backend 118, vitest 54, lint sem erro, tsc e build ok.
- [x] 9. Ficha: linhas novas em "dinheiro da educação" e maiores credores de Maceió (D6)
      Código e testes prontos (por tipo, com que dinheiro, contratos por ano, PDDE por escola). 102 fichas regeneradas em 24/12.

- [x] 9b. Alerta de cobertura (R9, D7): `cobertura.py`, campo na resposta de `/dinheiro`, caixa no topo da aba
      Financiamento e linhas no começo de "dinheiro da educação" na ficha; testes
      Porcentagem só de grupo e fonte da MSC (partições); itens, Siope e contratos sem número. Itens NÃO dividem o custeio
      (entidades e terceirizados pegam também pessoal): o "97% do custeio" dito na conversa estava errado e não entrou.

- [x] 9c. Listas na aba Financiamento (pedido do Thiago, 24/12): "Contratos da Secretaria de Educação" e "PDDE nas
      escolas da rede". Lista inteira no navegador (`ListaNoCliente`): ordem padrão por valor, clique na coluna troca a
      ordem (aria-sort), busca sem acento, 15 por página. Pessoa física numa linha sem nome; suspensão escrita com ícone.
      Rotas `/contratos` e `/pdde-escolas`. Ficha: seção "PDDE nas escolas da rede" (total, suspensas, maiores). Testado.
      Motivos (pedido de 24/12): condições do PDDE Info viram `pendencias` por escola (prestação pendente, mandato vencido,
      sem caixa escolar, adesão e prestação da prefeitura). Tela: coluna "O que impede de receber", contagem por motivo e
      os 5 motivos possíveis (Resolução CD/FNDE nº 15/2021); ficha agrupa escolas por motivo com recebido × previsto.

## B. Linha do tempo
- [x] 10. Formato YAML, validação e carregador `linha_do_tempo.py` → `observatorio.linha_do_tempo` (D5)
      Valida tudo antes de abrir o banco (campos, tema, certeza, data, link, CPF); troca tudo do município. Testado.
- [ ] 11. Candidatos de Maceió pelo Querido Diário; eu escolho e escrevo o YAML com link de cada edição (D5)
      Script `querido_diario_candidatos.py` pronto (4 tentativas, cache). A API do Querido Diário estava fora do ar em
      24/12 à tarde (503 e depois sem resposta); voltou. 1ª rodada trouxe quase só 2015–2016 (30 mais antigos por termo):
      agora busca ano a ano. 7 fatos escolhidos até aqui; continuar com os candidatos de 2018 em diante.
- [ ] 12. Cartão "Linha do tempo" na página do município; seção na ficha (D5, D6)
      Rota `/contexto/municipios/{ibge}/linha-do-tempo`, cartão `LinhaDoTempoDoMunicipio` (some sem dado) e seção
      "linha do tempo do município" na ficha prontos e testados. YAML de Maceió com 7 fatos (2015 a 2024), carregado.

## Fechamento
- [x] 13. Links oficiais novos (Siconfi MSC, Querido Diário, portal de Maceió) e `FONTE_LINK`
      Mais o PDDE Info. Os quatro conferidos com resposta 200 em 24/12.
- [~] 14. Testes de tudo (backend, gerador, frontend) e ficha de Maceió regenerada para o Thiago conferir
      24/12: tudo verde (fora o teste antigo do Saeb que pede pyxlsb). Falta o Thiago conferir Maceió e Palmeira.
- [x] 15. Rodar para os 102 de Alagoas o que não for só de Maceió (1 a 6, 8, 9), com ok
      Ok do Thiago em 24/12 ("se possível carregar se tivermos os dados"), banco local. MSC dos 102 rodando; `rodar_tudo.sh`
      já tem os carregadores novos. PDDE por escola fica só em Maceió (2 s por página: os 102 levariam dias).
      MSC dos 102 carregada; msc_educacao (102 municípios, 7.505 valores), mde_base e ipca rodados; alerta conferido em
      Arapiraca, Palmeira e Coruripe. PDDE por escola ampliado aos 25 maiores (pedido de 24/12), em carga.
- [x] 18. Receita imposto por imposto, Estado e convênios a partir da MSC já baixada (D8, parte 1)
      `msc_receita.py`: impostos pela natureza (6 dígitos), carimbado pela fonte, rendimentos (1321) à parte, só 2022+ (antes,
      outro ementário). Soma dos impostos = base dos 25% do Siope no município mediano (100,0%); 75 município-ano fogem
      mais de 5% e ganham `receita_impostos_sobre_base_percentual` (aviso na tela e na ficha). AL 2025: precatórios
      R$ 183 mi recebidos × 191 gastos; Estado 87 × 76; rendimentos R$ 138 mi.
- [x] 19. Download da disponibilidade por fonte (MSC classe 8/7): precatórios, saldos, rendimentos (D8, parte 2)
      `siconfi_msc.py --classe 8` (msc_controle, saldo de dezembro) → `staging.tesouro_msc_controle`; `msc_saldos.py`
      soma 8.2.1.1.1 a 8.2.1.1.3 por fonte carimbada. Maceió 31/12/2024: R$ 132,8 mi em caixa, 73,0 de precatórios.
      Feito para os 102 (2022–2025). Cerca de 4 em 10 põem todo o caixa na fonte 500 e ficam sem saldo da educação.
- [x] 20. Tela "De onde vem o dinheiro", frase no alerta, ficha; testes (D8)
      Feito: seção `receita_msc` na aba, `de_onde` na resposta de dinheiro e na ficha, alerta com % do gasto com entrada
      nos painéis, carimbado, impostos × base e saldo com que o ano começou; testes. Rodado com os 102; fichas regeneradas (24/12).
- [x] 21. Procurar o índice do ICMS educacional de Alagoas (Sefaz-AL, lei estadual, por município e ano) e carregar se houver (R11)
      Achado: Anexo II da portaria Sefaz do IPM (Diário Oficial), com IQEAL, fatia do IQEAL (18%) e índice final por município.
      Carregado o de 2026 (Portaria nº 1.332/2026, última republicação; 102 municípios) por `icms_educacional.py`
      (extrair do PDF → CSV em fontes/icms_al; carregar → staging.sefaz_al_ipm e 6 indicadores icms_*). AL 2026: ~R$ 356 mi
      pelo IQEAL; 0,01 de IQEAL ≈ R$ 77 mil/ano; parte do ICMS que vem da educação de 0,9% (Maceió) a 46,5% (Belo Monte).
      Falta a série (portarias de 2024 e 2025, e a preliminar de 2027, Portaria nº 2.099/2026).
- [x] 22. Área "Dinheiro que depende de resultado" no alto da aba Financiamento: VAAR, condições, ICMS educacional (ou o aviso
      de que falta), ligação com Ideb/Saeb; frase no alerta; seção em destaque na ficha; testes (R11)
      Seção `resultado` abre a aba (VAAR + icms_*; a antiga `vaar` saiu); frase no alerta (VAAR e % do Fundeb, ou "nada
      previsto"; ICMS educacional estimado e valor de 0,01 de IQEAL); primeiro item da seção de dinheiro da ficha; testes.
- [x] 23. Cada receita: o que é, como deve ser gasta, exemplos e o que não pode (`app/observatorio/guia_receitas.py`) na tela,
      na ficha e em `conhecimento/gestor/financiamento/BR-cada-receita-como-gastar.md` (rever ao fim da exploração)
      Feito. 24/12: tirado "dinheiro livre" e "imposto pago pelas escolas"; agora "entra no caixa geral da prefeitura e segue a regra de todo imposto".
- [x] 24. Radar dos municípios com mais potencial de aumentar a receita, com evidência (R12), no fechamento: painel do
      administrador; parte agregada na tela estadual, renomeada "Governança estadual"
- [x] 25. R13: `app/observatorio/origem_dos_numeros.py` (36 fontes: quem produz, de onde tiramos, link), campo `origem` no
      `info` de cada indicador, (i) com "Quem produz o dado" e "De onde o EduTrilha tirou"; teste de cobertura total.
      Telas sem dicionário (Ideb, Saeb, Censo, escola): `ORIGENS` no glossário (o tipo obriga um por termo), no (i) de cada
      termo; botão "Fonte" nos cartões de fluxo da escola, PDDE e contratos. Fichas: seção "de onde vêm os números desta
      ficha" no fim (cada rótulo citado: quem produz, de onde tiramos, link; `fontes_ficha.ORIGEM_ROTULO`, teste falha se
      faltar). ICMS pela nota passou a citar a Sefaz-AL na ficha. Alerta não diz mais "120% do gasto" (soma por fonte maior
      que o balanço vira frase própria).
- [x] 26. R14: quadro "Como o dinheiro chega à educação do município" (`ComoODinheiroChega.tsx`), abaixo do dinheiro que
      depende de resultado; o mesmo texto em `BR-cada-receita-como-gastar.md`. Frase do ICMS refeita ("de cada 100 reais, 20
      ficam no Fundeb antes de chegar...").
- [x] 24. Tela renomeada "Governança estadual (teste)"; mapa de quadrados por rede (`MapaDoResultado.tsx`,
      `contasDoMapa.ts`): tamanho = alunos, cor = VAAR que entrou menos o que deixou de entrar, por ano, em % do gasto
      com educação (azul ganha, vermelho perde, 7 faixas com texto), dica com R$ mi, clique abre o plano da rede, tabela
      em ordem de nome. 24/12: a cor soma o ICMS pela nota (ganho ou perda contra a nota média do estado). Rota nova
      `/ufs/{sigla}/governanca` (`governanca.py`): ICMS por município (soma zero, valor de 0,01 comum a todos) e PDDE
      travado por motivo e por município, com saldo em conta dos caixas escolares. Gráficos `GovernancaGraficos.tsx`
      (barras para os dois lados do zero; motivos; tabela por município). Mapa das escolas no município
      (`MapaDasEscolas.tsx`, seção PDDE): tamanho = alunos, cor = situação do PDDE, dica com previsto, recebido, saldo
      em conta e pendência. Rotas dinheiro, contratos, pdde-escolas, linha-do-tempo e saeb entraram nas listas de
      permissão (faltavam). Radar (`governanca.radar`, `RadarDeOportunidade`): por rede, VAAR a recuperar, ICMS até a
      média, PDDE travado, total por ano e % do gasto, com "por quê"; lista com busca e ordem por coluna. AL: ~R$ 171 mi/ano,
      84 de 102 redes. Falta (depois): acesso só do administrador; matrículas que trariam Fundeb e salário-educação.
- [x] 27. Home e Sobre: "três trilhas" (estudante, escola, dinheiro), "o rastro do dinheiro" no Sobre; contagem de
      fontes da home de 13 para 17 (liberações do FNDE, PDDE Info, Sefaz-AL, RAIS; Saeb e transição agora contados).
- [x] 28. Governança estadual nas fichas (caminho do dado): `scripts/governanca_ficha.py` usa `governanca.do_estado`; seção "quanto pode
  entrar a mais por ano" em cada ficha (radar, ICMS contra a média, saldo do mapa, PDDE travado) e `AL-governanca-estadual.md`.
- [x] 16. Commit (ok em 24/12): backend ec220d4, frontend d5a64b8, deeptutor-br 6191c71ee e o da tarefa 28
- [~] 17. Produção: 6 tabelas do observatorio carregadas em 24/12 (reserva em `observatorio_anterior_20261224`); falta deploy do sis2tea e republicação das bases
