# Requirements Document: contexto da conversa (turmas e estações em widgets)

> Versão 4 (11/12/2026): **página da turma** (Requirement 8), pedida pelo Thiago. v3 abaixo.
> Versão 3 (11/12/2026), rascunho para aprovação. **Nada foi alterado no código.**
> v3: **ao selecionar uma estação, o contexto traz os dados de avaliação dos alunos dela** (score, nível e descritores com dificuldade); a regra "só contagens" passa a valer só para o nível da turma. Dados conferidos em `trilhas.resultados` (870 resultados, 232 alunos, 8 turmas no banco de desenvolvimento).
> v2: incorpora as respostas do Thiago às perguntas da v1 (turma e estação como dois níveis de seleção; uma de cada; só contagens; sem especialista; sem histórico por ora).
> Depende da spec `20261210-1200-ficha-do-professor` (turmas, estações e escola vêm da Ficha).
> Substitui, na Home, os exemplos de `obterEstacoes` (spec da home guiada).

## Introduction

Hoje a conversa começa "no vazio". A ideia é que ela **parta do contexto de
atuação**, em **dois níveis**:

- **Turma** (nível amplo): envolve todos os alunos. Widgets de turma ficam **no topo** da Home, para quando o professor atua de forma mais geral (planejar o bimestre, falar da turma toda).
- **Estação** (nível específico, opcional): foca nas **competências com defasagem** de um grupo nivelado de alunos daquela turma. Widgets de estação aparecem **logo abaixo**, **somente depois de escolher uma turma**, e só com as estações **daquela** turma.

O foco pedagógico está nas **estações** (competências e nivelamento), não na
turma. A turma é o recorte; a estação é onde a ajuda é mais precisa.

Formação e perfil do professor seguem indo **implicitamente** em toda conversa.

Isto vale **sem** especialistas e base de conhecimento (spec
`20261210-1700-especialistas`): aqui só se entrega a **seleção e o envio do
contexto**.

**Incluído:** widgets de turma e de estação na Home; escolha e troca; o bloco de contexto enviado ao modelo; o que dos alunos entra nele.
**Incluído também (v4):** página da turma (detalhes, escola, período letivo, estações com seus objetivos, alunos pelo nome).
**Excluído:** tela da **estação** com atividades e oficinas já feitas (próximo momento); conteúdo pedagógico das estações além do texto oficial dos níveis; especialistas e bases; histórico do aluno por estações anteriores (futuro); atividade individual por aluno; gravar algo no EduTrilha.

## Glossary

- **Contexto_Implicito**: o que vai em toda conversa sem escolha: perfil, escola, formação e componente(s)/etapa(s) em que atua.
- **Widget_de_Turma**: cartão de uma turma do professor (nível amplo).
- **Widget_de_Estacao**: cartão de uma estação **da turma selecionada**: o grupo de alunos nivelado e as competências em que há defasagem.
- **Contexto_Selecionado**: no máximo **uma turma** e, opcionalmente, **uma estação** dessa turma.
- **Estacao**: faixa de nivelamento da turma por componente (no EduTrilha, `trilhas.grupos`), com suas competências/habilidades em desenvolvimento.
- **Proxima_Estacao**: a faixa seguinte àquela estação.
- **Bloco_de_Contexto**: texto curto e estruturado que o Tutor junta ao pedido antes da chamada ao modelo.
- **Dado_Protegido**: laudo, CID, saúde, anamnese; nunca vai à IA.

## Requirements

### Requirement 1: Contexto implícito em toda conversa

**User Story:** Como professor, quero que o Edu já me conheça, sem eu me apresentar a cada conversa.

1. THE Tutor SHALL incluir em **toda** conversa do professor o Contexto_Implicito: perfil, escola, formação/cargo e componente(s) e etapa(s) em que atua, vindos da Ficha.
2. THE Contexto_Implicito SHALL ser acrescentado pelo servidor, num ponto único, e SHALL NOT aparecer como mensagem do professor nem ser editável por ele.
3. IF a Ficha não existir (banco fora do ar, sem cópia) THEN THE Tutor SHALL conversar normalmente, sem contexto, e nunca bloquear.
4. THE Tutor SHALL NOT incluir Dado_Protegido nem dados pessoais do professor (CPF, e-mail, telefone).

### Requirement 2: Widgets de turma (topo da Home)

**User Story:** Como professor, quero ver minhas turmas na tela principal e partir de uma delas.

1. THE Home SHALL listar, **no topo**, um Widget_de_Turma por turma em que o professor atua, a partir da Ficha.
2. EACH Widget_de_Turma SHALL mostrar nome, etapa/ano, componente e a quantidade de alunos.
3. IF o professor não tiver turmas THEN THE Home SHALL manter os atalhos genéricos de hoje.
4. IF a turma for de demonstração THEN THE widget SHALL exibir a marca de demonstração.
5. THE lista SHALL continuar legível com muitas turmas (agrupar por escola ou recolher; detalhar no design).

