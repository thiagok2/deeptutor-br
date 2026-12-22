# Tarefas: co-writer do gestor

> Só começam depois da aprovação de `requirements.md` (22/12/2026) e `design.md`. Marcar `[x]` ao concluir, com a data.

## Decisões
- [x] 22/12: requisitos aprovados pelo Thiago ("segue o co-writer").
- [ ] 22/12: **adiado pelo Thiago** ("não vou fazer agora o co-writer"). Retomar daqui.
- [ ] Aprovar `design.md` (inclui as decisões da seção 7: chat que escreve no documento fica para a fase 2; modelo com todas as metas do PNE que cabem ao município; só a conta dona vê).

## Backend
- [ ] B1. `politica_docente.py`: `GESTOR_REDE` com cópia da política e superfície `escrita`; teste de que `DOCENTE` e `GESTOR_ESCOLAR` não a têm (R1).
- [ ] B2. `edutrilha/gestor/escrita.py`: `parceiro_da_escrita` e `editar_com_parceiro` (turno avulso, só o trecho, sem internet); testes com runtime falso (R2).
- [ ] B3. `co_writer.py`: desvio para o parceiro em `edit`, `edit-react` e `edit-react/stream`, marcado `fork (EduTrilha)`; `tools` e `kb_name` ignorados para o gestor (R2).
- [ ] B4. Rotas `escrita/contexto` e `escrita/modelo` (R3, R4).
- [ ] B5. Pedidos prontos em `prompts/pt/edit_agent.yaml` (R5).

## Modelos
- [ ] M1. `modelos_gestor.py`: Novo PME e Relatório da rede para Maceió, Murici, Palmeira dos Índios e Alagoas, com os números das fichas (R3, R4); teste.
- [ ] M2. `rodar_perguntas.py atualizar` copia `modelos/` para o parceiro, fora das bases.

## Front
- [ ] F1. Item do menu com `surfaces: ['escrita']` (R1).
- [ ] F2. `CoWriterWorkspace`: fonte fixa do parceiro, sem internet e sem seletor de base; botões dos pedidos prontos; "novo a partir de modelo"; aviso de privacidade (R2, R3, R5, R6).
- [ ] F3. `tsc -b`, eslint e testes do co-writer.

## Verificação
- [ ] V1. Ponta a ponta local com conta de gestor de Murici: Novo PME, meta de pré-escola, "Completar a ficha da meta", valor-base 85,1% (2025), sem internet. Medir o tempo da edição.
- [ ] V2. Professor continua sem o co-writer no menu e com as notas funcionando.
- [ ] V3. Publicar em produção (só com o ok do Thiago).
