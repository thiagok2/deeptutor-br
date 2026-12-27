# Tasks: Painel do administrador

Status: 1–11 feitas (26/12); falta a 12, conferência na tela. Nada commitado.

## Servidor

- [x] 1. `deeptutor/edutrilha/painel/numeros.py`: `usuarios`, `ativos`, `bases`, `questoes`, `parceiros`, `resumo` com `try` por contagem e cache de 60 s (D2; R2.1, R2.2, R2.4).
- [x] 2. Testes de `numeros.py` com dados falsos: contagem por perfil, janela 7/30 dias, falha vira `None`, nenhuma chave com nome/e-mail/id (P4, P5).
- [x] 3. `deeptutor/edutrilha/painel/api.py`: `GET /api/edutrilha/painel` só admin, com `parceiros_existentes` (D4; R4.4).
- [x] 4. Registrar a rota em `modules/manifests/server.json`; teste: admin 200, não-admin 403 (P1).

## Web

- [x] 5. `web/features/edutrilha/painel/itens.ts`: listas `WIDGETS` e `ACOES` (D3; R4.3).
- [x] 6. `PainelDoAdmin.tsx` e `web/app/(utility)/painel/page.tsx` (D5; R2, R3).
- [x] 7. Ação "especialista de mercado" desabilitada com "em breve" enquanto o parceiro não existir; quando existir, abre `/partners/<id>` (R3.2).
- [x] 8. `inicio.ts` (`inicioDaConta`, `useInicio`); linha no login e na aba "Início" (`CategoryNavigation`) (upstream, com ok); registrar as duas na tabela de `como-estender-o-fork.md` com teste de guarda (D1; R1.1–R1.3).
- [x] 9. Item **Painel** no menu do usuário (`MenuVerComo`, só admin) (R1.4).
- [x] 10. Testes web: login e "Início" levam admin ao Painel; "Nova conversa" vai ao chat; professor e admin "vendo como" não vão; widgets mostram "—" quando falta número; ação em breve desabilitada (P1–P3, R2.2, R3.2).

## Fechamento

- [x] 11. Rodar pytest (edutrilha), vitest (edutrilha), tsc; reiniciar backend.
- [ ] 12. Conferência na tela pelo Thiago (login como admin, Início, Nova conversa, Iniciar conversa, ver como, como gestor de uma rede).
