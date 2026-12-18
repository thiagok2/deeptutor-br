# Design

## Dados
Leitura de `observatorio.contexto_municipio`, `observatorio.contexto_uf` e `observatorio.dicionario`, que já existem.
Nada novo a carregar. O backend só lê (o esquema `observatorio` é de leitura para a API), e o isolamento do módulo
(`isolamento.test.ts`) continua valendo.

## Configuração única dos grupos
Partir de `scripts/observatorio/contexto/segmentos.py` (já existe: área, grupo e fonte de cada indicador; o catálogo
`conhecimento/catalogo.md` sai dele). Para a API, mover para `app/observatorio/contexto_eixos.py` e fazer o script importar de lá. Acrescentar: lista de eixos, grupos e, em cada grupo, os
indicadores com a ordem e o tipo de gráfico (série, barras por faixa, composição).
Exemplo de grupo: Demografia → "Crianças e jovens em idade escolar" → populacao_faixa_0_a_3_anos … 18_a_24_anos,
nascidos_vivos (série), frequencia_escolar_* (barras por faixa). O gerador de `.md` lê o mesmo arquivo.
Teste: todo indicador configurado existe no dicionário e tem valor para ao menos um município de AL.

## API (somente leitura)
- `GET /observatorio/v1/contexto/{codigo_ibge}` → eixos, grupos e indicadores do município com série; estado e Brasil
  no mesmo formato; descrição do dicionário; `situacao` por ponto (`ok`, `sem_dado`, `suprimido`).
- `GET /observatorio/v1/contexto/uf/{sigla}` → o mesmo, para a UF (e BR).
Um pedido por tela, cache curto; resposta pequena (só indicadores configurados).

## Frontend
Novas páginas em `src/observatorio/paginas/` (`Demografia.tsx`, `Financiamento.tsx`), reaproveitando `graficos.tsx` e
`ui.tsx`. Botão de informação reaproveita o glossário atual, alimentado pelo dicionário. Gasto por aluno: componente
próprio que mostra a medida em destaque e as outras explicadas (decisão 3).

## Cuidados
- Dinheiro sempre com o rótulo de ano e "sem correção"; quando houver campo corrigido, o seletor alterna os dois.
- Alfabetização: no município é a rede municipal, na UF a rede pública; o aviso do dicionário aparece junto.
- Percentuais de pequenos grupos (por cor, em município pequeno) mostram aviso de oscilação.

## Testes
Contas e regras que erram em silêncio: série com ano faltando não vira zero, comparação com estado usa contexto_uf,
configuração só aponta para indicador existente, sem ordenação de municípios na resposta.
