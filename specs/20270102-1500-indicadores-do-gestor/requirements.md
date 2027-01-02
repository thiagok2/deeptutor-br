# Indicadores do painel do gestor

Pedido do Thiago em 02/01/2027: o painel deve mostrar o uso da ferramenta e o desempenho dos alunos.

1. **Uso (7 dias).** Pessoas ativas; escolas usando, sobre as escolas com turma (para o gestor escolar, professores
   ativos); e um quadro só com conversas, respostas e tokens.
2. **Aprendizagem.** Por ano e componente, na última rodada do diagnóstico: % de alunos em Proficiente ou Avançado, a
   mudança desde a primeira rodada do ano letivo e quantos estão em Insuficiente. Avisa quando os dados são de demonstração.
3. **Meta do Ideb.** Por etapa: escolas que já alcançam a próxima meta, as que estão a até 0,3 ponto e as 3 mais
   distantes, com link para a página da escola no Observatório. O gestor escolar vê o Ideb, a meta e quanto falta. A meta depois de 2021 é estimativa do Observatório.
4. Só totais: nenhum aluno, turma ou professor é identificado.
5. Sem os dados (view ausente ou banco fora), o bloco não aparece e o resto do painel continua.

Para aparecer em produção, falta aplicar `views_gestor.sql` no banco de produção (com o ok do Thiago).
