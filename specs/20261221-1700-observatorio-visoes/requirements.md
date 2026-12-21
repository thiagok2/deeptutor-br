# Requisitos: cinco visões novas no Observatório

Em 21/12/2026 o Thiago aprovou as visões 1, 2 e 3 e pediu para explicar melhor a 4 e trocar o formato da 5. A 4 vale também para as escolas da rede estadual. Protótipo com dados reais: `prototipo.html` (gerado por `gerar_prototipo.py`). Aprovado pelo Thiago em 21/12/2026.

## As visões

| | Pergunta | Página do município | Página do estado | Página da escola | Página inicial |
|---|---|---|---|---|---|
| 1. Acima do esperado | Quem ensina mais do que se espera, dado o perfil dos alunos? | escolas da rede | escolas da rede estadual | | estados |
| 2. O que puxou o Ideb | Foi o aprendizado ou a aprovação? | rede e escolas | rede estadual e escolas | a escola | |
| 3. O caminho | Por onde a rede andou desde 2005? | rede, com o Brasil | rede estadual, com o Brasil | | |
| 4. A diferença entre as escolas | O aluno aprende parecido em qualquer escola da rede? | escolas da rede | escolas da rede estadual | | |
| 5. O gasto subiu. E o resultado? | Quanto o gasto por aluno e o Ideb mudaram desde 2019? | | | | estados |

## Regras

1. **Esperado (visão 1):** reta entre nível socioeconômico e nota, com todas as escolas públicas do Brasil da mesma etapa. Para estados, a reta é a dos 27. "Perto do esperado" é meio desvio-padrão para cada lado (0,42 nos anos iniciais, 0,35 nos finais, 0,28 no médio). O nível é o do Inep de 2023, o último publicado.
2. **Partes do Ideb (visão 2):** Ideb = nota × aprovação. A parte da nota é a mudança da nota vezes a aprovação média das duas edições, e o contrário para a aprovação. A soma fecha com a mudança total.
3. **Diferença entre as escolas (visão 4):** faixa com as 80% de escolas do meio. A tela abre com 2019 e 2025 e traz um "como ler" (juntos e altos, espalhados, juntos e baixos). A frase do topo julga as duas coisas juntas, nota e diferença: ficar parecido porque caiu não é bom. Com menos de 8 escolas, só os pontos.
4. **Gasto (visão 5):** quadrantes com a mudança do gasto por aluno (sem a inflação) e a do Ideb, de 2019 a 2025, na rede estadual. A divisa é o estado do meio. Substitui as 27 setas, que o Thiago achou confusas. A tela diz que não prova causa.
5. Sem ranking: listas em ordem de nome. Quem fica fora por falta de dado é contado na tela.
6. Gasto por escola não existe em fonte pública e não aparece.

## Para não pesar a tela

- As visões 1 a 4 ficam na aba Resultados, uma por vez, em um quadro só com botões (o caminho saiu do quadro dos quadrantes, porque o estado não tem esse quadro).
- Na página inicial, as visões 1 e 2 dos estados são botões no quadro "Onde está cada estado".
- Na página inicial, a visão 5 divide o quadro das bolhas: "Hoje" e "De 2019 a 2025".

## Limites dos dados

- Anos iniciais por estado em 2025: a planilha do Inep veio sem a aprovação. As visões 2 e 3 não mostram essa etapa para estados.
- O conjunto de escolas com nota muda a cada edição, e isso mexe na visão 4.
