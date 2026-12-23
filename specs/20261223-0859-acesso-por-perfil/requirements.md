# Requisitos: o Tutor de acordo com o perfil (gestor com o seu parceiro)

> 23/12/2026. Decisões D1–D3 tomadas pelo Thiago no mesmo dia (abaixo). Pedido do Thiago: "uma customização de acesso de acordo com o perfil,
> um perfil gestor deve ter acesso ao seu parceiro". Continua `specs/20261220-1500-parceiros-gestor` (decisões 6, 10
> e 11 de lá valem aqui).

## Como está hoje

- No login, o gestor (`GESTOR_ESCOLAR` ou `GESTOR_REDE`) recebe o parceiro da sua rede (`politica_docente.conceder_modelo`
  → `gestor/acesso.parceiros_da_conta`), e cada mensagem dele vai a esse parceiro (`contexto/ligacao._rota_do_gestor`).
- **A tela não mostra isso.** O gestor vê a home do professor: "Peça um plano de aula, questões ou uma ideia para a
  turma", sem dizer com quem ele fala. Nada indica que existe um "Parceiro do Gestor · Maceió".
- **Gestor sem parceiro cai no chat genérico** (sem base de conhecimento, sem o banco do Observatório), com o mesmo
  convite do professor. Em produção, hoje, isso vale para todo gestor que não é de Maceió: só a rede de Maceió está
  cadastrada com código IBGE no EduTrilha (17 gestores vinculados); Murici, Palmeira dos Índios e a rede estadual
  ainda não existem lá (tarefa T1c2b da spec dos parceiros, pendente).
- Quem é gestor e também dá aula (ex.: diretora que leciona na própria escola) fica sempre como gestor: o perfil é o
  mais abrangente (`ROLE_PRIORITY`), e as turmas dela não aparecem.

## Glossário

- **Perfil**: `DOCENTE`, `GESTOR_ESCOLAR` ou `GESTOR_REDE`, vindo do EduTrilha no login.
- **Parceiro do gestor**: um dos quatro (Maceió, Murici, Palmeira dos Índios, Alagoas), escolhido pelo vínculo.
- **Home**: a tela inicial do chat, antes da primeira mensagem.

## Requisitos

### Requisito 1: O gestor vê o seu parceiro

**User Story:** Como gestor, quero saber, ao entrar, que estou falando com o parceiro da minha rede, para perguntar o
que ele sabe responder.

1. WHEN um gestor com parceiro abrir a home, THE Tutor SHALL mostrar o nome do parceiro ("Parceiro do Gestor ·
   Maceió") e uma frase do que ele faz (indicadores da rede, Ideb e Saeb, financiamento, metas).
2. THE convite da caixa de texto SHALL ser de gestor (ex.: "Pergunte sobre os indicadores, o financiamento ou as metas
   da sua rede"), e não o do professor.
3. THE home do gestor SHALL NOT mostrar a escolha de turma nem a frase "que tal uma atividade para o 5º Ano B".
4. THE home do gestor SHALL ter um link para a página da sua rede no Observatório
   (https://edutrilha.com.br/observatorio, rota do município ou do estado).
5. THE conversa do gestor SHALL indicar, como hoje, que a resposta veio do parceiro (sem a resposta presa em
   "chamadas de ferramentas").

### Requisito 2: Gestor sem parceiro não cai no chat genérico

**User Story:** Como Thiago, não quero que um gestor de rede ainda não habilitada receba respostas sem base, como se
fossem do parceiro.

1. IF o gestor não tiver parceiro (rede fora das quatro, rede sem código IBGE, banco do EduTrilha fora do ar), THEN THE
   home SHALL dizer que o parceiro da rede dele ainda não está disponível, e SHALL indicar o Observatório.
2. THE decisão do que ele pode fazer nesse caso é do Thiago (ver "Decisões a tomar", D1).
3. THE regra SHALL ser aplicada no servidor (no turno), e não só na tela.

### Requisito 3: Gestor que também dá aula

1. THE decisão de como atender quem é gestor e docente é do Thiago (D2).

### Requisito 4: O professor não muda

1. THE conta `DOCENTE` SHALL continuar com a home de hoje (turmas, estações, especialistas de Matemática e Português).
2. THE conta `DOCENTE` SHALL NOT ver nem alcançar parceiro do gestor (já garantido no servidor; ganha teste de tela).

### Requisito 5: Produção

1. THE redes de Murici, Palmeira dos Índios e a estadual de Alagoas SHALL existir no EduTrilha de produção com o
   código IBGE (municipais) ou a UF (estadual), para os gestores delas receberem o parceiro (T1c2b; só com ok).

## Decisões do Thiago (23/12/2026)

- **D1. Gestor sem parceiro próprio vai ao Parceiro do Gestor · Alagoas** (rede fora das quatro, sem código IBGE ou
  banco fora do ar). A home avisa que a rede ainda não tem parceiro próprio. Substitui o requisito 2.1 e o 1.7 da spec
  dos parceiros.
- **D2. Gestor que também dá aula ganha a troca "Como gestor / Como professor".** No modo professor: turmas, estações
  e especialistas, como o docente. O servidor confere que ele tem turmas na Ficha; o navegador só pede.
- **D3. O gestor mantém as ferramentas do professor**; só mudam a home e o destino da conversa.

## Achado durante o trabalho (23/12/2026)

A cada login, a concessão era regravada só com os parceiros do gestor: o professor perdia, no login seguinte, o
especialista que o Administrador tinha atribuído (Matemática, Português). Corrigido: o login preserva os parceiros
atribuídos que não são do gestor e refaz só os do gestor. O destino da conversa do gestor só pode ser um parceiro do
gestor, nunca um especialista do professor.
