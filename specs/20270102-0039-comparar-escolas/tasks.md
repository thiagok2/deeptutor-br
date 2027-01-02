# Comparar escolas: tarefas

Status (02/01/2027): 1–5 feitas e commitadas (sem push); falta 6 (conferência do Thiago na tela) e 7 (parceiro gestor),
e o deploy junto com a spec 20270102-0013.

1. [x] Backend: `comparar_escolas.py` + rota `sugestoes-para-comparar`; teste `test_observatorio_comparar_escolas.py`
   (2 passam, com os 7 das regiões). Referência no estado pelo percentil 90 (design 2).
2. [x] Frontend: `CompararEscolas.tsx` (página e modal), rota `comparar-escolas/:a/:b`, tipos e chave.
3. [x] Entradas: botão na página da escola; "Comparar" em cada vizinha de "Escolas da mesma região".
4. [x] Testes: `CompararEscolas.test.tsx` (espelho, mediana das parecidas, aviso de público, modal com sugestões, axe) e
   o link "Comparar com" em `Regioes.test.tsx`. Observatório + invariantes: 36 arquivos, 123 passam; tsc e build ok.
5. [x] Lint: nenhum aviso novo (o de `Comparar.tsx:23` já existia).
5b. [x] Pedido do Thiago (02/01, imagem 2025 × 2009): anos diferentes não se comparam. `Valor.ano` em
    `Comparar.tsx`; linha com anos diferentes nos dois lados fica sem ▲ e diz "Anos diferentes (2025 e 2009): não compare"
    (ícone + texto); vale também na comparação de municípios. Teste novo em `CompararEscolas.test.tsx`. Lint sem erro,
    build ok, 124 testes do Observatório e das regras do repositório passando. Commit no sis2tea-frontend pendente de ok.
6. [ ] Conferir à mão: http://localhost:5173/observatorio/escola/27036049 → "Comparar"; celular (360 px) e computador.
7. [ ] R4.2: a alma do parceiro gestor de Maceió indicar `https://edutrilha.com.br/observatorio/comparar-escolas/A/B`
   quando a pergunta for "a escola X está melhor que a Y?" (depois do deploy, para o link existir).
8. [ ] Commit (feito 02/01, sem push, junto com a spec 20270102-0013) e deploy junto com ela.
