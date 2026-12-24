# Tarefas: ficha do município revisada e dados novos

> Requisitos e design aprovados em 24/12. Banco local apenas; produção, deploy do sis2tea e republicação das bases só
> com ok. Commit só com ok, mensagem de uma linha, sem coautoria.

## Cargas (sis2tea-backend, `scripts/observatorio/contexto/`; staging → observatorio, D0 e D2)
- [x] 1. `saeb_participacao.py`: de `staging.inep_saeb_participacao_escola`, por município de Alagoas, série e edição
      (2019, 2021, 2023): escolas avaliadas, escolas com participação abaixo de 80% e percentual; consolidado em
      `contexto_municipio` + `dicionario`; teste de contagem contra a staging (R4.1)
      *Feito 24/12: 102 municípios × 3 edições, 1.208 valores por edição; contagem igual à staging. Indicadores
      `saeb_publicas_*`: o Saeb não separa rede municipal de estadual, e o aviso vai no nome e no cuidado do
      dicionário. Sem `VACUUM FULL` (tabela de 3 GB para 3,6 mil valores). Na lista do `rodar_tudo.sh`.*
- [x] 2. `inep_vinculo.py`: achar a aba pelo título em vez do número; bruto de 2019 a 2025 em
      `staging.inep_sinopse_vinculo`; consolidado da rede municipal para todos os anos; conferir 2024 igual ao atual
      (R4.3)
      *Feito 24/12: abas achadas pelo título (2025: 2.6, 2.14, 2.19, 2.30, 2.35, 2.42); 2019 a 2025, 5.570 municípios
      por ano; 2024 igual ao anterior. Maceió, temporários nos anos finais: 10,7% (2019), 3,6% (2021), 29,6% (2022),
      45,3% (2025): o salto de 2021 para 2022 entra como "a conferir" na ficha.*
- [x] 3. Taxas de transição: baixar do Inep a edição mais recente (se o site exigir, pedir o download ao Thiago);
      `inep_transicao.py` com bruto em `staging.inep_taxas_transicao` e promoção, repetência e evasão da rede
      municipal por etapa em `contexto_municipio` (R4.4)
      *Feito 24/12: edições 2018/2019 a 2021/2022 (a última publicada), baixadas em `fontes/transicao/`; ano gravado =
      o de partida. **O arquivo por município também não separa rede municipal de estadual** (só Total, Pública,
      Privada): indicadores `transicao_publicas_*` com o mesmo aviso do Saeb no nome e no cuidado. Maceió conferido
      contra a planilha. Falta rodar `publicar.py` (fica para o fim das cargas, tarefa 5).*
- [x] 4. Questionários do Saeb: escolher os itens nos dicionários de 2019, 2021 e 2023 (forma de acesso do diretor,
      anos na direção, problemas que atrapalham, formação continuada e anos na escola do professor) e registrar a
      correspondência das questões no design; `saeb_questionarios.py` com bruto de Alagoas em
      `staging.inep_saeb_diretor` / `staging.inep_saeb_professor` e percentuais por município (mínimo 3 escolas; escolas
      públicas, municipais e estaduais juntas, com o aviso no indicador) em
      `contexto_municipio` (R4.5)
      *Feito 24/12: 5 itens comparáveis (tabela em D2.4); forma de acesso do diretor não existe no Saeb dessas
      edições. Staging só com os itens escolhidos (sem dado pessoal). 2019: 1.240 diretores e 3.231 professores;
      2023: 1.168 e 3.054. Indicadores `saeb_publicas_*` com o aviso das redes juntas.*
- [x] 5. Conferência das cargas: contagens por ano, amostra de Maceió, Murici e Palmeira contra a planilha de origem;
      textos do `dicionario` (o que é, cuidado, fonte) para cada indicador novo (R4.7)
      *Feito 24/12: Murici e Palmeira (vínculo 2025, transição 2021) lidos direto das planilhas, iguais ao banco; Maceió
      conferido em cada carga. `publicar.py` rodado: 707 indicadores no dicionário (22 novos além dos 12 da participação).*

