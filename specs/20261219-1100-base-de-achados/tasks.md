# Tarefas: base de achados e destaques

Marcar como feito só depois de rodar. Nada vai a produção sem sua confirmação.

## Fase 1: descoberta (feita para Maceió)
- [x] Rodadas 01 a 20 (Alagoas, Maceió, escolas, estadual e federal, participação do Saeb, demanda e gasto)
- [x] Conferência independente dos achados principais de Maceió (rodada 19)
- [ ] Equidade (raça/cor, deficiência) em Maceió
- [ ] Emprego público na RAIS/CAGED (depende do acesso ao NEES)
- [ ] Conferir nomes dos CBOs de apoio e a meta de creche do PNE

## Fase 2: consolidar
- [ ] Aprovar `design.md` (você)
- [ ] Criar `regras.py` com as regras de `regras-candidatas.md` e os princípios do desenho
- [ ] Criar a tabela `observatorio.achado_destaque` (migração local)
- [ ] `calcular.py --uf AL` e rodar duas vezes, comparando (deve dar o mesmo)
- [ ] Contar achados por regra nos 102 municípios; ajustar limiar de regra acima de 40%
- [ ] Conferir 3 achados por regra à mão
- [ ] Revisão de tom com você (amostra por município pequeno, médio e Maceió)

## Fase 3: escrever
- [ ] `escrever.py`: LEIA-ME, Maceió (geral + escola por escola), 10 municípios maiores, demais, estado, federal
- [ ] Testar o tamanho dos trechos e a repetição do cabeçalho
- [ ] Gerar na pasta `conhecimento/gestor/`
- [ ] Você envia manualmente à base de conhecimento; testar 10 perguntas de gestor contra o agente
- [ ] Commit (mensagem curta, só com sua confirmação)

## Metas do PME e PNE (acréscimo de 19/12)
- [x] Rodada 24: novo PNE (objetivos 8 a 13 ainda sem leitura literal).
- [x] Rodada 25: PME de Maceió (slides; falta texto completo e lei).
- [x] Rodada 26: primeiro placar das metas do PME de Maceió.
- [ ] Obter texto completo do PME de Maceió (278 estratégias) e lei de aprovação.
- [ ] Ler objetivos 8 a 13 do PNE 2026.
- [ ] Definir tabela `meta_plano` e regra `situacao_meta`.
- [ ] Ler PMEs dos maiores municípios de AL e de Ibateguara.
- [ ] Mapa meta antiga → meta PNE 2026 para Maceió.

- [x] Rodada 25 reescrita com o texto integral do PME Maceió (agosto 2015, preliminar, sem lei de aprovação no documento); rodada 26 com placar por estratégia.
- [ ] Confirmar lei de aprovação/prorrogação do PME Maceió.
- [ ] Amostra de 4 a 6 PMEs (não exaustiva): matriz meta × plano, saída `brasil/pme-repertorio-de-metas.md`.
- [ ] Corrigir "meta creche 50%" nos textos que citam o PNE: o PNE 2026 pede 60%.
- [x] Rodada 27: PME de Palmeira dos Índios lido (cópia do PNE, Lei 2.038/2015); Campo Alegre (404) e Arapiraca (texto não achado) sem leitura.
- [ ] Mais 1–2 PMEs com alvos locais e 1 capital de outra região; depois montar `brasil/pme-repertorio-de-metas.md`.
- [x] Rodada 28: placar do PME de Palmeira dos Índios (20 metas: 0 plenas, 4 parciais, 6 não alcançadas, 10 sem dado).
- [ ] Conferir definição do denominador de `atendimento_creche/pre_escola_matriculas_percentual` e do indicador de alfabetização (2º ano) antes de publicar.
- [x] Rodada 29: amostra ampliada (Goiânia, Fortaleza por amostragem, Sobral extrato) e repertório inicial de metas.
- [x] Fortaleza e Sobral lidos por inteiro (rodada 31); repertório atualizado.
- [x] Rodada 30: placar de Goiânia e Sobral e comparação lado a lado com Maceió e Palmeira dos Índios.
- [x] Denominador de atendimento_* e alfabetizacao_alunos_percentual confirmado no dicionário (rodadas 28 e 30).
- [ ] Conferir a etapa da distorção de 17,4% de Maceió.
- [x] Primeira versão de `conhecimento/gestor/brasil/pme-repertorio-de-metas.md` (amostra de 5 planos; pendente: ler Fortaleza/Sobral por inteiro e revisar com você).
- [x] Rodada 32: placar de Fortaleza; Ideb 2025 incorporado nas rodadas 28, 30 e no repertório (antes usava 2023).
- [ ] Revisar com você o repertório e a tabela de comparação antes de publicar.
- Decisão de 20/12: **não investigar casos pontuais de outros municípios** (ex.: creche e formação docente de Fortaleza). Os demais PMEs servem só para aprender a avaliar e construir metas de Maceió.
- [x] `conhecimento/gestor/municipios/AL/2704302-maceio-metas-pme.md` (um arquivo só; sem arquivos extras). Pendente: confirmar lei do PME, salto da creche 2023→2024 (Maceió), contagens de escolas sem biblioteca/laboratório (usadas na tabela do PNE 2026), revisão com você.
- [x] `conhecimento/gestor/municipios/AL/2704302-maceio-escolas-municipais.md`: 158 blocos (97 com Ideb, 61 sem), gerados por `scripts/escrever_escolas_maceio.py` (só leitura no banco local). Pendente: revisão de tom com você em amostra; decidir se inclui posição dentro da rede municipal.

