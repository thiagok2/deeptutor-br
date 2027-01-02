# Comparar escolas: design

> Status: escrito junto com a implementação em 02/01/2027, a pedido do Thiago (entrar no mesmo deploy da spec 20270102-0013).

## 1. Sem número novo (R4.1)

Cada lado da comparação lê a rota da página da escola, `GET /instituicoes/{inep}` (mesma chave `chaves.escola`, mesmo
cache). Os blocos montam as linhas a partir de `serie` (Ideb, Saeb, rendimento, meta), `retrato.escola` (nível
socioeconômico, formação, permanência, distorção, infraestrutura por grupo, técnicos, complexidade), `historico`
(alunos por turma e por professor, índice de infraestrutura), `parecidas` (porte, etapas e mediana das parecidas) e
`pdde`. A mediana das parecidas é a do recorte "estado, mesmo nível socioeconômico" e, sem ele, "estado".

## 2. Backend: só as sugestões (R3.1)

`GET /instituicoes/{inep}/sugestoes-para-comparar` (`app/observatorio/comparar_escolas.py`), três listas curtas:
- `mesma_regiao` (até 6): escolas em funcionamento da mesma região (colunas da spec 20270102-0013), as de público mais
  parecido primeiro (diferença de nível socioeconômico, depois de alunos);
- `parecidas_no_municipio` (até 6): mesma rede, município, porte e nível socioeconômico;
- `referencia_na_uf`: entre as parecidas do estado (rede, porte e nível), a do percentil 90 do Ideb na etapa principal,
  com o tamanho do grupo. Não é o máximo: em AL o máximo das municipais de porte 3, nível IV é um Ideb 10,0 com Saeb de
  matemática 346 no 5º ano, caso fora da curva que não serve de referência.

## 3. Frontend

- `CompararEscolas.tsx`: `ComparacaoDeEscolas` (rota `comparar-escolas/:a/:b`) e `BotaoCompararEscola` + modal (busca do
  `/busca` e as sugestões; cada opção é link direto para a comparação). Reusa `Espelho`, `Marca`, `COR_A`, `COR_B` de
  `Comparar.tsx`.
- Blocos: Resultado (Ideb AI e AF com meta, Saeb 5º e 9º, aprovação do Ideb; gráfico do Ideb das duas), Trajetória
  (quanto o Ideb mudou desde a primeira edição que as duas têm; distorção), Turmas e professores, Condições, Dinheiro
  (PDDE do último ano e por aluno). Linha sem dado nas duas some; sem dado numa só: "sem dado" ou o motivo
  ("sem anos finais no Ideb", "Ideb não divulgado").
- Comparação justa (R2): linha "Público" com nível socioeconômico, porte, etapas em comum e rede; aviso quando são 2
  níveis ou mais de diferença ou nenhuma etapa em comum.
- Entradas: botão "Comparar" ao lado do nome na página da escola; "Comparar" em cada linha de "Escolas da mesma região"
  (`NaRegiao.tsx`); na comparação, "Inverter", "Trocar a primeira" e "Trocar a segunda".
