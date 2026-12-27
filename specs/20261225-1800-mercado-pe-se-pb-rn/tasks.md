# Tarefas: mercado e retorno do investimento em PE, SE, PB e RN

> Requisitos aprovados e design aprovado em 25/12 ("ok"). Tarefas aguardando ok. Banco local apenas; produção, deploy
> e troca de nomes em produção só com ok. Commit só com ok, mensagem de uma linha, sem coautoria. Nada de Docker ou
> infra. Testes de API de IA, se houver, no gpt-4.1-mini.

## Status (26/12, 00:30)
D1 ampliado para todos os municípios dos 4 estados (650). Feitas 1 a 5 e 7 a 14; 15 e 17 com código pronto. Balanço
(Fundeb) e MSC dos 650 carregados e consolidados (`msc_educacao`, `msc_receita`, `icms_estados`, `financas_educacao`,
`publicar`), AL igual (hash de 55.718 valores de dinheiro e ICMS antes = depois). Notas `notas/<UF>-mercado.md` geradas
sem as compras. Rodando: 3b (PNCP, `fontes/pncp/busca_4ufs.log`), previsão 5h–7h de 26/12. Quando terminar: 6 (carregar
compras), notas de novo, limpar a lista do PNCP, 16 (conferir na tela). Nada commitado.

