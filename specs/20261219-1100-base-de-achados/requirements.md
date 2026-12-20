# Requisitos: base de achados e destaques

> Rascunho de 19/12/2026, para aprovação. Decisões do usuário no mesmo dia: municípios de até 40 mil ficam em **um só arquivo por UF**; os `.md` são **gerados e guardados no repositório** (não sob demanda); **toda construção só em Alagoas**. Contexto da sessão em [contexto.md](contexto.md).

## Objetivo
Cada rodada de cálculo já deve **evidenciar os destaques relevantes, positivos e negativos** (incluindo crescimento acima do esperado), gravá-los em tabela e gerar arquivos `.md`. Os `.md` são a base de conhecimento de um **agente** com quem o gestor conversa sobre o seu município, de forma **honesta, crítica e baseada em evidências**, sempre **comparando com pares**.

Referência de formato: `dw2.fa_municipio_achado` do NEES (a descrever; ver pendências).

## Público e uso
- **Quem usa:** gestores públicos e pessoas interessadas em política pública, conversando com um agente do DeepTutor que consulta esta base. Querem evidência, não elogio nem alarme.
- **Leitor direto:** o agente, lendo trechos recuperados; o gestor lê o que o agente repete.
- **Tom:** crítico sem acusar. "Acompanha", nunca "causa". Diz o que os dados mostram, o que não mostram e o que não dá para concluir. Não recomenda política: expõe evidência e limite.
- **Trecho autocontido:** cada achado se entende sozinho, com entidade, indicador, valor, ano, fonte, pares e aviso.

## Como o DeepTutor consome (restrições que moldam os arquivos)
- A base é **indexada** (provedor `llamaindex`, busca híbrida): os arquivos viram trechos de cerca de 512 tokens com 50 de sobreposição, recuperados por similaridade. Um trecho chega ao agente **sem o resto do arquivo**.
- Logo, **todo trecho repete o cabeçalho de identificação** (município, UF, etapa, ano) e não depende de "como visto acima". Achados curtos, um por bloco, com título próprio.
- A base fica **plana** (`raw/` sem subpastas, nome único por arquivo; troca detectada por hash). A organização em pastas é do repositório; um passo de publicação copia para a base com **nome achatado e estável** (ex.: `gestor-municipio-AL-2704302-maceio.md`).
- Base própria, **`gestor`**, separada de `comum`, `matematica-9ano` e `lingua-portuguesa-9ano` (que servem ao professor), para o agente do gestor não misturar assuntos. Quem anexa a base ao agente é o administrador (decisão já tomada para os parceiros).
- Os arquivos já existentes `conhecimento/dicionario.md` e `catalogo.md` entram na mesma base como **referência de significado e cuidado**; continuam gerados pelos scripts atuais.
- Nome de pessoa não entra. Nome de escola pública e posição entram (decisão A da descoberta de fatores).

## Arquivos (saída)
Mesmo lugar da base que já temos (`conhecimento/`), numa pasta **`gestor`**:
```
conhecimento/
├── catalogo.md, dicionario.md          (já existem, gerados)
└── gestor/
    ├── LEIA-ME.md                      como ler, regras dos achados, cuidados
    ├── brasil/{municipios,estados,federal}.md    consolidados nacionais (só desenhados)
    ├── municipios/<UF>/<ibge>-<nome>.md          município com mais de 40 mil hab.
    ├── municipios/<UF>/demais-municipios.md      os de até 40 mil, um arquivo só por UF
    ├── estados/<UF>.md                           rede estadual, ensino médio
    └── federal/<UF>.md                           institutos federais da UF
```
- **Maceió (piloto, decisão de 19/12):** além do arquivo do município, detalhamento **escola por escola** da rede municipal (~158 unidades: ~88 de ensino fundamental e ~70 CMEI/creches). Arquivos `municipios/AL/2704302-maceio.md` (visão geral e achados), `2704302-maceio-escolas-fundamental.md` e `2704302-maceio-escolas-infantil.md`, um bloco por escola, cada bloco repetindo o cabeçalho (nome, INEP, localização, etapas, ano) para sobreviver ao chunking. CMEI não tem Ideb nem Saeb: o bloco usa só Censo (matrículas, turmas, docentes, infraestrutura) e não afirma nada sobre aprendizagem.
- **Município:** infantil e fundamental (rede municipal). Infantil não tem Ideb: usa Censo e Sinopse (atendimento, docentes, formação).
- **Estado:** ensino médio e rede estadual. **Federal:** um por UF.
- **Nacionais:** consolidados para se localizar (quartis, ranking por UF, extremos). Não repetem o detalhe.

