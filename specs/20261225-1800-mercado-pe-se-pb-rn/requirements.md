# Requisitos: mercado e retorno do investimento em PE, SE, PB e RN (recorte enxuto)

> 25/12/2026. Pedidos do Thiago:
> - "quero ver outras oportunidades em outros estados como Pernambuco, Sergipe, Paraíba e Rio Grande do Norte";
> - "vamos escolher menos dados... acho pesado trazer tudo... temos que aprender com o que temos. Talvez não trazer
>   todos os municípios desses estados";
> - "saber sobre compras educacionais eu acho importante para entender o mercado desses";
> - "o ICMS educacional é fundamental porque tem relação com a melhoria... é o retorno do investimento";
> - "Siconfi (MSC) também parece fundamental porque é onde vemos se estão contratando soluções de tecnologia".
>
> Dois públicos: o gestor da rede (convencer) e a equipe do EduTrilha (ver o potencial de mercado).
> Caminho do dado, como sempre: staging → observatorio → Observatório web → .md.

## Decisões a confirmar
- **D1. Corte:** municípios com **30 mil habitantes ou mais** (Censo IBGE 2022): PE 63, PB 17, RN 18, SE 14 = **112**,
  com 58% das matrículas das redes municipais desses estados. Alternativa: 50 mil ou mais = 59 municípios.
- **D2. Redes estaduais:** incluir as 4 secretarias estaduais de educação (compras e MSC do estado). **Confirmado
  ("secretaria com certeza", 25/12).**
- **D3. Repasses do FNDE:** **fora** ("tira o fnde", 25/12). Merenda, transporte e salário-educação já estão
  consolidados para 26 UFs; PDDE e PAR dos 4 estados ficam em `staging.fnde_repasse` para depois.
- **Requisitos aprovados em 25/12** ("ok, ... segue pro design"), com D1 = 30 mil habitantes.
- **D1 ampliado em 25/12** ("troca pra todos os 649"): **todos os municípios** dos 4 estados (PE 185, PB 223, RN 167,
  SE 75 = 650 com Fernando de Noronha). A lista do PNCP já vinha do estado inteiro; o custo extra é a MSC e o balanço
  (algumas chamadas por município). O aviso de "fora do recorte" fica no código, mas não aparece mais nesses estados.

## Como está hoje (banco local, 25/12)
**Já cobre o Brasil e não precisa de carga:** Ideb, metas e Saeb por escola, município e UF; rendimento; indicadores
do Inep; comparações; perfil do secretário; VAAR; Sinopse do Censo; Censo por escola de 2025; RAIS; MDS; população e
PIB; despesa total em educação (`staging.tesouro_despesa_funcao`, 26 UFs); repasses do FNDE (`staging.fnde_repasse`,
27 UFs, consolidado só para AL).

**Só Alagoas hoje e entra nesta spec:** compras de educação (PNCP), ICMS educacional, Siconfi MSC.

**Só Alagoas e fica fora desta spec:** série do Censo 2011–2024, Siope, liberações do FNDE, PDDE por escola,
descoberta de fatores, linha do tempo, contratos.

**Prova em AL (2023–2025):** 39 municípios com despesa de serviços de tecnologia (elemento 40) na educação pela MSC;
81 com compras de educação no PNCP; 32 nos dois; 7 só na MSC.

## Glossário
- **Recorte:** os municípios de D1, mais as redes estaduais se D2 for aceita.
- **ICMS educacional:** parte do ICMS que o estado repassa aos municípios conforme resultados de educação (EC 108/2020
  manda pelo menos 10 pontos percentuais). Em AL é o IQEAL.
- **Elemento 40:** natureza de despesa "serviços de tecnologia da informação e comunicação – pessoa jurídica"
  (3.3.90.40 e 4.4.90.40).

## Requisitos

### R1. Recorte
1. O sistema SHALL guardar a lista do recorte (código IBGE, UF, população, matrículas da rede municipal 2025) com a
   regra que a gerou, para refazer a conta se o corte mudar.
2. As cargas de R2 e R4 SHALL se limitar ao recorte; a de R3 cobre todos os municípios do estado quando a fonte vier
   inteira (é uma tabela por estado).

### R2. Compras de educação (PNCP)
1. Para cada UF, de 2023 a 2026, o sistema SHALL buscar as compras no PNCP e guardar na staging a fonte como veio,
   com o mesmo script e as mesmas categorias usadas em AL.
2. Itens, resultados e fornecedores SHALL ser buscados só para compras de órgãos do recorte.
3. O sistema SHALL consolidar em `observatorio.compras_solucoes` (quem comprou, categoria, fornecedor pessoa jurídica,
   valor, preço unitário quando houver, data).
4. Pessoa física SHALL aparecer só somada, nunca com nome.

### R3. ICMS educacional
1. Para PE, SE, PB e RN, o sistema SHALL registrar a lei vigente, a fórmula (o que pesa e quanto) e a fonte oficial.
2. Quando o estado publicar índice por município, o sistema SHALL carregar na staging e consolidar índice, parte
   educacional e valor estimado por ano, como já feito para AL.
3. O sistema SHALL calcular, por município, quanto vale em reais um ponto a mais no índice educacional ("retorno da
   melhoria"), com o aviso de que é estimativa.
4. WHEN o estado não publicar dado por município, THEN o sistema SHALL registrar só a regra e dizer que o número falta.

### R4. Siconfi MSC, versão leve
1. Para o recorte, de 2023 a 2025, o sistema SHALL buscar só a MSC de encerramento do ano (dezembro) e guardar na
   staging apenas a função educação (12).
2. O sistema SHALL consolidar por município e ano: despesa total da educação, pessoal, serviços de terceiros pessoa
   jurídica e **tecnologia (elemento 40)**, em valor e em percentual da despesa da educação.
3. O sistema SHALL cruzar R4 com R2 e marcar o município que gasta com tecnologia sem compra no PNCP.

### R5. Telas e textos
1. O Observatório SHALL mostrar R2, R3 e R4 para os municípios do recorte, no mesmo lugar em que já aparecem para AL.
   Telas e textos hoje presos a Alagoas SHALL passar a valer por estado: o ICMS educacional (indicadores com nome
   `iqeal`, "média de Alagoas", glossário de Saveal/IQA/IQF, origem Sefaz-AL) e o rótulo padrão "Alagoas" das notícias
   de compras.
2. A tela SHALL mostrar a despesa com tecnologia da educação (R4.2) e a marca de R4.3.
3. WHEN o município estiver fora do recorte, THEN a tela SHALL dizer que compras, MSC e ICMS ainda não foram
   carregados para ele, em vez de mostrar vazio.
4. As compras e a MSC das secretarias estaduais SHALL aparecer na página da rede estadual.
5. O sistema SHALL gerar um .md por estado com: retorno da melhoria (R3), quem gasta com tecnologia e quanto (R4),
   quem vende o quê e a que preço (R2), e os municípios com maior potencial pelo cruzamento.
6. A leitura de mercado SHALL levar o aviso "nota interna para a equipe do EduTrilha", como em AL.

### R6. Cuidados
1. Nada vai para produção sem confirmação explícita do Thiago.
2. Nenhuma alteração em Docker ou infra.
3. As buscas usam cache em disco e podem ser retomadas sem baixar de novo.

## Fora do escopo
Série do Censo, Siope, liberações do FNDE, PDDE por escola, descoberta de fatores, municípios fora do recorte.
