# Requisitos: receitas e despesas completas, linha do tempo do município, planos e parâmetros internacionais

> 24/12/2026. Pedidos do Thiago, depois da conferência da ficha revisada (spec 20261224-1100):
> - "já temos em nossa base e nas telas todas as receitas da educação e também as despesas? tem mais ETL a fazer?";
> - receita corrente e Fundeb do Siconfi entram na aba Financiamento ("sim");
> - "nos dados vagos eu acho que cabe, mesmo de forma imprecisa, manter um texto livre com essas informações por
>   município e ano... não tem como estruturar... mas não vale a pena perder. Seria como se fosse um bio temporal do
>   município";
> - "outros indicadores interessantes, além de buscar planos governamentais, que também devem estar claros e exibidos e
>   comparados com as redes, mas as estimativas e metas ou qualquer parâmetro que haja internacionalmente, como a OCDE".
>
> Caminho do dado, como sempre: staging → observatorio → Observatório web → .md da ficha.

## Decisões do Thiago (24/12)
0. Requisitos aprovados ("aprovado").
1. Agora, centrar em Maceió: varrer o portal da transparência e outras ferramentas públicas da prefeitura para dados
   detalhados. Depois, seguir o caminho de sempre: raspar, staging, observatorio, painéis e .md da base.

## Como está hoje (levantado no banco local em 24/12)

**Receitas já nas telas e na ficha:** Fundeb (cota e complementação da União, com o VAAR dentro), VAAR, salário-
educação, merenda (PNAE), transporte (PNATE), precatório do Fundef. Mínimos legais declarados ao Siope (25% em ensino,
70% do Fundeb para remuneração).

**Despesas já nas telas e na ficha:** gasto por área declarado ao Siope (fundamental, creche, pré-escola, EJA,
especial, médio, administração, merenda, transporte), despesa total com educação (Tesouro), gasto por aluno.

**Já no banco, só na staging (falta levar adiante):**
- `staging.tesouro_receita_dca`: receitas brutas das 102 prefeituras de Alagoas, 2019 a 2025, conta a conta (ICMS,
  FPM, IPTU, ISS, IPVA, ITBI, ITR...), com as deduções do Fundeb. É a base dos 25% que a lei manda aplicar em ensino.
- `staging.fnde_liberacao`: liberações do FNDE aos 102 municípios, 2019 a 2026, por programa (PDDE, PAR, Proinfância,
  tempo integral, Brasil Carinhoso, novas turmas de educação infantil, quadras, Caminho da Escola...).
- `staging.fnde_siope_subfuncao`: empenhado, liquidado e pago por subfunção, incluindo convênios (120) e "outros
  recursos destinados à educação" (190).
- `observatorio.contexto_municipio`: `receita_corrente`, `receita_corrente_por_habitante` e `fundeb_recebido_siconfi`
  já consolidados, mas fora da aba Financiamento.

**Não está no banco:** despesa por tipo (pessoal, custeio, obras e equipamentos); ICMS repartido por resultado na
educação; repasses do Estado de Alagoas às prefeituras para educação; metas dos planos como dado; parâmetros
internacionais.

**Já existe como texto, sem estar no banco nem nas telas:** `conhecimento/gestor/comum/pne-2026-2036-lei-e-prazos.md`
(Lei 15.388/2026), `alagoas/AL-seduc-metas-pee.md` (PEE-AL 2016–2026, 20 metas), `comum/pme-repertorio-de-metas.md` e
os `…-metas-pme.md` de alguns municípios.

## Glossário
- **Base dos 25%:** receita de impostos próprios e de transferências de impostos (FPM, ICMS, IPVA, ITR...). A
  Constituição manda aplicar pelo menos 25% dela em manutenção e desenvolvimento do ensino.
- **Linha do tempo do município ("bio temporal"):** registros em texto livre, cada um com município, data ou ano,
  fonte e grau de certeza. Guarda o que não cabe em tabela: o que a Secretaria contou, uma notícia, uma mudança de
  gestão, um programa novo, a resposta a um pedido.
- **Parâmetro internacional:** número de referência publicado por organismo internacional (OCDE, Unesco), mostrado ao
  lado do número da rede, nunca como ranking.

## Requisitos

