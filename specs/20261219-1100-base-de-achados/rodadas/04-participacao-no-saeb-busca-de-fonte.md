# Rodada 04: onde achar a participação no Saeb

Data: 19/12/2026. Pergunta que ficou da rodada 02: os municípios com salto avaliaram menos alunos?

## O que se procurou
- **Banco local (todos os schemas):** nenhuma coluna de participação ou alunos avaliados do Saeb. Só existe `alfabetizacao_participacao_percentual` (Criança Alfabetizada, 2º ano; 2023 e 2025).
- **Planilha do Ideb 2025 que já temos** (`ideb2025/divulgacao_anos_iniciais_municipios_2025.xlsx`): não traz participação, mas tem **marcas nas notas de rodapé**:
  - `(**)`: média calculada com participação do Saeb inferior a 50% por extravio de provas.
  - `ND***`: município com pelo menos 20% do material extraviado, sem divulgação.
  - `ND`: número de participantes insuficiente para divulgar.
- **Conferência da marca `(**)` em Alagoas:** 10 linhas com a marca no Brasil, **nenhuma em Alagoas**. Logo, o Inep não sinalizou participação baixa por extravio em nenhum município alagoano nesta edição (a planilha não diz nada sobre participação de 50% a 100%).
- **Inep na internet:** página de resultados do Saeb carrega por JavaScript e não expôs arquivo de participação; busca não achou planilha pública de participação por município. A página de microdados do Saeb (`gov.br/inep/.../microdados/saeb`) não foi aberta e é o caminho provável (microdados de alunos, de onde se calcularia presentes por município; arquivos grandes).
- **Regras de divulgação** (de fontes secundárias, não conferidas no Inep): desde 2021, exige-se participação mínima do município e da escola; em 2025, pelo menos 10 estudantes presentes na etapa. Pesquisadores também apontam que as médias municipais de 2023 podem se referir só a escolas urbanas. **Essa última afirmação não foi confirmada e, se verdadeira, afeta todos os municípios com muita escola rural.**

## Conclusão
- O que dá para afirmar: o Inep **divulgou** o resultado desses municípios, o que pressupõe participação mínima, e não os marcou com a ressalva de extravio.
- O que não dá para afirmar: que a participação foi alta e estável. Isso só sai dos microdados.

## Pendências (ordem de utilidade)
1. Abrir a página de microdados do Saeb e ver se há arquivo de participação por município ou escola; se só houver microdados de alunos, decidir com você se vale baixar (tamanho e tempo).
2. Verificar se as médias municipais do Saeb 2023 cobrem só escola urbana (comparar com o Ideb por escola, que já temos, somando as escolas urbanas e rurais de um município).
3. Carregar as marcas `**` e `ND` da planilha para a base (hoje `motivo_sem_divulgacao` vem vazio nos municípios de AL, e a marca pode ser aviso útil nos outros estados).
