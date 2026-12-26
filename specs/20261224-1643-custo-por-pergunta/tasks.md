# Tasks

> Requisitos e design aprovados em 24/12/2026 (gestor = 2× o professor). Requisito 1 (alma) adiado.
> Nenhuma tarefa chama o modelo: custo de teste zero.

## Status (26/12)

Tarefas 1–10 feitas, nada commitado. Próxima: 11 (conferência local).

## Cota do gestor (Requisito 2)

- [x] 1. `cota/config.py`: `PERFIS_PADRAO` com "gestor" (800 mil por janela, 6 milhões por semana) e `FUNCAO_PADRAO`
      (GESTOR_REDE e GESTOR_ESCOLAR → gestor); `interpretar()` parte dos padrões e o arquivo sobrepõe. _Req. 2.1, 2.3_
- [x] 2. `perfil_da_funcao()`: cada limite no mínimo igual ao do "padrao". _Req. 2.2_
- [x] 3. Testes do servidor: gestor e professor sem `cota.json`; arquivo com gestor menor que o professor; arquivo
      quebrado; consumo já registrado igual antes e depois. _Req. 2.1–2.4_
- [x] 4. Conferir que o medidor e a tela de professores (uso por semana e janela) mostram o limite do gestor sem mudança
      de tela; ajustar só se mostrarem o limite fixo do professor. _Req. 2.1_

## Conversa longa (Requisito 3)

- [x] 5. `cota/config.py`: campo `conversa_longa_tokens` (padrão 20.000). `cota/api.py`: o status devolve o campo.
      Teste. _Req. 3.1_
- [x] 6. `useCota.ts`: lê `conversa_longa_tokens` (sem o campo, 20.000). _Req. 3.1_
- [x] 7. `AvisoDeConversaLonga.tsx`: estimativa por caracteres ÷ 4, faixa com "Começar conversa nova" e "Continuar
      aqui", lembrança por conversa no `localStorage`, só para quem tem cota. _Req. 3.1–3.3_
- [x] 8. Ligado em `ChatWorkspace.tsx`, logo acima da caixa de texto (o `ChatComposer` não guarda estado; a conversa e
      a ação de conversa nova moram no `ChatWorkspace`). `// fork (EduTrilha)`. _Req. 3.1_
- [x] 9. Testes da tela (`web/tests/edutrilha-conversa-longa.spec.tsx`): abaixo e acima do limite, "Continuar aqui",
      outra conversa, administrador. _Req. 3.1–3.3_

## Fechamento

- [x] 10. Suítes: servidor 800 ok (tests/multi_user); web 1955 ok, 3 falhas que já existiam: sidebar-lazy-history e
      chat-messages "empty reply outcomes" (2; esperam o erro cru do provedor, que o erro amigável do fork troca).
- [ ] 11. Conferência local: professor e gestor no Tutor local (8035/8036), medidor do gestor com o limite novo e faixa
      de conversa longa; prints.
- [ ] 12. Commit no develop, uma linha, só com ok.
- [ ] 13. Produção, só com ok (sem pressa: ainda não há uso real).