## Fases (decisão de 19/12: descobrir primeiro, escrever depois)
1. **Descoberta em rodadas.** Muitas análises sobre o banco: consultas, ordenações, comparações com pares, séries no tempo, quebras e saltos. Cada rodada tem um tema, é só leitura e deixa um **diário** em `specs/20261219-1100-base-de-achados/rodadas/NN-<tema>.md`: pergunta, consulta, resultado, o que se concluiu e o que foi descartado (e por quê). Rodada que não acha nada também fica registrada.
2. **Consolidação.** Depois de N rodadas, os achados que se sustentam (regra clara, par suficiente, passa nas conferências) viram regras fixas e vão para `observatorio.achado_destaque`. Os descartados e os "não apareceu" também ficam registrados.
3. **Escrita dos `.md`.** Só depois da consolidação. Os arquivos são gerados das tabelas, nunca à mão.

N não é fixo: a Fase 1 termina quando uma rodada nova deixa de trazer achado novo, ou quando você disser que bastou. Você vê e aprova o diário a cada rodada antes da seguinte.

**Conferências que um achado precisa passar para sair da Fase 1:** repete em mais de um ano ou em mais de uma leitura; tem par de ao menos 10; não é artefato conhecido do dado (capital na RAIS, 2021, escola sem Ideb, 2026 copiado); ao menos uma conferência feita à mão por consulta independente.

## Requisitos
1. **Achado como registro.** Tabela nova `observatorio.achado_destaque` (grão: entidade × indicador × período × regra), distinta de `descoberta_achado` (que é sobre fatores do Ideb). Guarda: tipo, sinal (positivo, negativo, neutro), entidade (município, escola, UF, instituto), indicador, valor, comparação, relevância, texto, fonte, ano e aviso. As `descoberta_*` alimentam a nova, sem serem alteradas.
2. **Regras explícitas e reproduzíveis**, escritas antes de calcular, cada uma com nome e limiar (ex.: "entre os 10% piores da UF"; "variação acima de 3 p.p. em 3 anos"). Rodar duas vezes dá o mesmo resultado.
3. **Os dois sinais.** Para cada indicador, destaque do que está bem e do que preocupa. Incluir **crescimento acima do esperado** e queda, comparados a pares, não só ao valor absoluto.
4. **Comparar com pares.** Todo achado traz o grupo de comparação e o tamanho dele: mesma UF, mesma faixa de população, mesma etapa e rede, nível socioeconômico parecido quando houver. Grupo com menos de 10 não gera veredito.
5. **Honestidade.**
   - Cada achado cita fonte e ano e carrega o aviso do dicionário quando houver "cuidado".
   - Diz o que não se pode concluir: sem Ideb (escola pequena), dado ausente, 2021 (pandemia), RAIS inflada em capital, 2026 da RAIS é cópia de 2025.
   - O que **não apareceu** também é registrado (silêncio não vira "está bem").
   - Taxas por 100 alunos de território são total ÷ total; cartões de território, média por escola.
