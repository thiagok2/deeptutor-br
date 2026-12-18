# Design

## Dados
Leitura de `observatorio.contexto_municipio` (11,8 milhões de linhas, 2015–2030), `contexto_uf` e `dicionario`, já em produção.
Nada novo a carregar. O backend só lê (conexão própria somente leitura) e o isolamento do módulo (`isolamento.test.ts`, e o teste
de que o módulo não importa `app.*`) continua valendo. A tabela é grande: toda consulta filtra por `codigo_ibge` (chave primária
começa por ele) e pelos indicadores da aba; nunca varre a tabela.

## Configuração única das seções
Partir de `scripts/observatorio/contexto/segmentos.py` (área, grupo e fonte de cada indicador; o catálogo sai dele). Para a API,
mover para `app/observatorio/contexto_abas.py` e fazer o script importar de lá. Acrescentar por seção: lista de indicadores
(ordem), tipo de gráfico (série, barras por faixa, composição, número único) e o aviso do R8, quando houver.

Seções por aba (grupos do catálogo, com a quantidade de indicadores):
- **Rede e profissionais**: Matrículas, escolas e turmas (122) em blocos por etapa e rede; Tempo integral (80); Formação e vínculo dos docentes (108).
  Muitos indicadores têm o padrão `<medida>_<etapa>_<rede>`: a configuração gera o seletor de **etapa** e de **rede** em vez de listar um a um.
- **Demografia**: População e território (49); Escolaridade e frequência (58); Renda, pobreza e programas (23); Domicílios e deslocamento (21).
- **Financiamento**: Despesa e gasto por aluno (13); Limites legais (2); VAAR (7).
- **Resultados** (2ª entrega): Crianças alfabetizadas (4); Distorção idade-série (12), ao lado do Ideb e do rendimento que já existem.

Teste: todo indicador configurado existe no dicionário e tem valor para ao menos um município de AL; todo indicador do catálogo cai
em alguma seção ou numa lista explícita de "só base".

## API (somente leitura)
- `GET /observatorio/v1/contexto/{codigo_ibge}?aba=<rede|demografia|financiamento>` → seções e indicadores da aba com série
  por ano, estado e Brasil no mesmo formato, descrição do dicionário e `situacao` por ponto (`ok`, `sem_dado`, `suprimido`, `sem_declaracao`).
- `GET /observatorio/v1/contexto/uf/{sigla}?aba=...` → o mesmo para a UF, com Brasil.
Um pedido por aba, cache curto, resposta só com os indicadores configurados (nunca a tabela inteira). Sem listas de municípios ordenadas.

## Frontend
`Explorar.tsx` ganha navegação por abas (rotas filhas `demografia`, `financiamento`, `rede`, `resultados`; a atual vira `resultados`).
Páginas novas em `src/observatorio/paginas/` (`Demografia.tsx`, `Financiamento.tsx`, `RedeEProfissionais.tsx`), reaproveitando
`graficos.tsx` (`Historico`) e `ui.tsx` (`Cartao`, `Tile`, `Comparado`, `Aviso`). Botão de informação alimentado pelo dicionário
em vez de `glossario.ts` fixo. Atalhos de seção no topo da aba (rolagem), seletor de etapa e rede na aba Rede. Gasto por aluno:
componente próprio (R9).

## Cuidados
- Dinheiro sempre com o ano e "sem correção"; quando houver campo corrigido, o seletor alterna.
- Os avisos do R8 ficam junto do número.
- Peso: série de até 7 anos por indicador; carregar a aba sob demanda, não todas de uma vez.

## Testes
Contas e regras que erram em silêncio: série com ano faltando não vira zero; comparação com estado usa `contexto_uf`; configuração só aponta
para indicador existente; sem ordenação de municípios na resposta; resposta de uma aba cabe em poucos KB (limite no teste).
