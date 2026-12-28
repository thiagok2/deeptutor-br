# Tarefas: parceiro especialista em mercado

Status (27/12 10h): criado LOCAL, base `mercado` com PE, PB (completo) e AL (coleta v2), refeita inteira. Empresa individual numerada por UF (AL-1, AL-2…); entes públicos (universidade, federal, municipal…) deixaram de cair em "empresa individual" (UFJF/CAEd na PB). RN e SE anexados 27/12 (16h–17h). Faltam BA, CE, MA, PI (fila PNCP, BA começou 16:40). Limpeza 27/12 18h: "assessoria, mentoria e cursos" sem serviço administrativo (contábil, licitação, RH, convênios, engenharia, energia); cursos para alunos (profissionalizante, preparatório) em grupo à parte; alma exige os 10 do ranking. Revisão Learning Set 27/12 22h: fornecedor unido por CNPJ ou nome; "pessoa jurídica" deixou de ser lido como serviço jurídico (RN +116 compras); ficha com "Contratos por rede (todos)"; contratos.md com fornecedor e rede em toda linha; alma: contratos de um fornecedor só da ficha dele. Conferência fixa (conferencia.py, 30 perguntas) 27/12 22h14: 30 de 30 (2 falhas eram do conferidor, corrigido).
Produção: depois, com ok e token (`publicar.py`).

1. [x] Requisitos, design e tarefas.
2. [x] Alma (`alma.md`).
3. [x] `publicar.py` (plano sem `--executar`).
4. [x] Criar base e parceiro local (`local.py criar`, 1min35). [ ] Produção (`publicar.py`, com ok e token).
5. [x] Concorrência sem superficialidade (Thiago, 27/12): `concorrencia.py --uf X` gera trechos/ (rankings, quem domina cada
       tipo, uma ficha por fornecedor, um arquivo por trecho) e o panorama fixo que vai junto da alma (top 10 por redes e top 5
       por tipo). Motivo: a busca devolve 5 trechos e um resumo pronto; ranking pela busca vinha com 3 nomes ou errado. Conferido
       no mini: ranking por redes (10), formação (IAUPE, FGV), avaliação (CAEd, Eleva), ficha da Eleva e da PAE; Educatio ok mas vaga.
6. [ ] Ao chegar cada UF: `especialista_mercado.py --uf X` e `local.py anexar X` (parcial). Arquivo que já estava e mudou (AL v2, PE com filtro novo, README): `local.py refazer`. Ordem: PB, AL, RN, SE, depois BA, CE, MA, PI.
7. [x] Painel do admin (27/12): o cartão "Conversar com o especialista de mercado" procurava `especialista-de-mercado`;
       trocado para `especialista-em-mercado` em `web/features/edutrilha/painel/itens.ts` (local já habilitado, modo dev).
8. [ ] AL v2 (coleta começou 27/12 00h02): `especialista_mercado.py --uf AL` → `local.py anexar AL` → Thiago testa
       (manhã de 27/12): quem contratou o quê, quem vendeu para quantas redes, preço em cada caso e por aluno, objeto.
9. [ ] **Caminho para produção** (cada passo com ok do Thiago):
       a. commit: esta spec + `conhecimento/mercado/` + `scripts/especialista_mercado.py` (spec 20261225-1800) + `itens.ts`;
       b. deploy do front (o cartão do painel só aparece habilitado depois dele);
       c. `DEEPTUTOR_TOKEN=... .venv/bin/python specs/20261226-2355-parceiro-de-mercado/publicar.py --url <prod>` (plano)
          e depois com `--executar` (cria a base `mercado` e o parceiro; refaz a base se algum .md mudou);
       d. conferir: só o administrador vê o parceiro (sem concessão, fora dos mapas); cartão do painel abre a conversa;
       e. modelo em prod: perfil dos parceiros do gestor (D1); bateria só no gpt-4.1-mini.
