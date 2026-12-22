# Tarefas: ranking das redes pelo ganho com o resultado

- [x] 1. Requisitos (Thiago, 22/12/2026: "escreva e amplie e implemente")
- [x] 2. Design
- [x] 3. Backend: campos novos em `municipais_do_estado`, teste
- [x] 4. Frontend: `RankingDoGanho` com ordenação, (i) e "Comparar"; testes
- [x] 5. Conferência local com fotos de tela. Achado: o cálculo do aprendizado adequado tirava os níveis vazios do Saeb e deslocava o corte; corrigido aqui e na comparação de municípios (teste com Santana do Mundaú)
- [x] 5a. Perda em vermelho com alerta (Thiago, 22/12/2026): cartão "Onde está a maior oportunidade" com borda, título e barras vermelhas e um aviso com quantas redes deixaram de receber e quanto; ícone de alerta vermelho no valor "Deixou de entrar em 2025 e 2026" do plano da rede
- [x] 6. Valores fora do comum (Thiago, 22/12/2026: "deixa um aviso"): regra única no backend (`a_conferir.py`): Ideb de 2025 de 8 ou mais nos anos iniciais ou 7 ou mais nos finais (menos de 2% das redes do país; 13 das 102 em Alagoas, Murici entre elas). O número fica; selo "a conferir" no ranking e aviso no plano da rede e na comparação
- [ ] 7. Commit e produção (com ok)
