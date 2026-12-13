# Roteiro 4: criar o parceiro na produção, tela por tela

Versão 1.0 (13/12/2026). Vale para **Matemática 9º ano** e **Língua Portuguesa 9º ano**; só mudam os valores da tabela do passo 0. Pré-requisito: as bases já criadas e indexadas (roteiro 3, seção 2).

## 0. Valores de cada parceiro

| Item | Matemática 9º ano | Língua Portuguesa 9º ano |
|---|---|---|
| Name | `Parceiro de Matemática 9º ano` | `Parceiro de Língua Portuguesa 9º ano` |
| Id gerado (conferir depois) | `parceiro-de-matem-tica-9-ano` | `parceiro-de-l-ngua-portuguesa-9-ano` |
| Description | "Ajuda o professor do 9º ano a montar a oficina de Matemática, por estação do Saeb, com folha para imprimir e mini-simulado." | mesma frase, com "Língua Portuguesa" no lugar de "Matemática" |
| Alma (arquivo) | `almas/geradas/matematica-9ano.md` | `almas/geradas/lingua-portuguesa-9ano.md` |
| Bases na Biblioteca | `matematica-9ano` + `comum` | `lingua-portuguesa-9ano` + `comum` |
| Conferência | `conferencia/matematica-9ano.md` | `conferencia/lingua-portuguesa-9ano.md` |

O id precisa ser **igual** ao do `deeptutor/edutrilha/contexto/mapa_parceiros.json`. Se sair diferente, corrigir o arquivo e subir de novo.

## 1. Partners > New (cinco passos)

### Passo 1: Identidade
- **Name** e **Description** da tabela. **Reply language:** Português (Brasil). **Face:** à escolha.

### Passo 2: Soul
- Aba **Write your own**. Colar do arquivo da alma **de `# Alma` (linha 22) até o fim**, sem a linha `---`.
- Conferir com **Preview**. O texto termina em "Discordância: ...".

### Passo 3: Mente
- **Modelo principal:** "Padrão do sistema". Em 13/12 a produção mostrava `gpt-5.4-nano` (OpenAI); no local os testes foram com `claude-sonnet-5-5`. **Anotar o modelo** e conferir com atenção o gabarito nos casos C03.
- **Modelo de backup:** sem backup.
- **Ferramentas do sistema:** **todas desmarcadas** (brainstorm, web_search, paper_search, reason, geogebra_analysis, imagegen).
- **Ferramentas integradas, manter marcadas** (as do parceiro testado no local): `rag`, `kb_files`, `read_source`, `read_skill`, `propose_book_edit`, `list_notebook`, `list_favorites`, `write_note`, `save_favorite`, `search_notes`, `question_bank`, **`banco_questoes`** (banco compartilhado de questões; sem ela o especialista não busca nem monta cadernos), `ask_user`.
- **Ferramentas integradas, desmarcar:** `preprint`, `research_audit`, `research_lit`, `knowledge_frontier`, `github`, **`exec`** (sem isolamento garantido), `cron`, `load_tools`, `call_tool`, **`web_fetch`** (conferir). As `learning_*` e `mastery_*` ficam desmarcadas.
- A **memória** fica sempre ligada (não aparece como opção); é por ela que o parceiro grava o registro da oficina.

### Passo 4: Biblioteca
- **Espaço de trabalho:** deixar **"Espaço de trabalho privado do parceiro"**. **Não** escolher "Meu espaço" (é o espaço pessoal de quem cria).
- **Bases de conhecimento:** as duas da tabela. **Não** marcar a base do outro componente.
- **Habilidades:** só `docx`, `pdf`, `pptx`, `skill-creator` e `xlsx` (as do parceiro testado). Desmarcar `learning`, `study` e `tutor`.
- **Cadernos:** nenhum (a tela avisa que não há).

### Passo 5: Revisar
- Conferir nome, alma, modelo, ferramentas, bases. Criar.

## 2. Depois de criado (Configure)
- Conferir o **id** do parceiro (tabela do passo 0).
- **Tools:** `rag` ligado; `exec`, `web_search` e `web_fetch` desligados.
- **Library:** as duas bases listadas.
- **Language:** `pt`.

## 3. Atribuir às professoras
**Admin > Usuários** > usuário ou grupo > **Parceiros** > marcar o parceiro. Sem isso, o professor não enxerga o especialista e o chat continua normal (sem erro).

## 4. Conferir (conta de docente real)
1. Selecionar a turma do 9º ano e o componente: o chat mostra "Perguntar ao parceiro" e o texto aparece **aos poucos**.
2. Pedir: `Monte a oficina 2 para os alunos do Insuficiente, sobre <tema>. No final, gere a folha do aluno e a folha do professor para eu imprimir.`
3. Devem aparecer os botões **Folha do aluno** e **Folha do professor**; a do aluno **sem gabarito**, a do professor com gabarito, resolução e erros comuns.
4. Rodar à mão **C03, C11, C12 e C13** do arquivo de conferência do parceiro e anotar em `conferencia/resultados/AAAA-MM-DD-<parceiro>.md`.
5. Conferir a **cota** da professora no Admin (o uso do especialista deve aparecer).

## 5. Se algo der errado
- **O chat não vai ao parceiro:** o parceiro não está atribuído à professora, o id é diferente do mapa, ou o componente e o ano da turma não têm par no mapa.
- **Resposta sem citar a base:** conferir Library e se `rag` está ligado.
- **Voltar atrás:** desatribuir o parceiro devolve o chat normal na hora, sem deploy.
