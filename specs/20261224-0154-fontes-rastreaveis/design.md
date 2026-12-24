# Design: fontes rastreáveis nas respostas do parceiro do gestor

> 24/12/2026. Requisitos aprovados em [requirements.md](requirements.md). Piloto: as 38 fontes do parceiro de Maceió.

## Overview

Três peças, nesta ordem:

1. **Leitura crítica (IA, uma vez por arquivo)** → `*.anotacao.yaml` ao lado de cada `.md`.
2. **Geração (script, sem IA)** → `.md` + anotação + regras fixas de link viram uma página pronta (JSON com o texto
   limpo e já linkado, título, origem e data) e um índice.
3. **Tutor** → rota `/fontes/<arquivo>` mostra a página; a linha "Fonte:" da resposta liga cada arquivo que está no
   índice.

```
conhecimento/gestor/maceio/X.md ──┐
conhecimento/gestor/maceio/X.anotacao.yaml ──┼─ gerar_fontes.py ─► web/features/edutrilha/fontes/geradas/X.json
regras fixas (INEP, IBGE) ──┘                └► web/features/edutrilha/fontes/geradas/indice.json
                                                     │
              resposta "Fonte: X.md" ── fonteDaResposta ──► link /fontes/X ──► page.tsx (MarkdownRenderer)
```

## Decisões arquiteturais

### D1. Anotação em arquivo separado, não dentro do `.md` (conversa de 24/12)
O `.md` é o que vai para a busca do parceiro. Anotação dentro dele (mesmo como comentário ou cabeçalho, removidos na
publicação) depende de alguém lembrar de limpar: um envio pela tela ou um script novo a levaria ao modelo e ela
tomaria vaga dos trechos com resposta (lição do dicionário e do catálogo, 21/12). Em arquivo separado
(`X.anotacao.yaml`), `publicar_bases.py`, que só pega `*.md`, nunca a envia: seguro por construção.

### D2. Link mecânico por regra fixa; a IA só onde há julgamento
Os links do Observatório para escola e município seguem formatos fixos e os códigos já estão no texto
("(INEP 27230171)", "IBGE 2704302"). O script os cria sozinho (D5). A IA fica com o que exige leitura: o que é
instrução para o modelo, qual fonte oficial cabe em cada seção, quando um link de comparação ajuda, e os alertas.
Menos texto para a IA ler e escrever, e nenhum link mecânico errado por distração.

### D3. A página é gerada como dado e mostrada pelo Tutor (não um `.html` solto)
O script grava JSON (texto Markdown já limpo e linkado + metadados). A rota `/fontes/[arquivo]` mostra esse texto com
o mesmo `MarkdownRenderer` das respostas. Assim a página tem o visual do Tutor sem CSS duplicado (R2.4), imprime pelo
mesmo caminho e passa pelo portão de login existente (D4). Para o gestor, é uma página HTML comum.

### D4. Só para quem está logado (R4.2)
Recomendação: **só logado**, sem indexação. Motivos:
- os textos dão leituras sobre escolas nomeadas ("abaixo dos pares em todos os grupos"); os números são abertos, mas
  a leitura pronta e indexável no Google é uma exposição política que ninguém pediu;
- os nomes de arquivo e a organização da base são internos;
- é o padrão do Tutor: o `proxy.ts` já exige login em toda rota fora de `isAuthExempt`, então não há código novo de
  acesso. A página também leva `robots: noindex`.
Abrir ao público depois é só acrescentar `/fontes` às exceções, se for decidido.

