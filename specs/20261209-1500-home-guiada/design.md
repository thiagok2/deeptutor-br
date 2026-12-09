# Design Document: home guiada do EduTrilha Tutor

> Versão 4 (09/12/2026: resultado do ensaio 1.1, a política do docente não cabe no molde infantil). Versão 3: modelo de IA do docente. Versão 2: perfis do EduTrilha. Aprovada na v1; a v2 só acrescenta a seção de perfis. Requisitos: [requirements.md](requirements.md) (v3).

## Visão geral

Dois mecanismos que o upstream já tem fazem a maior parte do trabalho. A ideia
é usá-los, e escrever código do fork só onde eles não alcançam.

| Necessidade | Mecanismo do upstream | O que falta |
|---|---|---|
| **Esconder** controles na Home | `PageCustomization` (`hidden_modes`, `controls.skills/mcp/partners/preferences/voice/create`) | é **pessoal** (cada usuário tem o seu) e não cobre o menu do **+**, os atalhos Resolver/Pesquisar nem as Ideias |
| **Bloquear** no servidor | política de conta "aprendiz" (`learning_policy`): capacidades permitidas, sem ferramentas, sem busca na web, sem base de conhecimento, sem parceiro | o modelo pronto é de **criança** (só leitura, sem upload); precisa de uma versão **docente** |

Resultado: a escolha do que o professor vê fica em **um arquivo do fork**, e o
servidor aplica o mesmo critério para o que gasta.

## Arquitetura

```
Administrador                       Professor (conta vinculada)
  vê tudo (nada muda)                 vê a Home guiada
  + botão "Ver como professor"       servidor recusa o que gasta
        |                                   |
        v                                   v
  web/features/edutrilha/home-guiada.ts   deeptutor/edutrilha/politica_docente.py
  (Lista_de_Liberação + ideias)           (política de conta docente)
```

### 1. Lista de liberação (frontend)

Arquivo novo `web/features/edutrilha/home-guiada.ts`, um só lugar, uma linha
por recurso:

```ts
export const LISTA_DE_LIBERACAO = {
  composer: { voice: false, skills: false, mcp: false, partners: false,
              preferences: false, create: false, modelPicker: false },
  atalhos: ["explain", "plan", "practice"],        // resolver e pesquisar guardados
  menuMais: ["anexar-arquivo"],                    // demais tipos de recurso guardados
  modos: [/* a levantar: ver "Modos" */],
  ideias: "fixas",                                 // sem chamada ao modelo
} as const;
```

`telaDoProfessor(base)` devolve a personalização efetiva: para o Professor
ignora o que ele salvou e aplica a lista; para o Administrador devolve `base`
**sem alteração**.

### 2. Onde o código do fork se liga ao upstream (degrau 4, uma linha cada)

| Arquivo do upstream | Uma chamada para |
|---|---|
| `web/context/PageCustomizationContext.tsx` | `telaDoProfessor(value, { isAdmin, previa })` ao entregar o valor |
| `web/components/chat/home/ChatComposer.tsx` | esconder o seletor de modelo e o menu do **+** (filtra pelos `menuMais`) |
| `web/components/chat/home/StarterSuggestions.tsx` | filtrar os grupos (`atalhos`) e trocar a fonte das Ideias pela lista fixa |
| `web/components/auth/ProfileLink.tsx` (menu do usuário) | item **"Ver como professor"**, só para o Administrador |
| `deeptutor/edutrilha/auth.py` | gravar a política docente ao criar/atualizar a conta vinculada |

Cada ligação entra em `specs/docs/como-estender-o-fork.md` e tem teste.

### 2b. Contexto do professor: estações

`web/features/edutrilha/contexto-professor.ts` define `Estacao` (título, ano,
habilidades com código e texto) e `obterEstacoes()`. Hoje devolve **4 estações de
exemplo** com habilidades da matriz de Matemática do Saeb (BNCC, Inep 2022), em
texto oficial: Frações, Porcentagem e partes de um todo, Operações com números
naturais (5º ano) e Equações do 2º grau (9º ano). `pedidoDaEstacao(grupo,
estação)` gera o pedido de Explicar, Planejar ou Praticar. A tela já consome só
isso; quando o EduTrilha entregar as turmas e estações da pessoa, **só
`obterEstacoes` muda**.

Da pasta `drive` entram só os textos oficiais das matrizes. As duas planilhas de
simulado trazem nome de estudante por questão e **não são usadas**. O
Referencial Curricular de Alagoas (738 páginas) e a BNCC completa ficam para
ampliar as estações e, depois, para a base de conhecimento do Tutor (spec à
parte).

