# Design: mercado e retorno do investimento em PE, SE, PB e RN

> 25/12/2026. Requisitos aprovados ("ok, tira o fnde e segue pro design"). Pedido junto: "fazer a revisão no design
> para substituir Alagoas", ou seja, tirar das telas, da API e dos scripts o que está preso a Alagoas, para que o
> estado novo entre pelos dados e não por cópia de código.
>
> Código: `sis2tea-backend` (scripts em `scripts/observatorio/contexto/`, API em `app/observatorio/`) e
> `sis2tea-frontend` (`src/observatorio/`). Banco: só o local `edutrilha` até a confirmação para produção (R6).

## 1. Visão geral

```
recorte (R1) ──► PNCP (R2) ─────────────► staging.pncp_compra_solucao ─► observatorio.compras_solucoes ─┐
            └──► Siconfi MSC (R4) ──────► staging.tesouro_msc ─────────► observatorio.contexto_municipio ├─► API ─► telas
ICMS por estado (R3) ─► staging.icms_ipm ─► observatorio.icms_educacional_regra + contexto_municipio ────┘      └─► .md
```

Ordem de execução: recorte → (PNCP em segundo plano ∥ MSC ∥ pesquisa do ICMS) → consolidação → revisão de Alagoas
no código → telas → .md. O PNCP roda os 4 estados em sequência num processo só, porque o limite de pedidos vale para
todos. A MSC e o ICMS usam outros servidores e rodam ao mesmo tempo.

## 2. Recorte (R1)

Tabela nova `observatorio.recorte_de_carga`:

| coluna | tipo | nota |
|---|---|---|
| codigo_ibge | int | município (7 dígitos) ou estado (2 dígitos, para a secretaria estadual) |
| uf | text | sigla |
| esfera | text | `municipal` ou `estadual` |
| populacao | int | indicador `populacao` (IBGE 2022) |
| matriculas_rede | int | matrículas 2025 da rede (`censo_da_instituicao` × `instituicoes.rede`) |
| regra | text | `populacao >= 30000` ou `secretaria estadual` |
| spec | text | `20261225-1800` |

Script `recorte.py --ufs PE,SE,PB,RN --populacao 30000`: apaga e regrava só as linhas dessas UFs e desta spec.
Resultado esperado: 112 municípios e 4 estados. Os outros scripts leem o recorte com `--recorte PE` em vez de listas
à mão. Alagoas não entra no recorte: lá a carga já foi completa.

## 3. Compras no PNCP (R2)

**Coletor (`pncp_compras_educacao.py`):**
- `--esferas M,E` (hoje só `M`). Na esfera estadual entram só os órgãos ou unidades da educação: razão social ou nome
  da unidade com "EDUCA" (Secretaria de Educação, fundações e institutos da educação).
- `--recorte <UF>` ou `--municipios <lista>`: o filtro passa a ser aplicado **antes** de buscar itens e resultados,
  que são a parte cara. A lista do estado (passo 1) continua inteira: vem por UF, é leve e fica no cache.
- A saída ganha `uf` e `esfera`. Na compra estadual, `codigo_ibge` passa a ser o código da UF (26, 28, 25, 24), e
  não o município da unidade, para a compra do estado não cair na capital.
- O cache continua em `deeptutor-br/fontes/pncp/cache` (o nome do arquivo da lista já leva a UF). A saída vai para
  `compras_educacao_<UF>.jsonl`.

**Consolidação (`compras_solucoes.py`):**
- Hoje faz `TRUNCATE` das duas tabelas. Passa a apagar e regravar **só as UFs dos arquivos recebidos**. Alagoas e
  Maceió ficam intactos.
- `observatorio.compras_solucoes` ganha as colunas `uf text` e `esfera text`. As linhas que já existem recebem
  `AL` e `municipal`.
- As regras de pessoa física, MEI e empresa individual ficam como estão.

**Execução:** 4 UFs em sequência, de 2023 a 2026, em segundo plano, com log por UF. Se o PNCP bloquear (429), o
processo para e retoma do cache.

## 4. ICMS educacional (R3)

### 4.1 O que cada estado usa (levantamento inicial, a confirmar no texto consolidado da lei)