### D5. Regras fixas de link (sem IA)
| Padrão no texto | Link | Quando |
|---|---|---|
| `(INEP 27230171)` | `https://edutrilha.com.br/observatorio/escola/27230171` | na **primeira** vez que a escola aparece em cada seção (`##`) |
| título `## Escola X — Maceió/AL (INEP 27230171) — ...` | linha "Ver a escola no Observatório" logo abaixo do título | uma vez, na seção da escola (incluído em 24/12, tarefa 4: o arquivo de escolas tem uma seção por escola) |
| `IBGE 2704302` (no título ou "Como ler") | `https://edutrilha.com.br/observatorio/municipio/2704302` | uma vez, no topo da página |
| link que o `.md` já tem | mantido como está | sempre |
O link vai no nome da escola (o texto antes do parêntese), não no número. Só esses formatos, que já existem na base
(158 links de escola e 14 de município nos 38 arquivos).

### D6. Endereços oficiais só de uma lista conferida
`specs/20261224-0154-fontes-rastreaveis/links-oficiais.yaml`: nome curto → URL (ex.: `ideb-resultados`,
`saeb-microdados`, `censo-escolar-resultados`, `fnde-fundeb`, `siconfi`, `lei-14113-fundeb`). Cada endereço é
conferido (resposta 200) antes de entrar. A anotação refere o **nome curto**, nunca uma URL livre; também vale um
endereço que já esteja no próprio `.md`. O script recusa nome que não está na lista (R1.3).

### D7. Quem faz a leitura crítica
O Claude Code, nesta sessão e nas próximas, arquivo por arquivo, seguindo `prompt-de-leitura.md` (na pasta da spec),
para que qualquer agente refaça igual. Não é um script com chamada de API: é leitura com julgamento, uma vez, e o
resultado é conferível no Git. Lotes por pasta, com pausa para o Thiago ver as primeiras anotações antes do resto.

## Componentes e interfaces

### Anotação: `X.anotacao.yaml`
```yaml
arquivo: maceio/2704302-maceio-escolas-municipais.md
sha256: "<hash do .md lido>"          # R2.6 e R5.1: anotação velha se o .md mudou
lido_em: 2026-12-24
titulo: "Maceió: escolas da rede municipal"   # título legível para a página
esconder:                              # trechos que são instrução para o modelo (R1.1a)
  - linha_comeca: "Uso: "              # remove a linha inteira
  - secao: "Como usar este arquivo"    # remove a seção ## inteira
fontes_oficiais:                       # R1.1c: no fim da seção indicada, "Fonte oficial: <nome>"
  - secao: "Panorama da rede municipal (Ideb 2025)"
    links: [ideb-resultados]
links_extra:                           # R1.1b: links do Observatório que não são mecânicos
  - trecho: "comparação com os pares"  # texto exato, primeira ocorrência na seção
    secao: "Como ler"
    url: "https://edutrilha.com.br/observatorio/comparar/2704302/2700300"
alertas:                               # R1.1d, R1.4: vão para alertas.md, não para a página
  - trecho: "0 de 17 atingiram a meta do Inep"
    nota: "conferir: nenhuma escola de anos finais na meta?"
```
Regras: `trecho` precisa aparecer no `.md`, senão o script avisa e ignora esse item. `url` em `links_extra` só nos
formatos do Observatório (D5 e `/comparar/<a>/<b>`, `/municipio/<ibge>/<aba>`, `/uf/27/...`).

### Script: `specs/20261224-0154-fontes-rastreaveis/gerar_fontes.py`
- `python3 gerar_fontes.py` → gera as páginas do escopo (lista fixa do piloto no topo do script).
- `python3 gerar_fontes.py --situacao` → R5.1: lista cada arquivo do escopo como `ok`, `sem anotação` ou
  `anotação velha` (sha256 diferente), sem gerar nada.
- Para cada arquivo: lê o `.md`, aplica `esconder`, aplica D5, aplica `links_extra` e `fontes_oficiais`, separa o
  "Como ler" (vira o bloco "De onde vêm estes dados", R2.2), e grava
  `web/features/edutrilha/fontes/geradas/<nome-sem-.md>.json`:
  ```json
  {"arquivo": "2704302-maceio-escolas-municipais.md", "titulo": "...", "origem": "<markdown do Como ler>",
   "corpo": "<markdown limpo e linkado>", "atualizado_em": "2026-12-22", "anotacao_velha": false}
  ```
  `atualizado_em` vem da data do último commit do `.md` (`git log -1`), estável entre execuções (R2.5).
