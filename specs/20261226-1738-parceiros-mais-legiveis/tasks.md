# Tarefas: parceiros mais fáceis de achar e de entender

Status (26/12/2026): commitado em develop (feat(parceiros): nome curto…); falta push, deploy e as descrições em produção.

## Etapa 1. Regra do nome (D1, D2, D3)
1. [x] `web/features/edutrilha/parceiros/nome.ts`: `nomeCurto`, `iniciais`, `grupoDoParceiro`.
2. [x] `web/tests/edutrilha-parceiros-nome.spec.ts`: Traipu → "Tr", São José da Tapera → "SJ", União dos Palmares → "UP",
   Alagoas → "Al", nomes sem "·" sem mudança, grupos.
3. [x] `PartnerAvatar.tsx`: iniciais do nome curto e fonte menor com duas letras.
4. [x] `PartnerRoster.tsx`: nome curto e `title` com o nome completo; guarda do sync no teste.

## Etapa 2. Seletores do chat (D4)
5. [x] `AnswerModeMenu.tsx`: blocos "Professor" e "Gestor da rede"; título com o nome curto; busca pelo nome completo, pelo
   nome curto e pela descrição.
6. [x] `ResponderList.tsx`: rótulo com o nome curto; o `name` do `onPick` continua completo.

## Etapa 3. Status, botão e listagem (D5, D6)
7. [x] `StatusDoParceiro.tsx` com `BotaoLigar` (só para `can_manage`, sem navegar, desabilitado durante a chamada).
8. [x] `CardCompacto.tsx` para o bloco "Gestor da rede" (3 colunas, descrição em uma linha, sem "Nenhum canal conectado").
9. [x] `partners/page.tsx`: dois blocos, status novo e botão; `[partnerId]/page.tsx`: só o texto do status.
10. [x] Textos em `web/overlays/pt-BR.json`; conferir que o "Interrompido" do chat continua.
11. [x] `web/tests/edutrilha-parceiros-lista.spec.tsx`: dois blocos, "Disponível", clique chama `stopPartner` e não navega.

## Etapa 4. Desligar sozinho (D8)
12. [x] `deeptutor/edutrilha/parceiros/ocioso.py`: `marcar_uso`, `vigiar` (5 min), `EDUTRILHA_PARCEIRO_OCIOSO_MIN`
    (padrão 30; 0 desliga).
13. [x] `partners.py` (`_ensure_running_partner`): `marcar_uso`, com import protegido.
14. [x] `main.py` (lifespan): criar e cancelar a tarefa `vigiar` quando o módulo `partners` está ligado.
15. [x] `tests/multi_user/test_edutrilha_parceiro_ocioso.py`: descarrega quem passou do tempo; poupa quem tem canal, resposta
    em andamento ou uso recente; 0 desliga; guarda do sync para as duas chamadas.

## Etapa 5. Registro e conferência (R8, R9)
16. [x] Linhas novas na tabela de `specs/docs/como-estender-o-fork.md` para os 8 arquivos do upstream.
17. [x] Rodar os testes do web e `pytest tests/multi_user tests/partners tests/api/test_partners_router.py`.
    Servidor: 871 ok. Web: 1964 ok, 3 falhas que já existiam (sidebar-lazy-history e 2 de chat-messages). Lint e tipos ok nos
    arquivos tocados. Ajustes no caminho: o vigia lê o "ligar ao reiniciar" salvo antes de parar (o upstream, ao preservar,
    tratava a falta da opção como ligada); `CardCompacto` ficou em `ListaDeParceiros.tsx`.
18. [ ] Conferência na tela local: menu, os dois seletores, listagem, botão, e uma conversa que leva o parceiro de
    "Disponível" para "Ativo". O backend local (porta 8035) precisa reiniciar para o vigia entrar; o web recarrega sozinho.
19. [x] Descrições curtas dos 23 parceiros do gestor (D7). Achado: a descrição vem do manifesto (`criar_parceiros.py` a regrava),
    então editar só pela tela se perderia. Feito: modelo dos leves em `manifesto.py` ("Rede municipal · AL · Panorama da rede")
    e Maceió/Alagoas em `conhecimento/gestor/bases.yaml`. Aplicado aos 23 pela API local (PATCH, ok do Thiago 26/12): 21 municipais + Maceió + Alagoas.

## Etapa 6. Ajustes da 1ª conferência (D10)
20. [x] `PartnerLinkList`: nome curto, blocos e busca; teste em `edutrilha-parceiros-nome.spec.tsx`.
21. [x] `theme.css`: menu lateral 64 px, 2 linhas no nome, 2 fileiras com 9+; seletor 420 px.
22. [x] Atalho "Parceiros" no rodapé do menu (e na barra recolhida), só para admin (`SoAdmin`), pedido de 26/12.
23. [x] Cor da bolinha pelo nome curto (`indiceDeCor`, estável), para parceiro sem cor escolhida; pedido de 26/12.
24. [ ] Conferência na tela de novo.

## Depois, com ok
- Commit (mensagem curta, ex.: `feat(parceiros): nome curto, status e desligar ocioso`), push e deploy.
- Descrições em produção.
