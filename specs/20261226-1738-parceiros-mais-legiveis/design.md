# Design: parceiros mais fáceis de achar e de entender

Status: aprovado pelo Thiago em 26/12/2026, com a conferência a cada 5 minutos (D8).

Segue [como estender o fork](../docs/como-estender-o-fork.md): a lógica fica nos módulos do fork e os arquivos do upstream
só chamam essas funções. Cada arquivo do upstream tocado entra na tabela daquele documento, e cada mudança tem um teste.

## D1. Regra do nome (R1, R2): `web/features/edutrilha/parceiros/nome.ts` (novo)

```ts
nomeCurto("Parceiro do Gestor · Traipu")        // "Traipu"
nomeCurto("Parceiro de Matemática 9º ano")     // igual (sem "·")
iniciais("Traipu")                              // "Tr"
iniciais("São José da Tapera")                  // "SJ"  (palavras com maiúscula, sem "da/de/do/dos")
iniciais("União dos Palmares")                  // "UP"
iniciais("Alagoas")                             // "Al"
grupoDoParceiro({ name })                       // "gestor" | "professor"
```

- O separador é o `·` (com espaços). Se houver mais de um, vale o último.
- Iniciais: com duas ou mais palavras principais, a primeira letra de cada uma das duas primeiras. Com uma só palavra,
  as duas primeiras letras.
- Grupo: "gestor" quando o nome começa com "Parceiro do Gestor". Nos demais casos, "professor". Um parceiro novo de gestor
  já entra no grupo certo, sem configuração.

## D2. Bolinha (R2): `web/components/partners/PartnerAvatar.tsx` (upstream)

Uma mudança: `initial` passa a ser `iniciais(nomeCurto(name))`. Com duas letras, a fonte fica menor (`size * 0.36`).
Emoji e imagem continuam na frente. Muda em todo lugar que usa a bolinha (menu, seletores, listagem e página do parceiro).

## D3. Menu lateral (R3): `web/components/sidebar/PartnerRoster.tsx` (upstream)

- `<span>{nomeCurto(partner.name)}</span>`, com `title={partner.name}` no `Link` (dica nativa, que não atrapalha o
  arrastar do menu). O `aria-label` continua com o nome completo.

## D4. Seletores do chat (R4)

São dois:
- `web/components/chat/home/AnswerModeMenu.tsx`, o "Parceiros" no alto da conversa (o do 4º print):
  - `partnerRows` vira dois blocos com `TraySection`: "Professor" e "Gestor da rede", nessa ordem, separados por
    `grupoDoParceiro`;
  - `title={nomeCurto(item.name)}`; `meta` = a descrição (que será revisada, ver D7);
  - a busca (`matches`) passa a olhar o nome completo, o nome curto e a descrição.
- `web/components/chat/home/ResponderList.tsx`, a conversa lateral: só `label={nomeCurto(partner.name)}`. O `name`
  enviado no `onPick` continua completo.

## D5. Status e botão (R5)

`web/features/edutrilha/parceiros/StatusDoParceiro.tsx` (novo):
- ponto + texto: "Ativo" (verde) / "Disponível" (cinza), com uma dica: "Carregado agora; desliga sozinho depois de 30 min
  sem conversa" / "Responde normalmente: liga ao abrir a conversa";
- `BotaoLigar`: ícone Power, dica "Desligar" / "Ligar". Usa `startPartner`/`stopPartner` de `lib/partners-api.ts`.
  Dentro do card (que é um `Link`), o clique faz `preventDefault` + `stopPropagation`. Fica desabilitado durante a
  chamada e só aparece para quem pode gerenciar o parceiro (`can_manage`). Depois atualiza a lista.

Usado em:
- `web/app/(workspace)/partners/page.tsx` (upstream): troca o `<span>` do status por `<StatusDoParceiro>` + `<BotaoLigar>`;
- `web/app/(workspace)/partners/[partnerId]/page.tsx` (upstream): só o texto do status (linhas 618 e 688) vem de
  `StatusDoParceiro`. O botão Parar/Iniciar dessa página já existe e continua igual.

Textos novos em `web/overlays/pt-BR.json`. A chave "Stopped" da tradução comum não muda.

## D6. Listagem em dois blocos (R6): `web/app/(workspace)/partners/page.tsx`

- O `partners.map` vira dois blocos com título: "Professor" (card de hoje) e "Gestor da rede" (`CardCompacto`, em
  `web/features/edutrilha/parceiros/CardCompacto.tsx`, novo). O card compacto tem a bolinha, o nome curto, o status, o
  botão e uma linha da descrição (`line-clamp-1`), e fica em grade de 3 colunas no desktop.
- O "Nenhum canal conectado" sai do card compacto: canais ficam para depois. No card do professor ele continua.
- Um bloco sem parceiros não aparece.

