# Design: receitas e despesas completas, linha do tempo, planos e parâmetros (partes A e B, Maceió primeiro)

> 24/12/2026. Requisitos aprovados. Decisão do Thiago: "podemos centrar só nela [Maceió] agora". Fontes testadas em
> `fontes-maceio.md`. A parte C (planos e parâmetros internacionais) ganha design próprio depois.

## Visão geral

Mesmo caminho de sempre: **staging → observatorio → Observatório web → .md**. Carregadores novos em
`sis2tea-backend/scripts/observatorio/contexto/`, no padrão de `receita_siconfi.py`: baixa e guarda cada resposta
em pasta (rodar de novo continua de onde parou), grava com `comum.gravar`, entra no `rodar_tudo.sh`.

**Maceió primeiro, mas sem atalho:** todo carregador recebe a lista de municípios (`--municipios 2704302`), para
depois rodar nos 102 de Alagoas sem reescrever nada.

## D1. MSC do Siconfi (receita e despesa detalhadas) — R1, R2

- **Carregador `siconfi_msc.py`.** API `msc_orcamentaria`, classes 5 e 6 (orçamento), `ending_balance` de dezembro
  de cada ano, 2019 a 2025; paginação por `offset`. Cerca de 9 mil linhas por município e ano.
- **Staging `tesouro_msc`:** a linha como vem (conta contábil, fonte de recursos, função, subfunção, natureza da
  receita ou despesa, valor, natureza D/C, ano). Nada de dado pessoal: a MSC não tem credor.
- **Consolidado em `observatorio.contexto_municipio`** (indicadores por município e ano, com `dicionario`):
  - despesa com educação (função 12) por grupo: `despesa_educacao_pessoal`, `_custeio`, `_investimento`,
    `_amortizacao`, e `despesa_educacao_pessoal_percentual`;
  - por elemento que importa ao gestor: `despesa_educacao_terceirizados` (33.90.37 e 33.90.34),
    `despesa_educacao_temporarios` (31.90.04), `despesa_educacao_servicos_empresas` (33.90.39),
    `despesa_educacao_subvencoes` (33.50.43), `despesa_educacao_material` (33.90.30), `despesa_educacao_obras`
    (44.90.51) e `despesa_educacao_equipamentos` (44.90.52);
  - receita da educação por fonte: `receita_fonte_fundeb`, `_salario_educacao`, `_pnae`, `_pnate`, `_outras_fnde`,
    `_livres_educacao` (despesa de educação paga com recursos livres, que é o "esforço próprio" da prefeitura).
- **Conciliação (tarefa própria, antes de ir à tela):** testar quais contas (empenhada, liquidada, paga, restos a
  pagar, intraorçamentária) fecham com a despesa liquidada do Tesouro (R$ 776 mi em 2025) e com o Siope. A regra
  escolhida fica escrita no dicionário. Diferença acima de 2% vira aviso "a conciliar" no indicador.

## D2. Base dos 25% e mínimo a aplicar — R1.1, R1.2

- De `staging.tesouro_receita_dca` (já carregada): impostos próprios (IPTU, ISS, ITBI, IRRF) e transferências de
  impostos (FPM, ICMS, IPVA, ITR, IPI-exportação), **brutos**, menos nada (a base da MDE é bruta).
- Indicadores `receita_base_mde` e `mde_minimo` (25% da base). Na tela, ao lado de `aplicacao_mde_percentual` (Siope):
  "devia aplicar R$ X; declarou aplicar Y%".
- Teste: a base de Maceió conferida contra o Siope (que também calcula a base) com tolerância de 1%.

## D3. Liberações do FNDE e PDDE por escola — R1.4

- De `staging.fnde_liberacao` (já carregada): grupos fixos por programa (dinheiro direto na escola; PAR e obras;
  creches e educação infantil; tempo integral; transporte e ônibus; merenda; outros), soma por município e ano.
  Indicadores `fnde_liberado_<grupo>`. Cuidado: PNAE e PNATE já estão em `fnde_merenda`/`fnde_transporte`; a soma
  total diz o que inclui (R1.7).
