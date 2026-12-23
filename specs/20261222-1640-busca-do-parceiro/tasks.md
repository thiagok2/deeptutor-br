# Tasks: busca do parceiro do gestor

- [x] 1. Uma conta só para o VAAR perdido (financiamento_potencial.py; arquivos regerados) — 22/12
- [x] 2. conferir_numeros.py e trava na publicação — 22/12
- [x] 3. Bloco de números da rede na alma (numeros_da_rede.py) — 22/12
- [x] 4. Nome da rede na busca automática e 8.000 caracteres por base (busca.py, runtime, pipeline, testes) — 22/12
- [x] 5. Metodologia sem nomes das redes no título; pendências e reprodução fora da base — 22/12
- [x] 6. Reindexar e rodar as 32 perguntas (build/gestor-testes/v2-32.json): 26 certas, 6 parciais, nenhum número errado (antes: 22, 10, 7 com número errado) — 22/12
- [x] 7. Avaliar a base dos 102 municípios nos parceiros municipais — 22/12
  - v3 (ficha dentro da base da rede + arquivos do estado): comparações certas; perdeu as escolas de Murici (ficha disputa com 21 arquivos).
  - v4 (base `ficha-<rede>`: ficha da rede + 3 arquivos do estado): 18 de 22 certas, igual à v2 com as 102 fichas, sem número errado;
    1,8 MB por parceiro contra 97 MB; reindexa em minutos. O Estado segue com as 102 fichas. Manifesto local já na v4.
  - Variação entre rodadas nas perguntas de regra (balanço com placar, causa): mesmo modelo, respostas diferentes.
- [x] 7b. Modelo maior nas perguntas de regra (ampla 9, plano 5, 6, 7), duas rodadas cada (build/gestor-testes/m41-*.json e mini-*.json) — 22/12
  - gpt-4.1: placar no balanço 2 de 2; minuta sem "Garantir", com todas as redes e 60% como referência nacional 2 de 2;
    "por que não cumpriu" separa o que não se sabe, mas ainda aponta causa em 1 de 2; VAAR de Maceió dá só a parcela de 2026.
  - gpt-4.1-mini: 0 de 8 nessas regras. gpt-4.1 também respondeu mais rápido (5–8 s contra 7–16 s).
- [x] 7c. Modelo dos parceiros do gestor: gpt-4.1 no MVP (quem decide precisa de resposta melhor), decisão do Thiago — 22/12
  - Alma: VAAR perdido traz o total com o motivo; "por que não cumpriu" sem ligar lacuna do plano ao resultado.
  - 32 perguntas (build/gestor-testes/v5-gpt41-32.json): 26 certas, 4 parciais, 2 com número inventado de outra rede
    (Craíbas com o Ideb de Satuba; Major Isidoro inventado). O dado da outra rede não veio na busca e o gpt-4.1 completou.
- [x] 7d. Outra rede citada na pergunta vem com o resumo da ficha dela — 22/12
  - resumos_municipios.py gera deeptutor/edutrilha/gestor/resumos_municipios_al.json (102 resumos: como está a rede,
    link do Observatório, posição entre as redes); rodar de novo quando as fichas mudarem.
  - busca.py: outras_redes_citadas / resumo_das_outras_redes (até 3 redes); runtime põe em kb_seed["extra"]; pipeline junta aos trechos.
  - Alma: número de outra rede só se veio num trecho com o nome dela; se não veio, diz que não está aqui e manda a tela Comparar.
  - 32 perguntas (build/gestor-testes/v6-32.json): 28 certas, 4 parciais, nenhum número inventado.
- [x] 8. Produção: imagem 735a691b0, gpt-5.4 no catálogo, 9 bases e 4 parceiros recriados; 4 perguntas com pegadinha
      certas (Craíbas × Palmeira, VAAR de Maceió, Ideb 9,2 de Murici, PEE de Alagoas) — 22/12
