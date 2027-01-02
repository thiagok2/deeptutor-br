# Tasks: Painel do gestor e acesso ao parceiro de normas

Requisitos e design aprovados em 26/12/2026. Nenhum arquivo do upstream.

Status: 1–10 feitas em 26/12 (pytest e vitest do fork verdes, tsc ok). Ajuste em `test_edutrilha_papel.py`: dois testes supunham o catálogo de normas vazio (agora tem Maceió e Alagoas). D1 ficou assim: o cartão das normas aparece logo abaixo da grade de turmas e continua visível depois da escolha. Backend reiniciado em 26/12 (com o `.env` carregado) e testado pela API: admin como gestor de Maceió vê a rede (3 contas, 14 turmas, 7 respostas, 62 mil tokens) e o geral; as 3 ações liberadas; professores recebem 403 no painel; professor de Maceió tem o botão das normas. Correção no teste: a rede do gestor vem do vínculo com a rede (`redes_do_papel`), com a ficha só como reserva. Falta: olhar as telas e commit.

## Servidor

- [x] 1. `deeptutor/edutrilha/painel/uso.py`: `uso_da_conta(conta_id, desde)` (conversas, respostas, tokens) lendo
  `chat_history.db` e `usage.sqlite3` em modo leitura; conta sem arquivo = zeros; erro = `None` (D4).
- [x] 2. `deeptutor/edutrilha/painel/gestor.py`: `contas_do_alcance(papel)` (rede, escola, admin como rede) e `resumo(papel)`
  com alcance (cache 60 s por papel) e geral (cache 5 min), `parcial` quando alguma conta falhou (D3, D4).
- [x] 3. Rota `GET /api/edutrilha/painel/gestor` em `painel/api.py`, com `acoes` (normas, modo_professor, equipe); 403 para
  quem não é gestor (D5).
- [x] 4. Testes: uso da conta (janela, tokens, sem arquivo), alcance (escola só a escola; rede só a rede), rota (docente 403,
  sem id/nome na resposta) (D7; P1–P4).

## Web

- [x] 5. `inicio.ts`: gestor e admin "como gestor da rede" começam em `/painel-do-gestor` (D2).
- [x] 6. `PainelDoGestor.tsx`, `itens.ts` (`WIDGETS_DO_GESTOR`, `ACOES_DO_GESTOR`) e `web/app/(utility)/painel-do-gestor/page.tsx` (D6).
- [x] 7. Item "Painel" no menu do usuário também para o gestor (D2).
- [x] 8. Botão das normas em forma de cartão, logo abaixo da escolha de turma; tirar a pílula do fim (D1; P5).
- [x] 9. Testes web: início do gestor, admin vendo pessoa não vai ao painel, widget "—" e "≈", ação escondida sem permissão.

## Fechamento

- [x] 10. pytest (edutrilha), vitest (edutrilha), tsc.
- [~] 11. Conferência na tela pelo Thiago (gestor, gestor escolar, admin como gestor da rede, professor com o botão das normas).
- [x] 12. (27/12: feito; deploy sha-67cf1b9) Commit, com ok do Thiago (junto ou separado do parceiro de normas).

## Ajustes depois da conferência na tela (27/12)

- [x] Admin "como gestor da rede" cai direto no Painel (`usarComoGestorDaRede` → `/painel-do-gestor`).
- [x] Nome da rede/escola em destaque (selo com ícone) acima dos números.
- [x] "no geral" virou "em todo o Tutor".
- [x] Botão de informação em cada quadro abre um modal: o que o número conta, rede × todo o Tutor, período e aviso do ≈.
