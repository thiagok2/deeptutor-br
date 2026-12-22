# Tarefas: comparar municípios

- [x] 1. Requisitos (Thiago, 22/12/2026: lista curta, página única, lado a lado; pode começar)
- [x] 2. Design
- [x] 3. Backend: rotas `comparavel` e `parecidos`, testes, listas de rotas públicas
- [x] 4. Frontend: link "Comparar", modal com busca e prévia, página da comparação com linhas paralelas, testes
- [x] 5. Conferência local com fotos de tela
- [x] 6. Retorno do Thiago (22/12): sem barra de rolagem junto ao "Comparar"; ▲ diz "a mais que <outro>"; total em reais menor ao lado; destaques no topo (VAAR que entra e como mudou desde 2023, o que deixou de entrar, Ideb por etapa, e menores: receita, português, matemática e aprovação por etapa); linha "Fundeb recebido, % da receita corrente"
- [x] 7. Receita pela API do Siconfi (DCA anexo I-C), 2019–2025, para municípios com 100 mil habitantes ou mais e todos de AL (`receita_siconfi.py`); no resto do país as linhas de receita não aparecem até baixar o Finbra
- [x] 8. Retorno do Thiago (22/12, 2ª e 3ª rodadas): linhas espelhadas (um município de cada lado, indicador no meio); destaques lado a lado, intercalados no celular; sem "não se sabe" (linha vazia nos dois some); blocos Aprendizagem (Saeb adequado) e Escolas da rede; Fundeb por aluno; (i) em todas as linhas e cartões (termos no glossário); "% do gasto" e "subiu/caiu" nos destaques; tabela "Mais indicadores" (23, por grupo); formação adequada oficial do Inep
- [ ] 9. Ranking do estado por ganho proporcional (spec própria, depois da avaliação)
- [ ] 10. Produção (com ok): publicar backend e frontend; levar as linhas novas de receita para `contexto_municipio`
