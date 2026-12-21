# Requisitos: fontes de financiamento, assistência da União e gestão para a base do gestor

> Aprovado pelo Thiago em 20/12/2026, com autonomia para seguir por várias rodadas e foco nas **receitas que crescem com o desempenho da educação** (ICMS educacional, VAAR, matrícula do Fundeb). A revisão dele vem depois. Complementa `specs/20261219-1100-base-de-achados` (arquivos `.md` do gestor) e `specs/20261217-1700-contexto-municipal-e-confiabilidade` (contexto no banco).

## Introdução

Os arquivos do gestor já cobrem educação (Ideb, Censo Escolar, metas), demografia, finanças declaradas (despesa, gasto por aluno, limites, VAAR), Saeb por nível e profissionais. Falta o que explica **quanto dinheiro entra e para onde vai**, **o que a União e o Estado mandam para a rede** e **como a rede se organiza**. Sem isso, o parceiro não consegue dizer se o município gasta pouco por escolha ou por falta de receita, nem o que ele deixa de receber.

## Glossário

- **VAAF, VAAT, VAAR**: complementações da União ao Fundeb (por aluno-ano mínimo nacional, por receita total por aluno, por resultados).
- **PNAE, PNATE, PDDE**: alimentação escolar, transporte escolar e Dinheiro Direto na Escola (repasses do FNDE).
- **MUNIC**: Pesquisa de Informações Básicas Municipais do IBGE (gestão: plano de carreira, conselhos, gestão democrática).
- **RREO, DCA, Finbra**: demonstrativos fiscais de municípios (Siconfi/Tesouro).
- **Cópia bruta**: tabela em `staging.*` com o arquivo da fonte como veio; o contexto do Observatório sai dela.

## Fontes e o que já se sabe delas (verificado em 20/12/2026)

| Fonte | O que traz | Acesso verificado | Dificuldade |
|---|---|---|---|
| Receita total do Fundeb por ente federado (FNDE) | Contribuição do município, complementação VAAF, VAAT e VAAR, total previsto, por município, 2024 a 2026 | PDF em gov.br/fnde (resposta 200); revisões a cada quatro meses | PDF de tabela: extração e conferência |
| RREO, Anexo 8 (MDE e Fundeb) e DCA, via API do Siconfi | Receita de impostos, Fundeb recebido, aplicação por bimestre, por município | API já usada no projeto para a DCA (Alagoas 2019 a 2025) | Uma chamada por município; sem captcha |
| Finbra 2019 a 2022 | Receitas e despesas por município | Download manual (captcha), mesmo caminho dos arquivos 2023 a 2025 | **Uma pessoa precisa baixar** |
| FNDE: PNAE, PNATE, PDDE | Repasses por município, ano e programa; também Caminho da Escola | Conjuntos no dados.gov.br (resposta 200) e consulta SIGPC; falta confirmar CSV por município e ano | Pode exigir pedido por LAI |
| MUNIC (IBGE) | Plano de carreira, conselhos, gestão democrática, plano municipal | FTP do IBGE `Perfil_Municipios/` (resposta 200); edições 2011 a 2024; variáveis de educação por edição a confirmar | Variáveis mudam entre edições |
| Censo 2022 por bairro (IBGE) | População por bairro em grupos de 5 anos; o "subdistrito" de Maceió é a Região Administrativa (Primeira a Oitava) | **Baixado e testado em 20/12/2026** (`Agregados_por_Bairro_csv`). Maceió 50 bairros; Palmeira 16; **Murici nenhum** | Escola ligada ao bairro pelo nome: 503 de 517 em Maceió; Palmeira só 41 de 69 (bairro em branco). Solução para o resto: endereço das escolas × CNEFE (IBGE), sem Semed |
| IDHM e Gini | Desenvolvimento humano (2010) e desigualdade | Atlas do Desenvolvimento Humano; Gini do Censo 2022 a verificar | Dado antigo (IDHM) |
| Pontos de corte dos níveis do Saeb e "nível adequado" do PNE 2026 | Para classificar a distribuição por nível | Escala de 2025 em download.inep.gov.br (baixada); falta a escala dos níveis usados nas séries 2019–2025 e o corte do PNE | Texto técnico do Inep |
| Participação no Saeb por município | Para saber se a média é confiável | Arquivos por escola já na base (`staging.inep_saeb_participacao_escola`) | Agregar por município e rede |

