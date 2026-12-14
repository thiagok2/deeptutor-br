# Requirements Document: página da estação e botão Iniciar

> Versão 2 (14/12/2026), rascunho para aprovação. **Nada foi alterado no código.** v2: decisões do Thiago (abaixo) e **página do aluno** (Requirement 10). v1: primeira versão.
> Pedido do Thiago em 14/12/2026. É o "próximo momento" que a spec `20261211-1000-contexto-da-conversa` deixou de fora ("tela da estação com atividades e oficinas já feitas").
> Depende de: `20261211-1000-contexto-da-conversa` (turmas, estações, página da turma), `20261213-1400-banco-de-questoes` (cadernos e questões usadas) e `20261210-1200-ficha-do-professor`.

## Introduction

Hoje, na Home, escolher uma estação **inicia a conversa sozinha** (manda a mensagem de boas-vindas). Ao
trocar de tela, o professor perde a leitura das informações da estação que estavam na Home. Além disso,
a estação só tem um cartão e três competências: o banco do EduTrilha e o do Tutor têm muito mais
(o que a estação trata, os próximos passos, o que já foi feito com ela).

Esta spec traz duas mudanças ligadas:

1. **Botão "Iniciar"** na Home: escolher a estação só **mostra** as informações dela; a conversa começa quando o professor pede.
2. **Página da estação** (nova, com cara de sistema): detalhes pedagógicos, próximos passos, e **conversas, atividades e oficinas já feitas**, com **linha do tempo em destaque**.

**Incluído:** botão Iniciar e fim do início automático; página nova da estação; linha do tempo; vínculos com conversas e cadernos da estação; link da Home e da página da turma para a nova página.
**Incluído também (v2):** página do aluno (avaliações em ordem decrescente e PEI).
**Excluído:** edição de qualquer dado; atividade individual por aluno; gráficos de evolução do aluno; qualquer escrita no EduTrilha; histórico de estações anteriores de cada aluno.

## Glossary

- **Estacao**: faixa de nivelamento da turma por componente (`trilhas.grupos`), identificada por turma + componente + faixa.
- **Pagina_da_Estacao**: tela nova `/turma/{id}/estacao/{componente}/{faixa}`.
- **Linha_do_Tempo**: lista cronológica, do mais recente ao mais antigo, dos acontecimentos da estação, com o período letivo ao fundo.
- **Atividade**: caderno de questões montado para a turma e o componente (`tutor.cadernos`).
- **Oficina**: encontro com os alunos, registrado ao fim (`REGISTRO DE OFICINA`, na memória do parceiro).
- **Rodada**: avaliação diagnóstica ou simulado que gerou os grupos (`trilhas.avaliacoes_diagnosticas`).

## Requirements

### Requirement 1: Botão Iniciar na Home

**User Story:** Como professor, quero ler as informações da estação antes de começar a conversa, sem que ela comece sozinha.

1. WHEN o professor escolher uma estação na Home THEN THE Home SHALL mostrar as informações dela (alunos, próxima estação, competências com mais erro) e **SHALL NOT** iniciar a conversa nem enviar mensagem.
2. THE Home SHALL mostrar um botão **"Iniciar conversa"** em destaque ao lado dessas informações; só ao clicar nele a mensagem de boas-vindas é enviada.
3. THE Home SHALL mostrar também o link **"Ver detalhes da estação"**, que abre a Pagina_da_Estacao.
4. WHEN o professor trocar de tela e voltar THEN THE Home SHALL manter a estação escolhida e as informações visíveis (a seleção já sobrevive no `sessionStorage`).
5. WHEN já existir conversa da estação (R6) THEN THE botão SHALL virar **"Continuar a última conversa"**, com a opção **"Nova conversa"** ao lado; sem conversa anterior, continua "Iniciar conversa".
6. THE comportamento de dar a boas-vindas SHALL continuar igual ao de hoje depois do clique (mesmo texto, mesmo contexto), para não mexer na parte pedagógica.

### Requirement 2: Cabeçalho da página da estação

**User Story:** Como professor, quero abrir a estação e entender de imediato quem está nela e o que ela trata.

1. THE página SHALL mostrar: componente, nome da estação, turma, escola, quantidade de alunos, **próxima estação** e a rodada que originou o grupo (nome e data).
2. THE página SHALL ter o mesmo botão da Home (Iniciar, ou Continuar a última conversa com a opção de nova), que leva ao chat já com a turma e a estação selecionadas.
3. THE página SHALL ter o link "Voltar" para a turma.
4. IF a estação não pertencer à Ficha do professor THEN THE servidor SHALL responder "não disponível" e a página SHALL dizer isso sem quebrar.

### Requirement 3: O que esta estação trata