| UF | Lei e decreto | Índice | Parte da cota municipal | Onde publica |
|---|---|---|---|---|
| AL | Lei 5.981/1997, Lei 9.763/2025; Port. Conj. Seplag/Seduc 12/2025 | IQEAL (IQA, IQF e outros) | 18% | Portaria da Sefaz-AL no DOE (PDF) |
| PE | Lei 10.489/1990, alterada pelas Leis 16.616/2019, 18.425/2023 e 19.014/2025 | IDE (Índice de Desempenho da Educação) | a confirmar | Sefaz-PE / DOE-PE |
| SE | Lei 8.628/2019 (ICMS-Social), alterada pelas Leis 9.090/2022 e 9.509/2024; Dec. 40.540/2020 | IQE (com o Saese) | a confirmar (dentro dos 25% da quota social) | Sefaz-SE / DOE-SE |
| PB | Lei 9.674/2022; Dec. 2.838/2022 | IQE (aprovação do 1º ao 5º ano e Siave-PB) | 10% | Sefaz-PB (índice em 31/05) |
| RN | Lei 11.253/2022, alterada pela Lei 11.657/2023; Dec. 33.438/2024 | IMATIN, IMALFA, IMOEJA e IMNSE | 10% | SET-RN (portaria com índices provisórios) |

Fontes do levantamento: legislação estadual citada e as fichas de condicionalidade do MEC (gov.br/mec,
"condicionalidades" por estado). Percentuais e fórmulas são confirmados na tarefa de cada estado, no texto
consolidado da lei.

### 4.2 Modelo comum aos estados

Hoje o modelo é o de Alagoas: indicadores `icms_iqeal` e `icms_valor_de_um_centesimo_de_iqeal`, e o texto "18%"
escrito no código. Passa a ser assim:

**Tabela nova `observatorio.icms_educacional_regra`**, uma linha por UF e ano de aplicação: `uf`, `ano`, `lei`,
`indice_sigla` (IQEAL, IDE, IQE, …), `indice_nome`, `parte_da_cota_percentual` (18, 10, …), `componentes` (jsonb:
nome, peso, prova estadual), `passo` (quanto mede "subir um pouco" na escala do índice: 0,01 no IQEAL),
`passo_rotulo`, `preliminar` (bool), `fonte`, `link`.

**Indicadores neutros** em `contexto_municipio`:

| novo | antes (AL) |
|---|---|
| `icms_nota_educacional` | `icms_iqeal` |
| `icms_valor_de_um_passo_da_nota` | `icms_valor_de_um_centesimo_de_iqeal` |
| `icms_nota_educacional_parcela_percentual` | `icms_iqeal_parcela_percentual` |
| `icms_educacional_estimado`, `icms_educacional_parte_percentual`, `icms_indice_final_percentual`, `icms_indice_preliminar` | iguais |

Em Alagoas a troca é de nome, sem recálculo: `UPDATE` em `contexto_municipio` e `dicionario`, e
`staging.sefaz_al_ipm` fica como está. Em produção a troca só vai junto com o deploy do código que lê os nomes novos
(R6).

**Estado com mais de um índice (RN):** a staging guarda cada componente. A nota consolidada é a participação do
município na parte educacional do estado (soma das fatias dos componentes ÷ parte educacional). A regra registra
isso em `componentes`, e a tela explica.

**Staging:** `staging.icms_ipm` (uf, ano, municipio como veio, colunas da fonte em jsonb, arquivo de origem),
comum aos 4 estados. `sefaz_al_ipm` não muda.

**Script:** `icms_educacional.py` ganha `--uf`, com um extrator por estado (PDF, planilha ou HTML, conforme a
fonte). O cálculo do estimado e do passo fica único: cota do ICMS do município no ano anterior (MSC, `receita_imposto_icms`)
× parte educacional da regra × participação do município. Quando a fonte não traz o índice por município (R3.4),
grava só a regra, e a tela diz "o estado não publica o índice por município".

## 5. Siconfi MSC, versão leve (R4)

**Download (`siconfi_msc.py`):**
- `--recorte <UF>` (municípios e o estado) e `--anos 2023-2025`. Continua lendo só o saldo de dezembro.
- `--so-educacao`: grava na staging só as linhas de despesa da função 12 e as de receita, que o ICMS estimado e a
  base dos 25% precisam. O cache da API continua inteiro em disco, sem custo novo se um dia quisermos o resto.
- Sem `--municipios` nem `--recorte`, o script **passa a dar erro**, em vez de rodar "os 102 de Alagoas".

**Consolidação (`msc_educacao.py`):** os indicadores atuais (pessoal, terceirizados, serviços de empresas, material,
fonte...) e mais:
- `despesa_educacao_tecnologia`: elemento 40 (3.3.90.40 e 4.4.90.40), liquidado, sem a modalidade 91;
- `despesa_educacao_tecnologia_percentual`: sobre a despesa liquidada da educação;
- os dois com `_corrigido_ipca`, como os demais.

O estado (secretaria estadual) vai para `observatorio.contexto_uf` (`local` = sigla), com os mesmos indicadores.

