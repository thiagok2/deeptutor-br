# Tarefas: base ampla de todos os municípios

- [x] 1. Requisitos e design (rascunho de 22/12/2026)
- [x] 2. Organização decidida (Thiago, 22/12/2026): escopo Alagoas; comum com financiamento e panorama de AL; base da rede para quem tem contrato; base municipios-al para todos
- [x] 3. Gerador `base_ampla.py` com a ficha de um município (Murici), conferida com a API
- [x] 4. Arquivos do estado: ranking do ganho, perdas e 2027, redes a conferir
- [x] 5. Todas as fichas do estado; testes de conteúdo e de que rodar de novo não muda nada
- [x] 6. `bases.yaml`: financiamento dentro da comum, base municipios-al, parceiros com [comum, rede, municipios-al]; panorama de AL na comum (o especialista de finanças, quando existir, usa [comum, municipios-al])
- [x] 7. Perguntas-teste: busca por papel (13 de 13) e 22 perguntas nos quatro parceiros do DeepTutor local (`perguntas-teste-base-ampla.md`; rodada 1: 18 certas, 3 em parte, 1 errada). Correções: 'com quem aprender' explícito, 'comparar' avisa que parecido não é melhor, almas com as três bases e regras de leitura da ficha. Rodada 3 (depois das correções): 'aprender', 'comparar' e 'perto do adequado' certos; faltava o aviso 'a conferir' sem tom de elogio (Coruripe), corrigido no texto da ficha e na alma. Erro do modelo visto uma vez: Ideb de Palmeira nos anos finais (5,2 no lugar de 5,4). Perguntas-teste no parceiro (por exemplo: "quem ganha mais VAAR por aluno em Alagoas?", "com quem Murici se parece?", "quanto Coruripe perdeu?"), rodando localmente
- [x] 7b. Releituras (22/12): alunos do Censo × do VAAR, motivo de escola sem Ideb, rótulos, empates, ordem sem acento, nota de >100%
- [x] 8. Commit (ok do Thiago, 22/12/2026)
- [ ] 9. Publicação da base no DeepTutor de produção (com ok)
- [x] 10. Ajustar a docstring de `criar_parceiros.py`, que ainda fala em gestor-financiamento
- [ ] 11. **Consulta ao banco pelo parceiro** (decisão do Thiago, 22/12/2026): a alma pode consultar o banco do Observatório, só leitura e por consultas prontas; internet aberta continua fora. Precisa de spec própria: que ferramenta (MCP de leitura ou rota da API do Observatório), quais consultas, como citar a fonte, e o que fica na base escrita.