**Nível do aluno.** Cada pedido cita um nível no vocabulário do Saeb
(insuficiente, básico, proficiente, avançado) e orienta o pedido de acordo: do
nível insuficiente, retomar pré-requisitos com material concreto; do avançado,
desafios e generalizações. Hoje o nível é de exemplo (cada estação aparece com
um nível diferente em cada atalho); quando o EduTrilha entregar os dados da
turma, o nível virá dela ("12 alunos em nível básico em Frações"). Os PDFs de
escala da pasta `drive` usam faixas numéricas de proficiência, que serão ligadas
aos quatro níveis nessa etapa.

**Menu Modo escondido** (`controls.mode = false`): com a lista atual só sobrariam
Quiz e Trilha, e Quiz é o que o atalho Praticar já faz. A política do servidor
continua permitindo os três modos, para o menu voltar sem mexer no servidor.

### 3. Ideias fixas

`web/features/edutrilha/ideias.ts` guarda as 30 frases do anexo da spec. O
botão de atualizar sorteia outra, sem repetir a anterior. Nenhuma chamada ao
servidor ou ao modelo. Depois as frases serão adequadas ao material da
pasta Drive e das atividades (tarefa futura, fora desta spec).

### 4. Prévia para o Administrador

- Item **"Ver como professor"** no menu do usuário, **só quando `is_admin`**.
- Liga/desliga uma chave guardada no navegador (`edutrilha:previa-professor`);
  desligada por padrão.
- Com a chave ligada, aparece uma faixa discreta "Você está vendo como professor · Voltar" para ninguém esquecer o modo.
- Só muda a **apresentação**. O servidor continua tratando a pessoa como
  Administrador, então nada fica bloqueado para ele por engano.

### 5. Bloqueio no servidor (Requisito 4)

**Resultado do ensaio 1.1 (09/12/2026):** o molde "aprendiz" do upstream é um
contrato fechado, pensado para crianças, e **não serve ao docente**:

- só aceita as capacidades `chat`, `immersive_reading` e `mastery_path` (não aceita **Perguntas**);
- exige faixa etária de 6 a 15 anos;
- **trava a persona em "teacher"**, um tutor socrático que responde com perguntas em vez de entregar o plano de aula que o professor pediu;
- o servidor **valida o arquivo ao ler**: gravar uma política fora do molde faz a leitura falhar (`GrantStorageError`), e não dá para contornar escrevendo o arquivo à mão.

**Caminho escolhido** (provado em `tests/multi_user/test_edutrilha_politica_docente_ensaio.py`, 4 testes):

1. **A política do docente vem do fork**, não do arquivo de concessão: `deeptutor/edutrilha/politica_docente.py` devolve a política por perfil.
2. **Uma ligação nova no upstream**, de uma linha, em `deeptutor/multi_user/learning_access.py` (`learning_policy_for_user`): para conta vinculada ao EduTrilha que não é administradora, devolve a política do fork. O resto do upstream (recusar modo, cortar ferramentas, busca na web, base de conhecimento e parceiros) **funciona sem mudança**.
3. **O arquivo de concessão leva só o modelo** (`models.llm`), no formato válido, gravado ao vincular a conta.

| Campo | Valor docente | Efeito (testado) |
|---|---|---|
| capacidades permitidas | `chat`, `deep_question` (gerar questões), `mastery_path` (Trilha) | modo fora da lista é recusado (`solve` recusado no teste) |
| persona | **vazia** (sem tutor socrático) | professor recebe resposta direta |
| ferramentas, busca na web, base de conhecimento, parceiros | nenhuma | cortados no turno (testado) |
| superfícies | `chat` | livros e outras páginas recusadas (testado) |
| anexo de arquivo | permitido | a conferir no teste de ponta a ponta |
| voz | fora das rotas liberadas | microfone bloqueado (tarefa 2.2) |
| modelo de IA | o ativo do Administrador, em `models.llm` | ver achado abaixo |

O Administrador não tem política e segue com tudo.

**Efeito colateral aceito:** se alguém abrir a concessão de uma conta docente
na tela de administração e salvar, a validação do upstream reclama dos valores
do fork. Contas vinculadas não devem ser editadas por ali.

## Perfis: docente e gestores partem iguais

O login do EduTrilha já informa o papel (`DOCENTE`, `GESTOR_ESCOLAR`,
`GESTOR_REDE`, `ADMINISTRADOR`), mas hoje o Tutor guarda só "administrador ou
não". Para os perfis poderem **divergir depois**, o Tutor passa a guardar o
papel e a escolher a tela e a política **por perfil**:

```ts
// web/features/edutrilha/home-guiada.ts
const BASE_PROFESSOR = { /* a lista da seção 1 */ };
export const POR_PERFIL = {
  DOCENTE:        BASE_PROFESSOR,
  GESTOR_ESCOLAR: BASE_PROFESSOR,   // hoje igual ao docente
  GESTOR_REDE:    BASE_PROFESSOR,   // hoje igual ao docente
} as const;
```

