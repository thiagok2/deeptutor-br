# Requisitos: redefinir a senha de um usuário pela tela de administração

Status: aguardando aprovação do Thiago.

## Problema

Em 27/12/2026, o Thiago criou em produção a conta de um novo administrador. A pessoa não conseguiu entrar por causa da senha, e
a tela `/admin/users` não oferece como dar uma senha nova a ela. Para cada linha, a tela tem só três ações: ajustar a
predefinição, mudar o papel (admin/usuário) e excluir. O caminho que sobrou foi apagar a conta e criar de novo, o que perde o
histórico dela.

O backend já tem a rota pronta, `PUT /api/auth/users/{username}/password`. Ela:

- é só para admin;
- recusa senha com menos de 8 caracteres;
- recusa conta ligada ao EduTrilha ("Esta conta troca a senha no EduTrilha.");
- marca a conta para trocar a senha no próximo acesso.

Nenhuma parte da interface chama essa rota.

## Requisitos

- **R1. Botão "Redefinir senha" em cada linha.** Fica junto das outras ações, para contas de usuário e de admin. Não aparece:
  - na linha do próprio admin, que troca a senha pelo perfil;
  - em conta ligada ao EduTrilha (`linked`), que troca a senha no EduTrilha.
- **R2. Janela simples.** O botão abre uma janela com:
  - o nome da conta;
  - um campo de senha provisória, com mínimo de 8 caracteres;
  - um botão "Gerar senha", que preenche o campo com uma senha legível de 10 caracteres sem caracteres que se confundem
    (0/O, 1/l/I);
  - um botão "Copiar".
- **R3. Aviso claro do que acontece.** A janela diz: "A pessoa vai entrar com esta senha e o sistema vai pedir que ela crie uma
  nova no primeiro acesso." Quando a redefinição dá certo, a senha continua visível na janela para copiar, até ela ser fechada.
- **R4. Erros em português.** Os erros da rota aparecem na janela traduzidos: senha curta, conta ligada ao EduTrilha, conta não
  encontrada.
- **R5. Nada muda no backend.** A rota já existe e não muda. A senha nunca vai para o log nem fica salva no navegador.

## Fora do escopo

- Enviar a senha por e-mail.
- Link de "esqueci minha senha" na tela de login.
- Definir a senha na hora de promover a admin, ou acrescentar ações novas ao botão de papel.

## Critérios de aceite

1. Localmente, um admin redefine a senha de outra conta pela tela, entra com ela numa janela anônima e o sistema pede a troca.
2. O botão não aparece na própria linha nem em conta ligada ao EduTrilha.
3. Senha com 7 caracteres mostra o erro em português e não chama a rota.