## Requisitos

### Requisito 1: Capacidade fiscal e Fundeb por município

**User Story:** Como gestor, quero ver quanto a rede recebe do Fundeb, da União e dos impostos, para saber se o gasto por aluno é folga ou aperto.

1. THE base SHALL ter, por município de Alagoas e por ano, a receita de impostos, a contribuição ao Fundeb, as complementações VAAF, VAAT e VAAR e o total previsto e realizado.
2. THE arquivos `.md` de cada município SHALL mostrar a receita por aluno e a parte de cada fonte, ao lado do gasto por aluno já existente, com a mesma regra de R$ de 2025.
3. WHEN a fonte trouxer previsão e realizado, THEN THE arquivo SHALL separar os dois e dizer qual é qual.
4. IF o município não declarou, THEN THE valor SHALL ficar vazio e **nunca zero**.
5. THE arquivo do Estado SHALL mostrar o perfil por porte (quantos municípios recebem VAAF, VAAT, VAAR e quanto por aluno), sem ranking.

### Requisito 2: Assistência direta da União (PNAE, PNATE, PDDE)

**User Story:** Como gestor, quero saber o que o FNDE repassou para a rede e para as escolas, para cobrar o que falta e planejar a alimentação, o transporte e o custeio.

1. THE base SHALL ter, por município, ano e programa, o valor repassado e, onde a fonte trouxer, o número de alunos atendidos e as escolas.
2. THE arquivo do município SHALL mostrar o repasse por aluno de cada programa, a série de 2019 em diante e o contraste com o Estado.
3. WHEN o município não aparecer em um programa em algum ano, THEN THE arquivo SHALL dizer "sem repasse registrado" e **não** "zero".
4. THE arquivo SHALL explicar o que cada programa cobre e quem é responsável pelo gasto, para o gestor não confundir repasse com gasto efetivo.
5. IF os dados por município não estiverem abertos, THEN THE equipe SHALL fazer o pedido por LAI (texto pronto no `design.md`) e o arquivo SHALL registrar a lacuna.

### Requisito 3: Gestão da rede (MUNIC) e desenvolvimento (IDHM, Gini)

**User Story:** Como gestor, quero ver se a minha rede tem plano de carreira, conselhos e gestão democrática, para ver as metas 18 e 19 do PNE e do PME.

1. THE base SHALL ter as respostas de educação da edição mais recente da MUNIC para os municípios de Alagoas, com a pergunta, a resposta e o ano.
2. THE arquivo SHALL listar apenas o que a pesquisa pergunta e **não** inferir o que não perguntou.
3. THE arquivo SHALL trazer IDHM (2010) e Gini (Censo 2022, se existir) com o aviso da data.

### Requisito 4: Censo 2022 por bairro e vagas por bairro (Maceió, Murici, Palmeira)

**User Story:** Como gestor de Maceió, quero a população por bairro, para estimar o déficit de vagas de creche e pré-escola por bairro.

1. THE base SHALL ter população e domicílios por bairro do Censo 2022 para os três municípios do foco, e as idades onde a fonte as trouxer.
2. THE projeto SHALL criar uma tabela de correspondência entre o bairro do IBGE e o bairro usado nas escolas do Censo Escolar, **conferida pelo Thiago** antes de qualquer cálculo.
3. WHEN a correspondência for incerta (bairro dividido, renomeado, afetado pela Braskem), THEN THE arquivo SHALL marcar o bairro como "não calculado".
4. THE arquivo SHALL mostrar, por bairro, matrículas na faixa ÷ população da faixa, com o aviso de que não distingue a escola em outro bairro.
5. (Resolvido em 20/12/2026) A agregação acima de bairro vem do próprio IBGE (subdistrito = Região Administrativa em Maceió); **a Semed não é necessária** para agrupar escolas. Primeira versão pronta: `conhecimento/gestor/maceio/2704302-maceio-censo-bairros-vagas.md`.
6. THE próximo passo para escolas sem bairro (Palmeira, zona rural) SHALL ser cruzar o endereço e o CEP da escola com o CNEFE do Censo 2022 (traz o setor censitário por endereço).

