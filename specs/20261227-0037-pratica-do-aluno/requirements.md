# Requirements: Prática do aluno sem IA, ligada ao EduTrilha

Status: v3 (27/12/2026). v2 aprovada (R5.3 em 30 dias). v3 acrescenta o caminho "misto" escolhido pelo Thiago
(aproveitar o DeepTutor sem abrir o chat ao aluno), escala de prova de conceito (várias escolas, 100 alunos simultâneos, com radar para crescer) e merge com o upstream (R1, R10–R12). v4 (27/12, aguardando ok): R13, sessão única e aviso de entrada duplicada; PIN adiado.

## Introdução

O banco do Tutor (`tutor.questoes`, Postgres do EduTrilha) tem 1.856 questões ativas, todas com gabarito: 471 sementes do
EduTrilha (240 LP, 231 MT) e 1.385 variantes geradas pelo Tutor. Hoje elas só são usadas pelo parceiro no chat (ferramenta
`banco_questoes`) e na impressão. A tela "Banco de questões" do DeepTutor lê outra coisa (SQLite, `notebook_entries`), por
isso aparece vazia.

A ideia é abrir o Tutor para os alunos com **só uma coisa**: resolver questões do banco e ver a resolução. Sem chat, sem
parceiros, sem Criar, sem voz, **sem nenhuma chamada a modelo de IA**. Custo por aluno ≈ zero.

O aluno **é o aluno do EduTrilha**, não um cadastro à parte: o Tutor sabe a turma e a **estação** dele em cada componente,
indica questões da estação, e o **parceiro do professor** consegue ver se ele está praticando.

O que já existe e é reaproveitado:
- `tutor.questoes`: enunciado, texto-base, alternativas, gabarito, descritor, nível da escala, figura SVG e
  `nota_pedagogica`, que já traz a conta e o porquê de cada alternativa errada (começa com "Nível N da escala: …", linha do
  professor).
- `tutor_leitura.turma_estudantes` (turma, estudante, nome de exibição, situação) e `tutor_leitura.estacao_resultados`
  (estação = `faixa` por estudante e componente, com nível, proficiência e acertos por descritor, por rodada).
  `estacao_objetivos` liga cada estação aos níveis da escala que ela trabalha.
- Contexto da conversa (spec 20261211-1000): o professor escolhe turma e estação; o aluno vai ao modelo só como
  `ALUNO_` + hash do id (`contexto/codigos.py`); nome só na tela.
- `banco_questoes/ferramenta.py`: a ferramenta do parceiro (buscar, ver, cadernos).
- `papel.py`: papel da tela num lugar só.

Hoje o EduTrilha tem só alunos de demonstração (420, em 14 turmas, 840 resultados de estação), e aluno ainda não tem
login lá. A estrutura, porém, já é a definitiva: quando os alunos reais forem cadastrados, a Prática funciona sem mudança.

## Glossário

- **Aluno**: é sempre um `estudante_id` do EduTrilha. **Não é conta do DeepTutor**: tem uma sessão própria da Prática.
  Só enxerga a Prática.
- **Estação**: a faixa do aluno num componente, pela rodada de avaliação mais recente publicada. LP e MT têm estações
  diferentes para o mesmo aluno.
- **Prática**: a tela do aluno: escolher questão, responder, ver se acertou e ler a resolução.
- **Resolução**: a `nota_pedagogica` sem a linha "Nível N da escala".
- **Tentativa**: uma resposta do aluno a uma questão (alternativa, acerto, data, estação do aluno naquele momento).
- **Parceiro do professor**: o especialista com que o professor conversa no chat.

## Requisitos

### R1. Papel "aluno" sem acesso a IA

**User story:** como responsável pelo custo, quero que o aluno só tenha a Prática, para abrir o Tutor a muitos alunos sem
gastar com IA.

1. O aluno NÃO DEVE ter conta no cadastro de usuários do DeepTutor nem token do DeepTutor. A sessão do aluno DEVE ser da
   Prática (do fork) e valer só nas rotas da Prática.
2. A tela do aluno DEVE mostrar só a Prática (e sair). Chat, parceiros, Criar, voz, cadernos, bases de conhecimento e
   configurações NÃO DEVEM aparecer.
3. QUANDO a sessão do aluno chama qualquer rota do DeepTutor (chat, websocket, Criar, voz, quiz, correção por IA, etc.),
   o backend DEVE recusar (401), mesmo que a chamada não venha da tela.
4. A Prática NÃO DEVE chamar modelo de IA em nenhum passo: a conferência é a comparação com o gabarito.
5. Defesa extra: QUANDO uma conta do DeepTutor tiver perfil `ALUNO` (ex.: um login futuro mal configurado), a política
   DEVE negar todo modo de IA e toda superfície do upstream (papel `aluno`, já feito na tarefa 3).

