# Roteiro 1: criar o parceiro pela tela (Matemática 9º ano)

> Para o Thiago, primeira rodada. Nada aqui usa script: é só a interface do Tutor.
> Texto a colar: `especialistas/almas/geradas/matematica-9ano.md`.
> **Se a tela mostrar algo diferente do que está escrito aqui, anote o que viu**: o roteiro se corrige pelo que você encontrar.

## Antes de começar

1. Suba o Tutor local (o mesmo que você usa) e abra o navegador.
2. Abra o arquivo `almas/geradas/matematica-9ano.md` no editor. Você vai copiar daí: os campos do **Passo 1** e o bloco do **Passo 2** (de `# Alma` até a linha `---` final).

## Criar

Menu **Partners** > botão de novo parceiro (a tela se chama `Partners / New`). São cinco passos, com título no topo de cada um.

| Passo da tela | O que fazer | Esperado |
|---|---|---|
| **1. Identity** ("Who is this partner?") | **Name:** `Parceiro de Matemática 9º ano`. **Description:** o texto do arquivo. **Face:** escolha uma. **Reply language:** Português (Brasil). | Pode avançar. |
| **2. Soul** ("Give it a soul") | Abas: *Soul library*, *Clone a persona*, **Write your own**. Escolha **Write your own** e **cole o bloco da alma**. Use o botão **Preview** para ver como ficou formatado. | O texto aparece num editor chamado `SOUL.md`. |
| **3. Mind** ("Shape its mind") | **Primary model:** deixe o padrão do sistema na primeira vez. **Backup model:** *No backup*. **Tools:** deixe os padrões. | Anote qual modelo ficou. |
| **4. Library** ("Hand over some knowledge") | **Não adicione nada agora.** A base de conhecimento ainda não existe; vamos criá-la no roteiro 2 e adicioná-la depois. | Pode avançar vazio. |
| **5. Review** | Confira nome, descrição, alma (deve dizer algo como "Write your own"), modelo e ferramentas. Clique em criar. | O parceiro aparece na lista. |

## Depois de criado: conferir

1. Abra o parceiro e vá à aba de configuração (**Configure**). Você vê as seções **Identity**, **Soul**, **Model**, **Tools** e **Library**, cada uma com botão **Save**.
2. Em **Soul**, confirme que o texto colado está inteiro (o final é "Sem base... Discordância...").
3. Abra um chat com o parceiro e mande: **"Oi! Preciso da oficina de amanhã."**
   - **Esperado:** ele pergunta se é oficina regular ou integrada, o tempo e o tema, e **diz que não tem o histórico** da turma (nada foi cadastrado ainda). Ele **não deve** inventar habilidades do ReCAL, porque ainda não há base.
4. Mande: **"Saeb"**. Esperado: fala do Sistema de Avaliação da Educação Básica, e não de outro assunto.

## Se algo sair diferente

- **O texto colou cortado ou com símbolos estranhos:** volte à aba Soul, use Preview e cole de novo.
- **O parceiro responde longo e sem perguntar:** anote a resposta; é matéria da conferência (roteiro 4), não da criação.
- **Quiser mudar a alma depois:** Configure > Soul > edite > **Save**. Vale "a partir da próxima mensagem". Se o modelo mudar (`_modelo.md`), gere de novo com `python scripts/montar_alma.py` e cole outra vez.

## O que vem depois

- **Roteiro 2:** criar a base de conhecimento pela tela (documentos e recorte) e adicioná-la ao parceiro em Configure > Library.
- **Roteiro 3:** conferir o registro de oficina (memória) com uma conversa de teste.
- **Roteiro 4:** o dataset de conferência.
