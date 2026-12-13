# Design: banco de questões do Tutor

> Versão 0.1 (13/12/2026), para aprovação. Requisitos: `requirements.md` v0.2.

## 1. Visão
Sementes do EduTrilha (`trilhas.itens`) → **multiplicador** do Tutor (variantes com portão de qualidade) → banco `tutor.questoes` (Postgres do EduTrilha) → o **especialista** monta o mini-simulado e a atividade com itens do banco → **folha** impressa (aluno e professor). O mesmo registro alimenta, no futuro, o quiz do Tutor.

## 2. Identificadores (R1)
- Semente do EduTrilha: o próprio código (`MT9-3FA2C1`).
- Variante: `T-` + código da semente + `-` + número (`T-MT9-3FA2C1-3`). Estável e legível, diz de onde veio.
- Item novo sem semente: `T-MT9-N-` + 4 caracteres (`T-MT9-N-7K2Q`).
- Todo enunciado impresso ou exibido começa com `[ID]`. O id é a chave; o texto não precisa repetir a regra.

## 3. Tabela `tutor.questoes` (R2, R3)
| Coluna | Para quê |
|---|---|
| `id` (texto, PK) | o identificador acima |
| `origem` | `EDUTRILHA`, `TUTOR_VARIANTE`, `TUTOR_NOVO` |
| `semente_id` | código da semente (variante) |
| `item_edutrilha_id` (uuid, nulo) | `trilhas.itens.id`, para a sincronia |
| `componente`, `ano_avaliado` | `MT`/`LP`, `9º ano` |
| `descritor_codigo`, `nivel`, `bloom` | o norte pedagógico (mantidos nas variantes) |
| `texto_base`, `enunciado`, `alternativas` (jsonb), `gabarito`, `nota_pedagogica` | o item |
| `figura_svg`, `figura_descricao` | figura (R9) |
| `situacao_revisao` | `IMPORTADO`, `GERADO_IA`, `REVISADO_IA`, `REVISADO_PESSOA`, `APOSENTADO`; por ora entra `REVISADO_IA` |
| `revisor_id`, `revisado_em` | quando houver pessoa |
| `portao` (jsonb) | resultado da conferência: gabarito, distratores, nível, cópia |
| `usos` | quantas vezes entrou em folha (para não repetir na estação) |
| `criado_em`, `atualizado_em`, `removido_em` | rastro |
Ligação de uso: `tutor.questoes_usadas (questao_id, turma_id, estacao, oficina, usado_em)` para o "sem repetir na estação". **Sem dado de aluno.**

### Cadernos (impressão e, depois, resolução)
- `tutor.cadernos (id, titulo, professor_id, turma_id?, componente?, ano_avaliado?, criado_em, atualizado_em, removido_em)`: conjunto que o professor monta e imprime.
- `tutor.cadernos_questoes (caderno_id, questao_id, ordem)`: a mesma questão pode estar em vários cadernos de vários professores.
- Impressão parte do caderno: **folha do aluno** (sem gabarito) e **folha do professor** (gabarito, nota pedagógica, `[ID]`). O especialista também monta o caderno pelo chat.
- `bloom` restrito a LEMBRAR, ENTENDER, APLICAR, ANALISAR, AVALIAR, CRIAR.
- Fase seguinte: `tutor.respostas` (professor e depois aluno respondem no sistema); dado de aluno, desenho só após conversa.

## 4. Multiplicador (R4)
Entrada: uma semente. Saída: até 5 variantes. Passos, **um item por vez** (laço enxuto, aproveitando o esquema de questão do DeepTutor):
1. **Gerar** a variante: muda contexto, números e texto-base; **mantém descritor, nível e Bloom**; **reescreve os distratores** para cada erro típico da nota pedagógica da semente continuar representado.
2. **Portão de qualidade** (nesta ordem; reprova → descarta, sem reaproveitar):
   - esquema válido (enunciado, 4 ou 5 alternativas, uma única correta);
   - **gabarito conferido por segunda passada independente** (MT: refazer a conta/expressão; LP: apontar a evidência no texto-base);
   - distratores plausíveis e distintos, nenhum também correto;
   - **mesmo descritor, nível e Bloom** da semente;
   - **não é cópia** da semente nem de variante já aceita (similaridade);
   - texto adequado ao 9º ano; sem dado pessoal.
3. Gravar as aprovadas; **parar quando chegar a 5 ou esgotar as tentativas** (limite de tentativas por semente, ex. 10). Menos de 5 é aceito e fica registrado (taxa de aprovação por semente).
Execução em **lote assíncrono**, com orçamento de custo, retomável, e com **amostra para revisão de pessoa** (a estrutura de revisão fica pronta).

## 5. Uso pelo especialista (R5, R6)
- Nova ferramenta do parceiro, `banco_questoes`, com as ações: `buscar` (componente, ano, descritor(es), nível(is), Bloom, quantidade, **excluir usados na estação**), `ver` (um id) e `marcar_uso`.
- A alma passa a mandar: **mini-simulado com itens do banco** (e os ids), completar com variantes geradas na hora só se faltar item, e **nunca inventar item quando há semente**.
- A folha do aluno e a do professor saem com `[ID]` em cada item; a do professor traz gabarito, **nota pedagógica** e **situação de revisão**. A impressão atual (botões) continua; o texto da resposta já vem em Markdown. **Figuras SVG**: a impressão precisa renderizá-las (tarefa própria).
- A ferramenta só entrega gabarito e nota pedagógica **ao especialista**, e a folha do aluno **não os leva** (R8).

## 6. Acesso ao banco (decisão 8)
Hoje o `tutor_app` só tem `SELECT` nas views `tutor_leitura.*`; o esquema `tutor` existe vazio. Pedido ao EduTrilha (SQL em `tutor_questoes.sql`):
- `GRANT USAGE, CREATE ON SCHEMA tutor`, e `ALL` nas tabelas do esquema `tutor`;
- `GRANT SELECT` em `trilhas.itens`, `trilhas.descritores` e `pedagogico.peis_do_estudante` (PEI).
**Risco consciente:** conceder `SELECT` em tabelas cruas amplia o que o Tutor poderia ler se o código errasse. Mitigações: concessão **por coluna** em `trilhas.itens` (sem `autor_id`, `revisor_id`), nenhuma concessão em `laudos_do_estudante` e correlatas, e o código só consulta o que está nas listas permitidas.

## 7. Teste antes de construir (spike)
3 sementes de MT e 3 de LP (níveis diferentes, uma com figura), 5 variantes cada, com o portão. Medir: **custo por item aprovado, tempo, taxa de aprovação por motivo de reprova, acerto do gabarito** (conferido por mim e por pessoa). Decide se o laço enxuto basta ou se vale reaproveitar mais do gerador do DeepTutor.

## 8. Fora desta fase
Aluno resolvendo no Tutor (quiz), revisão por pessoa na tela, calibragem estatística dos itens do Tutor, outros anos.
