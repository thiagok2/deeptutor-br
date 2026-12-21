# Design: finanças da educação no Observatório

Situação: **aprovado pelo Thiago em 21/12/2026**, com o aviso "a conferir" visível para todos. Tarefas em `tasks.md`.

**Para ver as telas:** abrir `prototipo.html` (nesta pasta) no navegador. É um rascunho com números reais de Murici, Maceió, Palmeira dos Índios e Arapiraca.

## 1. O que aparece na tela

Tudo fica na página do município, na aba **Financiamento**, que já existe. De cima para baixo:

### Topo: quatro números do último ano

| Impostos em ensino | Fundeb em salários | Fundeb recebido | Creche: gasto por criança |
|---|---|---|---|
| **26,8%** | **81,7%** | **R$ 79,7 mi** | **R$ 11.223** |
| mínimo legal de 25% | mínimo legal de 70% | 43,9% veio da União | no ano de 2025 |

Exemplo: Murici, 2025. Cada cartão também tem o botão (i).

### Seções

| Seção | Indicadores | Como aparece | Etapa |
|---|---|---|---|
| **1. Mínimos legais** | Impostos em ensino; Fundeb em salários; Fundeb que sobrou no ano; VAAT na educação infantil; VAAT em obras e equipamentos | Um gráfico de linha pequeno para cada, com o **limite da lei tracejado**. Embaixo: "✓ dentro do limite" ou "⚠ fora do limite em 2021" | 1 |
| **2. Quanto entrou de Fundeb** | Quanto o Fundeb representa do gasto com educação | **Frase em destaque**: "Em 2025, o Fundeb equivaleu a 83% do que Murici declarou gastar". Ao lado, o mais comum em Alagoas: perto de 80% | 1 |
| | Cota do município; complementação da União | **Colunas empilhadas** por ano, com o total em cima | 1 |
| | Precatório do antigo Fundef | **Frase fora do gráfico**, com valor e ano. No gráfico, pareceria aumento permanente | 1 |
| **3. Para onde vai o gasto** | Fundamental; creche e pré-escola; EJA, especial e médio; merenda e transporte; administração | **Colunas empilhadas em % do total**, com botão para ver em reais | 1 |
| | O que há em "administração" | **Caixa que só aparece quando ela passa de 10% do gasto**, com o detalhe por tipo de despesa, se existir | 1 (detalhe: 2) |
| **4. Gasto por aluno em um ano** | Creche; pré-escola; fundamental | Três linhas, com "R$ por criança **ao ano**" no título e o valor por mês embaixo (Murici, creche: R$ 11.223 no ano, cerca de R$ 935 por mês), mais o **aviso de valor a conferir** | 1 |
| **5. Repasses do FNDE** | Merenda; salário-educação; transporte | Três linhas separadas, em reais | 2 |
| **6. Dinheiro do ICMS que vem pela educação** | Parte do município no total dividido | **Frase**: "De cada R$ 100 que o Estado divide pela educação, Murici fica com R$ 1,39". Três barras (2025 a 2027) e a explicação: "a nota subiu, mas a parte caiu: os outros melhoraram mais" | 2 |

O que vale para todas:

- **Tabela** com os números exatos embaixo de cada seção.
- **Botão (i) em todo indicador**, com três partes: o que é, o que faz mudar e cuidado ao ler. Os textos estão no rascunho e na seção abaixo.
- **Botão "R$ do ano" ou "R$ de 2025"** (corrigido pela inflação), que a aba já tem. Não está no rascunho.
- **Sem dado:** a linha se interrompe e a tabela mostra "—". Nunca zero.
- **VAAT** só aparece para quem recebe. Maceió não recebe, então as duas linhas somem.

### As explicações do botão (i)

Hoje o dicionário guarda fonte, conta e cuidado. Entram duas colunas novas: **o que é** e **o que faz mudar**. O texto fica no banco, não na tela.

**Fundeb, o texto principal:**

- **O que é:** o principal fundo da educação pública. Junta 20% de impostos como ICMS e FPM e divide entre as redes pelo número de alunos. A União completa onde falta.
- **Quanto pesa:** nos municípios de Alagoas, o Fundeb equivale, no caso mais comum, a 82% do gasto declarado com educação em 2025. Maceió: 51%, porque gasta mais com impostos próprios e outras fontes.
- **O que faz mudar:**