6. **Relevância ordenada.** Cada achado tem um número de relevância (regra fixa, descrita no design) para o agente e o `.md` listarem primeiro o que mais importa.
7. **Escola dentro do município.** Escolas em destaque (positivo e negativo) aparecem no arquivo do município, com itens ausentes declarados ao Censo. Nome de escola e posição vão para o `.md` do gestor, não para tela aberta (mesma decisão da descoberta de fatores).
8. **Município de até 40 mil** fica agrupado por UF. Corte pela `populacao` do IBGE em `contexto_municipio` (Censo 2022; o texto cita o ano).
9. **Markdown gerado, nunca à mão.** Todo número vem das tabelas. Frases por modelo fixo, sem IA.
10. **Gerados e versionados.** Os `.md` ficam em `conhecimento/gestor/` no repositório, prontos para o agente ler; refazer a rodada regrava só os arquivos da UF.
11. **Repetível por UF.** Um comando com a UF como parâmetro; apaga e recria só as linhas da UF.
12. **Só Alagoas.** Nada é construído, calculado ou gerado para outra UF nesta spec; o comando aceita a UF como parâmetro, mas só `AL` é executado.
13. **Entrega manual.** Os `.md` saem prontos numa pasta para o usuário enviar à base de conhecimento (envio manual, decisão de 19/12); nome achatado e único. Sem publicação automática.
14. **Local primeiro.** Piloto em Alagoas no banco local. Produção só depois de você ver os achados e confirmar.

## Escopo do piloto (Alagoas)
- 102 municípios, 11 com mais de 40 mil (Maceió em destaque); rede estadual (médio); institutos federais de AL.
- Fontes: Ideb e Saeb, aprovação e rendimento, Censo, indicadores do Inep, `contexto_municipio` (inclui RAIS), `comparacao_*` e `descoberta_*`.

## Fora desta versão
- Outras UFs e o Brasil. Os consolidados nacionais (`brasil/*.md`) ficam apenas desenhados; só são gerados quando houver mais de uma UF. Em Alagoas, o equivalente é o resumo do estado.
- Mostrar achados em tela.
- Integrar o agente à leitura dos `.md` (outra spec).
- Dados de fora do Observatório (orçamento detalhado, programas, IDH).

## Pendências antes do design
1. **NEES:** descrever `dw2.fa_municipio_achado` e olhar amostras (colunas, tipos de achado, redação, ordenação). MCP não está nesta sessão; preciso dele ou de um export.
2. **Lista de regras** (requisito 2): indicadores e limiares. Proponho montar a primeira lista no design, para você revisar.
3. **Tamanho dos arquivos:** o agente lê trechos; definir se o município grande vira um arquivo com índice ou vários.

## Critérios de aceite
1. Maceió tem arquivo com destaques positivos e negativos, cada um com valor, ano, fonte, grupo de pares e tamanho do grupo.
2. Três achados conferidos à mão contra o banco.
3. Nenhum achado sem fonte e ano; nenhum veredito com grupo de pares abaixo de 10.
4. Rodar a UF duas vezes dá o mesmo conteúdo nas tabelas e nos `.md`.
5. Teste com o agente: perguntas como "onde meu município está pior que os parecidos?" e "o que melhorou de verdade?" respondidas só com o que está nos arquivos, e "por quê?" respondida com "acompanha" e limites.

## Uso para planejamento: prestação de contas do PME e subsídio ao novo plano (decisão de 19/12)
- O conteúdo deve permitir ao gestor **(a)** conversar sobre o que o plano anterior (PME 2015–2025) alcançou ou não e **(b)** escrever o novo PME, alinhado ao PNE 2026–2036 (Lei 15.388/2026).
- Cada município com arquivo próprio ganha uma **seção dedicada às metas** e, em Maceió, um arquivo separado `<ibge>-<nome>-metas-pme.md`, para a recuperação do agente achar a meta pelo nome (ex.: "meta 1 do PME").
- Para cada meta do plano anterior: texto da meta, indicador usado, valor-base do plano (se o plano trouxe), valor mais recente, situação (**alcançada / parcialmente / não alcançada / sem dado / não mensurável com nossos dados**), fonte e ressalva.
- Para o novo plano: mapa meta antiga → meta do PNE 2026, valor atual contra a meta federal, e **lacunas de dado** que o município precisaria produzir (ex.: razão entre grupos por raça/cor e NSE).
- Regra de honestidade: nunca dizer "descumpriu" sem o texto completo do plano, o ano-base e o indicador oficial. Quando o dado não é o mesmo do plano, dizer "aproximação".
- Uma seção própria **dentro do sistema DeepTutor** (tela de metas) ficaria para uma spec separada; esta spec entrega o conteúdo.
