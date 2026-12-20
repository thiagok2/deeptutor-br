# Base de achados e destaques: contexto para iniciar

Escrito em 2026-12-19, ao fim da sessão do Observatório (salário RAIS, cartões de comparação, telas da escola). Serve para abrir uma conversa nova sem perder o fio.

## Objetivo

Criar uma base de **achados e destaques** a partir dos dados do Observatório e dos metadados documentados em Markdown, parecida com `dw2.fa_municipio_achado` (banco `iorpbj9c-pg-dev.nees.ufal.br`, que tem MCP). O resultado final são arquivos `.md` compilados com os achados relevantes, destacando escolas e suas características.

## Formato de saída desejado (decisões do usuário)

- Município com **mais de 40 mil habitantes**: arquivo próprio.
- **Rede federal / institutos**: um arquivo por UF.
- Ainda em aberto: um arquivo por estado, ou estado por nível (médio; municípios por fundamental e infantil) com um compilado dos dados relevantes.

## O que já está documentado

- `conhecimento/catalogo.md` (tabelas e fontes) e `conhecimento/dicionario.md` (indicador, unidade, fonte, anos, cálculo, cuidados). Os dois são **gerados** de `observatorio.dicionario` por `scripts/observatorio/contexto/publicar.py` e `catalogo.py` (sis2tea-backend). Não editar à mão.
- Specs em `specs/<timestamp>-<feat>/{requirements,design,tasks}.md`. Relevantes: `20261217-0930-descoberta-de-fatores`, `20261217-1100-indicadores-do-inep`, `20261217-1700-contexto-municipal-e-confiabilidade`, `20261217-2000-observatorio-contexto-do-territorio`, `20261218-1600-salario-dos-profissionais-da-educacao`.

## Já existe uma base de achados nossa

Schema `observatorio` tem: `descoberta_achado`, `descoberta_municipio`, `descoberta_posicao`, `descoberta_selo`, `descoberta_rodada`, `descoberta_item_ausente` (vêm da spec de descoberta de fatores). **Primeiro passo:** ler essa spec e a estrutura dessas tabelas, e decidir se estendemos ou criamos outra, para não duplicar.

## Referência do NEES

`dw2.fa_municipio_achado` em `iorpbj9c-pg-dev.nees.ufal.br`. Descrever a tabela e olhar amostras: colunas, tipos de achado, redação do texto, ordenação por relevância. Confirmar o nome do MCP ao abrir a conversa (não consta nesta sessão).

## Dados para minerar (schema `observatorio`)

- `contexto_municipio`, `contexto_uf`: indicadores por município/ano (inclui RAIS: salário e vínculos de profissionais da educação).
- `comparacao_escola`, `comparacao_territorio`, `comparacao_posicao`, `comparacao_grupo`: posição da escola entre parecidas, infraestrutura, corpo técnico por 100 alunos.
- `ideb_da_instituicao`, `ideb_do_municipio`, `saeb_do_municipio`, `aprovacoes_*`, `rendimento_da_instituicao`, `censo_da_instituicao`, `instituicoes`, `municipios`, `ufs`, `redes_de_ensino`, `metas_*`.
- Acesso: local `postgresql://thiagooliveira@127.0.0.1:5432/edutrilha`; produção por MCP `edutrilha-db` (somente leitura). Credenciais nunca em texto.

## Pontos a verificar logo no início

- De onde vem a **população** (corte de 40 mil)? Conferir se há indicador de população por município em `contexto_municipio`; se não houver, carregar.
- Escopo do achado: por escola, por município, ou os dois (o do NEES é por município).
- Regras explícitas e reproduzíveis, por exemplo "entre os 10% piores do estado", "variação de mais de 3 p.p. em 3 anos".
- Público do `.md`: orientador de professores, ou conhecimento para o DeepTutor?

## Cuidados com a interpretação dos dados (aprendidos nesta sessão)

- Taxas "por 100 alunos" em território são **total ÷ total**, não média das escolas. Os cartões de alunos, professores, turmas e equipe do território são **média por escola**.
- Município com uma única escola na rede: o recorte do município é a própria escola.
- Comparação entre parecidas: grupo mínimo de 10 escolas (senão amplia para o porte vizinho; abaixo de 10, sem veredito). O tamanho do grupo varia por indicador.
- RAIS: vínculos contam no município do empregador (capitais inflam, interior some); salário é normalizado para 40h; valores nominais, com versão corrigida pelo IPCA; 2026 na origem é cópia de 2025.
- Valor de achado deve citar a fonte e o ano, e carregar o aviso do dicionário quando houver "cuidado".

## Convenções do projeto

- Desenvolvimento por spec, com portões de aprovação; teste local antes de produção; produção só com confirmação explícita.
- Commit só quando o usuário confirmar; mensagem de uma linha, estilo conventional commits, sem linha de atribuição.
- Português do Brasil.