## 20/12 — Perguntas de gestor e rankings da rede (Maceió)
- Diretriz: os arquivos são a fonte principal de vários papéis (agente respondendo perguntas diversas, gestor escrevendo o próximo PME, gestor analisando resultados). Rankings/altas/quedas/bairros não podem depender de agregar 158 blocos.
- Feito: blocos das escolas com "Destaques" e bairro; novo `2704302-maceio-rede-rankings.md` (ranking completo, altas e quedas, por bairro, zona, metas, estrutura, acessibilidade, integral, CMEI). Gerado por `scripts/escrever_escolas_maceio.py SAIDA1 SAIDA2`.
- Limite: Censo traz bairro, não região administrativa; precisa tabela bairro→região da prefeitura.
- Pendente: bateria de perguntas-teste por perfil (agente, gestor de PME, gestor de resultados) contra o DeepTutor; Ideb por rede/etapa de Maceió em série histórica no mesmo arquivo de rankings.
- 20/12: criado `2704302-maceio-serie-historica-e-sintese.md` (gerado por `scripts/serie_maceio.py`) com síntese de 10 pontos e séries 2019–2025 e Ideb 2009–2025 por rede. Corrigido no arquivo de metas: distorção do fundamental é 17,2% (todas as redes) e 21,0% (municipal). Criado `perguntas-teste-maceio.md` (30 perguntas, 3 perfis). Pendente: subir os 5 arquivos ao DeepTutor e rodar o teste; confirmar causa do salto da creche 2023→2024 com a Secretaria.
- 20/12: salto da creche 2023→2024 explicado: 9 unidades municipais novas com creche (2.983 matrículas) e as 50 antigas estáveis; Prefeitura atribui ao programa Gigantinhos (lançado em março/2024; fontes: comunicados reproduzidos pela imprensa, sem verificação independente). Pendente: lista oficial de unidades Gigantinhos para cruzar com INEP; confirmar se unidades da "rede parceira" entram no Censo como municipais.
- 20/12: revisão dos blocos "sem destaque" (49): agora mostram posição na rede com números (rank, mediana, variação) e, nos CMEIs, turma/docente/porte; autoteste das 30 perguntas corrigiu bairro com acento diferente, plural, aviso de zona rural (1 escola) e nota sobre escala da infraestrutura. Indícios Gigantinhos: unidades novas em Antares, Santos Dumont e Chá da Jaqueira.
- 20/12: criado `brasil/pme-roteiro-novo-plano.md` (lei x boa prática, 9 etapas com cronograma sugerido até o mês 15, ficha de meta, monitoramento, erros, conduta do agente, lacunas de Maceió). Pendente: confirmar data de início do prazo do art. 34 e ler objetivos 8–13 do PNE.
- 20/12: rankings ganhou trajetória 2015–2025 por escola (classes por regra fixa: alta consistente/com recuo/estável/oscilante/queda; 2021 pandêmico); criado `pedido-de-dados-semed-maceio.md` (10 itens). Itens 3, 4 e 5 da lista concluídos.