### R1. Receitas da educação completas
1. Para cada município de Alagoas e ano de 2019 a 2025, o sistema SHALL consolidar a base dos 25% (impostos próprios e
   transferências de impostos, a partir de `staging.tesouro_receita_dca`) e o mínimo que a prefeitura devia aplicar.
2. A tela SHALL mostrar, por ano, quanto a prefeitura devia aplicar em ensino e quanto declarou ter aplicado, com o
   aviso de que é declarado ao Siope e não é parecer do Tribunal de Contas.
3. A aba Financiamento SHALL mostrar receita corrente, receita corrente por habitante e Fundeb recebido (Siconfi).
4. O sistema SHALL consolidar as liberações do FNDE por grupo de programa e ano (dinheiro direto na escola, plano de
   ações e obras, creches, tempo integral, educação infantil, transporte e ônibus, outros), e a tela SHALL mostrá-las
   em "Quanto entra".
5. Convênios e "outros recursos da educação" declarados ao Siope SHALL entrar em "Quanto entra", identificados como
   declarados pela prefeitura.
6. WHEN um valor for redondo demais ou der salto grande de um ano para o outro, THEN o sistema SHALL marcá-lo "a
   conferir" pela mesma regra já usada (`dinheiro.a_conferir`), mantendo o número.
7. O sistema SHALL NOT somar duas vezes o mesmo dinheiro (por exemplo, o VAAR dentro da complementação, ou o PNAE na
   liberação e no repasse); cada soma SHALL dizer o que inclui.

### R2. Despesas por tipo
1. Para cada município de Alagoas e ano de 2019 a 2025, o sistema SHALL carregar a despesa com educação por tipo:
   pessoal e encargos, custeio do dia a dia, obras e equipamentos (Siconfi, função 12), na staging e depois no
   observatorio.
2. A tela SHALL mostrar a divisão por tipo, ano a ano, e a parte de pessoal como percentual da despesa total.
3. WHERE o Siope tiver empenhado, liquidado e pago, a tela SHALL dizer qual dos três está sendo mostrado.

### R3. Caminho completo do dado
1. Todo dado novo de R1, R2, R4, R5 e R6 SHALL percorrer staging → observatorio → tela do Observatório → ficha `.md`.
2. Cada número na tela e na ficha SHALL citar a fonte, com link oficial quando houver (lista de `links-oficiais.yaml`).
3. A ficha SHALL ganhar as receitas e despesas novas dentro da seção "dinheiro da educação: quanto entra e onde vai".

### R4. Linha do tempo do município ("bio temporal")
1. O sistema SHALL guardar registros em texto livre por município, cada um com: data ou ano, tema (dinheiro, gestão,
   programa, obra, avaliação, outro), texto, fonte (quem informou ou link) e grau de certeza (confirmado em documento,
   informado por alguém, indício).
2. Os registros SHALL ser mantidos em arquivo versionado no repositório (um por município) e carregados para o
   observatorio por script, para o Thiago e quem ajudar poderem escrever sem programar.
3. A página do município no Observatório SHALL mostrar a linha do tempo em ordem de data, com o grau de certeza
   escrito em palavras (não só por cor).
4. A ficha SHALL ter a seção "linha do tempo do município", com o aviso de que são informações em texto livre, podem
   ser imprecisas e não substituem os dados oficiais.
5. As respostas aos pedidos a pessoas (R7) que não couberem em tabela SHALL entrar na linha do tempo.
6. Os registros SHALL NOT conter CPF, dado de aluno ou de professor identificado, nem dado de saúde. Nome de
   autoridade pública no exercício do cargo (prefeito, secretário) é permitido.

### R5. Planos de educação como dado, comparados com as redes
1. O sistema SHALL guardar as metas do PNE 2026–2036, do PEE-AL (o vigente e o novo, quando sair) e dos PMEs
   disponíveis: indicador, alvo, prazo, de quem é a meta (país, estado, município) e fonte.
2. WHEN a meta tiver indicador que o observatorio já mede, THEN a tela SHALL mostrar o valor atual da rede, o do
   estado e a distância até a meta, com o ano do dado.
3. WHEN a meta não for medível com os dados disponíveis, THEN a tela SHALL dizer isso, sem estimar.
4. Meta que é do país (por exemplo, os 60% de creche) SHALL ser apresentada como referência, não como obrigação do
   município.