## Status (26/12, 11:35)
Produção: banco carregado (hash igual ao local), tutor com bases e almas novas, sis2tea na main (merge de
`feat/entrada-pelo-tutor` nos três repositórios) para o deploy do Carlos. Pedido de 26/12 ("BA, MA, PI e outro do NE... e o
Brasil todo"): `scripts/rodar_ufs.sh` roda recorte + balanço + MSC de BA, CE, MA, PI (log `fontes/ufs_ne.log`) e depois das
outras 18 UFs e DF (`fontes/ufs_brasil.log`), com consolidação no fim de cada bloco; PNCP de BA, CE, MA, PI na fila depois
da nova coleta de AL (`scripts/rodar_pncp_ufs.sh`, log `fontes/pncp/busca_ne.log`). Falta: ICMS educacional de BA, CE, MA, PI
(pesquisa por estado); staging fica só no local; produção recebe só o `observatorio`, com ok.

## Status (26/12, noite): especialista em oportunidade
`scripts/especialista_mercado.py --uf PE` gera `conhecimento/mercado/PE.md` (+ `README.md`): compras do PNCP filtradas (só
educação, camadas contadas), concorrentes, preço por produto, VAAR 2023–2027, ICMS, lista de oportunidade com faixa de preço.
Também `PE-contratos.md` (cada contrato por fornecedor e por rede). **Parceiro `especialista-em-mercado` criado local (spec 20261226-2355-parceiro-de-mercado), com PE e PB; AL entra quando o v2 chegar; caminho para produção na tarefa 9 de lá.** AL espera `compras_educacao_AL_v2.jsonl` (o script recusa o arquivo antigo, sem esfera); SE/PB/RN depois da coleta. Nada
commitado.

## A. Base (antes das cargas)
- [x] 1. Foto de Alagoas antes da revisão: salvar as respostas da API (Maceió, Murici, Palmeira dos Índios, Governança
      AL, rede estadual AL) em `fixtures/antes/` para a conferência de regressão (§6.1).
- [x] 2. `recorte.py` e `observatorio.recorte_de_carga`: 112 municípios com 30 mil habitantes ou mais e os 4 estados;
      idempotente por UF; teste com contagem por UF (63/17/18/14) (R1, §2).
      *25/12, D1 ampliado: `recorte.py --populacao 0` → 185/223/167/75; `scripts/rodar_todos.sh` baixa balanço e MSC
      dos que faltavam; a passada 2 do PNCP lê os novos `recorte_<UF>.txt`. Disco com folga (pedido de 25/12):
      `siconfi_msc.py --so-educacao` grava a página do cache já enxuta (só função 12 e receita, com `n_original` para
      a paginação); cache dos 4 estados enxugado com `scripts/enxugar_msc.py` (1.192 → 215 MB; Aracaju 2025 recarregado
      do cache enxuto: 846 linhas e soma iguais). **No fim de PE: rodar `enxugar_msc.py` de novo** (a carga de PE começou
      com o código antigo).*
      *Feito: 63/17/18/14 e mais as 4 secretarias; ordem capital → secretaria estadual → população; rodado 2 vezes,
      mesmo resultado. Campo `ordem` e `recorte.py --listar UF` para os outros scripts.*

## B. Cargas (rodam em paralelo: B3 em segundo plano ∥ B4 ∥ B5)
- [x] 3. PNCP: coletor com `--esferas M,E`, `--recorte`, filtro aplicado antes de itens e resultados, `uf` e
      `esfera` na saída, compra estadual com o código da UF; teste do filtro com o cache de AL (o resultado de AL não
      muda) (R2, §3, E2).
      *Feito: `--ordem` (arquivo do recorte) e esfera estadual só da educação, com o código da UF; `--uf` obrigatório.
      Regressão: AL sem recorte deu as mesmas 837 linhas do arquivo antigo. Teste Maceió + estado: 37 + 13 linhas,
      só a Secretaria de Estado da Educação.*
- [ ] 3b. Rodar PE, SE, PB e RN, 2023 a 2026, em sequência, em segundo plano, com log por UF e retomada pelo cache.
      *Rodando desde 25/12 20:07 (`scripts/rodar_pncp.sh`): passada 1 só capitais e secretarias dos 4 estados, passada 2
      o recorte inteiro. A lista de PE anda a ~4 meses a cada 25 min: só a lista dos 4 estados deve passar de 10 h.
      Pedido de 25/12: a lista vai para o disco só com as compras de interesse (municipal de educação ou software,
      estadual da secretaria de educação), todos os municípios do estado; em AL ficam 765 de 29.067 e a seleção é a
      mesma (797 = 797). Páginas já gravadas enxugadas (103 MB → 7 MB). **No fim: enxugar as de PE gravadas pela
      rodada em andamento e apagar `cache/lista/{PE,PB,RN,SE}_*`** (fica `cache/compras`, só educação).*
      *26/12: com o classificador ampliado, a lista enxuta guarda toda compra de educação; no fim, **enxugar as de PE e
      manter** as listas (pequenas) em vez de apagar. Depois dos 4, roda sozinho `scripts/rodar_pncp_al.sh` (AL de novo,
      lista antiga em `fontes/pncp/lista_AL_antiga`, saída `compras_educacao_AL_v2.jsonl`, log `busca_al_v2.log`);
      carregar AL só depois de comparar com a saída antiga.*
- [x] 4. Siconfi MSC: `--recorte`, `--so-educacao`, erro sem lista de entes; rodar 2023 a 2025 para os 112 municípios
      e os 4 estados; anotar quem não enviou (R4.1, §5, E1).
      *Código feito: `--recorte`, `--uf`, `--so-educacao`, erro sem lista; `rodar_tudo.sh` passa `--uf AL`. Teste:
      Aracaju 2025 (846 de 7.976 linhas) e governo de SE (2.377 de 30.868). Carga (`scripts/rodar_msc.sh`) terminou
      em 25/12 20:22: 372 cargas, nenhuma falha.*
- [x] 5. ICMS educacional, pesquisa: confirmar lei consolidada, percentual, componentes e onde sai o índice por
      município, um estado por vez (PE, SE, PB, RN); registrar em `fontes-icms.md` nesta pasta (R3.1, §4.1).
      *Feito em `fontes-icms.md`: PE 18% (IDE, Port. SF 101/2025), SE 18% (IQE, planilha oficial), PB 18% (melhoria da
      educação, anexo da Port. 162/2025), RN 10% (4 índices). Anexo do RN (Port.-SEI 6605/2026) obtido em 25/12 pela
      rota pública do Diário (ver `fontes-icms.md`).*

## C. Consolidação
- [ ] 6. `compras_solucoes.py`: colunas `uf` e `esfera` (AL = `AL`/`municipal`), troca só as UFs recebidas; carregar
      os 4 estados; conferir que AL e Maceió ficam iguais (R2.3, §3, E3).
- [x] 7. `msc_educacao.py`: `despesa_educacao_tecnologia` e `_percentual` (com `_corrigido_ipca`); estado em
      `contexto_uf`; consolidar o recorte; conferir em AL que o elemento 40 bate com a soma da staging (R4.2, §5).
      *Feito: 214 municípios e 4 governos estaduais. AL sem mudança nos indicadores antigos (mesmo hash). Elemento 40
      de AL 2025: R$ 14.206.491,80 na staging e R$ 14.206.114,80 no consolidado (a diferença são valores abaixo de
      R$ 1 mil, que o consolidado já descartava). TIC dos governos estaduais em 2025: PE R$ 86,7 mi (1%), RN R$ 47,0 mi
      (1,38%), SE R$ 32,8 mi (1,42%), PB R$ 16,9 mi (0,44%). `msc_receita.py` e `msc_saldos.py` ignoram os estados.
      IPCA e dicionário: `publicar.py` rodado.*
- [x] 8. ICMS, modelo comum: `observatorio.icms_educacional_regra` (linha de AL incluída), `staging.icms_ipm`,
      renomear os indicadores de AL no banco local e no `dicionario` (§4.2).
      *Feito: tabela da regra (AL, PE, SE, PB, RN), `staging.icms_ipm` e os 3 indicadores neutros no dicionário. Renomeação de AL
      feita no banco local (306 + 306 + 293 linhas) junto com a tarefa 10; `icms_educacional.py` já grava os nomes novos;
      a regra ganhou a coluna `escala` (nota em AL, participação nos outros). Em produção, só junto com o deploy.*
- [x] 9. ICMS por estado: extrator em `icms_educacional.py --uf` e carga de cada estado que publica índice por
      município; os que não publicam ficam só com a regra (R3.2–R3.4).
      *Feito em `icms_estados.py` (não em `icms_educacional.py`, que segue só de AL). PE 184 municípios (Fernando de
      Noronha fora), SE 75, PB 223: em cada um o índice final soma 100,00 e a parte da educação soma 18,00. ICMS da
      educação estimado: PE R$ 1,23 bi, PB R$ 436 mi, SE R$ 256 mi. Conferência: índice final × cota estimada fica
      a menos de 8% da receita de ICMS da MSC 2025 (Recife, Jaboatão, Aracaju, Lagarto, João Pessoa, Campina Grande).
      SE: o PDF da Portaria 356 sai embaralhado; leitura pelo código da Sefaz (mapa fixo para o IBGE, conferido nome a
      nome) e 3 valores lidos à mão (Siriri, Tobias Barreto, Umbaúba), conferidos pela média dos dois anos. RN só com
      RN 167 municípios (aplicação em 2027), parte da educação soma
      10,00, R$ 235 mi; cota pelo repasse do estado na MSC, que em PE, SE e PB fica a 1–8% da estimativa pelos
      municípios. Corrigido também: a regra marcava "por município" só para os estados da rodada.*

## D. Revisão de Alagoas no código (§6)
- [x] 10. ICMS na API e nas telas (A1–A10): indicadores neutros, `regra` na resposta, alias `iqeal` por uma versão.
      *Feito: `app/observatorio/icms_regra.py` (nomes novos com os antigos de AL como alternativa, regra da UF, `de(estado)`);
      governança (nota ÷ passo, `escala`, `regra`, alias `iqeal` e `valor_de_um_centesimo`), frases da cobertura, aviso da
      seção resultado, guia de receitas (o .md de AL sai idêntico), fontes públicas (uma por estado, da regra), origem dos
      números, textos do dicionário. Frontend: tipos, Finanças, gráficos da Governança, radar, Plano de ganho, glossário.
      Conferido contra `fixtures/antes/`: números de AL iguais; mudam só os nomes dos 3 indicadores, textos de fonte e
      aviso, e a ordem de empate das compras (agora fixa). Backend: 61 testes ok (falha antiga do `pyxlsb`, sem relação).
      Frontend: lint sem erro, build ok, 113 testes ok.*
- [x] 11. Nome do estado no texto (B1–B5).
      *Feito: rótulo da comparação com a sigla da UF (B1); notícia sem município usa o nome do estado (B2); "Como o
      dinheiro chega" e "município do meio" sem estado escrito, pois valem para todos (B3, B4). B5: Fundeb por município
      (cota e complementação) carregado do balanço anual (DCA, Siconfi) para os 112 do recorte, 2023–2025 (25/12; Recife
      R$ 646,5 mi + 79,1 mi = receita do Fundeb na MSC); o "valor do meio" fica só em AL (depende do Siope).*
- [x] 12. Avisos de cobertura (C1–C5), com o aviso de município fora do recorte.
      *Feito: Siope "ainda não foi carregado para Pernambuco / para o Rio Grande do Norte" (C1); aviso de município fora do
      recorte em `app/observatorio/recorte.py`, no dinheiro e nas compras do município (C5; ex.: Agrestina-PE). C2, C3 e
      C4 continuam verdade (Saeb por escola, série do Censo e lista de escolas do plano só existem em AL, e as seções
      somem sem dado).*
- [x] 13. Números fixos de AL (D1–D3).
      *Feito: D2 sem a frase de AL (regra nacional). D1: a tabela de Fundeb por matrícula "Alagoas, 2026" fica, porque só
      aparece no plano por rede, que só existe para AL. D3: comentário atualizado (o gasto por área é do Siope, só AL).*
- [x] 14. Conferência de regressão: respostas da API de AL contra a tarefa 1 (só diferenças esperadas: nomes do ICMS);
      *Feito em 25/12: 50 respostas de AL comparadas com `fixtures/antes/` (`fixtures/depois/`): números iguais; mudam
      os nomes do ICMS, textos de fonte, aviso e cuidado, campos novos (`nota`, `escala`, `regra`, `icms_regra`,
      `fora_do_recorte`) e a ordem de empate das compras (agora fixa, mesmo conteúdo). Backend 61 ok (falha antiga do
      `pyxlsb`); frontend lint sem erro, build ok, suíte completa 1.081 ok.*
      backend, vitest, lint, tsc e build passando.

## E. Telas e textos
- [ ] 15. Telas (R5, §7): linha de tecnologia em Finanças; Governança com ICMS por estado, compras da secretaria e a
      marca "tecnologia sem compra no PNCP" (calculada na API); compras e tecnologia na página da rede estadual.
      *Em parte (25/12): tecnologia (TIC) em Finanças (seção "Despesa por tipo") e em Dinheiro; Governança ganha
      `tecnologia` (MSC × PNCP no mesmo ano, calculado na API, só marca onde as compras do estado estão carregadas; a
      secretaria estadual em uma frase) e o cartão "Tecnologia na educação" em "Quem está agindo". Teste do componente,
      lint e build ok. Compras da secretaria estadual: `compras.do_estado` traz `secretaria` (código de 2 dígitos) e a
      tela mostra o bloco "Secretaria estadual de educação" fora das somas das prefeituras (teste novo
      `ComprasPedagogicas.test.tsx`); compras de AL iguais à foto (848, R$ 444.060.349). Aparece quando a 6 carregar.*
      *Tarefa 6: o código (`uf`, `esfera`, troca só as UFs recebidas) já está em `compras_solucoes.py`; falta só o arquivo.*
- [ ] 16. Conferir na tela um município de cada estado (Recife, Aracaju, João Pessoa, Natal e um médio de cada).
      *26/12, pela API (sem erro em nenhuma rota): Recife, Garanhuns, João Pessoa, Patos, Natal, Caicó, Aracaju, Itabaiana
      e Maceió de controle. Todos com Financiamento (ICMS pela sigla do estado: IDE, IME, IPM-Educação, IQE), Fundeb,
      tecnologia em "Despesa por tipo", Fundeb no plano (Recife R$ 725,6 mi) e sem aviso de fora do recorte. Caicó sem a
      seção do balanço do ano (não enviou). Falta: compras (depois da 6) e olhar na tela.*
- [ ] 17. `nota_mercado.py --uf` e `notas/<UF>-mercado.md` dos 4 estados, com o aviso de nota interna (R5.5–R5.6, §8).
      *Script feito (`scripts/nota_mercado.py`): 4 seções do §8, lista cruzada em ordem de nome, sem nota única. Testado
      em AL (compras: 848, R$ 444,1 mi, igual à tela) e PE (ICMS e tecnologia; compras quando a 6 carregar). Rodar de novo
      para os 4 estados depois da consolidação da MSC e da tarefa 6.*
- [ ] 17b. Tecnologia e Ideb (pedido de 26/12: "se tá se pagando"). *Primeira leitura em `notas/tecnologia-e-ideb.md`:
      sem sinal (MSC dos 5 estados e compras de AL). Falta repetir com as compras dos 4 estados depois da 6, e o atraso em AL.*
      *26/12: caso Learning Set (Satuba e São Sebastião acima, Rio Largo abaixo) e classificador do PNCP ampliado
      ("assessoria, mentoria e cursos"; lista em disco guarda toda compra de educação). AL pede nova coleta do PNCP.*
- [ ] 17c. Revisão do que é contratado (pedido de 26/12: serviços comuns e venda casada). *Primeira leitura de AL em
      `notas/revisao-das-compras.md` (`scripts/revisao_compras.py <UF>`); as redes já recebem o PNLD, é fato (26/12). Repetir com os
      4 estados e com a nova coleta de AL.*
- [x] 17d. ME/EPP com nome de pessoa (26/12, "troca ME/EPP com nome de pessoa"). *`compras_solucoes.fornecedor_publico`:
      porte não conta como marca de empresa (6 nomes em AL viram "empresa individual"; mais palavras de negócio para não
      esconder empresa). `maceio_contratos.credor_publico` no resumo de contratos (3 nomes; total igual, 145 contratos,
      R$ 639,9 mi). Objetos sem o nome do dono. Teste novo em `test_contexto.py`. Compras de AL recarregadas: 852
      (antes 848: 4 contratos de Maceió entram pela categoria nova; aluguel de imóvel sai). Produção: junto com a 18.*

## F. Produção (só com ok explícito)
- [ ] 18. Plano de envio: backup das tabelas trocadas, tabelas novas, renomeação do ICMS junto com o deploy, `tutor_app`
      com SELECT, contagem e hash igual ao local.
- [ ] 19. Commit (backend, frontend, spec), com ok.