```python
# deeptutor/edutrilha/politica_docente.py
POLITICA_POR_PERFIL = {
    "DOCENTE": POLITICA_DOCENTE,
    "GESTOR_ESCOLAR": POLITICA_DOCENTE,   # hoje igual
    "GESTOR_REDE": POLITICA_DOCENTE,      # hoje igual
}
```

Amanhã, dar mais recursos ao gestor da rede é trocar **uma linha** em cada
tabela. O Administrador do EduTrilha continua sendo administrador do Tutor e
segue sem política.

**O que muda para isso funcionar** (pequeno, no módulo do fork):

- `Person` ganha o campo `perfil`; `link_account` grava `edutrilha_role` no registro da conta, atualizado a cada login (como o nome).
- O status de autenticação (`/api/auth/status`) passa a devolver `perfil`, para a tela escolher a lista.
- Contas já vinculadas recebem o perfil no próximo login. Até lá, uma conta sem perfil gravado usa o padrão do docente (o mais restrito), nunca o do administrador.

### Achado da revisão: o docente precisa de um modelo concedido

Para uma conta que não é administradora, o servidor só oferece os modelos
**concedidos na conta** (`models.llm`). Conta sem concessão fica **sem modelo**,
mesmo com a chave configurada. Até agora só o administrador testou o chat.

Portanto, ao vincular ou atualizar a conta docente, o fork grava a concessão
do **modelo ativo do Administrador** (perfil e modelo escolhidos no catálogo):

- **Troca de modelo pelo Administrador:** vale para cada professor no **próximo login** (a concessão é refeita a cada entrada). Se isso for tarde demais, uma tarefa futura faz a concessão seguir o modelo ativo sem esperar o login.
- **Custo:** o professor só usa o modelo que o Administrador escolheu, sem seletor. Fica coerente com o princípio de custo mínimo.
- **Ensaio obrigatório (tarefa 1.1):** conferir que o docente envia uma mensagem e recebe resposta.

## Modos (a decidir)

Levantado no servidor em 09/12/2026 (`/api/capabilities/registered`): 11 modos.

| Id interno | O que é | Para o professor |
|---|---|---|
| `chat` | Conversar | **fica** |
| `deep_question` | gerar questões e quiz | **fica**, serve a "Praticar" e "Avaliar" |
| `mastery_path` | trilha de domínio de um assunto | **fica**, é o centro das "trilhas do saber" |
| `deep_solve` | resolver problema passo a passo | guardado (Resolver sai) |
| `deep_research` | pesquisa profunda com busca na web | guardado: custo alto |
| `visualize`, `math_animator`, `video_lesson`, `audio_overview` | gráficos, animação, vídeo e áudio | guardados: custo e exigem configuração |
| `immersive_reading` | leitura com material | guardado até haver material (pasta Drive) |
| `ask_questions` | o tutor pergunta ao aluno no meio da conversa | não é um modo da lista; segue com o `chat` |

**Aprovado pelo Thiago:** os três que ficam. Falta só o ensaio de ponta a ponta (6.2): confirmar que gerar questões e a trilha funcionam sem ferramentas e sem base de conhecimento, que é o que a política docente impõe.

## Riscos e verificações

1. **Anexo na política**: o modelo infantil proíbe upload de material de leitura; confirmar que o **anexo de arquivo na conversa** é um caminho diferente e continua funcionando para o docente.
2. **Persona travada**: o modelo infantil trava a persona em "teacher"; para docente, **não** travar. Verificar o efeito de deixar vazio.
3. **Telas fora da Home**: a barra lateral e outras páginas (cadernos, livros, painel) ainda mostram recursos. Esta spec cobre a **Home**; a barra lateral entra em uma segunda etapa, depois do levantamento (tarefa 1).
4. **Atualização do upstream**: as 5 ligações são linhas pequenas, listadas e testadas; um teste falha se o sync apagar uma delas, como nas outras specs.

## Testes

- Lista de liberação: o Professor não vê nada fora dela (teste que percorre os controles).
- Administrador: Home idêntica à de hoje (teste de regressão).
- Prévia: só aparece para Administrador; liga e desliga.
- Ideias: nunca chamam a rede; o sorteio não repete a frase anterior.
- Servidor: conta docente recebe 403 em voz, busca na web e modo guardado; conta Administrador, não.
- Ligações com o upstream: teste que confere cada uma (padrão das outras specs).

## Fora desta spec

Barra lateral e páginas internas; adequar frases ao material da pasta Drive;
liberação gradual dos recursos guardados (cada um com a sua spec ou tarefa).
