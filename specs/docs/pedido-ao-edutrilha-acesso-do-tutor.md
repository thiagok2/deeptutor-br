# Pedidos do Tutor (lista única): à equipe do EduTrilha e a quem tem dados

> **Documento único dos pedidos.** Toda necessidade nova entra aqui. Revisado em 24/12/2026: o estado de cada pedido
> foi conferido no banco de produção (só leitura).

## Resumo para quem não acompanhou (24/12/2026)

Há dois tipos de pedido:

1. **À equipe técnica do EduTrilha** (tabela "Índice de pedidos", 1 a 16). Os que bloqueavam já foram atendidos
   na produção: papel `tutor_app`, views de professor, escola, turma e estação, e leitura dos esquemas `identidade`,
   `pedagogico` e `trilhas` (pedidos 1, 2, 6, 12, 14, 15 e 16). Sobram perguntas e melhorias que não bloqueiam
   nada; a mensagem pronta está logo abaixo.
2. **A pessoas e órgãos que têm dados** (tabela "Pedidos de dados", 17 em diante). Cada um tem mensagem pronta para
   copiar, quem recebe e quem pode levar. Respostas que não couberem em tabela entram na linha do tempo do município
   (spec `20261224-1254-receitas-despesas-e-planos`, R4): resposta vaga também serve.

**Como enviar sem esforço:** copie a mensagem pronta do pedido, cole no WhatsApp ou no e-mail de quem recebe (ou de
quem leva, quando você não conhece quem recebe) e marque aqui a data em "Estado". Uma mensagem por destinatário.

### Mensagem pronta para a equipe técnica do EduTrilha

> Oi! Sobre o EduTrilha Tutor: as views e as permissões que pedimos já estão na produção, obrigado. Ficaram algumas
> perguntas, sem pressa e sem bloquear nada: (1) quem mantém o servidor do banco, o TLS e a cópia de segurança?
> (2) a formação do professor fica em campo novo ou usamos `cargo`/`especialidade`? (3) onde está a ligação entre
> habilidade e faixa de estação? (4) as estações guardam só a rodada atual ou também o histórico? (5) resultado
> `EM_CONFERENCIA` pode ser mostrado ao professor? (6) existe uma lista oficial dos recursos do EduTrilha (título e
> uma frase) que possamos ler? (7) quem tem acesso ao Oracle Cloud do Tutor para liberar a porta 80? Pode responder
> em texto curto, item por item.

## Índice de pedidos