5. Projeções e estimativas (do Inep, quando publicadas, ou do EduTrilha) SHALL aparecer separadas do dado observado e
   com o nome "estimativa" e o método.
6. A ficha SHALL ter a seção "metas dos planos: onde a rede está".

### R6. Parâmetros internacionais
1. O sistema SHALL guardar parâmetros internacionais de referência com ano e fonte, começando por: gasto por aluno
   (OCDE, em dólar pela paridade de poder de compra), gasto com educação em % do PIB, alunos por turma, alunos por
   professor, salário inicial do professor, horas de aula por ano (OCDE, Education at a Glance) e os indicadores do
   ODS 4 (Unesco) que tiverem par no observatorio.
2. A tela SHALL mostrar o parâmetro como linha ou valor de referência ao lado do número da rede, com o aviso de
   comparabilidade (ano, conversão de moeda, definição diferente).
3. O sistema SHALL NOT ordenar redes por esses parâmetros nem usá-los como nota.

### R7. Pedidos a pessoas
1. As informações que dependem de gente (ICMS educacional de Alagoas, repasses da Seduc-AL às prefeituras, conferência
   dos valores "a conferir" com as prefeituras) SHALL entrar no documento único de pedidos, cada uma com texto pronto
   para enviar, destinatário sugerido e formato de resposta.

### R9. Alerta do que o dado cobre e do que falta (pedido do Thiago, 24/12)
> "como sabemos que não temos todos os dados é importante um alerta destacado... e se tiver uma estimativa de quantos %
> está faltando" e "a margem de mais de 90%, às vezes 100%, fica mais específica no contexto... o risco é passar a
> mensagem em um sentido amplo demais".
1. QUANDO a aba Financiamento ou a seção de dinheiro da ficha de um município for exibida, O SISTEMA DEVE mostrar, antes
   dos números, um alerta destacado (ícone e texto, não só cor) calculado para aquele município e ano.
2. O alerta DEVE dizer de que total cada porcentagem é parte: "100% da despesa liquidada na função Educação declarada ao
   Tesouro", nunca "100% do dinheiro da educação".
3. O alerta DEVE listar o que fica fora desse total: rede estadual, PDDE que vai direto à conta da escola, despesa
   empenhada e ainda não liquidada (com o valor), despesa intraorçamentária.
4. Do lado das receitas, O SISTEMA DEVE dizer o que temos e o que não temos: Fundeb, FNDE, base dos 25% (impostos
   municipais e transferências num número só), verba estadual carimbada (pela contabilidade, quando carregada), ICMS
   educacional (não separado), impostos municipais um a um (não separados), convênios e saldos de anos anteriores.
5. Porcentagem só onde a conta é honesta (recorte que soma o total por construção). Onde não é (itens destacados, áreas
   do Siope, contratos), o alerta DEVE dizer que não soma o total, sem número.
6. SE o detalhe (MSC) não estiver carregado para o município, O SISTEMA DEVE dizer isso no alerta.

### R10. Receita completa: imposto por imposto, Estado, convênios, precatórios e saldos (pedido do Thiago, 24/12)

Medição de 24/12 (2025, 100 municípios com MSC): 95% do gasto é pago com fontes cuja receita já mostramos; 4% vem de
precatórios do Fundef (2,7%), verba do Estado (1,1%) e convênios/outras (0,5%), sem receita nos painéis; ~1% são MSC
incompletas. Os recursos próprios (14% do gasto no estado, 45% em Maceió) aparecem só como total.

1. QUANDO a MSC do município tiver receita realizada, ENTÃO o painel SHALL mostrar os impostos e transferências da base
   dos 25% um a um (IPTU, ISS, ITBI, IRRF, FPM, ICMS, IPVA, ITR) e a soma SHALL bater com a base dos 25% já carregada,
   ou a diferença SHALL ser escrita.
2. O painel SHALL mostrar a verba do Estado e os convênios recebidos para a educação, não só o que foi gasto com eles.
3. O painel SHALL mostrar precatórios do Fundef, saldos de anos anteriores e rendimentos, por fonte de educação.
4. O alerta de cobertura (R9) SHALL passar a dizer quanto do gasto tem receita identificada, com o total de referência.
5. ICMS educacional separado fica fora: depende da Sefaz-AL.

### R11. Dinheiro que depende de resultado, em destaque (pedido do Thiago, 24/12)