### Requisito 5: Saeb com cortes e participação

1. THE arquivo do Saeb SHALL passar a classificar os níveis em "abaixo do básico", "básico" e "adequado" **apenas** com o corte oficial citado, e com o ano da escala.
2. THE arquivo SHALL trazer a participação por município e rede, para sinalizar média pouco confiável.
3. WHEN a variação entre 2023 e 2025 passar de 30 pontos, THEN THE arquivo SHALL manter o alerta de conferência.

### Requisito 5A: Receitas ligadas ao desempenho (incluído em 20/12/2026, prioridade máxima)

**User Story:** Como prefeito ou secretário, quero saber quanto a receita muda quando a educação melhora, para decidir onde investir.

1. THE arquivo do município SHALL mostrar, para IQEAL, VAAR e matrícula do Fundeb, a situação atual, a estimativa de mudança em reais e o que move cada uma.
2. THE estimativa SHALL vir com o ano-base, a conta e o aviso de que o total do IQEAL e do VAAR é dividido com os outros entes.
3. IF a receita tende a cair, THEN THE arquivo SHALL dizer isso no resumo, e não só o ganho.
4. WHEN o resultado tiver salto sem confirmação, THEN THE arquivo SHALL avisar que a receita ligada a ele pode ser revista.
5. THE base SHALL ter um arquivo de regras com fórmula, pesos, prazos e fontes.

### Requisito 6: Qualidade, escopo e segurança

1. THE carga SHALL começar pelos 102 municípios de Alagoas; o Brasil entra só onde a fonte já vier completa.
2. EACH indicador novo SHALL entrar no dicionário (nome, unidade, fonte, cálculo, cuidado) e no catálogo, e SHALL ter um teste de conferência contra a fonte (amostra de cinco municípios, incluindo Maceió, Murici e Palmeira).
3. THE banco SHALL ser alterado só na máquina de desenvolvimento até a aprovação do Thiago; nada vai à produção sem pedido.
4. THE downloads SHALL ficar em pasta própria, tratados como dado não confiável, e lidos por script sem executar nada do arquivo.
5. THE arquivos `.md` SHALL seguir o padrão da base (contexto no início de cada tabela, "—" para sem dado, hipótese marcada como hipótese).

## Decisões em aberto (precisam do Thiago)

1. **Finbra 2019 a 2022:** você baixa os arquivos (captcha) ou usamos só a API do Siconfi (RREO e DCA), que dá a receita sem captcha? Recomendo a API primeiro.
2. **PNAE, PNATE, PDDE:** se o CSV por município não existir, autoriza o pedido por LAI?
3. **Onde guardar:** estender `contexto_municipio` (mesma chave, entra nas abas) ou criar tabelas próprias para receita e repasse (mais fácil de auditar)? Recomendo tabelas próprias em `observatorio.financiamento_municipio` e `observatorio.repasse_fnde`, e só os indicadores resumidos no contexto.
4. **Bairros:** confirmar as 7 correspondências de nome listadas no arquivo de Maceió (ex.: "Tabuleiro" → Tabuleiro do Martins). Mapa da Semed deixou de ser necessário.
5. **Ordem:** sugiro 1) Fundeb e receita (Requisito 1), 2) PNAE/PNATE/PDDE (2), 3) Saeb cortes e participação (5), 4) MUNIC e IDHM (3), 5) bairros (4, depende da correspondência).
