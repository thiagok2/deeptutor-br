# Design

## R1. Tela única
- Servidor: `GET /api/edutrilha/usuarios` (`ficha/api.py`) ganha, **só nos itens da página**, `uso`
  (`cota.verificacao.estado_da_conta`, o mesmo que `/cota/equipe` usava) e, se quem pede é administrador, `cpf`.
  A resposta diz `administrador: bool` para a tela decidir CPF e "Ver como". A permissão continua `_exige_equipe` e o
  filtro de rede do gestor vale também para o uso (antes `/cota/equipe` mostrava todos).
- Tela: `features/edutrilha/identidade/ProfessoresPage.tsx` (colunas Professor/CPF, Perfil, Escola · Rede, Uso, ações).
  Zerar sai da antiga `EquipePage` para `features/edutrilha/equipe/ZerarUso.tsx` (select + confirmação).
- `EquipePage.tsx` é apagada; `app/(utility)/equipe/page.tsx` faz `redirect("/professores")`.
- Menu lateral (`SidebarShell.tsx`): sai o link "Uso da equipe".
- `/admin/users` e `GET /api/auth/users` voltam ao upstream (sem `cpf`, sem `BotaoVerComo`).
- `/api/edutrilha/cota/equipe` fica (API, sem tela) para não quebrar quem chame; pode sair depois.

## R2. `acoesDoVerComo.ts`
- `pedir(..., destino)`: com destino, `window.location.assign("/")`; sem, `reload()` (voltar).

## R3. Folha
- `.et-folha-da-conversa` sai de dentro do invólucro das mensagens e vai para o contêiner `relative isolate` que tem as
  mensagens **e** o `ChatComposer`; só aparece com mensagens. O CSS (`bottom: 0`) não muda.

## R4. Carga
- `edutrilha/auth.py`: `pessoas_sem_cpf()` e `preencher_cpfs(mapa, gravar=)` (sob o lock de escrita das contas).
- `edutrilha/carga_cpf.py`: `python -m deeptutor.edutrilha.carga_cpf [--gravar]`; lê `id, cpf` de `identidade.users`
  pela conexão da Ficha (`EDUTRILHA_DB_*`/`EDUTRILHA_DATABASE_URL`), somente leitura, prazo curto, erro só com o tipo.
- Produção: o papel `tutor_app` só lê `tutor_leitura`. Para a carga: `GRANT SELECT (id, cpf) ON identidade.users TO
  tutor_app` (revogar depois), rodar no contêiner do Tutor, e `REVOKE`. Nenhum CPF passa pela IA (Claude não lê a saída
  da consulta; só as contagens).
- Local: as contas locais vêm do EduTrilha de produção; a carga local precisa da mesma leitura (ou cada um entra de novo).