Melhorar o resultado não traz receita nova à parte: aumenta a parte que vem dentro do Fundeb (VAAR) e da cota do ICMS
(ICMS educacional, EC 108/2020 e lei estadual de Alagoas). Hoje o VAAR fica numa seção no meio da aba e o ICMS
educacional não aparece. É MVP: a área existe mesmo quando o dado falta, e diz o que falta.

1. A aba Financiamento SHALL abrir com a área "Dinheiro que depende de resultado": VAAR ano a ano e quanto é do Fundeb,
   condições cumpridas para o próximo ano e o que falta, e a ligação com Ideb e Saeb (melhora, não nível).
2. A mesma área SHALL ter o ICMS educacional: índice e valor estimado por município quando a Sefaz-AL publicar; sem o
   dado, a área SHALL dizer que existe, como funciona e que o número ainda não foi carregado.
3. O alerta de cobertura (R9) SHALL dizer quanto do Fundeb do ano veio por resultado (VAAR).
4. A ficha SHALL ter a seção em destaque, logo no começo do dinheiro.
5. Sem ranking: a rede é comparada consigo mesma (ano anterior) e com a regra.

### R12. Radar dos municípios com mais potencial de aumentar a receita da educação (pedido do Thiago, 24/12)

No fim do processo, com evidência de cada número: VAAR que deixou de entrar (plano da rede), ganho possível no ICMS pela nota
(IQEAL), PDDE travado por pendência, e matrículas que trazem Fundeb e salário-educação. Cada linha diz a fonte e se é estimativa.

1. O radar SHALL ser um painel do administrador do EduTrilha, não da rede (ajuste do Thiago, 24/12).
2. Parte da informação, sem ranking de rede, SHALL ir para a tela de nível estadual, que passa a se chamar "Governança
   estadual" para não ser confundida com a rede (por exemplo: quanto o estado reparte pelo IQEAL, quantas redes recebem VAAR,
   PDDE travado no estado).
3. Nunca ranking de escola em tela.
4. Ajuste do Thiago (24/12, depois): o painel do administrador fica junto da Governança estadual ("é focado em Alagoas vendo
   todas as redes, com um olhar de oportunidade de melhora e investimento no EduTrilha; muitas visões são comuns"). A seção
   "Radar de oportunidade" SHALL dizer que é visão do EduTrilha (administrador); acesso só do administrador fica para depois.

### R8. Regras de sempre
1. Sem ranking; status nunca só por cor; "componente curricular", nunca "matéria".
2. Banco local apenas; produção, deploy e republicação das bases só com ok; commit só com ok.

## Fora do escopo
- Outros estados além de Alagoas (a estrutura não impede, mas as cargas são só de AL).
- Edição da linha do tempo pela tela (primeiro, arquivo no repositório).
- Reidentificar escola nos microdados do Saeb.

## Ordem proposta
Três partes, cada uma com aprovação própria do design e das tarefas:
- **A. Dinheiro (R1, R2, R3):** quase tudo já está na staging.
- **B. Linha do tempo (R4):** estrutura simples e começa a receber as respostas dos pedidos.
- **C. Planos e parâmetros internacionais (R5, R6):** a maior pesquisa; o PNE e o PEE-AL já foram lidos.

### R13. Quem produz o dado e de onde o EduTrilha tirou (24/12, pedido do Thiago)
"Cada número nosso na plataforma deve ter a fonte e a fonte de extração... são coisas diferentes." Cada indicador SHALL
mostrar, no (i), quem produz o dado (ex.: a prefeitura, que declara ao Tesouro) e de onde o EduTrilha tirou (ex.: Siconfi),
com link quando houver. Um teste SHALL falhar se uma fonte do dicionário ficar sem as duas coisas.

### R14. Como o dinheiro chega à educação, para leigo (24/12, pedido do Thiago)
"Quem acessa a plataforma é leigo... talvez caiba até uma arte mais sofisticada do que apresentar os itens separadamente."
A aba Financiamento do município SHALL ter um quadro visual com a divisão de 100 reais de imposto (20 Fundeb, 5 ensino,
75 outras áreas) e os três caminhos (Fundeb, caixa da prefeitura, FNDE direto), dizendo que o Fundeb não é repasse
federal direto e que a prefeitura não repassa nada ao Fundeb. O mesmo texto SHALL estar no .md da base.
