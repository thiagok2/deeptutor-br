# Implementation Plan: login pelo EduTrilha

> Status: aprovado; em implementação. Falta fechar o ensaio (6.2) e a publicação. Documentos: [requirements](requirements.md) e [design](design.md).

## Overview

De baixo para cima: primeiro o risco (a chamada ao EduTrilha), depois o módulo
do fork, as ligações no upstream, as telas e a publicação. Cada tarefa de
código vem com os testes dela.

## Tasks

- [x] 0. Preparação
  - [x] 0.1 Criar a branch `custom/login-edutrilha` a partir da `custom/modelo-fallback`
    - Confirmar antes de versionar as specs que hoje estão fora do git
  - [x] 0.2 Rodar os testes de autenticação e multiusuário (backend e web) e anotar o resultado de partida

- [x] 1. Provar a chamada ao EduTrilha
  - [x] 1.1 Testar, deste computador e do servidor do Tutor, se a Cloudflare deixa passar um `POST /api/auth/login`
    - Usar um CPF inválido, uma única vez em cada lugar; esperado: 401 em JSON
    - Se for barrado, parar e decidir a regra na Cloudflare
    - Feito em 09/12/2026: do servidor, 401 em JSON ("CPF ou senha invalidos")
    - _Requirements: 2.1, 2.6_

- [x] 2. Módulo do fork `deeptutor/edutrilha/`
  - [x] 2.1 `auth.py`: cliente do EduTrilha
    - HTTPS obrigatório (exceto `localhost`), 10 s, sem seguir redirecionamento, `X-Forwarded-For`
    - Devolver a pessoa autorizada (`sub`, `nome`, papel) ou o motivo da recusa
    - Testes com EduTrilha falso para cada linha da tabela de erros e para as funções (Property 2)
    - _Requirements: 2.1 a 2.6, 5.2_
  - [x] 2.2 `auth.py`: conta vinculada
    - Criar ou atualizar `edu_<id>` com `edutrilha_id`, nome e papel
    - Testes das Properties 3 e 4
    - _Requirements: 3.1 a 3.4_
  - [x] 2.3 `throttle.py`: 5 erros em 15 minutos, por conta e por origem
    - Testes com relógio controlado
    - _Requirements: 4.4_

- [x] 3. Ligações no backend do upstream
  - [x] 3.1 `identity.py`: preservar `edutrilha_id` nas duas funções que regravam o registro
    - Teste de ida e volta
    - _Requirements: 3.3_
  - [x] 3.2 `runtime_settings.py`: opção `edutrilha_url` e variável `EDUTRILHA_URL`
    - _Requirements: 5.2_
  - [x] 3.3 `routers/auth.py`: o `/login` escolhe o caminho pelo identificador
    - CPF vai ao EduTrilha; o resto segue local, com o limite de tentativas
    - Conta `edu_...` não entra por senha local (Property 5) nem troca de senha
    - _Requirements: 2.2, 3.5, 4.2, 4.4_
  - [x] 3.4 Conferir a conta a cada pedido autenticado, em HTTP e WebSocket
    - Recusar conta apagada ou desativada; o papel do cadastro prevalece
    - Testes das Properties 1 e 6
    - _Requirements: 1.1, 3.6_
  - [x] 3.5 Rota do administrador para desativar e reativar conta
    - Não permitir desativar a si mesmo
    - _Requirements: 3.6_

- [x] 4. Checkpoint do backend
  - Suíte de autenticação e multiusuário sem falhas novas em relação à 0.2
  - Cada arquivo do upstream alterado está na lista de [como estender o fork](../docs/como-estender-o-fork.md)

- [x] 5. Telas
  - [x] 5.1 Login: campo "CPF ou e-mail", mensagens de erro em português, sem o link de cadastro
    - _Requirements: 1.2, 2.2 a 2.6_
  - [x] 5.2 Administração de usuários: mostrar o nome, desativar e reativar
    - _Requirements: 3.6_
  - [x] 5.3 Barra lateral e perfil: mostrar o nome; sem troca de senha para conta vinculada
    - _Requirements: 3.5_

- [ ] 6. Checkpoint local
  - [x] 6.1 Testes, verificação de tipos e build do frontend
  - [ ] 6.2 Ensaio com o login ligado, contra o `edutrilha.com.br`
    - Você digita as senhas: professor, gestor escolar, gestor da rede e administrador
    - Feito em 09/12/2026: login de professor, gestor escolar, gestor da rede e administrador; só o administrador vira admin; professor vê só as próprias conversas
    - Falta: recusa (CPF errado, perfil não autorizado), desativar conta e o administrador local
    - Conferir que o professor só vê as próprias conversas e não vê a administração
    - Conferir que o administrador local ainda vê as conversas e configurações de antes
    - _Requirements: 1.3, 4.2, 4.3_

- [ ] 7. Publicação (só com a sua confirmação em cada passo)
  - [ ] 7.1 Copiar o volume `deeptutor-data` e anotar a imagem atual
    - _Requirements: 5.3_
  - [ ] 7.2 Corrigir o certificado HTTPS do domínio
    - _Requirements: 5.1_
  - [ ] 7.3 Definir as variáveis no Coolify e gerar o hash da senha do administrador
    - Você escolhe a senha e gera o hash no seu terminal
    - _Requirements: 4.1, 5.1, 5.2_
  - [ ] 7.4 Levar a branch à `develop`, esperar a imagem e fazer o deploy
  - [ ] 7.5 Conferir no site: sem sessão dá 401, cadastro fechado, entrada por CPF e do administrador
    - _Requirements: 1.1, 1.2_

- [ ] 8. Encerramento
  - Atualizar este arquivo, o README do workspace e a estratégia de dados

## Notes

- A tarefa 1 vem antes de tudo: se a Cloudflare barrar, o desenho muda.
- Nenhum commit, push ou deploy sem confirmação.
- A tarefa 7.4 gera a imagem de produção e leva junto a correção do modelo removido, que está na `custom/modelo-fallback`.

## Task Dependency Graph

```json
{
  "waves": [
    ["0.1", "0.2"],
    ["1.1"],
    ["2.1", "2.3", "3.1", "3.2"],
    ["2.2"],
    ["3.3"],
    ["3.4"],
    ["3.5"],
    ["4"],
    ["5.1", "5.2", "5.3"],
    ["6.1"],
    ["6.2"],
    ["7.1", "7.2"],
    ["7.3"],
    ["7.4"],
    ["7.5"],
    ["8"]
  ]
}
```