### R2. Entrada do aluno, sempre como estudante do EduTrilha

**User story:** como aluno, quero entrar de um jeito simples; como professor, quero que seja o aluno da minha turma.

1. O aluno da Prática DEVE ser identificado pelo `estudante_id` do EduTrilha. O Tutor NÃO DEVE criar aluno que não exista
   em `turma_estudantes`.
2. Enquanto o aluno não tem login no EduTrilha: o professor DEVE poder gerar, para uma turma sua, um **código da turma**
   (curto, com validade); o aluno entra com o código e escolhe seu nome (nome de exibição) na lista da turma.
3. QUANDO o código está vencido ou não existe, o sistema DEVE recusar sem dizer qual parte errou e limitar tentativas por
   origem (como o login de hoje).
4. O professor DEVE poder desativar o código a qualquer momento; as sessões de aluno daquela turma DEVEM cair.
5. QUANDO o EduTrilha tiver login com perfil aluno, essa entrada DEVE poder substituir o código (como a entrada já logada do
   professor), abrindo a mesma sessão da Prática, no mesmo `estudante_id` e no mesmo histórico (sem criar conta do
   DeepTutor). A ligação em si fica para uma spec futura; aqui só não
   pode ser impedida.

### R13. Identidade do aluno: PIN e sessão única (acrescentado pelo Thiago em 27/12, v4)

> 27/12: **PIN fora do primeiro teste** (Thiago avaliando se é viável). Valem agora só 13.5 e 13.6 (sessão única e
> aviso ao professor). 13.1–13.4 e 13.7 ficam escritos para uma rodada futura.

**User story:** como professor, quero confiar que as respostas de um aluno são dele, para ver pontos fortes e fracos de
verdade; como aluno, quero entrar sem senha difícil.

1. Cada aluno da turma DEVE ter um **PIN de 4 dígitos**, gerado pelo professor. Para entrar, o aluno DEVE digitar o código
   da turma, escolher o nome e digitar o PIN. Sem PIN certo, NÃO DEVE entrar.
2. O professor DEVE poder gerar os PINs da turma de uma vez, numa lista para imprimir (nome + PIN), e gerar um PIN novo
   para um aluno só (esqueceu ou vazou). PIN novo invalida o anterior.
3. QUANDO o PIN erra 5 vezes seguidas, a entrada daquele aluno DEVE travar por 15 minutos, com mensagem simples
   ("Muitas tentativas. Espere um pouco ou fale com seu professor."). O limite por origem (R2.3) continua.
4. O PIN NÃO DEVE ser guardado como texto: o professor só o vê no momento em que gera.
5. Cada aluno DEVE ter **uma sessão ativa por vez**. QUANDO o mesmo aluno entra em outro aparelho, a sessão anterior DEVE
   cair, com o aviso "Seu nome entrou em outro aparelho. Se não foi você, avise seu professor."
6. A entrada duplicada DEVE ficar registrada (aluno, data e hora; sem IP nem aparelho), e o professor DEVE ver, na página
   da turma, um aviso por aluno com entradas duplicadas nos últimos 7 dias.
7. QUANDO o login de aluno do EduTrilha chegar (R2.5), ele DEVE poder substituir o PIN, mantendo a sessão única.

### R3. A estação do aluno guia a Prática

**User story:** como aluno, quero treinar o que é da minha estação e ver o caminho para a próxima.

1. A Prática DEVE saber a estação do aluno em cada componente (`estacao_resultados`, rodada publicada mais recente).
2. A tela DEVE mostrar, por componente, "estação atual → próxima estação" (metáfora das estações).
3. A ordem padrão das questões DEVE priorizar: (a) os níveis da escala da estação atual (`estacao_objetivos`), (b) os
   descritores em que o aluno foi mal na avaliação, (c) questões que ele ainda não fez.
4. QUANDO o aluno não tem estação num componente (sem avaliação), a Prática DEVE mostrar as questões liberadas sem essa
   priorização e sem inventar estação.
5. QUANDO sai uma rodada nova, a estação DEVE mudar sozinha na próxima entrada do aluno.

### R4. Escolher e resolver questões

1. A Prática DEVE mostrar só as questões liberadas para a turma do aluno (R6), com filtro por componente e descritor.
2. A questão DEVE aparecer com texto-base, enunciado, figura (quando houver) e alternativas, sem id, sem gabarito, sem nível
   e sem nota antes de responder (nem na resposta da API).
3. QUANDO o aluno marca uma alternativa e confirma, o sistema DEVE dizer se acertou, mostrar a alternativa certa e a
   resolução.
