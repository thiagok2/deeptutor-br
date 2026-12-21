# Requisitos: do resultado ao dinheiro

Pedido do Thiago em 21/12/2026: uma visão municipal, estadual e nacional de quem conseguiu aumentar o repasse por causa dos resultados obtidos. Protótipo com dados reais: `prototipo.html` (gerado por `gerar_prototipo.py`). Aprovado pelo Thiago em 21/12/2026, com a troca de "parcela" por "resultado".

O repasse é o VAAR, a parte do Fundeb que a União paga a quem cumpre cinco condições e melhora.

## As visões

| | Pergunta | Onde fica |
|---|---|---|
| 1. Brasil | De quantas redes o resultado virou dinheiro? Quantas foram zeradas, e por quê? | página inicial |
| 2. Estado | Quem melhorou a aprendizagem recebeu quanto por aluno? | página do estado |
| 3. Município | Quanto entrou em cada ano, por que motivo, e quanto está em jogo? | página do município, aba Financiamento |

A rede estadual tem a visão 3 na aba Financiamento do estado.

**A barra empilhada em cada rede** (pedido do Thiago em 21/12/2026): a barra é dividida pelas escolas da rede, em subiram, ficaram parecidas e caíram.

- **Município:** uma barra da rede municipal por período do Saeb.
- **Estado, dois modos:** a rede estadual resumida em uma barra por período, ou uma barra por município, com o que cada um recebeu ao lado.
- **Período:** as mesmas edições do Saeb que o Inep comparou: 2019 e 2023 para 2025 e 2026; 2023 e 2025 para 2027.
- **Subiu ou caiu:** a média de Português e Matemática mudou mais de 0,1 ponto. É a leitura das escolas; o dinheiro depende da conta do Inep para a rede toda, e a tela diz isso.

## Regras

1. **Grupos:** recebeu pelos dois resultados (aprendizagem e permanência); recebeu por um, e a tela diz qual; melhorou a aprendizagem mas foi zerada por uma condição; zerada sem melhorar a aprendizagem; cumpriu as condições e não melhorou.
2. **"Melhorou" é aprendizagem.** Na permanência, o Inep conta também quem só se manteve, cerca de 97% das redes. Por isso ela não entra na frase "melhorou e ficou sem nada".
3. **Nunca somar no país o que "deixou de entrar".** O total do VAAR é fixo: quando mais redes entram, o valor por aluno cai.
4. **Quanto está em jogo:** alunos da rede × a faixa de reais por aluno em que ficaram 80% das redes que receberam pelos dois resultados (R$ 725 a R$ 1.086 em 2026). A tela diz que é referência, não previsão.
5. 2026 é valor previsto. De 2027 só se sabe quem está habilitado. O motivo de 2023 e 2024 não está na base, e a tela diz isso.
6. Comparação só por aluno ou em %. Sem ranking: estados em ordem de nome.
7. A palavra "parcela" não aparece: parece prestação de pagamento. O que decide se a rede recebe é a meta; o orçamento do ano só influencia quanto.
8. A tela não promete valor e não atribui o ganho a nenhuma solução.

## Números de conferência (2026, 5.569 redes municipais)

- 3.067 cumpriram as cinco condições; 3.029 receberam (2.258 pelos dois resultados, 771 por um).
- 2.502 foram zeradas: 1.914 por não reduzir a desigualdade de aprendizagem e 588 só por outra condição.
- 524 das zeradas tinham melhorado a aprendizagem.

## Dados

As tabelas estão só no banco local, em `staging`: `inep_vaar`, `fnde_vaar` e `fnde_vaar_valor`. Para a tela, precisam ir para o esquema `observatorio`, e a carga em produção depende de ok do Thiago.

## Limites

- Melhorar o resultado e receber andam juntos pela regra do VAAR. A visão não mostra o que fez a rede melhorar.
- Murici tem um salto fora do comum em 2025 nos anos finais. Conferir antes de usar como exemplo.
