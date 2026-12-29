# Requisitos: painel do professor e ferramentas do gestor

Status: aprovado pelo Thiago em 29/12/2026, com as respostas às 5 perguntas.

## Problema

O professor e o gestor quase não encontram os recursos do Tutor. Os livros publicados (spec 20261228-0008) ficam nos
cartões da aba "Aprendizagem", que pouca gente abre. Os especialistas por ano (spec 20261227-1700) só aparecem depois
de escolher turma e componente no chat. O banco de questões só é achado pelo mesmo cartão.

O gestor não tem as ferramentas para escrever e ler documentos longos (plano de ação, PPP, resoluções), que o upstream
já traz: a Leitura imersiva (`/learning/reading`) e o Co-Writer (`/co-writer`).

Ao mesmo tempo, o servidor deixa passar o que a tela esconde (achados de 29/12, só leitura de código):
- **Co-Writer:** `/api/documents/*` é mapeado para "chat" na conta da home guiada (fork `superficie_dos_cadernos`, por
  causa das notas). Assim as ações de IA (`/api/documents/actions/edit`, `edit-react`, `edit-react/stream`,
  `automark`) ficam abertas ao professor e ao gestor, e **fora da cota**: a cota só é conferida no início de um turno do
  chat (`apply_learning_policy` → `verificar_turno`).
- **Trilha de Domínio:** a política do professor e dos gestores tem `mastery_path` em `allowed_capabilities`, e o
  upstream mapeia `/api/mastery-paths` e `/api/dashboard/learning-library/mastery` para "chat". Quem souber a URL usa.
- **Leitura imersiva:** fechada para todos (a superfície "reading" não está na política). Fica assim para o professor.

## O parceiro pedagógico é o parceiro de normas da rede

Decisão do Thiago (29/12): o "parceiro pedagógico" do painel é o **parceiro de normas e regras** que já existe
(`parceiros_normas.json`, spec 20261226-2234): especialista em educação e nas normas do Conselho da rede. Hoje há dois:
`normas-maceio` (rede municipal de Maceió) e `normas-alagoas` (rede estadual de Alagoas). Ele já é aberto pelo link
"Normas e regras da rede" (`abrirNormas`: o turno vai com `edutrilha_modo = "normas"` e o servidor escolhe o parceiro
da rede da pessoa). Professor de outra rede ainda não tem esse parceiro.

## Glossário

- **Professor:** perfil DOCENTE, e o gestor que também dá aula quando está no "modo professor".
- **Gestor:** gestor escolar (GESTOR_ESCOLAR) e gestor da rede (GESTOR_REDE).
- **Especialista:** parceiro de um componente (MT ou LP) e de um ano (1º ao 9º), do mapa
  `contexto/mapa_parceiros.json`. O servidor escolhe o especialista pela turma e pelo componente; o navegador só pede.
- **Painel do professor:** página nova, um lugar só com os recursos do professor.
- **Leitura imersiva:** ler um PDF, EPUB ou link com a IA ao lado (upstream `/learning/reading`).
- **Escrita com IA:** o Co-Writer do upstream (`/co-writer`), com o nome mudado na tela.
- **Ações de IA da escrita:** as rotas do Co-Writer que chamam o modelo (`actions/edit`, `edit-react`,
  `edit-react/stream`, `automark`) e as conversas presas a uma linha da página (`threads`), se chamarem o modelo.
- **Cota:** a cota de uso por janela e por semana (`edutrilha/cota`), já ampliada para o gestor (spec 20261224-1643).

## Requisitos

### R1. Painel do professor: um lugar fácil de achar

**User story:** Como professor, eu quero um lugar só com os especialistas, os livros e o banco de questões, para não
precisar procurar cada recurso numa tela diferente.

1. THE Tutor SHALL ter uma página "Painel do professor" para o professor (docente e gestor no modo professor).
2. THE painel do professor SHALL ser a **página inicial** do professor: depois do login e ao clicar em "Início", como o
   Painel do admin e o Painel do gestor já são para os seus perfis (regra do Thiago, 29/12: o painel é sempre a página
   inicial de qualquer perfil). O chat continua a um clique ("Nova conversa" e o menu lateral).
2a. WHEN o gestor passa ao modo professor, THE início SHALL ser o painel do professor; ao voltar ao modo gestor, o
   painel do gestor.
3. THE painel SHALL seguir a identidade atual (cartões claros, azul suave, sem degradê azul-marinho).
4. WHEN quem abre o painel é administrador (sem "ver como") ou gestor fora do modo professor, THE Tutor SHALL levá-lo à
   tela que já é dele (painel do admin ou do gestor), sem erro.

### R2. Especialistas das turmas