## D7. Descrições (R6): pela tela, sem script

Cada parceiro do gestor recebe, pela tela de edição, uma descrição curta que não repete o título:
- municipais: "Rede municipal · AL · Panorama da rede";
- Alagoas: "Rede estadual · AL · comparação entre redes e PEE";
- Maceió: "Rede municipal · AL · o que os dados mostram, hipóteses e o que não se sabe".

São 23 parceiros. Faço a edição pela tela local e confiro em produção depois, com ok.

## D8. Desligar sozinho (R7): `deeptutor/edutrilha/parceiros/ocioso.py` (novo)

```python
marcar_uso(partner_id)          # guarda time.monotonic() num dict do processo
async def vigiar(manager)       # laço: a cada 5 min, descarrega quem passou do tempo
```

Na volta do laço, um parceiro só é descarregado se tudo isto for verdade:
- está carregado (`instance.running`);
- não tem canal externo (`not instance.config.channels`);
- não tem resposta em andamento (`not any(not t.done for t in instance.live_turns.values())`);
- o último uso (ou `started_at`, se nunca houve marca) tem mais de `EDUTRILHA_PARCEIRO_OCIOSO_MIN` minutos (padrão 30;
  0 desliga o recurso).

Com a conferência a cada 5 minutos (pedido do Thiago, 26/12), o parceiro é descarregado entre 30 e 35 minutos sem uso.

O descarregamento é `manager.stop_partner(pid, preserve_auto_start=True)`. Assim não mexe na opção "ligar ao reiniciar" de nenhum parceiro.
Fica um log por parceiro descarregado.

Upstream, duas mudanças com import protegido (se o módulo do fork quebrar, nada para):
- `deeptutor/api/routers/partners.py` (`_ensure_running_partner`): uma linha, `marcar_uso(partner_id)`. Todas as entradas
  do chat web (HTTP e WebSocket) passam por aqui;
- `deeptutor/api/main.py` (lifespan): cria a tarefa `vigiar(get_partner_manager())` quando o módulo `partners` está
  ligado e a cancela no `cleanup`. Cada processo vigia os parceiros que ele mesmo carregou.

Agendamentos (cron) não dependem do parceiro estar carregado: o handoff já o liga quando precisa.

## D9. Testes (R9)

- `web/tests/edutrilha-parceiros-nome.spec.ts`: `nomeCurto`, `iniciais` (Tr, SJ, UP, Al, nomes sem "·") e `grupoDoParceiro`.
- `web/tests/edutrilha-parceiros-lista.spec.tsx`: a listagem mostra os dois blocos e "Disponível". O clique no botão chama
  `stopPartner` e não navega. O `PartnerRoster` mostra "Traipu" com `title` completo (guarda do sync).
- `tests/multi_user/test_edutrilha_parceiro_ocioso.py`: descarrega quem passou do tempo; poupa quem tem canal, resposta em andamento
  ou uso recente; 0 desliga. Mais um teste de guarda que confere a chamada a `marcar_uso` em `_ensure_running_partner`.
- Rodar `pytest` (pasta das partes tocadas) e os testes do web.
- Conferência na tela local: menu, os dois seletores, listagem, botão, e uma conversa com parceiro "Disponível" que vira
  "Ativo".

## D10. Ajustes da 1ª conferência (R10)

- O seletor do print é o `PartnerLinkList` (mesmo arquivo `AnswerModeMenu.tsx`, botão "Parceiros" da conversa), não o
  `AnswerList`. Ele ganha a mesma regra: nome curto (também no botão), `ParceirosAgrupados` e busca por nome e descrição
  a partir de 9 parceiros ("Buscar parceiro ou município").
- CSS só em `features/edutrilha/theme.css` (fork): item do menu com 64 px, nome em até 2 linhas; com 9 ou mais parceiros,
  o menu vira grade de 2 fileiras que rola de lado; seletores com avatar redondo passam a 420 px.

## Arquivos

| Novo (fork) | Upstream (só chamada) |
|---|---|
| `web/features/edutrilha/parceiros/nome.ts` | `web/components/partners/PartnerAvatar.tsx` |
| `web/features/edutrilha/parceiros/StatusDoParceiro.tsx` | `web/components/sidebar/PartnerRoster.tsx` |
| `web/features/edutrilha/parceiros/CardCompacto.tsx` | `web/components/chat/home/AnswerModeMenu.tsx` |
| `deeptutor/edutrilha/parceiros/ocioso.py` | `web/components/chat/home/ResponderList.tsx` |
| testes acima | `web/app/(workspace)/partners/page.tsx`, `[partnerId]/page.tsx` |
| | `deeptutor/api/routers/partners.py`, `deeptutor/api/main.py` |

Todos entram na tabela de `como-estender-o-fork.md`.
