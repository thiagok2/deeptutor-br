# Pedidos do Tutor à equipe do EduTrilha (lista única)

> Rascunho de 10/12/2026 para o Thiago encaminhar. **Este é o documento único dos pedidos**: toda nova necessidade do Tutor em relação ao EduTrilha entra aqui, na tabela abaixo. O SQL é **proposta**: foi escrito contra as colunas reais do banco (consulta somente leitura), mas **não foi executado**. Cabe à equipe do EduTrilha revisar, ajustar e aplicar.

> **SQL pronto para aplicar (pedidos 1 e 2):** [`views_tutor_leitura.sql`](../20261210-1200-ficha-do-professor/views_tutor_leitura.sql), gerado das mesmas consultas que o Tutor executa e coberto por teste. O bloco de SQL mais abaixo é o rascunho histórico; vale o arquivo.

## Índice de pedidos

| # | Pedido | Para quê (spec) | Prioridade | Estado |
|---|---|---|---|---|
| 1 | Papel `tutor_app`, esquema `tutor`, esquema `tutor_leitura` com views | ficha, cota no banco ([ficha](../20261210-1200-ficha-do-professor/design.md), [cota](../20261210-1130-cota-de-uso/design.md)) | Bloqueia a Ficha | SQL pronto |
| 2 | Escola **e rede** do professor na view (`escola_nome`, `rede_nome`) | cabeçalho, saudação e tela de usuários ([identidade](../20261210-1530-identidade-e-boas-vindas/requirements.md) Req. 1 e 5) | Bloqueia a Ficha | SQL pronto |
| 3 | **Entrada única**: abrir o EduTrilha já logado a partir do Tutor | link do rodapé ([identidade](../20261210-1530-identidade-e-boas-vindas/requirements.md) Req. 4) | Desejável | a pedir |
| 4 | Campo de **formação** do professor | ficha, tom das respostas | Importante | a decidir |
| 5 | Ligação **habilidade ↔ faixa de estação** | sugestão de conteúdo na saudação | Importante | a decidir |
| 6 | View com **id e nome dos alunos** (só para a máscara e a tela) | máscara reversível da ficha | Importante | coberto pelo pedido 15 (`turma_estudantes`) |
| 7 | Estações: **rodada vigente** x histórico; linhas repetidas do 9º ano | ficha, saudação | Importante | a confirmar |
| 8 | **Conteúdos por etapa** (para sugerir atividades na saudação) | saudação com turma e conteúdo ([identidade](../20261210-1530-identidade-e-boas-vindas/requirements.md) Req. 2) | Desejável | a perguntar |
| 9 | **Lista de recursos do EduTrilha** mantida por vocês (texto/JSON) | tooltip do link no rodapé | Desejável | a pedir |
| 10 | Operação do banco: TLS, cópia de segurança, quem mantém o servidor | produção | Importante | a perguntar |
| 11 | Infra do Tutor: recuperar acesso ao Oracle Cloud e **liberar TCP 80** (certificado Let's Encrypt) | HTTPS confiável ([registro de falhas](registro-de-falhas.md)) | Importante | a resolver |
| 12 | View **"PEI pedagógico"** por aluno: objetivos, estratégias (comunicação, rotina, sensorial), avaliação adaptada, materiais, o que evitar, data da revisão. **Sem** laudo, CID, saúde, anamnese nem texto livre clínico | o Tutor se adapta ao PEI ([especialistas](../20261210-1700-especialistas/requirements.md), Req. PEI) | Importante | a pedir (spec 052) |
| 13 | ~~Atividades aplicadas por turma e estação~~ | **Retirado** (10/12/2026): o EduTrilha ainda não é usado de fato (aulas e atividades do banco são carga de teste, criadas em 3 dias). O histórico fica no caderno de encontros do Tutor | n/a | Retirado |
| 14 | Views **`estacao_resultados`** (aluno por estação com proficiência, nível, acertos e acertos por descritor, **sem nome**) e **`descritores`** (texto) | contexto da conversa: ao escolher a estação, o Edu conhece a avaliação de cada aluno ([contexto](../20261211-1000-contexto-da-conversa/design.md) §2) | Bloqueia a produção da frente | SQL pronto ([`views_estacao.sql`](../20261211-1000-contexto-da-conversa/views_estacao.sql)); testado só por leitura no desenvolvimento |
| 15 | Views da **página da turma**: `turma_detalhes`, `turma_estudantes` (só nome de exibição; nome social respeitado; sem CPF, nascimento, matrícula, laudo ou tags), `estacao_objetivos` (texto oficial dos níveis da faixa) e `turma_periodos` (período letivo: turma, escola com períodos, rede, base). **Atende também o pedido 6** (nomes dos alunos). Peço confirmar a regra do período letivo | página da turma ([contexto](../20261211-1000-contexto-da-conversa/design.md) §10) | Bloqueia a produção da frente | SQL pronto ([`views_turma.sql`](../20261211-1000-contexto-da-conversa/views_turma.sql)); testado só por leitura no desenvolvimento |
| 16 | **Liberar o `tutor_app`** (leitura em `identidade`, `pedagogico`, `trilhas`, `tutor_leitura`, inclusive tabelas futuras; escrita só no esquema `tutor`), para o Tutor ler direto o histórico de avaliações do aluno, o PEI e o que mais precisar, sem pedido novo a cada tela. Hoje `tutor_app` lê 6 de 26 tabelas de `trilhas` e **nenhuma** de `pedagogico` e `identidade`. **Peço também** definir se resultado `EM_CONFERENCIA` pode ser mostrado ao professor | página do aluno ([página da estação](../20261214-1830-pagina-da-estacao/requirements.md), Req. 10) e PEI do aluno | Bloqueia a produção da frente | SQL pronto ([`liberar_tutor_app.sql`](../20261214-1830-pagina-da-estacao/liberar_tutor_app.sql)); quem tem acesso admin executa |

Como ler: **Bloqueia** = sem isso a frente não sai; **Importante** = melhora muito e tem alternativa provisória; **Desejável** = pode esperar.

## Contexto

O EduTrilha Tutor (assistente do professor) precisa **ler** dados escolares do
professor logado e **gravar** seus próprios dados (cota de uso, auditoria) no
mesmo Postgres. Decisão do Thiago (10/12/2026): acesso direto ao banco, em vez
de uma API. Em troca, pedimos que o contato seja por um **contrato estreito**,
para o EduTrilha poder mudar suas tabelas sem quebrar o Tutor.

## O que pedimos

1. **Papel `tutor_app`** (login, sem superusuário, sem `CREATEDB`/`CREATEROLE`), com TLS obrigatório. A credencial de superusuário que existe hoje no `.env` de desenvolvimento **não** deve ser usada pelo Tutor em produção.
2. **Esquema `tutor`**, dono `tutor_app`. As migrações do Alembic do EduTrilha devem **ignorar** esse esquema (`include_object`/`include_schemas`); as migrações do Tutor ficam no repositório do Tutor, com tabela de versão própria (`tutor.alembic_version`).
3. **Esquema `tutor_leitura`** com **views de contrato**, só leitura, mantidas pelo EduTrilha. O papel `tutor_app` **não** tem acesso às tabelas cruas.
4. **Nada em `ia.*`.** O Tutor **não** escreve nem depende das tabelas `ia.*` (agentes, gateways, cotas, execuções): elas podem mudar sem aviso. Tudo do Tutor (cota, uso, auditoria) fica no esquema `tutor`. Se a rede quiser enxergar o uso do Tutor, o EduTrilha cria **uma view sua** em cima de `tutor.uso_resumo`, quando e como quiser.
5. Decisões de dados: **formação** do professor (campo novo ou usar `cargo`/`especialidade`/`tags`), e a ligação **habilidade ↔ faixa de estação**.

## Rascunho do SQL

```sql
-- 1) papel e esquemas
CREATE ROLE tutor_app LOGIN PASSWORD '<definir fora do repositório>' NOSUPERUSER NOCREATEDB NOCREATEROLE;
CREATE SCHEMA tutor AUTHORIZATION tutor_app;
CREATE SCHEMA tutor_leitura;
GRANT USAGE ON SCHEMA tutor_leitura TO tutor_app;

-- 2) views de contrato (só o necessário; sem CPF, telefone, e-mail, laudo, saúde)

-- professor, escolas ativas e função em cada uma
CREATE VIEW tutor_leitura.professor_escolas AS
SELECT u.id            AS professor_id,
       u.cargo, u.especialidade, u.tags,
       u.demonstracao,
       v.funcao,
       e.id            AS escola_id,
       e.nome          AS escola_nome,
       e.codigo_inep,
       e.rede_id,
       r.nome          AS rede_nome,   -- pedido 2: o Tutor mostra escola e rede e filtra por elas
       r.municipio     AS rede_municipio
FROM identidade.users u
JOIN identidade.vinculos_escola v
  ON v.user_id = u.id AND v.deleted_at IS NULL
 AND (v.fim IS NULL OR v.fim >= current_date)
JOIN identidade.escolas e ON e.id = v.escola_id AND e.deleted_at IS NULL
LEFT JOIN identidade.redes r ON r.id = e.rede_id AND r.deleted_at IS NULL
WHERE u.deleted_at IS NULL AND u.is_active;

-- turmas do professor
CREATE VIEW tutor_leitura.professor_turmas AS
SELECT tp.professor_id, tp.tipo_vinculo,
       t.id AS turma_id, t.nome AS turma_nome, t.etapa, t.ano_escolar,
       t.escola_id, t.demonstracao
FROM pedagogico.turma_professores tp
JOIN pedagogico.turmas t ON t.id = tp.turma_id AND t.deleted_at IS NULL
WHERE tp.deleted_at IS NULL;

-- alunos por faixa (só identificadores)
CREATE VIEW tutor_leitura.turma_faixas AS
SELECT g.turma_id, g.componente, g.faixa, g.nome_da_faixa,
       g.nivel_complexidade, cardinality(g.estudantes_ids) AS quantidade,
       g.estudantes_ids
FROM trilhas.grupos g
WHERE g.deleted_at IS NULL;

-- referência das faixas (deduplicada)
CREATE VIEW tutor_leitura.faixas_de_estacao AS
SELECT DISTINCT componente, ano_avaliado, ordem, nome, nivel_de, nivel_ate
FROM trilhas.faixas_de_estacao WHERE deleted_at IS NULL;

-- nomes dos alunos: SÓ para a máscara e a tela do Tutor; nunca vão à IA.
-- A definir pela equipe: apenas id e nome (ou nome social), sem laudo, saúde ou CPF.
-- CREATE VIEW tutor_leitura.alunos_da_turma AS ...

GRANT SELECT ON ALL TABLES IN SCHEMA tutor_leitura TO tutor_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA tutor_leitura GRANT SELECT ON TABLES TO tutor_app;

-- 3) o Tutor não usa o esquema ia: tudo dele vive em tutor.* (criado e migrado pelo Tutor)
```

Observações para quem revisar:

- `trilhas.faixas_de_estacao` tem linhas **repetidas** no 9º ano (daí o `DISTINCT`); vale entender se são duas referências.
- Há registros com `demonstracao = true`; as views mantêm a marca para o Tutor não tratar demonstração como dado real.
- `trilhas.grupos` mistura rodada atual e histórico? Se houver histórico, a view deve filtrar a rodada vigente (confirmar com o dono do módulo Trilhas).
- O Tutor sempre consulta **filtrando por `professor_id`** na aplicação, e o papel só enxerga as views.

## O que o Tutor entrega do lado dele

Esquema `tutor` com as tabelas de cota (configuração, estado, zeragens, resumo de uso, auditoria) e cópia da ficha; leitura só das views acima; máscara de dados pessoais antes de qualquer envio à IA; reserva em JSON se o banco ficar indisponível. Detalhes em `specs/20261210-1130-cota-de-uso/` e `specs/20261210-1200-ficha-do-professor/`.

## Pedido 3: entrada única (detalhe)

**Necessidade.** O professor entra no Tutor com a conta do EduTrilha. Ao clicar
no link do EduTrilha no rodapé, queremos abrir o EduTrilha **já autenticado**,
sem pedir senha. Hoje o EduTrilha não tem rota de entrada por link seguro.

**Proposta A (recomendada): token curto assinado pelo Tutor.** O Tutor gera um
JWT com `sub` (id do professor), `aud` = EduTrilha, `iss` = `tutor`, validade de
**30 segundos** e `jti` de uso único, assinado com uma **chave do Tutor** (o
EduTrilha só guarda a chave pública). O link é `…/entrar?token=…`; o EduTrilha
valida assinatura, `aud`, `exp` e `jti` não usado, cria a sessão normal e
redireciona. Não há chamada de volta ao Tutor.

**Proposta B: código trocado por API.** O Tutor chama uma rota de serviço do
EduTrilha (credencial de serviço) que devolve um código de 30 s; o navegador
abre `…/entrar?codigo=…` e o EduTrilha troca por sessão. Exige credencial de
serviço guardada no Tutor.

**Regras para qualquer proposta:** uso único; validade de segundos; nunca
registrar o token em log; só para contas ativas e com função permitida; o Tutor
**nunca** guarda nem repete a senha do professor.

**Enquanto não existir:** o link abre a página comum do EduTrilha.

## Pedido 2: escola e rede (detalhe)

O banco já tem `identidade.escolas.rede_id` e `identidade.redes(nome, municipio,
esfera, uf)`. Pedimos que a view `tutor_leitura.professor_escolas` entregue
`escola_nome`, `rede_id`, `rede_nome` (já no SQL abaixo). Usos: cabeçalho do
professor, tela de usuários do administrador (com busca por escola e por rede) e
saudação. Sem dado pessoal de estudante.

## Pedido 8 e 9: conteúdo para a saudação e lista de recursos

- **Conteúdos por etapa:** a saudação sugere um tema para uma turma da etapa do
  professor. Perguntamos se o EduTrilha tem uma lista de habilidades/descritores
  por etapa e componente que possa virar uma view `tutor_leitura.conteudos_da_etapa`
  (etapa, componente, código, descrição curta). Se não, o Tutor começa com um
  banco próprio e editável.
- **Recursos do EduTrilha:** uma lista curta, mantida por vocês (título e frase
  de uma linha por recurso), para o Tutor mostrar no tooltip do link. Pode ser um
  arquivo JSON público ou um trecho das notas de versão. O Tutor guarda uma cópia
  e funciona sem ela.

## Perguntas ao EduTrilha

1. Quem mantém o servidor do banco, o TLS e a cópia de segurança?
2. Formação do professor: campo novo ou `cargo`/`especialidade`/`tags`?
3. Ligação habilidade ↔ faixa de estação: onde está?
4. Estações: só a rodada atual ou também o histórico?
5. Quais colunas de `pedagogico.estudantes` podem ir na view dos nomes (para a máscara)?
6. Entrada única: a equipe prefere a Proposta A (token assinado) ou a B (código por API)? Quem cuida da chave?
7. Existe lista de habilidades/descritores por etapa que possamos expor em view?
8. Onde vive a lista oficial de recursos do EduTrilha (para o tooltip)?
9. Quem tem acesso ao Oracle Cloud do Tutor para liberar a porta 80?

## Pedido 12: PEI pedagógico para o Tutor (detalhe)

O que é específico de um aluno vive no PEI (spec 052). Queremos que o Tutor **adapte as atividades ao PEI**, sem nunca receber dado protegido.

- **Fronteira no EduTrilha**: uma view `tutor_leitura.pei_pedagogico` (um registro por aluno e período) só com os campos pedagógicos acima. Campos clínicos e textos livres que possam citar condição ficam **fora da view**, e não filtrados pelo Tutor.
- **Escopo**: só alunos das turmas do professor que consulta.
- **Revisão**: a data da última revisão vai junto, para o Tutor avisar quando o plano estiver velho ou vazio.
- **Escrita**: o Tutor **não escreve** no PEI; só sugere à professora registrar o que funcionou.
- **Atualização (13/12/2026):** o PEI existe em `pedagogico.peis_do_estudante` (texto Markdown; seções *Na aula de…*, *Pontos fortes*, *Necessidades*, *Objetivos do bimestre*, *Estratégias na sala de aula*, *Na avaliação*, *Como acompanhar*). Decisão do Thiago: **view fina** com o texto e o Tutor filtra as seções (a *Necessidades* fica de fora). SQL pronto em `specs/20261213-1000-pei-do-aluno/views_pei.sql`; a spec está em `specs/20261213-1000-pei-do-aluno/requirements.md`. Pedido: criar `tutor_leitura.pei_pedagogico` e dar SELECT ao `tutor_app`.
- Perguntas: os campos "sensorial" e "o que evitar" são texto livre? Podem citar condição? Existe versão estruturada (marcadores)?