## Observatório web (sis2tea, D5b)
- [x] 6. Backend `app/observatorio/`: expor nas rotas que já existem os indicadores novos e o que já estava no banco
      sem tela (gasto por área, merenda e transporte União × rede, condições do VAAR, vínculo, transição,
      participação e níveis do Saeb, questionários); testes das rotas
      *Feito 24/12: seções `transicao` e `questionarios` (aba Rede) e `saeb_participacao` (Resultados) com o campo novo
      `atencao` (caixa antes dos números); transição segue o seletor de etapa e não o de rede. Rotas novas
      `/contexto/municipios/{ibge}/dinheiro` (entra, vai, União × rede, "a conferir": múltiplo de R$ 500 mil ou mais que
      3× / menos que 1/3 do ano anterior) e `/contexto/municipios/{ibge}/saeb` (níveis, só rede municipal). VAAR: a rota
      que já existia traz condições e `falhas`. Receita corrente e Fundeb do Siconfi ficaram em `SO_NA_BASE` (decidir
      com o Thiago). 109 testes do Observatório passam contra o banco local.*
- [x] 7. Aba Financiamento: bloco "Quanto entra e onde vai", com merenda e transporte "União × rede" e marca "a
      conferir"
      *Feito 24/12: `paginas/Dinheiro.tsx` (tabela entra / vai / para comparar, últimos 5 anos, ícone + texto "a conferir"
      e lista dos valores a conferir; merenda e transporte com a frase "a União mandou X; a rede declarou Y; Z saíram do
      próprio caixa" e tabela por ano). Só na página do município.*
- [x] 8. Aba Rede: vínculo, transição, Saeb (participação e níveis), diretor e questionários (Alagoas); a
      participação no Saeb abre com o aviso em destaque "O Saeb não separa rede municipal de estadual"
      *Feito 24/12: caixa de atenção (`atencao`) em transição, questionários e participação; níveis do Saeb da rede
      municipal (`paginas/SaebDaRede.tsx`) logo antes da participação. Pílula "Rede municipal" sai das seções que juntam
      as redes. A participação foi da aba Resultados para a Rede: a aba Resultados do contexto não aparece em tela
      nenhuma. Corrigido de passagem: `<p>` dentro de `<dl>` no LadoALado (axe).*
- [x] 9. Plano de ganho: condições do VAAR por ano e qual falhou
      *Feito 24/12: "Por que, ano a ano" no cartão do VAAR (`PorQueAnoAAno` em `Vaar.tsx`), da rota do VAAR. Só município.
      Frontend: 1.046 testes passam (uma falha instável de `GradeDeInstrumentos`, fora do Observatório, não se repetiu);
      lint e tsc limpos; build ok.*
- [x] 10. Página da escola: composição do Ideb, trajetória, fluxo por ano e "a conferir" (o que ainda não mostrar);
      testes Vitest das telas mexidas; conferência local com o Thiago (ele sobe os serviços)
      Feito: composição já estava ("Todos os números"); trajetória por regra fixa (`regraDaTrajetoria.ts`) no cartão "O que
      puxou o Ideb"; "Fluxo ano a ano" (aprovação, reprovação, abandono de `rendimento_da_instituicao`); "a conferir" da
      escola (`escola_extra.py`: salas > 2×turmas+5 no último Censo; matrículas que dobram ou caem pela metade, com 30+
      alunos; 11 de 2.851 escolas de AL caem na regra das salas). Corrigido erro antigo: o degrau dividia o rendimento
      por 100 de novo (Ideb aparecia 0,04). Backend 42 testes, Vitest 1.050. Falta a conferência local com o Thiago.

## Ficha (`base_ampla.py`, D3 a D5)
- [x] 11. Consultas novas em `carregar()` (Ideb 2019–2025 com composição e motivo, rendimento, aprovação por série,
      Censo 2019–2025, contexto da escola, indicadores novos da rede) e opção `--municipio`
      Feito: `bloco_escola.carregar` e `secoes_rede.carregar_contexto` (uma consulta por tabela); `--municipio` é o `--so`.
- [x] 12. Bloco da escola: perfil com evolução de matrículas e educação especial; Ideb nas quatro edições com
      composição e motivo; trajetória por regra fixa; Saeb numa linha por etapa com corte e faixa; fluxo; professores;
      escola (itens do Censo, transporte, equipe, conselho, grêmio); CMEI com itens infantis; "a conferir"; nomes
      (R1)
      Feito em `bloco_escola.py`: quatro edições com composição e motivo; trajetória; Saeb por etapa com corte e faixa;
      fluxo com a série que destoa; professores; itens do Censo (sem nota de 0 a 10); CMEI com itens infantis; "a conferir"
      pela regra do backend (`escola_extra.py`, agora sem marcar salto que vem de etapa aberta ou fechada); siglas
      (CMEI, EMEIF...). O "recurso do EduTrilha" e a frase pronta do plano saíram do bloco.
- [x] 13. Legenda da seção das escolas e fontes com link: `FONTE_LINK` ligado a `links-oficiais.yaml`, chaves novas
      conferidas (Sinopse, microdados do Saeb, taxas de transição, Todos pela Educação) (R2)
      Feito: `fontes_ficha.py` (lê a lista; rótulo sem chave fica sem link). Chaves novas conferidas em 24/12 (200 e título):
      Sinopse, taxas de transição, taxas de rendimento, Todos pela Educação. Legenda única antes de "cada escola da rede".
- [x] 14. Seções da rede: condições do VAAR; "Dinheiro da educação: quanto entra e onde vai"; Saeb da rede;
      vínculo e transição; diretor e questionários; B1 a B8 de `leitura-critica.md` (R3, R6). A participação no
      Saeb abre com o aviso "O Saeb não separa rede municipal de estadual: os números somam as escolas públicas das
      duas redes no município", antes dos números
      Feito em `secoes_rede.py`: condições do VAAR por ano (2027 "vai receber"); dinheiro 2021–2025 com "a conferir" e
      União × rede; Saeb da rede (níveis só municipal) e participação com o aviso; vínculo; transição e questionários com
      o aviso de redes juntas. B2 a B8 feitos. **B1 sem mudar a conta:** o plano de ganho ainda não decidiu; a ficha explica
      a estimativa uma vez ("inclui a parte de aprendizagem de 2026...") onde o total aparece. Decisão do Thiago.
- [x] 15. Testes em `test_base_ampla.py`: P1 a P6 do design, mais um que exige o aviso do Saeb sempre que a
      participação aparecer
      Feito: 21 testes (P1 a P6, aviso do Saeb, VAAR, dinheiro, CMEI, nomes, links), todos passando; as 106 saem iguais
      na segunda rodada.

## Geração e conferência (D6)
- [ ] 16. Gerar Maceió e **parar para o Thiago conferir** (gerada em 24/12, 334 KB; a anterior tinha 223 KB. Aguardando)
- [ ] 17. Murici e Palmeira dos Índios; conferir
- [ ] 18. As 102 fichas; conferir tamanhos e avisos
- [ ] 19. Fontes rastreáveis (spec 20261224-0154): reler com a IA a ficha de Maceió (anotação velha pelo sha256),
      regerar as páginas e o `alertas.md`

## Fechamento
- [ ] 20. Atualizar `leitura-critica.md` (o que foi feito, o que ficou) e o README dos scripts
- [ ] 21. Commit (deeptutor-br e sis2tea), só com ok
- [ ] 22. Produção: tabelas novas no banco de produção (só criar; troca com backup), deploy do sis2tea e
      republicação das bases do parceiro, cada um só com ok

## Decisões de 24/12 (Thiago)

- B1: manter a conta do VAAR perdido, dizendo que é estimativa e explicando como é feita (já está assim em "deficiências").
- Próximo passo repetido: sai da resposta em "perguntas", que agora remete a "deficiências".
- Receita corrente e Fundeb do Siconfi: entram na aba Financiamento (tarefa nova, a detalhar).