**User story:** Como professor, eu quero conversar com o especialista de Matemática e o de Língua Portuguesa do ano das
minhas turmas, para preparar aulas e atividades com quem conhece aquele ano.

1. THE painel SHALL mostrar, para cada ano das turmas do professor, um cartão do especialista de Matemática e um de
   Língua Portuguesa desse ano.
2. WHEN o professor tem várias turmas do mesmo ano, THE painel SHALL mostrar os especialistas desse ano uma vez só e
   deixar escolher a turma ao abrir a conversa (ou abrir com a primeira turma, com a troca à mão: decidir no design).
3. WHEN o professor clica num especialista, THE Tutor SHALL abrir a conversa com a turma e o componente já escolhidos,
   de modo que responda o especialista certo (o servidor continua decidindo o parceiro).
4. IF o ano da turma não tem especialista no mapa (educação infantil, ensino médio, EJA, ano sem parceiro), THEN THE
   cartão SHALL aparecer desabilitado com o motivo ("Ainda sem especialista para este ano").
5. IF o professor não tem turma, THEN THE área dos especialistas SHALL aparecer desabilitada com o motivo "Para quem tem
   turma", como nos cartões de hoje.
6. THE painel SHALL não mostrar nome de aluno nem nome de pessoa; nome de turma e escola pode, como já aparece no chat.

### R3. Parceiro pedagógico

**User story:** Como professor, eu quero um parceiro para as dúvidas gerais (planejamento, avaliação, inclusão,
relação com a turma), que não dependem de ano nem de componente.

1. THE painel SHALL ter um cartão "Parceiro pedagógico", aberto a todo professor cuja rede tem parceiro de normas, com
   ou sem turma.
2. WHEN o professor clica nele, THE Tutor SHALL abrir a conversa sem turma, no modo normas, como o link "Normas e regras
   da rede" faz hoje (o servidor continua escolhendo o parceiro pela rede).