4. O aluno DEVE poder seguir para a próxima questão e refazer uma que já fez.
5. QUANDO não há questão liberada, a tela DEVE dizer isso em linguagem simples ("Seu professor ainda não liberou questões").

### R5. Registro das tentativas e o que o professor vê

1. Cada tentativa DEVE ser gravada no Postgres (esquema `tutor`): estudante, turma, questão, alternativa, acerto, data e a
   estação do aluno no componente naquele momento.
2. O aluno DEVE ver o próprio resumo: quantas fez, quantas acertou, por descritor.
3. Na página da turma (`/turma/[id]`), o professor DEVE ver por aluno: última prática, questões feitas e acertos nos últimos
   30 dias, por componente, junto da estação.
4. O aluno NÃO DEVE ver dados de outro aluno.

### R6. O professor libera as questões

1. O professor DEVE poder liberar para uma turma questões por componente e descritor, ou "as da estação de cada aluno".
2. O professor DEVE poder retirar uma liberação.
3. Só questões ativas (`removido_em` nulo) DEVEM aparecer.

### R7. O parceiro do professor sabe se o aluno está praticando

**User story:** como professor, quero perguntar ao meu parceiro "quem da estação 2 não praticou esta semana?" e receber a
resposta com dados reais.

1. A ferramenta do parceiro DEVE ter uma consulta de prática, por turma e, opcionalmente, por estação ou aluno, que devolva
   para cada aluno: código `ALUNO_…`, estação por componente, última prática, questões feitas, acertos e descritores com
   mais erros no período (padrão: 30 dias, como R5.3).
2. A consulta DEVE respeitar o alcance do professor (só turmas dele; gestor no modo professor, as do seu alcance).
3. O aluno DEVE ir ao modelo **só pelo código** `ALUNO_…`, nunca pelo nome; a troca código → nome continua só na tela, como
   no contexto da conversa.
4. QUANDO o professor escolheu turma e estação no contexto da conversa, o bloco enviado ao modelo DEVE ganhar, por aluno,
   um resumo curto da prática (ex.: "praticou 12, acertou 8, última 26/12"), dentro dos limites de tamanho atuais.
5. QUANDO a turma não tem nenhuma prática, a ferramenta DEVE dizer isso, e o parceiro NÃO DEVE inventar números.

### R9. A prática entra no calendário (acrescentado pelo Thiago em 27/12)

**User story:** como aluno, quero ver no calendário os dias em que pratiquei; como professor, quero ver no meu calendário
os dias em que a turma praticou.

1. QUANDO o aluno responde uma questão, o calendário **do aluno** DEVE ter, naquele dia, um evento de dia inteiro por
   componente com o resumo do dia (ex.: "Prática de Matemática: 8 questões, 6 certas"), atualizado a cada resposta (um
   evento por dia e componente, nunca um por questão).
2. O aluno DEVE ver esse calendário num calendário do mês dentro da Prática (sem abrir a tela `/calendar` do DeepTutor,
   que levaria junto a superfície do chat). Como o aluno não tem conta do DeepTutor, o calendário dele é montado das
   tentativas no Postgres (sem um arquivo de calendário por aluno).
3. O calendário **do professor** da turma DEVE ter, naquele dia, um evento de dia inteiro por turma e componente com o
   resumo da turma (ex.: "Prática 9º A, Matemática: 14 alunos, 120 questões, 72% de acerto"), com link para a página da
   turma. Sem nome de aluno.
4. Os eventos do professor DEVEM ficar num calendário próprio ("Prática dos alunos"), que a pessoa pode esconder, e NÃO DEVEM ter
   lembrete.
5. QUANDO gravar no calendário falha, a resposta do aluno NÃO DEVE falhar (o calendário é efeito, não condição).

### R10. Revisão espaçada e caderno de erros do aluno (o que o DeepTutor já faz, sem o chat)

**User story:** como aluno, quero que a questão que errei volte depois, para eu fixar.

1. Cada questão respondida pelo aluno DEVE ter um estado de revisão (próxima data), calculado pelo **mesmo agendador do
   DeepTutor** (`services/practice/scheduler.py`), usado como biblioteca, sem copiar o código.
2. A nota da revisão DEVE vir da resposta, sem pedir ao aluno: errou → "de novo"; acertou → "bom".
3. A Prática DEVE ter "Revisar" (questões vencidas hoje, primeiro as erradas) e "Meus erros" (questões cuja última
   tentativa foi errada).
4. A ordem da R3.3 DEVE pôr as revisões vencidas antes das questões novas.
5. O estado de revisão DEVE ficar no Postgres (por aluno e questão), não no SQLite do DeepTutor.

