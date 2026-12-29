# Requisitos: caderno de questões do banco nos anos leves

Status: aprovado pelo Thiago em 28/12/2026, com as propostas das três perguntas (ver Respostas).

## Problema

Quando o professor pede questões ao especialista ("faça 10 questões", "monte um simulado"), o Tutor monta um caderno com
questões do banco (`banco_questoes/pedido.py`) e o põe no contexto do parceiro. Isso só acontece no 5º e no 9º ano:
- a montagem pede uma **estação** escolhida (`selecao.tem_estacao`), e os anos leves não têm estação (a seleção é só
  turma + componente, spec 20261227-1700, D3);
- as faixas de nível (`BANDAS`) existem só para "5º ano" e "9º ano".

Nos anos leves (3º, 4º, 6º, 7º e 8º), o parceiro tem a ferramenta `banco_questoes` e a alma manda usá-la (`buscar` e
`montar_caderno`), e recebe a quinzena da vez com os códigos das questões. Mas o uso do banco **depende de o modelo chamar
a ferramenta**: quando não chama, ele escreve questões próprias, que não passaram pelo portão nem pela resolução cega e
não têm `[ID]` para o acompanhamento. No 5º e no 9º, o servidor entrega o caderno pronto antes da resposta, e o modelo só
cola as folhas. (Correção de 28/12: a primeira versão deste texto dizia que o parceiro leve não usava o banco.)

Agora o banco dos anos leves está completo (spec 20261228-1400): toda habilidade tem 8 questões distintas (5 fora das
quinzenas), nos 3 níveis, em produção (2 051 questões nos anos leves).

## Glossário

- **Caderno:** lista de questões do banco que o Tutor escolhe e põe no contexto do parceiro, com ids, para imprimir,
  aplicar e acompanhar (o mesmo caderno do 5º e do 9º).
- **Nível do ano leve:** 1 "Precisa de apoio", 2 "No caminho", 3 "Avançando" (gravado em `tutor.questoes.nivel`).
- **Habilidade da quinzena:** a habilidade BNCC da quinzena da vez da turma (`quinzena/dados/<comp>-<n>ano.json`).

## Requisitos

### R1. Caderno do banco nos anos leves

**User story:** Como professor do 3º, 4º, 6º, 7º ou 8º ano, eu quero que, ao pedir questões, o especialista use as questões
revisadas do banco, para aplicar à turma questões já conferidas e acompanhar os resultados.

1. WHEN o professor de uma turma de ano leve, com o componente escolhido, pede questões (o mesmo reconhecimento de pedido
   do 5º e do 9º), THE Tutor SHALL montar um caderno só com questões do banco do ano e do componente da turma.
2. THE caderno SHALL ter a quantidade pedida (padrão e máximo iguais aos do 5º e do 9º), sem duas questões de texto igual.
3. WHEN a turma está sem componente escolhido, THE Tutor SHALL seguir como hoje (sem caderno).
4. THE 5º e o 9º ano SHALL continuar exatamente como estão.

### R2. Quais habilidades

1. WHEN a mensagem cita códigos de habilidade (ex.: EF07MA13), THE caderno SHALL usar só essas habilidades.
2. WHEN a mensagem não cita habilidade, THE caderno SHALL usar a habilidade da quinzena da vez.
3. IF a habilidade escolhida não tem questões suficientes, THEN THE caderno SHALL completar com as habilidades das
   quinzenas vizinhas (anterior e seguinte), e dizer isso ao professor.

### R3. Quais níveis

1. WHEN a mensagem não fala de nível, THE caderno SHALL misturar os 3 níveis, do mais simples ao mais difícil (proposta:
   a mesma divisão 3/3/2 da meta, ajustada à quantidade).
2. WHEN a mensagem pede um nível ("para quem precisa de apoio", "mais difíceis", "avançando"), THE caderno SHALL usar só
   esse nível.
3. THE caderno SHALL mostrar o nível de cada questão com o nome do ano leve, não o número.

### R4. Uso do caderno pelo parceiro

1. THE parceiro do ano leve SHALL apresentar as questões do caderno como estão (enunciado, alternativas, figura e
   gabarito no fim), sem inventar outras no lugar.
2. WHEN o professor pede mais questões do que o banco tem para aquela escolha, THE parceiro SHALL dizer quantas vieram do
   banco e oferecer completar com questões novas, avisando que não são revisadas.
3. THE folhas para imprimir (`folhas_do_banco`) SHALL funcionar com os ids dos anos leves.

### R5. Sem custo novo e sem mudança de dados

1. THE montagem SHALL usar só o banco (sem chamada de API além do que o pedido do 5º e do 9º já faz).
2. THE Tutor SHALL não mudar esquema de banco nem questões.

## Respostas (Thiago, 28/12/2026)

1. Nível padrão: misturar os 3 níveis (R3.1).
2. Habilidade padrão: a da quinzena da vez, com as vizinhas para completar (R2.2, R2.3).
3. 1º e 2º ano ficam fora (sem questões).

## Fora do escopo

- Estações para os anos leves.
- Questões novas no banco (a cobertura está completa pela spec 20261228-1400).