- **PDDE por escola:** `staging.fnde_repasse` traz o caixa escolar favorecido. Ligação caixa escolar → escola (Inep)
  por nome normalizado da escola e, onde houver, pela lista do PDDE Info com Inep. Ligação incerta não entra. Vai
  para o bloco da escola ("dinheiro direto na escola: R$ X em 2025") e para a página da escola.

## D4. Portal da transparência de Maceió (raspagem) — R1, R2, pedido 18

- **Carregador `maceio_transparencia.py`**, só Maceió (cada portal municipal é diferente). Simula o formulário JSF
  (sessão, `javax.faces.ViewState`, filtro por órgão "Secretaria Municipal de Educação" e por ano) e usa o botão
  "Exportar CSV". Uma requisição por vez, pausa de 2 s, identificação genérica.
- O que entra, 2020 a 2026:
  - **despesa da Secretaria de Educação por elemento e por credor pessoa jurídica** (staging `maceio_despesa`);
    credor pessoa física é descartado na leitura, antes de gravar;
  - **receitas vindas do Estado** (aba "Estado"), por natureza: responde em parte o pedido 18;
  - **servidores da Secretaria de Educação, só agregados** (contagem e soma da remuneração por mês, vínculo e cargo);
    nome e CPF são descartados na leitura e **nunca** gravados;
  - contratos, convênios e obras da Secretaria de Educação (objeto, valor, vigência, empresa).
- No observatorio: `maceio_despesa_educacao_por_credor` não vira indicador; vira **lista** (maiores credores do
  ano) para a página do município e para a ficha, com o aviso "declarado no portal da prefeitura".
- **Se o JSF resistir** (captcha, sessão que expira), a tarefa para e eu aviso; a alternativa é o portal novo
  (API interna) ou o pedido à prefeitura.

## D5. Linha do tempo do município — R4

- **Arquivo por município** em `deeptutor-br/conhecimento/gestor/linha-do-tempo/<ibge>-<nome>.yaml`:
  ```yaml
  - data: 2015-11-23        # ou só o ano: 2015
    tema: plano             # dinheiro | gestão | programa | obra | avaliação | plano | outro
    texto: "PME 2015–2025 aprovado pela Lei nº 6.493."
    fonte: "Diário Oficial de Maceió (Querido Diário)"
    link: "https://..."
    certeza: confirmado     # confirmado | informado | indício
  ```
- **Carregador `linha_do_tempo.py`:** valida (campos, tema e certeza da lista, data válida, sem CPF por regex) e
  grava em `observatorio.linha_do_tempo` (substitui tudo do município a cada carga: o arquivo é a verdade).
- **Semente de Maceió pelo Querido Diário:** script que busca termos fixos (Plano Municipal de Educação, tempo
  integral, Fundeb, creche, concurso e seleção da educação, nomeação de secretário de educação, programa) e gera
  **candidatos** num arquivo à parte; eu leio e escolho os que entram, com o link da edição. Nada entra sozinho.
- Tela: cartão "Linha do tempo" na página do município, em ordem de data, com a certeza escrita. Ficha: seção
  "linha do tempo do município", com o aviso de texto livre.
- Quem não programa escreve direto no YAML (ou me manda o texto e eu escrevo).

## D6. Tela e ficha — R3

- **Aba Financiamento** (`contexto_abas.py`): seções novas "Receita da prefeitura" (receita corrente, por habitante,
  Fundeb do Siconfi, base dos 25%), "Despesa por tipo" (pessoal, custeio, investimento e os elementos de D1), "Dinheiro
  por fonte" e "Liberações do FNDE". Seção sem dado não aparece (regra já existente).