| Fator | Efeito |
|---|---|
| Matrículas | o que mais pesa; cada aluno do Censo vale dinheiro no ano seguinte |
| Etapa e jornada | creche integral vale R$ 9.347 por ano; anos iniciais em meio período, R$ 6.030 (Alagoas, 2026) |
| Arrecadação de ICMS e FPM | se cai, o fundo cai |
| Receita por aluno da rede | quem tem pouca recebe mais da União (VAAT) |
| Resultados (VAAR) | parte pequena: cerca de 3% do Fundeb dos 102 municípios em 2025. O Ideb sozinho não muda o Fundeb |

### O que é "administração" e por que é tão grande em Maceió

É o que a prefeitura lança como "administração geral" da educação. Em Maceió foram R$ 234,1 milhões em 2025, 27% do gasto. Na maioria dos municípios de Alagoas, é quase zero.

O Siope só traz o detalhe de Maceió até 2024, quando foram R$ 245,7 milhões:

| Tipo de despesa | R$ milhões | Parte |
|---|---|---|
| Empresas contratadas (serviços) | 93,5 | 38% |
| Salários e encargos (39,7 são contratos temporários) | 72,4 | 29% |
| Mão de obra terceirizada | 33,9 | 14% |
| Pagamento de dívida | 19,9 | 8% |
| Serviços de pessoas físicas | 7,9 | 3% |
| Outros | 18,1 | 7% |

- **Não é erro só do Siope:** o balanço no Tesouro também mostra administração alta: R$ 132 milhões em 2019 e R$ 207 milhões em 2025.
- **Os salários dos professores estão quase todos em "fundamental", não em administração.** Folha declarada em 2024, em milhões: fundamental 335,2; administração 72,4; creche e pré-escola 7,5; EJA 6,0.
- **Por que a creche parece barata:** 7,5 milhões de folha para 15.423 crianças de creche e pré-escola dão R$ 486 por criança no ano, o que não paga uma equipe. O mais provável é que a folha da educação infantil esteja lançada no fundamental (leitura nossa, a confirmar com a Secretaria).
- **O que não se sabe:** 39,7 milhões da administração são contratos temporários pagos com recursos próprios. Podem incluir professores; o dado não diz a função. Também não diz quais contratos de serviço atendem as escolas.
- **Fonte:** Siope, recurso `Despesas_Siope`, 2024, ano fechado, consulta em 21/12/2026. A carga desse detalhe para os outros municípios é da etapa 2.

### Comparações

Nas seções novas não há outro município, estado nem Brasil. O número se compara com o limite da lei e com os anos anteriores. Há duas referências gerais, sem citar município: o peso mais comum do Fundeb (em %) e a parte igual do ICMS (R$ 0,98 de cada R$ 100).

As seções antigas da aba (gasto por aluno e despesa) já mostram o estado e o Brasil. Não mexo nelas.

### Aviso de valor a conferir

O ponto fica vazado e a frase explica. O número continua como a fonte publicou.

| Regra | Exemplo real | Quantos em 2025, de cerca de 100 |
|---|---|---|
| Creche ou pré-escola abaixo de R$ 3.000 por criança | Maceió, creche: R$ 2.563 | creche 9; pré-escola 8 |
| Percentual negativo ou acima de 100% | Arapiraca, ensino em 2019: -4% | nenhum |

"Mudou demais de um ano para outro" ficou fora das regras: de 2022 a 2025, entre 25% e 43% dos municípios dobrou ou caiu à metade a cada ano. Um aviso que aparece tanto deixa de avisar.

## 2. Como os dados ficam estruturados

```
FNDE, Tesouro, Censo      bruto, como a fonte publica        staging.*
        ↓                 um nome e uma unidade por item     staging.v_financas_educacao
        ├──→ geradores dos .md
        ↓                 o que o Observatório lê
observatorio.contexto_municipio + dicionario + contexto_aviso (nova)
```

A tela e os `.md` saem da mesma visão, por isso o número é o mesmo.

**Uma linha por município, ano e indicador:**

| codigo_ibge | ano_referencia | indicador | valor | fonte |
|---|---|---|---|---|
| 2705507 | 2025 | `aplicacao_mde_percentual` | 26,8 | Siope/FNDE |
| 2705507 | 2024 | `fundef_precatorio` | 56.234.531,50 | Siconfi/Tesouro |

**Tabela nova, `observatorio.contexto_aviso`:** município, ano, indicador, regra e texto do aviso. O aviso é um dado no banco, então serve para a tela, para o `.md` e para listar tudo o que falta conferir.

### Indicadores