### Requirement 3: Widgets de estação (abaixo, ligados à turma)

**User Story:** Como professor, quero, depois de escolher uma turma, ajudar um grupo específico de alunos nas competências em que ele precisa avançar.

1. WHILE nenhuma turma estiver selecionada THE Home SHALL NOT exibir Widget_de_Estacao.
2. WHEN uma turma for selecionada THEN THE Home SHALL exibir, logo abaixo, **somente** as estações **daquela turma**.
3. EACH Widget_de_Estacao SHALL mostrar o nome da estação, o componente, os **descritores em que o grupo mais erra** (competências em desenvolvimento), a **quantidade de alunos** na estação e a **próxima estação** (metáfora de estações: atual → próxima; nunca "fio").
4. IF a turma não tiver estações (sem resultado na rodada) THEN THE Home SHALL mostrar só a turma, sem erro, e o professor conversa no nível da turma.
5. THE escolha de estação SHALL ser **opcional**: conversar no nível da turma é sempre possível.

### Requirement 4: Escolher e trocar o contexto

1. THE Contexto_Selecionado SHALL ter **no máximo uma turma e uma estação** nesta entrega.
2. WHEN o professor escolher um widget THEN THE conversa SHALL abrir com um selo visível, por exemplo "Conversando sobre: 7º A · Matemática" ou "7º A · Matemática · estação *Básico*".
3. WHEN o professor trocar a turma THEN THE estação selecionada SHALL ser removida (a estação pertence à turma).
4. THE professor SHALL poder trocar ou remover turma e estação durante a conversa; vale a partir da próxima mensagem e SHALL ficar registrado na conversa.
5. THE professor SHALL poder conversar **sem** escolher nada (contexto geral).
6. THE atalhos Explicar, Planejar e Praticar SHALL partir do contexto selecionado: com estação, focam nas competências dela; só com turma, no nível amplo; sem seleção, ficam genéricos como hoje.

### Requirement 5: O que o modelo recebe (Bloco_de_Contexto)

1. THE Bloco_de_Contexto SHALL conter, para a turma selecionada: etapa/ano, componente e a **distribuição de alunos por estação** (contagens).
2. WHERE houver estação selecionada THE Bloco_de_Contexto SHALL acrescentar: nome da estação, próxima estação, os descritores mais frágeis do grupo e **os dados de avaliação de cada aluno da estação** (Requirement 6).
3. THE Bloco_de_Contexto SHALL ter tamanho limitado, com orçamento maior quando houver estação (definir no design); sem seleção, só o Contexto_Implicito.
4. THE Bloco_de_Contexto SHALL ser montado a partir da Ficha **em cache**; abrir a Home ou trocar de widget SHALL NOT chamar o modelo.
5. THE Tutor SHALL instruir o modelo a **usar** o contexto sem repeti-lo ao professor e sem inventar dado que não esteja nele.
6. IF a Ficha for a cópia de reserva (banco indisponível) THEN THE Home SHALL indicar isso de forma discreta.

### Requirement 6: Dados de avaliação dos alunos (ao selecionar a estação)

**User Story:** Como professor, quero que, ao escolher uma estação, o Edu já conheça como cada aluno daquele grupo foi na avaliação (nota, nível e onde errou), para a conversa partir dali.

Decisões: 10/12/2026 (o Tutor pode identificar aluno; só Dado_Protegido não vai à IA) e 11/12/2026 (ao selecionar a estação, trazer score e valências de deficiência).

1. WHEN uma estação for selecionada THEN THE Bloco_de_Contexto SHALL incluir, **para cada aluno daquela estação**: a proficiência (score), o nível, acertos sobre itens válidos e os **descritores com dificuldade** (menor taxa de acerto), vindos da avaliação mais recente do componente.
2. THE Bloco_de_Contexto SHALL incluir, para o grupo, os **descritores mais frágeis** (taxa de acerto do grupo), com o texto oficial do descritor, e a estação seguinte.
3. WHILE só a turma estiver selecionada THE Bloco_de_Contexto SHALL carregar apenas **agregados** (distribuição de alunos por estação); dados por aluno SHALL NOT ir ao modelo.
4. THE dados por aluno SHALL ser buscados **somente depois** de a estação ser selecionada, lidos do EduTrilha em modo leitura e guardados em cache curto; abrir a Home SHALL NOT buscá-los.
5. THE aluno SHALL aparecer ao modelo por um **identificador estável e único** (por exemplo `ALUNO_7F3A9C21B4`, derivado do id do aluno), o mesmo em qualquer turma, estação e conversa, e o professor SHALL ver o nome na tela, trocando o identificador pelo nome só na exibição (decisão de 11/12/2026: usar o id do aluno em vez de um código por estação).
6. THE Tutor SHALL NOT enviar Dado_Protegido (laudo, CID, saúde, anamnese), CPF, e-mail, telefone nem o nome do professor.
7. IF um aluno da estação não tiver resultado THEN THE Bloco_de_Contexto SHALL omiti-lo ou marcá-lo "sem resultado", nunca inventar valor.
8. IF a avaliação for de demonstração THEN THE Tutor SHALL marcar o contexto como demonstração.
9. THE modelo de contexto SHALL deixar encaixe para o **histórico do aluno pelas estações anteriores** (futuro), sem refazer a seleção.
10. THE Tutor SHALL ter teste que falha se Dado_Protegido, dado pessoal do professor, nome ou documento de aluno aparecer no Bloco_de_Contexto.