- **"Quanto entra e onde vai"** (`dinheiro.py`, que alimenta tela e ficha): ganha as linhas novas, com a mesma regra
  de "a conferir".
- Ficha (`secoes_rede.py`): as linhas novas dentro de "dinheiro da educação", a lista dos maiores credores (Maceió)
  e a seção da linha do tempo.
- Fontes novas no `links-oficiais.yaml` e no `FONTE_LINK`: Siconfi MSC, Querido Diário, Portal da Transparência de
  Maceió.

## D7. Alerta de cobertura — R9
- **Backend `app/observatorio/cobertura.py`**, função `montar(ibge)`: lê de `contexto_municipio` o último ano com despesa
  liquidada do Tesouro e devolve `{ano, total, despesa: [...], fora: [...], receita: [...]}`, cada item uma frase pronta
  com o total de referência escrito. Vai na resposta de `/dinheiro` (campo `cobertura`): a tela e a ficha usam a mesma.
- **Contas:** por tipo = (pessoal + custeio + investimento + dívida) ÷ liquidada; por fonte = soma das fontes ÷ liquidada
  (desde 2022). Grupos e fontes da MSC são partições: cada real cai em um só. Itens destacados, áreas do Siope e
  contratos não são partição: vão sem porcentagem.
- **Verba estadual:** com a MSC carregada, o valor pago com fontes estaduais (571, 576); sem ela, "não sabemos".
- **Tela:** caixa âmbar no topo da aba Financiamento do município, com ícone `aria-hidden` e título em texto ("O que estes
  números cobrem e o que falta"). **Ficha:** primeiras linhas da seção "dinheiro da educação".

## D8. Receita completa — R10

- Parte 1, sem download: `staging.tesouro_msc` já tem a receita realizada (classe 6, conta 6212*, `natureza_receita`) de
  2019 a 2025. Novo `msc_receita.py` agrupa por natureza (1112 IPTU, 1113 ITBI/ISS conforme ementário, 1711/1721 FPM e
  cota do ICMS etc.) e por fonte (estado, convênios), grava `receita_<item>` em `observatorio.contexto_municipio`, e
  confere com `receita_base_mde`.
- Parte 2, com download: classe 8 da MSC (serviço msc_controle), disponibilidade por fonte de recurso em 31/12, para
  saldos; rendimentos (natureza 1321) e precatórios (fontes 544/545) já saem da parte 1. Mesmo carregador de `siconfi_msc.py`, outra `classe_conta`.
- Tela e ficha: lista "De onde vem o dinheiro" na aba Financiamento; frase nova no alerta (D7) com % do gasto com receita
  identificada. Caminho de sempre: staging → observatorio → tela → .md.

## Propriedades de corretude
1. A soma dos grupos de despesa da MSC é igual ao total da função 12 da mesma conta (sem perda nem duplicação).
2. Nenhuma tabela do `observatorio` criada por esta spec tem nome ou CPF de pessoa física. Na staging o dado público fica como
   veio (decisão do Thiago, 24/12); telas, ficha e IA nunca mostram o nome.
3. A linha do tempo recusa registro sem fonte ou sem certeza, e registro com padrão de CPF.
4. Rodar qualquer carregador duas vezes dá o mesmo resultado (idempotente).
5. Indicador com diferença de conciliação acima de 2% sai com aviso.

## Erros
- API fora do ar: tenta 4 vezes com espera crescente, guarda o que já veio, para com mensagem clara.
- Portal JSF mudou: o carregador falha alto (não grava parcial) e diz qual passo quebrou.

## Testes
- Unidade: classificação de elementos em grupos, base dos 25%, validação do YAML, descarte de pessoa física.
- Integração (banco local): contagens da staging contra o consolidado; conciliação de Maceió 2025.
- Tela: os testes de sempre (lint, build, vitest, axe, isolamento); ficha: `test_base_ampla.py` com as seções novas.
