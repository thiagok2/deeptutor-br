# Passos do Thiago: chaves e perfis Claude (tarefa 1, D8)

Para fazer quando der. Nada aqui precisa de deploy, e o resto da spec não espera por isto até a tarefa 9 (custo das
conversas).

## 1. Claude Console (platform.claude.com)

- [x] **1.1 Ligar o Max ao Console.** Entrar com a mesma conta do plano Max. Na parte de cobrança/créditos, ligar a
  organização ao plano para liberar os US$ 100 mensais de API.
  - Os créditos do Max vencem no fim de cada ciclo e não cobrem o app nem o Claude Code.
  - Se não achar a opção, a ajuda do Claude explica em "Max plan" e "API credits".
- [x] **1.2 Conferir o saldo.** Em Billing, os créditos do plano aparecem antes dos comprados.
- [ ] **1.3 Limite de gasto (se houver).** Em Limits/Workspaces, um teto mensal baixo (ex.: US$ 30) para o workspace
  das chaves do Tutor.
- [x] **1.4 Criar duas chaves** em API Keys, com estes nomes:
  - `tutor-local`
  - `tutor-prod`
  - Copie cada uma na hora (o Console só mostra uma vez). **Não cole aqui no chat.**

## 2. Tutor local (http://localhost:8036, logado como admin)

- [x] **2.1** Configurações > Modelos (`/settings/llm`; se a chave ficar em conexões, `/settings/connections`).
- [x] **2.2** No perfil **Anthropic** que já existe (modelo `claude-sonnet-5-5`), trocar a chave pela `tutor-local`.
- [x] **2.3** **Não marcar como ativo.** O ativo continua o OpenAI (`gpt-4o-mini`).

## 3. Produção (https://tutor.edutrilha.com.br, logado como admin)

- [x] **3.1** Configurações > Modelos > novo perfil de LLM.
- [x] **3.2** Provedor **Anthropic**, modelo **`claude-sonnet-5-5`**, chave **`tutor-prod`**. Nome sugerido:
  "Claude (uso do admin)".
- [x] **3.3** **Não marcar como ativo.** O `gpt-5.4-mini` continua o padrão de todas as contas.
- [x] **3.4** Não liberar o perfil para nenhuma conta (nenhum grant). Só o admin usa.

## 4. Me avisar

Basta escrever "chaves feitas". Aí eu:

1. confiro os dois catálogos sem ler a chave: nomes dos perfis, se têm chave (sim/não) e qual é o ativo;
2. peço o seu ok e faço uma chamada curta de teste em cada lado (centavos);
3. marco a tarefa 1 no [tasks.md](tasks.md).

## Se algo der errado

- Chave vazou ou foi colada no lugar errado: revogar no Console (API Keys) e criar outra com o mesmo nome.
- O perfil novo não aparece na tela da produção: me avise; reinicio pelo Coolify, com o seu ok.
- Alguma conta passou a responder com Claude: o perfil ficou ativo por engano. Volte o ativo para o `gpt-5.4-mini`.
