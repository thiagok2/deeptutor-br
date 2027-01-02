# Títulos e termos da leitura: tarefas

> Status: concluída em 02/01/2027 (8/8). No ar desde o deploy 8b9b2877c; conversas anteriores renomeadas em produção.

- [x] 1. Marcador traduzido nas quatro telas (D1) · _R1_
  - Feito: `displaySessionTitle` em `ReadingBar`, `ReadingFolder`, `PartnerNavigation` e `CommandPalette`.
- [x] 2. Termos pt sem "companheiro" (D2) · _R2_
  - Feito: 16 textos; "Tutor de leitura" na leitura e nas mídias, "parceiros" nos companions.
- [x] 3. `edutrilha/titulos.py`: regra, prompt, registro e chamada no executor (D3) · _R3_
  - Feito. O pedido ao modelo começa pelo assunto, nunca por verbo genérico, e usa o documento nomeado na resposta
    quando a pergunta é vaga (ajustado depois de ver os primeiros títulos).
- [x] 4. Comando para as conversas anteriores (D4) · _R4_
- [x] 5. Sugestão da próxima pergunta em português (D5, achado na conferência)
- [x] 6. Testes e registro em `como-estender-o-fork.md` (D6)
  - 11 testes em `test_edutrilha_titulos.py`; `web/tests/edutrilha-titulos.spec.ts` (6). Testes do upstream de sessão,
    sugestões e i18n ok. As 2 falhas em `test_regenerate.py` já existiam: esperam "en" e o fork usa "pt".
- [x] 7. Conferência local (gpt-4.1-mini)
  - 3 perguntas numa conversa da leitura: depois da 3ª, o título virou "Análise e priorização de metas da educação
    infantil no PME" (sessão e registro).
  - Limite, já do upstream: o cabeçalho do painel da leitura não troca o título com a conversa aberta; ao reabrir,
    mostra o novo.
  - O comando na conta de demonstração: plano com 12 conversas (as 4 da minuta de exemplo ficaram de fora), depois
    `--aplicar`. Exemplos: "Metas de alfabetização do PME 2015", "Indicador Criança Alfabetizada 2025 de Maceió e
    Alagoas", "Prazo e requisitos para aprovação do novo PME". Uma conversa com pergunta vaga ficou "Objetivo e
    conteúdo do documento apresentado". Custo: menos de 1 centavo.
  - Depois, a conta de demonstração voltou à versão 1 para o ensaio da spec 20270101-1638 (tarefa 9).
- [x] 8. Produção (com ok, depois do deploy): plano do comando com `--todas`, depois `--aplicar`
  - Feito 02/01, com ok. O plano contou 94 porque os 5 admins dividem a mesma pasta (admin_scope) e a pasta era
    visitada 5 vezes; `_contas` agora passa por ela uma vez só (teste novo). Aplicado uma vez por pasta: 50 conversas
    em 4 pastas, 50 trocadas, modelo padrão de produção (GPT), centavos.

## Depois do fechamento

- [x] 9. Título sem nome de pessoa (pedido do Thiago, 02/01)
  - Regra principal no prompt do fork e `linha_sem_nome()` somada ao prompt do título do primeiro turno (upstream,
    `title_service.py`, linha com "fork (EduTrilha)", registro no guia e `test_guarda_de_sync_titulo_sem_nome`).
  - Conferido no gpt-4.1-mini com conversas que citam aluna pelo nome: "Plano para uma aluna do 5º Ano B",
    "Atividade de Matemática Adaptada para PEI".
  - Commit ceb83ff6e. Em produção, com ok (02/01): os 5 títulos com nome de aluna refeitos com a regra nova (ex.:
    "Desempenho de uma aluna da turma 5º Ano B"). Falta (com ok): push e deploy, para valer nas conversas novas.
