# Design: fluxo de dados do especialista

> Rascunho (10/12/2026). Decisão do Thiago: o **resumo das turmas é carregado antes** (a professora tem poucas turmas). O resto é consultado sob demanda.

## Princípios

1. O Tutor só lê o que a professora já pode ver pedagogicamente no EduTrilha. A fronteira é feita no EduTrilha (views `tutor_leitura`), nunca por pedido ao modelo.
2. Identidade e escopo vêm da **sessão**, no servidor. O modelo nunca informa o id da professora.
3. Somente leitura. Se o EduTrilha cair, usa o último dado em cache, diz a idade dele e avisa.

## Carregado ao abrir a conversa (cache de 10 min, reserva de 24 h)

- Ficha da professora (escola, formação, componentes).
- **Resumo das turmas**: turma, escola, estação do grupo, nº de alunos.

## Consultado na hora (ferramentas fechadas, só leitura)

| Ferramenta | Quando | Origem |
|---|---|---|
| `pei_pedagogico(aluno)` | a professora escolhe um aluno; nunca em lote | view `tutor_leitura.pei_pedagogico` (pedido 12) |
| `historico_da_estacao(turma)` | ao montar o próximo encontro | caderno de encontros do Tutor + atividades aplicadas (pedido 13) |

## Caderno de encontros (Tutor)

Por turma e estação: sequência, encontro, folhas geradas, o que a professora aprovou ou descartou. Sem dado protegido. Permite retomar ("no encontro 2 vocês fizeram frações") e não repetir atividade.

## Fora do escopo agora

Atividade individual por aluno com estação do aluno (depende da integração de alunos e diagnósticos).
