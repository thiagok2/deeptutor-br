# Design: redefinir a senha de um usuário pela tela de administração

Status: aguardando aprovação do Thiago. Requisitos aprovados em 27/12/2026.

## Visão geral

A mudança é só no front. O backend já tem `PUT /api/auth/users/{username}/password`
([auth.py:2282](../../deeptutor/api/routers/auth.py)), com teste em `tests/api/test_auth_password.py`. Seguindo o padrão do
fork (`DisableAccountButton`), o botão e a janela ficam num componente próprio em `web/features/edutrilha/`. Assim, o arquivo
do upstream `web/app/(admin)/admin/users/page.tsx` ganha só um import e uma linha, e o sync com o upstream fica fácil.

## Peças

### 1. `web/features/edutrilha/senha-provisoria.ts` (lógica pura, testável)

- `gerarSenhaProvisoria(tamanho = 10): string`: usa `crypto.getRandomValues` sobre o alfabeto
  `abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ23456789`, sem 0/O/o, 1/l/I/i (R2). Garante pelo menos uma letra e um dígito.
- `SENHA_MINIMA = 8`, igual à regra do backend (R2, critério 3).
- `mensagemDoErro(detalhe: unknown): string`: traduz o `detail` da rota para português (R4):

  | Backend | Tela |
  | --- | --- |
  | `Password must be at least 8 characters` (422) | "A senha precisa ter pelo menos 8 caracteres." |
  | `Esta conta troca a senha no EduTrilha.` | passa como está |
  | `User not found` | "Conta não encontrada. Atualize a lista." |
  | `Password changes are only available…` | "A troca de senha não está disponível neste ambiente." |
  | qualquer outro | "Não foi possível redefinir a senha. Tente de novo." |

### 2. `web/features/edutrilha/RedefinirSenhaButton.tsx`

- Props: `username`, `name` (via `displayName`), `isSelf`, `linked`.
- **Não renderiza nada** quando `isSelf` ou `linked` (R1). O botão some em vez de aparecer desabilitado, porque é uma ação
  nova e não precisa de explicação.
- O botão é um ícone `KeyRound` (lucide), com tooltip "Redefinir senha de {{name}}", no mesmo estilo dos outros ícones da linha.
- A janela usa o `ConfirmDialog` existente, com `tone="default"`. Ela tem dois estados:
  - **Editando:** mostra o nome da conta, o campo de senha (`type="text"`, para o admin ver o que vai passar, com
    `autoComplete="off"`), os botões "Gerar senha" e "Copiar", e o aviso do R3. O botão de confirmar fica desabilitado
    enquanto a senha tiver menos de 8 caracteres, e o erro aparece abaixo do campo sem chamar a rota (critério 3).
  - **Feito:** mostra "Senha redefinida. Passe esta senha para {{name}}:", a senha com o botão "Copiar" e o aviso de troca no
    primeiro acesso. O botão vira "Fechar".
- Ao fechar, todos os estados são zerados. A senha só vive no `useState` do componente: nada de `localStorage` nem
  `console` (R5).
- "Copiar" usa `navigator.clipboard.writeText`. Se falhar, por exemplo fora de HTTPS, mostra "Selecione e copie a senha".

### 3. `web/app/(admin)/admin/users/page.tsx` (upstream, mudança mínima)

Na célula de ações, antes do `DisableAccountButton`, entra:

```tsx
<RedefinirSenhaButton username={user.username} name={displayName(user)} isSelf={isSelf} linked={Boolean(user.linked)} />
```

### 4. Traduções

Todos os textos novos passam por `t()` e ficam em `web/overlays/pt-BR.json`, igual aos do `DisableAccountButton`. As chaves em
inglês servem de fallback.

## Testes

- `web/tests/senha-provisoria.test.ts` (node:test, padrão de `admin-users-filter.test.ts`):
  - a senha gerada tem 10 caracteres, só usa o alfabeto e sempre tem letra e dígito (1.000 amostras);
  - `mensagemDoErro` cobre as cinco linhas da tabela, incluindo o `detail` em lista que o Pydantic devolve no 422.
- O backend já está coberto. Não muda nada lá.
- Conferência manual local, que é o critério 1: criar uma conta, redefinir pela tela, entrar numa janela anônima e ver o pedido
  de troca. Conferir também que o ícone não aparece na própria linha nem em conta ligada ao EduTrilha.

## Rastreabilidade

| Requisito | Onde |
| --- | --- |
| R1 | `RedefinirSenhaButton` (não renderiza se `isSelf`/`linked`), page.tsx |
| R2 | `gerarSenhaProvisoria`, `SENHA_MINIMA`, campo e botões da janela |
| R3 | estados Editando/Feito da janela |
| R4 | `mensagemDoErro` |
| R5 | sem mudança no backend; senha só em `useState` |

## Riscos

- **Conflito no sync com o upstream:** baixo, porque a mudança em page.tsx é de uma linha.
- **Senha visível na tela:** é intencional, porque o admin precisa repassá-la. A janela fecha com Esc ou ao clicar fora, e o
  estado é zerado.
