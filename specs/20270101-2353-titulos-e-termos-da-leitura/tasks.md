# Títulos e termos da leitura: tarefas

> Status: implementada local (02/01/2027), nada commitado. Commit, deploy e produção junto com a spec 20270101-1638,
> cada um com ok.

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
- [ ] 8. Produção (com ok, depois do deploy): plano do comando com `--todas`, depois `--aplicar`