3. IF a rede do professor não tem parceiro de normas, THEN THE cartão SHALL aparecer desabilitado com o motivo ("Ainda
   não disponível na sua rede").
4. THE cartão SHALL dizer em uma linha para que serve, no tom do cartão de normas do gestor (proposta: "Faltas,
   conselho de classe, avaliação, inclusão, ECA e as regras da sua rede"; texto final no design).
5. THE link "Normas e regras da rede" de hoje SHALL continuar onde está.

### R4. Livros e banco de questões no painel do professor

1. THE painel SHALL ter a entrada "Livros", que abre a estante dos livros publicados (os 4 do 9º ano hoje).
2. THE painel SHALL ter a entrada "Banco de questões", que abre `/banco-de-questoes`.
3. IF o professor não tem turma, THEN THE entrada "Banco de questões" SHALL aparecer desabilitada com "Para quem tem
   turma" (mesma regra dos cartões de hoje).
4. THE cartões de "Toda a aprendizagem" SHALL continuar como estão (os livros ficam nos dois lugares).

### R5. Painel do gestor: entradas novas

**User story:** Como gestor escolar ou da rede, eu quero abrir os livros, ler documentos longos e escrever com a IA a
partir do meu painel, para preparar planos e documentos importantes.

1. THE painel do gestor (`/painel-do-gestor`) SHALL ganhar três entradas: "Livros", "Leitura imersiva" e "Escrita com
   IA", para gestor escolar e gestor da rede.
2. THE "Escrita com IA" SHALL ser o nome do Co-Writer no painel do gestor e nos cartões. A página do Caderno mantém o
   título "Caderno" (ajuste aprovado em 29/12: menos chamadas nas telas do upstream, que mudam com frequência).
3. THE entrada "Leitura imersiva" SHALL trazer estes exemplos de uso, escritos para o gestor:
   - ler uma resolução do PDDE ou do Fundeb e perguntar "o que muda para a minha escola?";
   - ler o boletim do Saeb ou do Ideb da rede (PDF do Inep) e pedir os 3 pontos de atenção;
   - ler o PPP atual antes de revisá-lo;
   - ler o Plano Municipal de Educação e conferir as metas;
   - ler a BNCC ou o ReCAL de um componente para alinhar o plano.
4. THE entrada "Escrita com IA" SHALL trazer estes exemplos de uso:
   - plano de ação depois do resultado do Ideb;
   - ofício ou relatório para a secretaria ou o conselho;
   - revisão do PPP, trecho por trecho;
   - pauta e ata da reunião pedagógica ou do conselho de classe;
   - comunicado às famílias.
5. THE exemplos SHALL ser curtos (uma linha cada), sem definições longas (preferência do gestor: números e ação).
6. WHEN o gestor está no modo professor, THE Tutor SHALL mostrar o painel do professor (R1), com os mesmos limites do
   professor: sem Leitura imersiva, sem as ações de IA da Escrita com IA e sem Trilha de Domínio. Para usar as duas
   ferramentas, ele volta ao modo gestor.

### R6. Leitura imersiva e Escrita com IA: só gestor, dentro da cota

1. THE Leitura imersiva e as ações de IA da Escrita com IA SHALL estar abertas no servidor só para gestor escolar e
   gestor da rede **no modo gestor**, e para o administrador.
2. WHEN o gestor usa a IA em uma das duas ferramentas, THE uso SHALL ser registrado na conta dele e contar na cota dele.
3. WHEN o gestor está bloqueado pela cota, THE Tutor SHALL recusar a ação de IA com a mesma mensagem da cota do chat, e
   deixar ler e editar o que já existe.
4. THE verificação da cota nas duas ferramentas SHALL falhar aberta como a do chat: só um bloqueio deliberado recusa;
   erro de medição deixa seguir.
5. THE Leitura imersiva SHALL aceitar envio de arquivo (PDF, EPUB) e link pelo gestor, com os limites de tamanho do
   upstream; o aviso "Não envie documentos com dados de alunos" fica no cartão do painel do gestor, por onde ele entra
   (ajuste aprovado em 29/12, mesmo motivo do R5.2).
6. THE cartão "Leitura imersiva" de "Toda a aprendizagem" SHALL ficar ativo para o gestor e continuar desabilitado
   para o professor.

### R7. Fechar no servidor, para o professor

1. THE servidor SHALL recusar ao professor (docente, e gestor no modo professor) as ações de IA da Escrita com IA.
2. WHEN o gestor está no modo professor, THE servidor SHALL tratá-lo como professor nas três ferramentas (Leitura
   imersiva, ações de IA da escrita, Trilha). Achado: hoje o modo do gestor fica só no navegador (`localStorage`) e
   chega ao servidor apenas dentro do turno do chat; as rotas da leitura e da escrita não o recebem. O design define
   como o modo chega a essas rotas. Como o gestor pode usar as ferramentas no modo gestor, esse limite organiza o uso;
   a barreira de custo continua sendo a cota.
3. THE servidor SHALL continuar permitindo ao professor guardar, ler, editar e apagar notas e cadernos (as rotas sem
   IA de `/api/notebooks` e `/api/documents`), como hoje.
4. THE servidor SHALL recusar a Trilha de Domínio ao professor e ao gestor: o modo `mastery_path` no chat e as rotas
   `/api/mastery-paths` e `/api/dashboard/learning-library/mastery`.
5. THE servidor SHALL continuar recusando a Leitura imersiva ao professor.
6. THE administrador SHALL continuar com tudo, como hoje.
7. THE recusa SHALL ser a mesma do upstream (403) e a tela não deve mostrar o recurso fechado como se funcionasse.

### R8. Regras do fork, custo e privacidade

1. THE lógica nova SHALL ficar em módulos do fork; num arquivo do upstream entra só a chamada, com o comentário
   "fork (EduTrilha)". Cada arquivo do upstream tocado entra na tabela de `specs/docs/como-estender-o-fork.md` e ganha um
   teste de guarda de sync.
2. THE implementação SHALL não chamar IA nas tarefas; teste de API, se preciso, só com o gpt-4.1-mini.
3. THE painéis SHALL nunca exibir nome de pessoa nem saldo do PDDE.
4. THE Tutor SHALL não mudar esquema de banco nem infraestrutura.

## Perguntas para o Thiago (todas respondidas em 29/12)

1. ~~Parceiro pedagógico~~ **respondida (29/12):** é o parceiro de normas e regras da rede (R3).
2. ~~Gestor no modo professor~~ **respondida (29/12):** no modo professor o gestor fica limitado como o professor
   (R5.6, R7.2).
3. ~~Envio de arquivo~~ **respondida (29/12):** liberar PDF, EPUB e link com os limites do upstream, com o aviso "Não
   envie documentos com dados de alunos" (R6.5).
4. ~~Nome~~ **respondida (29/12):** "Escrita com IA" (R5.2).
5. ~~Onde fica o painel do professor~~ **respondida (29/12):** os painéis são sempre a página inicial de qualquer perfil
   (R1.2).

## Fora do escopo

- Liberar Trilha de Domínio ou Leitura imersiva ao professor (voltam em períodos de formação, por spec própria).
- Mudar os limites da cota ou o peso por modelo.
- Livros novos ou outros anos (spec do acervo).
- Especialistas de outros componentes (Ciências, História etc.) ou do ensino médio.
- Deploy e produção (só com ok, depois da conferência local).
