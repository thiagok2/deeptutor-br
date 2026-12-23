# Tasks: conferência de números antes da resposta sair

Requirements e design aprovados pelo Thiago (22/12).

- [x] 1. `deeptutor/edutrilha/conferencia/numeros.py`: `extrair` e os testes de extração (Req. 1.1, 1.2, 1.3) — 22/12
- [x] 2. `indice`, `dono` e `conferir`: valor normalizado, arredondamento, soma/diferença, dono do número (Req. 1.3, 1.4, 2) — 22/12
- [x] 3. Testes com os erros da v5 (Ideb de Satuba como de Craíbas; gasto de Maceió como de Major Isidoro) e da c3
      (R$ 11.039 de Maceió como de Major Isidoro), e com os falsos alarmes achados nas medições — 22/12
- [x] 4. Pipeline e loop: material do turno, rodada guardada, segunda chance, aviso, registro no trace e no resultado,
      falha sem efeito (Req. 3, 4.1, 5.2) + testes do loop — 22/12
- [x] 5. Runtime e mapa: chave `conferencia` para os 4 parceiros do gestor, fora de grupo (Req. 5.1) — 22/12
- [x] 6. Falso alarme medido sem mexer na resposta (c1, modo registrar, 32 respostas): 3 na primeira versão da regra
      (faixa do estado, "contra", diferença); 0 depois do ajuste. Na c2 (modo corrigir), mais 3 formatos (":" que
      cortava a frase, dono na linha "Nome comparada com Outra (10.133 ...)", "R$ 877 de Craíbas") e
      "Limoeiro de Anadia" contado como Anadia; na c3, "81ª posição entre as 102 de Alagoas". Todos viraram teste.
      Reavaliação offline das 66 respostas guardadas (c1 + c3): 0 falso alarme; os 3 erros reais pegos — 22/12
- [x] 7. `rodar_perguntas.py`: guarda a conferência e imprime o resumo da rodada (Req. 4.2) — 22/12
- [x] 8. As 32 com a conferência ligada (build/gestor-testes/c3-corrigir.json): 30 certas, 2 parciais (balanço de
      Palmeira sem os pontos de atenção; PEE sem o placar), nenhum número errado entregue. A conferência pegou um erro
      real (Major Isidoro com R$ 11.039) e a segunda chance o tirou. Tempo mediano 4,4 s, igual à v6 — 22/12
- [x] 9. Commit no develop (ok do Thiago) — 22/12
- [x] 10. Produção junto com o resto da busca do parceiro (gpt-5.4 nos 4 parceiros do gestor); no histórico de Maceió,
      20 números conferidos, 0 sem fonte — 22/12

Ajuda para medir de novo: `DEEPTUTOR_CONFERENCIA_MODO=registrar DEEPTUTOR_CONFERENCIA_DUMP=<pasta>` no
`rodar_perguntas.py rodar ...` grava resposta, material e resultado de cada conferência; um script de 20 linhas
reconfere tudo com a regra nova sem chamar o modelo.