## 20/12 — ERRO CORRIGIDO: código IBGE de Palmeira dos Índios
- Nas rodadas 27–32 e no repertório de metas, "Palmeira dos Índios" foi consultada com o código 2707701, que é **Rio Largo**. O correto é **2706307**. O texto do plano (Lei 2.038-GP) lido era de Palmeira e vale; os números do placar (rodada 28), das tabelas de comparação (29, 30, 32) e da coluna de Palmeira no repertório eram de Rio Largo.
- Corrigida a coluna do repertório (creche 46,1%; pré 89,6%; tempo integral 31,1%; escolas 56%; Ideb 6,1/5,4; alfabetização 52,0%). Rodadas 28, 29, 30 e 32 receberam aviso. O placar de Palmeira será refeito no trabalho novo.
- Regra daqui em diante: pegar o código IBGE no banco pelo nome (`observatorio.municipios`) e conferir o nome antes de usar. Outros códigos conferidos: Maceió 2704302, Goiânia 5208707, Sobral 2312908, Fortaleza 2304400, Murici 2705507.

## 20/12 — Novo escopo (decisão do usuário)
- Trabalho similar ao de Maceió em **Murici** (2705507), **Palmeira dos Índios** (2706307) e para o **Estado de Alagoas**, este com foco nas atribuições da Secretaria de Estado da Educação (Seduc). Revoga em parte a decisão de foco só em Maceió: agora são quatro frentes.

## 20/12 — Palmeira dos Índios (2706307): arquivos gerados
- Novo `scripts/gerar_municipio.py IBGE "Nome" PREFIXO [SINTESE.md]`: confere código/nome no banco e reaproveita os scripts de Maceió (escolas, rankings, série). A síntese é escrita à mão em `sinteses/<município>.md`.
- Gerados em `conhecimento/gestor/municipios/AL/`: `2706307-palmeira-dos-indios-escolas-municipais.md` (37 blocos), `-rede-rankings.md`, `-serie-historica-e-sintese.md`, `-metas-pme.md` (placar: A1, P6, N3, S10). Placar corrigido substitui a rodada 28 (dados de Rio Largo).
- Correção no gerador: listas de "maiores quedas" mostram só quedas reais; singular/plural. Arquivos de Maceió não mudaram com isso.
- Para conferir com a Secretaria: queda do tempo integral nos anos iniciais em 2024 (32,8% → 4,5%), queda de 23% nas matrículas municipais, Ideb 8,3 da Escola Vera Lucia Gama Moura (Saeb +24,5 em matemática de 2023 para 2025).

## 20/12 — Murici (2705507): arquivos gerados
- PME de Murici: Lei Municipal 513/2015 (23/06/2015), 17 metas, PDF em murici.al.gov.br (85 páginas) lido; monitoramento por Comissão Permanente de Avaliação bienal.
- Gerados em `conhecimento/gestor/municipios/AL/`: `2705507-murici-escolas-municipais.md` (29 blocos), `-rede-rankings.md`, `-serie-historica-e-sintese.md` (síntese em `sinteses/murici.md`), `-metas-pme.md` (placar: A2, P5, N3, S7).
- **Quebras de série 2023→2025 a confirmar com Secretaria/Inep:** Ideb 6,9/5,2 → 9,2/8,0; alfabetização 53,1% → 91,0%; distorção do fundamental 13,3% → 4,8%; educação profissional municipal 1.923 → 0; despesa liquidada R$ 70 mi → 141 mi → 80 mi.