- Grava `geradas/indice.json`: `{"<nome>.md": "<título>"}` para o front saber quais arquivos têm página (R3.2).
- Grava `specs/.../alertas.md` com os alertas de todas as anotações, agrupados por arquivo.
- Saída ordenada e sem data da execução: rodar de novo sem mudança dá os mesmos bytes.

### Tutor
- `web/app/fontes/[arquivo]/page.tsx`: página de servidor; importa o JSON (`generateStaticParams` a partir do
  índice); 404 se não existe. Mostra título, "Usado pelo parceiro do gestor", bloco "De onde vêm estes dados",
  aviso se `anotacao_velha`, o corpo com `MarkdownRenderer` (variante prose) e "Atualizado em". Links externos em
  nova aba. `metadata.robots = noindex`. Layout simples, sem o menu lateral, legível impresso.
- `fonteDaResposta.ts`: além de `{corpo, fonte}`, devolve os pedaços da linha: texto e nomes de arquivo
  (`/[\w.-]+\.md/`) que estão no índice.
- `AssistantResponse.tsx`: a linha da fonte renderiza esses pedaços; nome com página vira
  `<a href="/fontes/<nome>" target="_blank" rel="noopener">`, com o mesmo estilo discreto e sublinhado leve (R3.3).

## Propriedades de corretude
- **P1. Nada de anotação no modelo:** `publicar_bases.py` nunca publica `*.anotacao.yaml` (teste sobre a saída).
- **P2. O que é escondido não aparece:** para todo item de `esconder`, o texto não está no `corpo` gerado.
- **P3. Nenhum link inventado:** todo link do `corpo` é (a) já existente no `.md`, (b) de regra D5, (c) do formato
  do Observatório em `links_extra`, ou (d) da lista D6.
- **P4. Determinismo:** duas execuções seguidas geram arquivos idênticos.
- **P5. `.md` intocado:** o script não escreve em `conhecimento/`.
- **P6. Sem link quebrado na resposta:** só vira link o nome que está no índice; os outros ficam texto.
- **P7. Sem dado de pessoa:** o `corpo` não tem CPF (11 dígitos formatados ou não) nem os campos de aluno do banco;
  a base do gestor já não tem, e o script confere e falha se achar.

## Tratamento de erros
- `trecho` não encontrado, nome curto fora da lista D6, URL fora dos formatos: aviso no terminal e o item é ignorado;
  a página sai sem ele.
- `.md` mudou depois da anotação: gera com `anotacao_velha: true` e aviso na página (R2.6).
- Arquivo do escopo sem anotação: gera só com as regras fixas e marca como `sem anotação` na situação.
- Página pedida que não existe: 404 do Next.

## Estratégia de testes
- **Python** (`tests/` da spec ou `pytest` existente): P2, P3, P4, P5, P7, `--situacao` e anotação velha, com dois
  `.md` pequenos de exemplo.
- **Vitest**: `fonteDaResposta` reconhece nomes e liga só os do índice (P6); a página mostra título, origem e aviso de
  anotação velha.
- **Na tela**: uma resposta real do parceiro de Maceió no ambiente local, clicar na fonte, conferir a página e a
  impressão.

## Riscos e limites
- **Links do Observatório para escola fora do ar ou com código mudado:** os formatos já estão na base; a tarefa de
  conferência testa uma amostra (10 escolas, 3 municípios).
- **Custo da leitura:** cerca de 176 mil palavras no piloto; em lotes, com pausa depois do primeiro.
- **Recriar as páginas:** custo zero por script; reler com a IA só os arquivos marcados como velhos.
- **Tamanho:** cerca de 1,2 MB de JSON no piloto, carregado só no servidor e por página, não no navegador.
