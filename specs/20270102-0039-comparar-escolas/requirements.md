# Comparar escolas: requisitos

> Status: aprovado pelo Thiago em 02/01/2027 ("quero fazer logo isso para fazer o deploy"), implementado no mesmo dia. Nasceu da spec
> [20270102-0013-regioes-das-escolas-de-maceio](../20270102-0013-regioes-das-escolas-de-maceio/requirements.md) (R5.6).

## Pedido do Thiago (02/01/2027)

"vamos criar uma alternativa de comparar escolas, assim como comparamos municípios"

## O que existe hoje

- **Comparar municípios** (spec 20261222-1055): `/observatorio/comparar/:a/:b`, `Comparar.tsx` + `comparar.py`.
  Cabeçalho com uma cor por município, destaques, linhas em espelho por bloco (o valor de cada lado e, no maior, ▲ com a
  diferença, sem cor de bom ou ruim), "mais indicadores" no fim, botão "Comparar" com modal de busca.
- **Página da escola** (`Escola.tsx`, `GET /instituicoes/{inep}`): Ideb e histórico, "o que puxou o Ideb", a escola
  "entre as parecidas" (mediana de escolas do mesmo porte, rede e nível socioeconômico, na UF e no Brasil), Censo ao
  longo dos anos, PDDE.
- Por escola, no banco: Ideb, Saeb (matemática e português), aprovação, alunos, turmas, professores, alunos por turma e
  por professor, infraestrutura (básica, pedagógica, tecnologia, esporte, acessibilidade), técnicos por 100 alunos,
  nível socioeconômico (INSE), formação adequada, regularidade docente, distorção idade-série, complexidade de gestão,
  PDDE (`observatorio.comparacao_escola`, `ideb_da_instituicao`, `censo_da_instituicao`).
- A busca do Observatório (`GET /busca`) já acha escolas pelo nome.

## R1. Página de comparação de duas escolas

1. Endereço próprio, que dá para compartilhar: `/observatorio/comparar-escolas/:a/:b` (códigos INEP).
2. Mesmo jeito de ler da comparação de municípios: cabeçalho com uma cor por escola (nome, rede, município, bairro e
   região quando houver, etapas, alunos), destaques, linhas em espelho por bloco, sem cor de bom ou ruim; o ▲ marca
   quem tem o número maior e a diferença.
3. Blocos:
   - **Resultado**: Ideb anos iniciais e finais (com meta e se atingiu), Saeb de matemática e português, aprovação.
   - **Trajetória**: distorção idade-série, evolução do Ideb desde a edição comum mais antiga.
   - **Turmas e professores**: alunos, alunos por turma, alunos por professor, formação adequada, regularidade docente.
   - **Condições**: nível socioeconômico, infraestrutura (os cinco índices), técnicos e apoio pedagógico por 100
     alunos, complexidade de gestão.
   - **Dinheiro**: PDDE recebido no último ano, total e por aluno.
4. Indicador que uma das escolas não tem aparece como "sem dado", com o motivo quando se sabe (ex.: "não oferece anos
   finais", "Ideb não divulgado").

## R2. Comparação justa

1. No topo, uma linha que diz se as duas atendem público parecido: mesmo nível socioeconômico (ou a diferença de
   níveis), mesmo porte, mesmas etapas, mesma rede.
2. Quando o público é bem diferente (2 níveis ou mais de INSE, ou etapas sem nada em comum), um aviso curto de que a
   diferença de resultado pode vir do público e não da escola.
3. Ao lado de cada escola, a mediana das parecidas (o grupo que a página da escola já usa), para mostrar se a diferença
   entre as duas é grande ou pequena perto do normal.

## R3. Como chegar na comparação

1. Página da escola: botão "Comparar" abre um modal com a busca de escolas e sugestões prontas:
   - escolas da mesma região (em município com regiões, spec 20270102-0013);
   - escolas da mesma rede no mesmo município com o mesmo porte e nível socioeconômico;
   - a escola de maior Ideb entre as parecidas da UF.
2. Na lista "escolas da mesma região" da página da escola, cada linha tem "Comparar com esta".
3. Na página da comparação, dá para trocar qualquer um dos lados sem voltar.

## R4. Para o Tutor

1. A comparação tem a mesma fonte dos números da página da escola; nada de número novo só na comparação.
2. O parceiro gestor pode indicar o link da comparação quando a pergunta for "a escola X está melhor que a Y?".

## Fora

- Comparar 3 ou mais escolas ao mesmo tempo.
- Ranking de escolas.
- Comparar escola com município (já existe a mediana do município na página da escola).
- Dados de aluno: só indicadores públicos por escola.