**User Story:** Como professor, quero saber o que a estação cobre e o que falta para chegar à próxima.

1. THE página SHALL mostrar o **texto oficial dos níveis** que a estação cobre ("o que o estudante provavelmente já faz"), de `trilhas.niveis_da_escala`.
2. THE página SHALL listar os **descritores** em que o grupo mais erra **e** em que mais acerta, com código, tema, eixo cognitivo, descrição e % de acerto do grupo (`trilhas.descritores` + resultados).
3. THE página SHALL mostrar o que **muda na próxima estação**: o texto dos níveis dela, para o professor ver o próximo degrau.
4. THE página SHALL mostrar a **"Trilha sugerida"**: a sequência de oficinas e atividades da estação (Sequência A a D, metodologia do Igor), **lida dos arquivos da base do parceiro** (`especialistas/base/<componente>-9ano/04a..04d`), rotulada como sugestão e distinta do que vem do banco. A sequência é a que **leva à estação** (A para o Insuficiente, B para o Básico, e assim por diante).
5. IF faltar alguma parte THEN THE parte SHALL ser omitida, sem erro.

### Requirement 4: Alunos da estação

1. THE página SHALL listar os alunos da estação **pelo nome** (nome social, se usa), com proficiência e nível, e os que estão **perto da próxima estação** em destaque; aluno sem avaliação na rodada aparece como "sem resultado nesta rodada".
1a. CADA aluno da lista SHALL ser um link para a **página do aluno** (Requirement 10).
2. THE nomes SHALL ir **só para a tela**, nunca ao modelo (mesma regra da página da turma, R8 da spec do contexto).
3. THE página SHALL NOT mostrar Dado_Protegido nem PEI.

### Requirement 5: Questões e atividades da estação

1. THE página SHALL mostrar, do banco de questões, **quantas questões existem para o nível da estação** por descritor frágil e quantas têm **figura**, para o professor saber o que o Tutor consegue montar.
2. THE página SHALL listar os **cadernos** já montados para a turma e o componente (título, data, quantidade de questões), cada um com os botões **Folha do aluno** e **Folha do professor** (a impressão existente).
3. THE página SHALL mostrar as questões **já usadas** pela turma nesta estação (`tutor.questoes_usadas`), para evitar repetição.
4. A lista SHALL respeitar o professor: só cadernos **dele** (`professor_id`), nunca de outro professor.

### Requirement 6: Conversas da estação

1. WHEN o professor iniciar uma conversa com turma e estação selecionadas THEN THE Tutor SHALL **gravar na própria conversa** (campo de preferências da sessão, que já existe) a turma, o componente e a faixa (só identificadores), para poder listá-la depois. Nada de tabela nova: usa as conversas e os links nativos.
2. THE página SHALL listar as **conversas dessa estação**, com título, data e primeira linha, cada uma com link para reabri-la.
3. Conversas antigas, sem essa marca, SHALL NOT aparecer na estação (sem tentar adivinhar pelo título).
4. THE listagem SHALL ler só o banco de conversas **do próprio professor** (já é um por conta) e SHALL aceitar índice sobre esse campo se o volume crescer.
5. THE gravação SHALL NOT guardar nomes de alunos nem o bloco de contexto, só os três identificadores.

### Requirement 7: Linha do tempo

**User Story:** Como professor, quero ver o que aconteceu com esta estação ao longo do tempo.

1. THE página SHALL mostrar uma Linha_do_Tempo com os eventos da estação: **rodadas** (diagnóstica, Simulados I a III), **conversas**, **cadernos/atividades** e **oficinas registradas**, do mais recente ao mais antigo.
1a. AS **oficinas** SHALL vir das **notas `REGISTRO` que o parceiro já grava na memória** (recurso nativo, sem tabela nova). A alma passa a gravar o registro com o **nome da turma como aparece no sistema** e a **data completa**, para a página ligá-lo à turma e à estação sem adivinhar; registro que não casar fica fora da linha do tempo.
2. EACH evento SHALL ter data, tipo (com ícone e cor próprios), título e link (conversa, folhas, registro).
3. THE Linha_do_Tempo SHALL mostrar o **período letivo** (bimestres da turma) ao fundo, com o período atual destacado e um marcador **"hoje"**.
4. THE Linha_do_Tempo SHALL ter destaque visual (é o centro da página, logo abaixo do cabeçalho), com filtro por tipo de evento.
5. IF não houver eventos THEN THE página SHALL dizer "nada registrado ainda nesta estação" e oferecer o botão Iniciar.

### Requirement 8: Aparência e acesso