**Cruzamento MSC × PNCP (R4.3):** calculado na API, não gravado. Por município e ano: `tecnologia > 0` e nenhuma
compra de software ou plataforma em `compras_solucoes` → marca "gasta com tecnologia sem compra publicada no PNCP".
Calcular na hora evita número velho quando uma das duas fontes for recarregada.

## 6. Revisão de Alagoas no código

Princípio: **o estado vem do território consultado e das tabelas** (`ufs`, `icms_educacional_regra`, cobertura dos
indicadores), nunca de texto fixo. O que é de fato só de Alagoas (prova estadual, Siope, série do Censo) aparece
só quando há dado e diz de onde é pelo nome do estado vindo do banco.

### 6.1 Inventário e troca

| # | Onde | O que está preso | Troca |
|---|---|---|---|
| **A. ICMS educacional** ||||
| A1 | `app/observatorio/governanca.py` (ICMS, `_icms`, `radar`) | `icms_iqeal`, `…centesimo_de_iqeal`, "nota do IQEAL" | indicadores neutros (§4.2); sigla e passo lidos da regra |
| A2 | `app/observatorio/cobertura.py` (~135–186) | texto do ICMS com "Fundeb de Alagoas" e IQEAL | texto montado com a regra da UF |
| A3 | `app/observatorio/contexto_abas.py` (33–44) | "ICMS educacional de Alagoas reparte 18%… soma dos 102" | percentual, sigla e número de municípios vindos da regra e de `municipios` |
| A4 | `app/observatorio/guia_receitas.py` (18–20, 92–106) | ICMS e Fundeb "de Alagoas" | parâmetro `uf`, gerado por estado |
| A5 | `app/observatorio/fontes_publicas.py` (41) e `origem_dos_numeros.py` (66–68) | uma fonte fixa: Sefaz-AL | uma entrada por linha de `icms_educacional_regra` (fonte, link) |
| A6 | `frontend …/paginas/Financas.tsx` (267–276) | "ICMS… (IQEAL)", "Nota do IQEAL", "subir 0,01" | sigla, nome e `passo_rotulo` da regra (vêm na API) |
| A7 | `frontend …/GovernancaGraficos.tsx` (28–39, 138) | "média de Alagoas", campo `iqeal` | "média de {estado}", campo `nota` |
| A8 | `frontend …/api.ts` (90) | `IcmsDoMunicipio.iqeal` | `nota`, mais `regra` (sigla, nome, passo) |
| A9 | `frontend …/glossario.ts` (35–38, 92, 106) | Saveal, IQA, IQF, ICMS "em Alagoas 18%", `SEFAZ_AL` | termo geral de ICMS educacional sem estado; os termos de cada estado vêm da regra (`componentes`); Saveal/IQA/IQF ficam, marcados como de AL |
| A10 | `frontend …/paginas/PlanoDeGanho.tsx` (336) | cartão do ICMS pela nota | sem mudança de lógica; textos de A7 |
| **B. Nome do estado escrito no texto** ||||
| B1 | `frontend …/paginas/InicioDoLugar.tsx` (103, 175) | rótulo `'AL'` na comparação | sigla da UF do território |
| B2 | `frontend …/ComprasPedagogicas.tsx` (101) | notícia sem município vira "Alagoas" | nome do estado da página |
| B3 | `frontend …/paginas/ComoODinheiroChega.tsx` (70–85) | "Fundeb: o fundo da educação de Alagoas"; ICMS "em Alagoas" | nome do estado; o parágrafo do ICMS usa a regra |
| B4 | `frontend …/paginas/Financas.tsx` (373) | "município do meio de Alagoas" | nome do estado |
| B5 | `app/observatorio/plano.py` (51) e `frontend …/api.ts` (126) | comentário e regra "Fundeb nos municípios de Alagoas" | conferir se o Fundeb do ano existe para os 4 estados; se não, a mesma regra de "falta" |
| **C. Avisos de cobertura escritos à mão** ||||
| C1 | `app/observatorio/dinheiro.py` (34, 106) | "Siope só está carregado para Alagoas" | aviso gerado pela cobertura do indicador: "ainda não carregado para {estado}" |
| C2 | `app/observatorio/contexto_abas.py` (33, 123, 129) | "Siope e Siconfi só em Alagoas"; "Saeb… só Alagoas" | a seção some sem dado (já é a regra da spec 20261221-1508); o aviso cita os estados que têm, lidos do banco |
| C3 | `frontend …/glossario.ts` (14) | "A série por ano existe só em Alagoas" | continua verdade (a série do Censo ficou fora); texto passa a vir da cobertura |
| C4 | `frontend …/paginas/PlanoDeGanho.tsx` (243) | "lista de escolas… só para as redes de Alagoas" | mesmo tratamento de C3 |
| C5 | município fora do recorte (R5.3) | hoje veria seções vazias ou sumidas | `cobertura.py` consulta `recorte_de_carga`: se a UF está em algum recorte e o município não, mostra "compras, contabilidade e ICMS ainda não carregados para este município (recorte: 30 mil habitantes ou mais)" |
| **D. Números de Alagoas fixos no código** ||||
| D1 | `frontend …/InfoDoPlano.tsx` (148) | tabela de VAAF "Alagoas, 2026" | ler de `vaar_da_rede`/Fundeb por UF; se não houver para a UF, não mostrar |
| D2 | `app/observatorio/a_conferir.py` (3) e `frontend …/AConferir.tsx` (21) | "13 das 102 redes de Alagoas…" | regra fica nacional; a frase com o número do estado é calculada |
| D3 | `frontend …/paginas/Financas.tsx` (156) | comentário "quase todo município de Alagoas lança perto de zero" | só comentário; revisar o limiar com os dados dos 4 estados |
| **E. Scripts** ||||
| E1 | `siconfi_msc.py`, `msc_educacao.py`, `msc_receita.py`, `msc_saldos.py` | padrão "os 102 de Alagoas" | exigem `--recorte` ou `--municipios` (§5) |
| E2 | `pncp_compras_educacao.py` | `--uf AL` padrão, só esfera M | sem padrão de UF; `--esferas`, `--recorte` (§3) |
| E3 | `compras_solucoes.py` | `TRUNCATE` geral | troca só as UFs carregadas (§3) |
| E4 | `icms_educacional.py` | só Sefaz-AL | `--uf` com extrator por estado (§4) |

