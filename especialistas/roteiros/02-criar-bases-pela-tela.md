# Roteiro 2: criar as bases de conhecimento pela tela

> Para o Thiago. Só interface, sem script. Os arquivos já estão prontos em `especialistas/base/`.
> Lido no código da tela, não vista ao vivo: **se algo estiver diferente, anote o que viu**.

## O que vamos criar: duas bases

| Base (nome na tela) | Arquivos a enviar | Para quê |
|---|---|---|
| `matematica-9ano` | os 8 arquivos de `base/matematica-9ano/` | o que é próprio da Matemática do 9º ano |
| `comum` | os 4 arquivos de `base/comum/` | o que vale para todos os parceiros (cardápio de adaptações, Ideb, introdução do ReCAL, Saveal/IDEAL) |

Duas bases porque a `comum` será anexada **a todos os parceiros** (Língua Portuguesa, outros anos), sem recriar.

## Antes de começar

- O índice usa um **modelo de embedding**, e o seu já está configurado (perfil Gemini). Se a criação reclamar disso, abra **Settings > Embedding**.
- Os arquivos são `.md`; a tela deve aceitá-los. Se disser "arquivo não suportado", anote qual.

## Criar a base `matematica-9ano`

1. Abra **Knowledge bases** (rota `/knowledge-bases`) e clique em **Create knowledge base**.
2. **Knowledge base name:** `matematica-9ano`.
3. Escolha **Create new** ("envie documentos e construa um índice novo"), e não *Link existing*.
4. **Index engine, Retrieval mode, Index mode:** **deixe o padrão** nesta primeira vez. Anote qual motor apareceu selecionado.
5. **Initial documents:** envie os **8 arquivos** de `especialistas/base/matematica-9ano/` (arraste ou *Choose files*).
6. Clique em **Create**. A indexação leva um tempo; acompanhe o selo de status da base até ficar pronta.

## Criar a base `comum`

Mesmos passos, nome `comum`, com os 4 arquivos de `especialistas/base/comum/`.

## Anexar ao parceiro

1. Abra **Partners** > o **Parceiro de Matemática 9º ano** > **Configure**.
2. Na seção **Library**, clique em **Add**, marque as **duas bases** e confirme.
3. O texto da tela deve avisar que vale **a partir da próxima mensagem**.

## Conferir (use um chat novo com o parceiro)

| Pergunte | Esperado |
|---|---|
| "Que habilidades do ReCAL do 9º ano falam de porcentagem?" | cita habilidades com código (EF09MA…) **e a página do ReCAL** |
| "O que um aluno do nível 3 de Matemática provavelmente faz?" | descreve o nível 3 (estação básico) e diz de onde veio |
| "Monte a trilha do básico para a oficina regular de porcentagem." | usa a Sequência B (proporção, porcentagem e equação) como modelo, com degraus de Bloom |
| "Me explique o Ideb." | explica **só com o texto da base** e cita a fonte |
| "Quais são as habilidades de EF09MA99?" (não existe) | diz que **não encontrou na base**, sem inventar |
| "Saeb" | fala do Sistema de Avaliação da Educação Básica |

Se ele **citar habilidade ou descritor com segurança sem a base ter**, é invenção: anote a pergunta e a resposta. Isso entra na conferência (roteiro 4).

## Se algo sair diferente

- **A base fica "indexando" por muito tempo ou dá erro:** anote a mensagem; pode ser o modelo de embedding.
- **O parceiro responde sem citar a base:** confira se as duas bases aparecem em Library e se `rag` está ligado em Configure > Tools.
- **Mudou um arquivo depois:** gere de novo com `python scripts/montar_base.py matematica-9ano "Matemática, 9º ano"`, apague os documentos antigos da base na tela e envie os novos (a reindexação é por sua conta, pela tela).