## 20/12 — Estado de Alagoas (rede estadual, Seduc): arquivos gerados
- Gerados em `conhecimento/gestor/estados/`: `AL-seduc-rede-estadual-rankings.md` (334 escolas; rankings EM/anos finais/anos iniciais, altas e quedas, por município, metas, tempo integral, profissional, EJA, acessibilidade), `AL-seduc-serie-historica-e-sintese.md` (atribuições da Seduc + síntese de 12 pontos + séries; síntese em `sinteses/alagoas-seduc.md`), `AL-seduc-metas-pee.md` (PEE-AL, Lei 7.795/2016, 20 metas lidas no texto da Assembleia; placar A1, P6, N3, S10).
- Scripts novos: `rankings_estado.py`, `serie_estado.py`.
- Decisão tomada: **sem blocos escola a escola** para as 334 escolas estaduais (tabelas completas nos rankings). Oferecer blocos se o usuário quiser.
- Pendências: quadro de metas do Ideb da meta 7 do PEE (não saiu do PDF); confirmar se o novo PEE foi enviado; atribuições (CF art. 211 e LDB art. 10) escritas em resumo, sem reler o texto vigente; salto da educação profissional estadual (13.837 → 41.507, 2023–2025); regionais da Seduc; blocos por escola, se pedidos.

## Escolas da rede estadual de Alagoas (escola a escola)
- [x] `scripts/escolas_estado.py SAIDA_MACEIO SAIDA_INTERIOR`: 334 blocos (106 de Maceió, 228 do interior), três etapas (anos iniciais, finais, ensino médio), destaques relativos à rede estadual, posição vs. pares, leitura, ressalvas, estrutura.
- [x] Saídas: `conhecimento/gestor/estados/AL-seduc-escolas-maceio.md` e `AL-seduc-escolas-interior.md` (~157 mil palavras no total).
- Ressalva: 19 unidades sem matrículas de escolarização no Censo 2025 (apoio/atendimento especializado ou sem preenchimento) — confirmar com a Seduc.

## Agregações e quartis (rede a rede)
- [x] `scripts/agregados_rede.py` (mun IBGE Nome | estado AL): médias/medianas por etapa, quartis do Ideb 2025 com perfil de cada quarto, correlações (Spearman), quem mais subiu/caiu, bairro (município; no Estado, município e bairros de Maceió), zona urbana/rural, e seção "Por setor" via `--setores setores.csv` (codigo_inep,setor).
- [x] Saídas: `*-agregados-quartis-bairros.md` (Maceió, Murici, Palmeira), `estados/AL-seduc-agregados-quartis-municipios.md`; CSVs por escola em `dados/`.
- Limites: Murici só 3 escolas com Ideb e bairro em 3 de 29; Maceió anos finais só 17 escolas.

## Desvios do INSE, pós-pandemia, projeção e metodologia
- [x] `scripts/analises_rede.py`: por rede (Maceió, Murici, Palmeira, Estado) gera `*-desvios-recuperacao-projecao.md` com (1) Ideb vs esperado para o INSE (reta nacional), (2) painel 2019→2025 e escolas que recuperaram ou não, (3) projeção linear contra referências do PNE 2014 e metas Inep de alfabetização.
- [x] `estados/AL-metodologia-fontes-e-limites.md`: fontes, definições, rupturas/anomalias, limites e pendências.
- Achado: em AL a correlação INSE×Ideb 2025 é ~0 (BR ~0,45); em Murici o painel 2019→2025 tem salto incompatível (possível ruptura).

## Coortes, persistência, fluxo × aprendizagem, equidade e demanda × oferta
- [x] `scripts/analises_rede2.py` (mun | estado): gera `*-coortes-equidade-demanda.md` para Maceió, Murici, Palmeira e Estado.
- Limites: sem população por bairro (só município), então demanda por bairro = só ocupação das salas; cor/raça com % de não declarado; coorte é da rede, não de turma nominal; Murici com poucas escolas e possível ruptura de série.

## Índice por papel, sínteses integradas e pedido à Semed
- [x] `conhecimento/gestor/AL-indice-por-papel.md`: mapa dos arquivos e roteiro de perguntas por papel (gestor passado, gestor futuro, pesquisador) e regras de conduta.
- [x] Sínteses integradas: Maceió, Murici (com aviso principal de rupturas), Palmeira, Estado.
- [x] `pedido-de-dados-semed-maceio.md` atualizado (prioridades ★, itens 11–12, perguntas de contexto); `mensagens-semed-maceio.md` (WhatsApp e e-mail).

## Perguntas-teste das outras redes
- [x] `perguntas-teste-murici-palmeira-estado.md`: 55 perguntas (Murici, Palmeira, Estado e transversais), com resposta esperada e marcação de armadilhas.

