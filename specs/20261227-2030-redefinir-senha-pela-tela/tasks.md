# Tarefas: redefinir a senha de um usuário pela tela de administração

Status: concluída em 27/12/2026 (conferida na tela pelo Thiago e commitada); falta só o deploy. Design aprovado em 27/12/2026, como está (qualquer admin redefine a senha de outra
conta, inclusive de outro admin).

Cuidado com o sync do upstream: tudo que é novo fica em `web/features/edutrilha/`, `web/tests/` e `web/overlays/pt-BR.json`. Em
`web/app/(admin)/admin/users/page.tsx` (arquivo do upstream) entram só um import e uma linha, cada um com o comentário
`// Fork (EduTrilha)`, para aparecerem num diff de merge.

## Tarefas

- [x] 1. Lógica pura em `web/features/edutrilha/senha-provisoria.ts`
  - `SENHA_MINIMA = 8`, `gerarSenhaProvisoria(tamanho = 10)` com `crypto.getRandomValues`, alfabeto sem 0/O/o/1/l/I/i e com
    pelo menos uma letra e um dígito.
  - `mensagemDoErro(detalhe)`: a tabela do design, incluindo o `detail` em lista do 422.
  - _Requirements: R2, R4_
- [x] 2. Teste em `web/tests/senha-provisoria.test.ts` (node:test)
  - Tamanho, alfabeto e presença de letra e dígito em 1.000 amostras; as cinco mensagens.
  - Rodar com `npm run test:node`.
  - _Requirements: R2, R4_
- [x] 3. Componente `web/features/edutrilha/RedefinirSenhaButton.tsx`
  - Ícone `KeyRound` com tooltip; não renderiza quando `isSelf` ou `linked`.
  - Janela com `ConfirmDialog` e os estados Editando/Feito: campo, "Gerar senha", "Copiar", aviso de troca no primeiro acesso,
    validação local de 8 caracteres e erro traduzido.
  - Chama `PUT /api/auth/users/{username}/password` com `apiFetch`. A senha fica só em `useState` e é zerada ao fechar.
  - _Requirements: R1, R2, R3, R4, R5_
- [x] 4. Ligar o componente na tela (`page.tsx`, mudança mínima)
  - Um import e o componente na célula de ações, antes do `DisableAccountButton`.
  - _Requirements: R1_
- [x] 5. Traduções em `web/overlays/pt-BR.json`
  - Tooltip, título, aviso, botões e estado de sucesso.
  - _Requirements: R3, R4_
- [x] 6. Checagem estática
  - `npx tsc --noEmit` e lint no web; `npm run test:node` passando.
  - Feito: tsc limpo; lint só com 1 aviso antigo do upstream (page.tsx:343); 4 testes novos passando. 3 falhas de
    contrato (`architecture-contracts`, `native-button-title`) já existiam e não tocam os arquivos desta spec.
  - Desvio do design: a janela é própria, no mesmo estilo, e não usa o `ConfirmDialog`, que não permite desabilitar o
    confirmar nem trocar os botões depois do sucesso. Assim o `ConfirmDialog` do upstream fica intocado.
- [x] 7. Conferência local (critérios de aceite)
  - Criar uma conta de teste, redefinir a senha pela tela, entrar numa janela anônima e ver o pedido de troca.
  - Conferir que o ícone não aparece na própria linha nem em conta ligada ao EduTrilha.
  - Senha de 7 caracteres: erro na tela, sem chamada à rota (aba Rede).
- [x] 8. Commit (com ok do Thiago)
  - Mensagem: `feat(admin): redefinir senha pela tela de usuários`.
  - Deploy fica para a próxima rodada de deploy, junto com os outros commits.