### R11. O professor traz as questões para o "Praticar" e o "Banco de questões" do DeepTutor

**User story:** como professor, quero estudar e montar listas com as nossas questões nas telas do DeepTutor, com revisão
espaçada, análises e calendário que ele já tem.

1. O professor DEVE poder trazer para o seu banco do DeepTutor as questões de um componente, de descritores ou de uma
   estação, com enunciado, alternativas, gabarito e resolução (campo de explicação).
2. A importação DEVE usar o caminho de importação do próprio DeepTutor (o mesmo da planilha), sem tabela nova no SQLite.
3. Trazer de novo NÃO DEVE duplicar: questão já trazida é pulada (pelo id do banco do Tutor, guardado na origem).
4. Questão com figura DEVE levar a figura, ou ficar de fora com aviso (o importador do DeepTutor pode não aceitar SVG).
5. Nenhuma chamada a IA na importação.

### R12. Escala da prova de conceito (várias escolas), com radar para crescer

**User story:** como responsável pelo Tutor, quero abrir a Prática em várias escolas sem atrapalhar os professores nem o
EduTrilha, e saber o que olhar antes de crescer.

1. Alunos NÃO DEVEM entrar no `users.json` do DeepTutor (lido a cada requisição de qualquer pessoa) nem ganhar pasta,
   SQLite ou calendário próprios no disco: todo dado do aluno fica no Postgres. (Também é o que garante R1.1.)
2. Meta da prova de conceito: **várias escolas, 100 alunos respondendo ao mesmo tempo** (até ~2.000 cadastrados), com
   resposta típica abaixo de 300 ms, sem piorar o chat dos professores.
3. A Prática NÃO DEVE abrir mais que um número fixo e pequeno de conexões ao Postgres do EduTrilha (que aceita 100 no
   total e é dividido com o próprio EduTrilha): pool do fork com limite e fila curta.
4. Um teste de carga com 100 alunos simultâneos DEVE medir a meta da R12.2 e o número máximo de conexões abertas antes
   de abrir para alunos reais.
5. O que passa disso (caches compartilhados, `users.json` dos professores, SQLite por conta, milhares de simultâneos)
   fica **fora desta spec**, em `specs/docs/radar-de-escala.md`, que vale para alunos e professores.

### R8. Separação, custo e testes

1. Tudo no fork (`deeptutor/edutrilha/`, `web/features/edutrilha/`). Se precisar mexer em arquivo do upstream (ex.: destino
   após o login, bloqueio de rotas), parar e pedir ok.
1a. O que for usado do DeepTutor (agendador, calendário, importação, componentes de tela) DEVE ser chamado por um
   adaptador do fork, um por recurso, cada um com teste de contrato que quebra se um sync mudar a API; nada do upstream é
   copiado.
2. A Prática NÃO DEVE usar a tela "Banco de questões" do DeepTutor (SQLite); lê `tutor.questoes` direto.
3. Leitura do EduTrilha só pelas views de `tutor_leitura`; se faltar coluna (ex.: login do aluno), vira pedido ao EduTrilha.
4. Testes: conta `aluno` recebe 403 em rotas de IA; o gabarito não sai na API antes da resposta; aluno de uma turma não vê
   questões nem tentativas de outra; código vencido recusa; a ferramenta do parceiro não devolve nome e não passa do
   alcance; estação certa pela rodada mais recente.

## Perguntas (com a resposta que assumo se não houver outra)

1. ~~Entrada do aluno~~ **Respondido (27/12):** entrada genérica por código da turma por ora; o login de aluno do EduTrilha
   substitui depois (R2.5).
2. ~~De onde vêm os nomes~~ **Respondido (27/12):** da turma no EduTrilha, nunca cadastro à parte (R2.1).
3. **Resolução.** A `nota_pedagogica` (sem a linha "Nível N") serve para o aluno? **Assumo que sim** na 1ª versão; reescrever
   em linguagem de aluno, em lote, fica para depois (custo único, pedir ok antes).
4. **O que fica liberado.** Só o que o professor liberar (R6)? **Assumo que sim.**
5. **Ano.** Hoje o banco é só 9º ano. **Assumo: só turmas de 9º ano** podem gerar código.
6. **Tentativa que conta para o professor.** **Assumo: a 1ª tentativa** de cada questão conta nos acertos do professor e do
   parceiro; refazer conta como prática, não como acerto.
7. **A prática volta ao EduTrilha?** Mandar as tentativas para o EduTrilha (ex.: para a ficha do aluno lá) não entra nesta
   spec. **Assumo que não**, por ora; fica no esquema `tutor`, que o EduTrilha já pode ler.