Alagoas é o teste de regressão: depois da revisão, as telas de AL têm de mostrar os mesmos números de antes. Isso
vale para Maceió, Murici, Palmeira dos Índios e a Governança de AL, conferidos lado a lado.

### 6.2 API

- `GET …/governanca/{uf}`: `icms` passa a trazer `regra` (sigla, nome, parte, passo, fonte, link) e `itens[].nota`.
  Para a transição, `iqeal` continua como alias por uma versão e sai depois do deploy.
- A página da rede estadual (`do_estado`) ganha `compras` (esfera estadual) e `tecnologia` (MSC do estado, de
  `contexto_uf`).
- `cobertura` ganha `recorte` (`dentro`, `regra`) para o aviso C5.

## 7. Telas (R5)

Sem tela nova. Muda o conteúdo das existentes:
- **Finanças do município:** linha "Tecnologia (TIC)" em "Para onde vai", com valor e % da educação. O cartão do
  ICMS fica genérico (§4.2).
- **Governança do estado:** gráfico do ICMS pela nota com a sigla do estado; compras do estado com as da secretaria
  estadual num bloco próprio; a marca "gasta com tecnologia sem compra publicada no PNCP" na lista de municípios.
- **Página da rede estadual:** compras e tecnologia da secretaria.
- **Município fora do recorte:** aviso de C5.

## 8. Textos (.md)

Um arquivo por estado, `notas/<UF>-mercado.md`, **na pasta desta spec** (nota interna, fora de `conhecimento/`,
como em AL `nota-interna-compras-pedagogicas.md`). Gerado por `scripts/nota_mercado.py --uf PE` a partir do banco.
Leva o aviso "nota interna para a equipe do EduTrilha" e estas seções:
1. Retorno da melhoria: a regra do ICMS e o valor de um passo da nota nos 10 maiores municípios;
2. Quem gasta com tecnologia: total e % da educação (MSC), do maior para o menor;
3. Quem vende o quê: fornecedores, categorias, preço unitário de referência, com município e ano;
4. Potencial: a lista cruzada (tamanho da rede, gasto com tecnologia, compra no PNCP, Ideb contra a média nacional e
   retorno do ICMS), sem ranking com nota única: cada coluna fica visível.

As fichas dos parceiros do gestor (`conhecimento/gestor/…`) ficam para quando houver parceiro nesses estados.

## 9. Riscos

| Risco | Efeito | Tratamento |
|---|---|---|
| PNCP bloqueia (429) | a carga demora mais | cache e retomada; rodar à noite |
| Prefeitura que não publica no PNCP (como Maceió) | compra escondida | o cruzamento com a MSC (§5) mostra o buraco |
| Estado não publica o índice do ICMS por município | sem o número do retorno | só a regra, com aviso (R3.4) |
| Município que não enviou a MSC | sem dado de tecnologia | "não enviou ao Tesouro", como já é feito em AL |
| Troca de nome do ICMS em produção antes do código novo | tela de AL quebra | renomear só junto com o deploy, com alias por uma versão (§6.2) |
| Regressão em AL | números mudam em Maceió e outros | conferência lado a lado (§6.1) e testes atuais do backend e do frontend |