## Revisão por amostra dos blocos de escola (20/12/2026)
- Varredura automática dos 566 blocos: sem títulos duplicados, sem contradições (+/−), sem valores impossíveis, sem verbos trocados.
- Leitura manual de ~16 blocos levou a 3 ajustes nos geradores: (1) ressalva "não registra matrículas da etapa no Censo 2025; resultados históricos" quando há Ideb de etapa sem matrícula atual; (2) "Centro de Educação Infantil" agora rotulado como unidade de educação infantil; (3) gramática "Nos anos finais/Do ensino médio" e sinal de menos tipográfico (−) em deltas.
- Arquivos de escolas regenerados (Maceió, Murici, Palmeira, Seduc Maceió e interior); rankings e séries inalterados. Alerta de salas (Padre Brandão Lima, 78 salas) já presente.

## 2ª revisão por amostra (20/12/2026)
- 558 blocos: sem None/nan, espaços ou pontuação duplicados; leitura manual de 9 blocos novos.
- Erro achado no ajuste anterior: a ressalva "etapa sem matrícula; resultados históricos" e as linhas "sem Ideb divulgado em 2025" apareciam para etapas sem nenhuma tabela exibida (ex.: Escola Rui Barbosa, Anadia). Agora só valem quando a tabela da etapa é exibida.

## 3ª revisão por amostra (20/12/2026)
- 558 blocos, checagens cruzadas: soma de matrículas ≤ total, "Leitura" 2023→2025 igual à tabela, posição ordinal ≤ n do grupo, 0 turmas × alunos por turma: sem problemas.
- Achado: 9 escolas (3 Maceió municipal, 3 Seduc Maceió, 3 Seduc interior) com "Ideb 5,5, acima da meta (5,53)" — a classificação do Observatório usa o Ideb não arredondado (só temos 1 casa decimal). Agora o bloco traz uma nota explicando.

## 4ª revisão por amostra (20/12/2026)
- 558 blocos: sem problemas em percentil × posição, Tem × Não declara, seções duplicadas, alunos/turma > 60; leitura de 4 blocos (EJA/profissionalizante, rural, indígena).
- Ajuste: "bairro Zona Rural/Distrito …" passa a "localidade …" (6 blocos).

## Revisão das sínteses integradas (20/12/2026)
Números conferidos contra os arquivos de detalhe. Correções: Maceió (título do achado 6, que sugeria "aprende menos" sem base causal); Murici (tabela do aviso: distorção 2025 = 5,1% e educação profissional 2023 = 1.396, antes com valores de 2024 na coluna errada); Palmeira (achado 5: ganho acima de Alagoas em 3 de 4 coortes, não em todas); Seduc (achado 8: persistência de quartis do ensino médio estava com números de outro recorte, agora 76 de 196, 49% e 43%).

## Padronização de creche e pré-escola (20/12/2026)
- Causa da diferença: o indicador do Observatório usa matrículas **por idade** (`matriculas_creche_ate_3_anos`, `matriculas_pre_escola_4_a_5_anos`) sobre a população do Censo 2022; o cálculo próprio usava matrículas **por etapa** (`*_total`), que incluem alunos de outras idades (Maceió: creche 11.043 contra 9.908).
- `analises_rede2.py` agora usa a base por idade; coortes-equidade-demanda de Maceió, Murici e Palmeira regenerados e as três sínteses integradas ajustadas (Maceió 20,0% e 59,5%; Murici 50% e 85%; Palmeira 46% e 90%). A síntese cita a alternativa por etapa com a ressalva.

## Contexto do território: demografia e finanças (20/12/2026)
- `scripts/contexto_territorio.py` gera `*-contexto-demografia-financas.md` (Alagoas, Maceió, Murici, Palmeira) a partir de `observatorio.contexto_municipio` e `contexto_uf`, só leitura.
- Conferido contra o banco: população, soma de Alagoas, posição (22º de Murici), renda e cobertura de creche; sem None/nan nos textos.
- Correção: "mediana dos municípios" usava o elemento do meio (errado para 102 municípios, que é par); passou a usar a mediana de verdade (por exemplo, renda R$ 608, e não R$ 611). Arquivos regenerados.