1. THE página SHALL usar o painel claro das páginas de funcionalidade (borda azulada, sombra e faixa de cor no alto), com seções em cartões, no padrão de sistema.
2. THE página SHALL abrir **só para o docente** dono da turma; gestor e demais perfis seguem a regra da página da turma.
3. THE página SHALL carregar por partes (cabeçalho primeiro) e mostrar "carregando" por seção, porque o banco do EduTrilha é remoto (cerca de 1 s por consulta).
4. IF o EduTrilha não responder THEN THE página SHALL mostrar o que tiver (partes do Tutor) e dizer o que ficou de fora.

### Requirement 9: Privacidade e limites

1. THE servidor SHALL conferir a estação contra a Ficha do próprio professor em **toda** rota nova.
2. THE página SHALL NOT enviar nada ao modelo; ela só lê.
3. THE rotas novas SHALL NOT expor Dado_Protegido, CPF, matrícula, e-mail ou PEI.

### Requirement 10: Página do aluno

**User Story:** Como professor, quero abrir um aluno da estação e ver a avaliação dele em detalhe e o plano pedagógico.

1. THE página SHALL abrir ao clicar no aluno na lista da estação (e da turma), em `/turma/{id}/aluno/{codigo}`, e SHALL mostrar o nome (nome social, se usa), a turma, e a **estação atual por componente**.
2. THE página SHALL mostrar a **avaliação mais recente em detalhe**: proficiência, nível, acertos, e o acerto **por descritor** (código, tema, descrição) com os pontos fortes e as dificuldades.
3. THE página SHALL listar as **avaliações anteriores em ordem decrescente** (da mais recente à mais antiga), cada uma com rodada, data, proficiência, nível e estação na época, para ver a evolução.
4. THE página SHALL ter o botão **"Abrir PEI"**, que usa a rota que já existe (PEI inteiro, só para o professor da turma, só na tela, nunca ao modelo). IF o aluno não tem PEI THEN THE botão SHALL ser omitido.
5. THE servidor SHALL conferir que o aluno pertence a uma turma da Ficha do professor; outro aluno recebe "não disponível".
6. THE página SHALL NOT mostrar CPF, matrícula, data de nascimento, laudo, CID ou saúde, e SHALL NOT enviar nada ao modelo.
7. IF o EduTrilha não tiver avaliações anteriores do aluno THEN THE página SHALL mostrar só a atual e omitir a lista, sem erro.

## Decisões de 14/12/2026 (Thiago)

1. **Oficinas:** usar o recurso que o Tutor já tem (notas na memória do parceiro), sem tabela própria.
2. **Conversas:** usar as sessões e os links nativos, com a marca de turma e estação na própria sessão. Escala: uma base por professor, volume de dezenas ou centenas por ano.
3. **Trilha sugerida:** sim, lida da base do Igor e rotulada como sugestão.
4. **Botão Iniciar:** se a estação já tem conversa, vira "Continuar a última", com opção de nova.
6. **Registros antigos de oficina (R7.1a):** a mudança na alma só vale para registros novos; os antigos ficam fora da linha do tempo. **Aceito pelo Thiago.**
5. **Aluno sem resultado:** aparece como "sem resultado nesta rodada" (adotado como na página da turma; avise se preferir outro).

## Perguntas em aberto

1. **Resultado em conferência (R10.3):** o EduTrilha tem resultados `EM_CONFERENCIA` (a rodada foi fechada e os itens ainda estão sendo conferidos). Mostro ao professor só avaliações **liberadas**, ou também as em conferência, marcadas "em conferência, pode mudar"? Isso também entra no pedido 16.

## Verificado no banco (14/12/2026, acesso admin, só leitura)

- O histórico **existe**: 203 alunos têm 4 resultados (2 rodadas × Língua Portuguesa e Matemática) e 29 têm 2 (5º ano). Cada resultado traz nível, proficiência, acertos e **acertos por descritor**.
- Rodadas do 9º ano: diagnóstica (232 resultados, **36 grupos/estações**), 1º ciclo (174 resultados, **sem grupos**, situação `EM_CONFERENCIA`), 2º e 3º ciclos (ainda sem resultados).
- Consequência: a view atual (`estacao_resultados`) só enxerga a diagnóstica. Para a página do aluno o Tutor **lê direto** as tabelas de `trilhas` (decisão do Thiago: consulta direta, sem view nova), partindo dos resultados e deduzindo a estação pelo nível. Falta só a permissão: [`liberar_tutor_app.sql`](liberar_tutor_app.sql) (pedido 16).
- A estação "na época" sai das faixas da avaliação; a rodada em conferência não tem faixas, então mostra "em conferência".
- Observação pedagógica: com a regra "a estação só muda quando sai o resultado", o 1º ciclo ainda não gerou grupos novos, então a estação de hoje continua a da diagnóstica.
