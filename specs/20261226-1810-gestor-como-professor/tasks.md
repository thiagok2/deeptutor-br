# Tarefas: gestores usam o modo professor com as turmas que alcançam

Status (26/12/2026): tarefas 1–19, 21 e 22–34 feitas; 2 linhas do upstream aplicadas com ok (request_preparer: pop de edutrilha_modo, que dava "Extra inputs are not permitted"; learning_access: politica_vista). Pendentes: tela local (20/35) e commit.

## Regra para o próximo pull do upstream (pedido do Thiago)

- **Nenhum arquivo do upstream é alterado nesta spec.** Tudo fica em `deeptutor/edutrilha/`, `web/features/edutrilha/`
  e nos testes `edutrilha*`. As ligações com o upstream que já existem (`learning_access.apply_learning_policy` →
  `ligacao.aplicar`; `executor` → `juntar_contexto`; `ChatWorkspace` → `ContextoDaConversa`, `SeloDeContexto`) não mudam
  de assinatura.
- Se alguma tarefa precisar tocar arquivo do upstream, **paro e pergunto** antes. Se aprovado, a mudança fica numa linha
  e entra na tabela de `specs/docs/como-estender-o-fork.md`, com teste de guarda.
- Nada de mudar tipo, função ou CSS do upstream: componentes do upstream só são usados como estão.
- Última tarefa: conferir pelo `git diff --stat` que só arquivos do fork mudaram.

## Etapa 1. Consolidar o que existe (D7, R9), antes de mexer
1. [x] `tests/multi_user/test_edutrilha_rota_por_perfil.py`: gestor por IBGE e por UF; padrão Alagoas; docente nunca
   recebe parceiro do gestor; `consult_partner_id` do navegador descartado; modo professor de quem não tem turma ignorado.
2. [x] Rodar e anotar a partida (`pytest tests/multi_user`, testes `edutrilha*` do web).

## Etapa 2. O alcance (D1, D2)
3. [x] `contexto/consultas.py`: turmas por escolas e por redes (tabelas direto, só turma e escola ativas).
4. [x] `contexto/alcance.py`: `ficha_do_alcance`, `alcanca_turmas`, `recortar`; cache de 10 min com cópia de reserva.
5. [x] Trocar a fonte em `contexto/api.py` (`/estacao`, `/nomes`, `/turma/{id}`, PEI) e em `ligacao.py`
   (`_parceiro_da_turma`, `texto_do_contexto`, `ve_turmas`, `_como_professor`).
6. [x] Rota `GET /api/edutrilha/contexto/turmas` (escolas e turmas do alcance, formato da Ficha da tela).
7. [x] `/meu-parceiro`: `alcanca_turmas` e `conta` (mantém `da_aula` como sinônimo, para a tela antiga).
8. [x] `tests/multi_user/test_edutrilha_alcance.py`: alcance por perfil; fora do alcance recusado nas rotas e no turno.

## Etapa 3. Bloco, especialistas e registro (D3, D4, D5)
9. [x] `bloco.py`: perfil de gestor ("consultando a turma, no lugar do professor") e Ficha recortada à turma.
10. [x] `politica_docente.conceder_modelo`: especialistas do `mapa_parceiros.json` para toda conta ligada.
11. [x] Registro `log_usage` uma vez por conta, turma e dia.
12. [x] Testes de 9 a 11.

## Etapa 4. Tela (D6)
13. [x] `useContexto.ts`: `alcanca_turmas`; gestor no modo professor lê `/contexto/turmas`.
14. [x] `selecao.ts`: `escolaId`; trocar de escola limpa turma e estação.
15. [x] `ContextoDaConversa.tsx`: passo da escola (some com uma escola; busca com mais de 12). Vale também para o docente com turmas em duas escolas (decisão de 26/12).
16. [x] "Voltar ao início" em `SeloDeContexto` e na home do gestor no modo professor.
17. [x] `meuParceiro.ts`: modo por conta (`edutrilha:modo-do-gestor:<conta>`).
18. [x] `web/tests/edutrilha-gestor-professor.spec.tsx`: passo da escola, voltar ao início, modo por conta.

## Etapa 5. Conferência
19. [x] Suítes: `pytest tests/multi_user tests/partners`, web `vitest`; tipos e lint nos arquivos tocados.
20. [ ] Tela local, com "ver como": um gestor da rede de Maceió (escola → turma → estação → pergunta ao especialista →
    voltar ao início) e um gestor escolar (sem o passo da escola).
21. [x] `git diff --stat`: só arquivos do fork; atualizar o status deste arquivo.

## Etapa 6. Papel da tela (D8), sem mudar comportamento

22. [x] Testes que fixam hoje: professor sem troca de modo; gestor → parceiro da rede; gestor como professor →
    especialista; administrador com tudo; "ver como pessoa" igual.
23. [x] `papel.py`: `Papel`, `papel_da_tela`, `pode_modo_professor`, `usa_contexto`; testes por perfil.
24. [x] `ligacao.py`, `contexto/api.py`, `alcance.py`, `/meu-parceiro` passam a usar o `Papel`; remover as quatro
    funções antigas; `da_aula` mantido no JSON.
25. [x] Web: `papel/usePapel.ts`; `useContextoDaTela`, `HomeDoGestor`, `TrocaDeModo`, selo leem dele; testes.

## Etapa 7. Catálogo de parceiros (D10), sem mudar comportamento

26. [x] `parceiros_catalogo.json` com os parceiros de hoje (gestor por IBGE/UF e padrão, especialistas); `catalogo.py`.
27. [x] `gestor/acesso.py`, `contexto/parceiro.py`, `politica_docente.py` leem do catálogo; testes da consolidação
    seguem verdes.

## Etapa 8. Administrador como gestor da rede (D9)

28. [x] `ver_como.py`: estado "como gestor da rede", exclusivo com "ver como pessoa"; rotas `/redes`, `/rede`; auditoria.
29. [x] `papel_da_tela` com `como_rede`; alcance por rede; registro no log do servidor.
30. [x] Tela: `/edutrilha/como-gestor` + `EscolhaDaRede.tsx`; item no `MenuVerComo`; `FaixaVerComo` com a rede.
31. [x] Testes: só administrador; rede sem gestor funciona; encerrar devolve tudo; turma de outra rede recusada.

## Etapa 9. Parceiro de normas da rede (D10)

32. [x] Catálogo: tipo `normas_da_rede`; `normas_da_rede(papel)`; pedido `edutrilha_parceiro = "normas"` no turno.
33. [x] `LinkDasNormas.tsx` nas homes do professor e do gestor (e do administrador como gestor).
34. [x] Testes com parceiro de exemplo: professor e gestor da rede abrem; outra rede não; sem parceiro, nada aparece.

## Etapa 10. Conferência

35. [ ] Suítes; tela local (professor, gestor da rede, gestor escolar, administrador como gestor de Maceió e de uma rede
    sem gestor); `git diff --stat` só do fork; status e memória.

## Depois, com ok
- Commit, push e deploy.