| Nome no Observatório | Vem de (visão) | Unidade |
|---|---|---|
| `aplicacao_mde_percentual` (já existe, só 2024) | `ensino_pct` | % |
| `fundeb_remuneracao_percentual` (já existe, só 2024) | `fundeb_pessoal_pct` | % |
| `fundeb_sobra_percentual` | `fundeb_nao_aplicado_pct` | % |
| `vaat_infantil_percentual`, `vaat_infantil_minimo_percentual`, `vaat_capital_percentual` | `vaat_*_pct` | % |
| `fundeb_cota`, `fundeb_complementacao` | os mesmos nomes | R$ |
| `fundef_precatorio` | `precatorio_fundef` | R$ |
| `siope_gasto_<área>` | `gasto_<área>` | R$ |
| `siope_gasto_aluno_creche`, `_pre_escola`, `_fundamental` | gasto ÷ matrículas municipais | R$ por aluno |
| `fnde_merenda`, `fnde_salario_educacao`, `fnde_transporte` (etapa 2) | a incluir na visão | R$ |
| `fundeb_percentual_do_gasto` | Fundeb ÷ gasto declarado | % |
| `icms_educacional_nota`, `icms_educacional_parte` (etapa 2) | a incluir na visão | 0 a 100; R$ de cada R$ 100 |
| `siope_administracao_<tipo>` (etapa 2) | a carregar de `Despesas_Siope` | R$ |

- **Zero no VAAT** quer dizer "não recebe": não é carregado.
- **Gasto por aluno** só com 20 matrículas ou mais, como nos `.md`.
- Valores em reais ganham a versão corrigida pela inflação, como os outros da aba.

### Cobertura

| | Situação |
|---|---|
| 102 municípios de Alagoas, 2019 a 2025 | no banco local |
| Municípios de outros Estados | página igual à de hoje; seção sem dado não aparece |
| Rede estadual | dado no banco, mas fica para depois: a página do estado mostra o território inteiro, e misturar com a rede da Seduc confundiria |

## 3. O que muda no código

| Onde | O quê |
|---|---|
| `scripts/observatorio/contexto/financas_educacao.py` (novo) | lê a visão e grava valores, dicionário e avisos |
| `app/observatorio/contexto_abas.py` | seções novas da aba |
| `app/observatorio/contexto.py` | devolve também os avisos |
| `src/observatorio/paginas/` | telas das seções 1 a 4; reaproveita os gráficos de linha e de colunas |
| `gastos_educacao.py` (geradores dos `.md`) | usa a mesma regra de valor a conferir |

A página continua só de leitura e aberta.

## 4. Como saber que está certo

1. Cada valor da tela é igual ao da visão, para os 102 municípios.
2. Murici: 26,8% em ensino em 2025 e precatório de 56,2 milhões em 2024.
3. Maceió: aviso na creche e nenhuma linha de VAAT.
4. Palmeira: nenhuma entrada de precatório.
5. Arapiraca: aviso no ensino de 2019.
6. Município de outro Estado: mesma resposta de antes.
7. Os testes atuais do Observatório passam.

## 5. Riscos

- **"Fundeb equivale a X% do gasto" é aproximação:** divide o que entrou no ano pelo que foi gasto no ano. A sobra passa de um ano para outro, e em 2025 dois municípios passam de 100%.
- **O dado é declarado.** "Fora do limite" pode ser erro de preenchimento. A tela diz "pelo declarado" e que não é parecer do Tribunal de Contas.
- **2019 e 2020** usam outro formulário no Siope e outra regra do Fundeb (60%). A tela avisa.
- **Ensino abaixo de 25% em 2020 e 2021** não gera punição (Emenda 119/2022). O botão (i) explica.
- **Os dois indicadores que já existem** só têm dados de Alagoas (2024). A carga nova os troca pela série de 2019 a 2025.

## Revisão de 21/12/2026

Muda duas decisões anteriores, a pedido do Thiago:

- **Comparação:** o município passa a ser comparado com o valor do meio (mediana) dos municípios do estado, porque temos os 102. Vale só para percentual e valor por aluno. Total em reais continua sem comparação. Valor "a conferir" fica fora da mediana.
- **Menos é mais:** as seções antigas foram revistas junto com as novas. O que saiu da tela continua no banco; a lista e o motivo estão em `SO_NA_BASE`, em `contexto_abas.py`.

Cuidado na carga do FNDE: `staging.fnde_repasse` tem Alagoas duas vezes (arquivos "AL" e "BR"). Somar sem filtrar `escopo = 'BR'` dobra o valor.