| # | Pedido | Para quê (spec) | Prioridade | Estado |
|---|---|---|---|---|
| 1 | Papel `tutor_app`, esquema `tutor`, esquema `tutor_leitura` com views | ficha, cota no banco ([ficha](../20261210-1200-ficha-do-professor/design.md), [cota](../20261210-1130-cota-de-uso/design.md)) | Bloqueia a Ficha | **Atendido** (conferido em produção, 24/12) |
| 2 | Escola **e rede** do professor na view (`escola_nome`, `rede_nome`) | cabeçalho, saudação e tela de usuários ([identidade](../20261210-1530-identidade-e-boas-vindas/requirements.md) Req. 1 e 5) | Bloqueia a Ficha | **Atendido** (24/12) |
| 3 | **Entrada única**: abrir o EduTrilha já logado a partir do Tutor | link do rodapé ([identidade](../20261210-1530-identidade-e-boas-vindas/requirements.md) Req. 4) | Desejável | a pedir |
| 4 | Campo de **formação** do professor | ficha, tom das respostas | Importante | a decidir |
| 5 | Ligação **habilidade ↔ faixa de estação** | sugestão de conteúdo na saudação | Importante | a decidir |
| 6 | View com **id e nome dos alunos** (só para a máscara e a tela) | máscara reversível da ficha | Importante | **Atendido** pelo pedido 15 (`turma_estudantes`) |
| 7 | Estações: **rodada vigente** x histórico; linhas repetidas do 9º ano | ficha, saudação | Importante | a confirmar |
| 8 | **Conteúdos por etapa** (para sugerir atividades na saudação) | saudação com turma e conteúdo ([identidade](../20261210-1530-identidade-e-boas-vindas/requirements.md) Req. 2) | Desejável | a perguntar |
| 9 | **Lista de recursos do EduTrilha** mantida por vocês (texto/JSON) | tooltip do link no rodapé | Desejável | a pedir |
| 10 | Operação do banco: TLS, cópia de segurança, quem mantém o servidor | produção | Importante | a perguntar |
| 11 | Infra do Tutor: recuperar acesso ao Oracle Cloud e **liberar TCP 80** (certificado Let's Encrypt) | HTTPS confiável ([registro de falhas](registro-de-falhas.md)) | Importante | a resolver |
| 12 | View **"PEI pedagógico"** por aluno: objetivos, estratégias (comunicação, rotina, sensorial), avaliação adaptada, materiais, o que evitar, data da revisão. **Sem** laudo, CID, saúde, anamnese nem texto livre clínico | o Tutor se adapta ao PEI ([especialistas](../20261210-1700-especialistas/requirements.md), Req. PEI) | Importante | **Coberto** pelo pedido 16: o `tutor_app` já pode ler `pedagogico.peis_do_estudante`; a view fina deixou de ser necessária |
| 13 | ~~Atividades aplicadas por turma e estação~~ | **Retirado** (10/12/2026): o EduTrilha ainda não é usado de fato (aulas e atividades do banco são carga de teste, criadas em 3 dias). O histórico fica no caderno de encontros do Tutor | n/a | Retirado |
| 14 | Views **`estacao_resultados`** (aluno por estação com proficiência, nível, acertos e acertos por descritor, **sem nome**) e **`descritores`** (texto) | contexto da conversa: ao escolher a estação, o Edu conhece a avaliação de cada aluno ([contexto](../20261211-1000-contexto-da-conversa/design.md) §2) | Bloqueia a produção da frente | **Atendido** (conferido em produção, 24/12) |
| 15 | Views da **página da turma**: `turma_detalhes`, `turma_estudantes` (só nome de exibição; nome social respeitado; sem CPF, nascimento, matrícula, laudo ou tags), `estacao_objetivos` (texto oficial dos níveis da faixa) e `turma_periodos` (período letivo: turma, escola com períodos, rede, base). **Atende também o pedido 6** (nomes dos alunos). Peço confirmar a regra do período letivo | página da turma ([contexto](../20261211-1000-contexto-da-conversa/design.md) §10) | Bloqueia a produção da frente | **Atendido** (conferido em produção, 24/12) |
| 16 | **Liberar o `tutor_app`** (leitura em `identidade`, `pedagogico`, `trilhas`, `tutor_leitura`, inclusive tabelas futuras; escrita só no esquema `tutor`), para o Tutor ler direto o histórico de avaliações do aluno, o PEI e o que mais precisar, sem pedido novo a cada tela. Hoje `tutor_app` lê 6 de 26 tabelas de `trilhas` e **nenhuma** de `pedagogico` e `identidade`. **Peço também** definir se resultado `EM_CONFERENCIA` pode ser mostrado ao professor | página do aluno ([página da estação](../20261214-1830-pagina-da-estacao/requirements.md), Req. 10) e PEI do aluno | Bloqueia a produção da frente | **Atendido** (conferido em produção, 24/12) |

Como ler: **Bloqueia** = sem isso a frente não sai; **Importante** = melhora muito e tem alternativa provisória; **Desejável** = pode esperar.

## Pedidos de dados a pessoas e órgãos

| # | O que buscar | Quem recebe (sugestão) | Quem pode levar | Para quê | Prioridade | Estado |
|---|---|---|---|---|---|---|
| 17 | **ICMS educacional de Alagoas:** a lei estadual que reparte parte do ICMS entre os municípios conforme o resultado na educação (obrigatória desde a EC 108/2020), o índice de cada município e o valor por ano, 2021 a 2026 | Sefaz-AL (cota-parte do ICMS) ou TCE-AL; pela Lei de Acesso à Informação, se ninguém responder | Alguém da Seduc-AL ou da Undime-AL | É dinheiro que depende de resultado, como o VAAR; entra em "Quanto entra" e nas oportunidades | Alta | a enviar |
| 18 | **Repasses da Seduc-AL às prefeituras para educação:** programas estaduais, convênios, transporte de alunos da rede estadual feito pela prefeitura, por município e ano, 2019 a 2025 | Seduc-AL (planejamento ou financeiro) | Alguém da Seduc-AL ou da Undime-AL | Completa as receitas da rede; hoje só vemos União e Fundeb | Média | a enviar; para Maceió, o portal da transparência tem a aba "receitas do Estado" (spec 20261224-1254, D4) |
| 19 | **Conferir valores "a conferir"** com a prefeitura: valores redondos demais declarados ao Siope. Maceió: creche 2024 com R$ 7.500.000 e EJA 2025 com R$ 10.000.000 | Semed de cada município (financeiro ou contador da educação) | O contato da rede no EduTrilha | Saber se é despesa apurada ou lançamento estimado | Média | a enviar (Maceió primeiro) |
| 20 | **Dados da Semed de Maceió para o novo PME** (12 itens e 6 perguntas) | Semed Maceió | Contato da Semed | Base do novo PME | Alta | item 1 em parte resolvido (Lei 6.493/2015 achada no Diário Oficial, 24/12); rascunho pronto: [pedido-de-dados-semed-maceio.md](../20261219-1100-base-de-achados/pedido-de-dados-semed-maceio.md) |

### Mensagem pronta, pedido 17 (ICMS educacional)

> Olá! Estamos montando um painel público sobre o financiamento da educação nos municípios de Alagoas. Precisamos
> entender a parte do ICMS que o Estado reparte conforme o resultado na educação: (1) qual é a lei estadual e o
> decreto que regulamenta; (2) o índice de cada município em cada ano, de 2021 a 2026; (3) o valor repassado por
> município e ano, se houver. Uma planilha ou o link da publicação já resolve. Se não existir, dizer que não existe
> também ajuda.

### Mensagem pronta, pedido 18 (repasses da Seduc-AL)

> Olá! Estamos completando as receitas da educação de cada prefeitura de Alagoas. A Seduc-AL repassa dinheiro às
> prefeituras para educação (programas estaduais, convênios, transporte de alunos da rede estadual)? Se sim, há uma
> planilha por município e ano, de 2019 a 2025, com o programa e o valor? Uma resposta aproximada, mesmo sem
> planilha, também serve: registramos como informação da Seduc, com a data.

### Mensagem pronta, pedido 19 (valores a conferir)

> Olá! No que a prefeitura declarou ao Siope aparecem dois valores muito redondos: creche em 2024, R$ 7.500.000, e
> EJA em 2025, R$ 10.000.000. É a despesa apurada ou um valor estimado lançado no sistema? Se houver o valor
> apurado, pode nos mandar? Só para o número ser lido com o cuidado certo no painel.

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