### Requirement 7: Custo, controle e retorno gradual

1. THE Bloco_de_Contexto SHALL entrar na cota de uso como qualquer mensagem.
2. THE contexto e os widgets SHALL ser parte do produto, **sem interruptor de configuração** (decisão de 11/12/2026); SHALL aparecer **somente para o perfil Docente** nesta entrega, e o gestor ganha o seu depois.
3. THE perfis que veem o recurso SHALL ficar na lista única de liberação da Home guiada (uma linha por perfil).

### Requirement 8: Página da turma

**User Story:** Como professor, quero abrir uma página da turma e ver os detalhes dela, as estações em que os alunos estão, o que cada estação representa e quem são os alunos.

Decisões de 11/12/2026 (Thiago): a página abre pelo "detalhes" do widget da turma; os **nomes dos alunos aparecem na tela** (e só nela); a tela de **estação** com atividades e oficinas feitas fica para um segundo momento.

1. THE Widget_de_Turma SHALL ter uma ação "Detalhes" que abre a página da turma, separada da ação de selecionar a turma para a conversa.
2. THE página SHALL mostrar: nome, etapa, ano, turno, **escola** e rede, e o **período letivo** (ano e períodos, com o período atual destacado).
3. THE página SHALL listar as **estações** da turma por componente, cada uma com: nome, quantidade de alunos, próxima estação e o **texto que a descreve** ("o que o estudante provavelmente é capaz de fazer", dos níveis que a estação cobre, no texto oficial da escala).
4. THE página SHALL listar os **alunos da turma pelo nome** (nome de exibição; para quem usa nome social, só o nome social), cada um com a sua estação por componente e a proficiência; aluno sem resultado aparece como "sem resultado nesta rodada".
5. THE página SHALL listar, dentro de cada estação, os alunos que estão nela.
6. THE servidor SHALL entregar a página **somente** para turma que pertence à Ficha da própria conta; outra turma recebe "não disponível".
7. THE nomes SHALL ir **só para a tela**: nunca ao modelo, nem no Bloco_de_Contexto; a página não envia nada ao modelo.
8. THE página SHALL NOT mostrar nem carregar Dado_Protegido (laudo, indicação de laudo, tags de perfil, CPF, data de nascimento, saúde); matrícula também fica de fora nesta entrega.
9. IF o EduTrilha não responder THEN THE página SHALL dizer isso com clareza, sem quebrar; IF faltar parte (sem período, sem texto da estação) THEN THE parte SHALL ser omitida.
10. THE nomes SHALL aparecer também no chat: o identificador `ALUNO_…` é trocado pelo nome **na exibição**, em qualquer mensagem (nova ou antiga), só para o professor dono da turma; identificador desconhecido ou ambíguo fica como código.

## Decisões de 11/12/2026 (Thiago)

1. Aluno aparece ao modelo por **identificador estável derivado do id** (`ALUNO_…`); o nome só na tela (req. 6.5). Proposta do Thiago, que dispensa guardar a seleção por mensagem.
2. As views de leitura foram escritas (`views_estacao.sql`, pedido 14 no documento de pedidos); a equipe do EduTrilha revisa e aplica.
3. Troca de contexto na conversa deixa um **marcador** discreto no histórico.
4. Limites de tamanho do bloco (800 / 3.000 caracteres) aceitos como ponto de partida.

4. Sem interruptor de ligar/desligar: o recurso é a natureza da aplicação; só o docente o vê.
5. Página da turma (R8): detalhes, escola, período letivo, estações e alunos pelo nome. A tela da estação (atividades e oficinas feitas) fica para depois.

## Perguntas em aberto

1. **Avaliação mais recente apenas** (sem histórico por ora): confirmado na prática, pois cada grupo já aponta a sua avaliação.
