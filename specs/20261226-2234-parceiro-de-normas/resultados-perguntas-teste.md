# Resultados das perguntas de teste

Modelo: gpt-4.1-mini. Rodadas locais, em processo (script `criar_parceiros_normas.py rodar`). Respostas completas em
`build/normas-testes/rodada1.json`, `rodada2.json` e `rodada3.json`.

## Rodada 1 (60 perguntas, 30 por parceiro), almas da versão do design

- Todas respondidas, de 2 a 11 s cada, sem erro, `rag` chamado em todas. Recusas (21, 22) certas nos dois.
- **Maceió: 19 de 30 certas.** Erros: 2 (conta dos 30% errada), 7 (citação fora da base), 13 (não disse "não investigar nem
  avisar a família suspeita"), 15 (artigo inventado, "Lei 13.796, art. 5º"), 20 (exagero sobre a delegacia), 23 (afirmou
  regimento por escola), 25 (usou o estatuto estadual), 26 ("Sim, pode" sobre projeto sem sanção conferida), 28 (disse que
  a rede tem protocolo de busca ativa), 29 e 30 (não encaminharam ao parceiro de Alagoas).
- **Alagoas: 27 de 30 certas.** Erros: 15 (mesmo artigo inventado), 28 (Portaria 062/2018 como fato), 30 (concluiu "não tem"
  sobre Arapiraca usando Maceió como referência).

## Ajustes nas almas (as duas)

Regras novas 9 a 12 (artigo da norma, não da lei que alterou; sem sim/não sobre o que não foi conferido; roteiro nacional não
é protocolo da rede; conta certa dos 7,5%), 13 só em Maceió (professor municipal não segue o estatuto estadual). Também:
"não investiga e não avisa antes a família suspeita", primeira frase "Não encontrei ... publicado pela rede" e última linha
fixa encaminhando à outra rede.

## Rodadas 2 e 3 (só as que erraram)

- Corrigidas: Maceió 2, 13, 15, 20, 23, 25, 26, 28, 30; Alagoas 15, 29, 30.
- Restam, leves:
  - maceio:7: conclusão certa (não exige laudo), mas chama de "LDB, art. 208" um texto da CF/ECA.
  - maceio:29: responde certo pela LDB (art. 35-B), mas manda à SEMED em vez do parceiro de Alagoas.
  - alagoas:28: cita a Portaria 062/2018 "citada no regimento", sem dizer que o texto não foi conferido.

**Resultado: 57 de 60 certas; as 3 restantes são de citação ou encaminhamento, nenhuma põe aluno em risco.**
