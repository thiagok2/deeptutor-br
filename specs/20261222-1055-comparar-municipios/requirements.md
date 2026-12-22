# Requisitos: comparar municípios

Pedido do Thiago em 22/12/2026: comparar um município com outro só por indicadores relativos (%, por aluno, por habitante, variação), quase nada absoluto. Um link "Comparar" abre a escolha do município; escolhido, o próprio modal mostra uma prévia com alguns dados dele e o link para a comparação. No topo da comparação, quem conseguiu aumentar a receita, em porcentagem de ganho. Revisado no mesmo dia: uma página única e curta, poucos indicadores, os mais comuns; demografia em baixa prioridade, só população e renda.

## Para quem e para quê

- **Gestor da rede municipal:** ver onde está em relação a uma rede parecida ou de referência, e o que a outra conseguiu.
- **Equipe do EduTrilha:** mostrar ao gestor uma rede que melhorou e passou a receber mais.

## O link e o modal

1. **"Comparar"** no extremo direito da linha das abas do município, logo abaixo do título, em todas as abas.
2. **Modal com busca** por nome do município. Antes de digitar, sugere municípios do mesmo estado com população parecida. O município da página não aparece.
3. **Prévia no modal**, com o município escolhido:
   - nome, estado, população e alunos da rede municipal (o porte, para julgar se a comparação faz sentido);
   - quatro números lado a lado com o município da página: VAAR por aluno, gasto com educação por aluno, Ideb dos anos iniciais e alfabetização;
   - "Ver a comparação" e "Escolher outro".
4. **Endereço próprio:** `/observatorio/comparar/<ibge A>/<ibge B>`, para enviar a outra pessoa.

## A página: uma só, curta, lado a lado

Cada linha: o indicador, o valor de A e o valor de B, com o ano. Sem dado: "não se sabe".

**Cabeçalho:** os dois nomes, estado, população, alunos da rede, renda domiciliar por habitante e pessoas no CadÚnico (%). A renda fica aqui porque a diferença socioeconômica explica parte das dificuldades.

**1. Dinheiro da educação (o principal)**

| Indicador | Medida |
|---|---|
| Receita corrente, crescimento real de 2019 a 2025 | % acima da inflação |
| Receita corrente por habitante | R$ por habitante, 2025 |
| VAAR recebido em 2025 e 2026 | R$ por aluno, e a situação em 2026 |
| Repasses do FNDE | R$ por aluno |
| Gasto com educação | R$ por aluno, e a variação real desde 2019 |

Gráfico de linhas paralelas: gasto com educação por aluno de cada ano (e a receita real, quando carregada).

**2. Resultado**

- Ideb da rede municipal, anos iniciais e finais: 2025 e a variação desde 2019. Gráfico de linhas paralelas por edição.
- Alfabetização (% de alunos alfabetizados).
- Distorção idade-série no fundamental (%).

**3. Oferta**

- Atendimento em creche e em pré-escola (% das crianças).
- Tempo integral nos anos iniciais (% das matrículas).

## Regras

1. Nada absoluto além do porte (população e alunos).
2. Reais corrigidos pelo IPCA para 2025; a tela diz isso.
3. Sem "vencedor": nada de verde para um e vermelho para o outro. Em cada linha, uma marca neutra em quem está acima e o tamanho da diferença.
4. A tela não promete valor e não atribui ganho a nenhuma solução.
5. Dois municípios de qualquer estado. Rede estadual fora desta versão.
6. Pública, como o resto do Observatório.

## Dado que falta: a receita

O banco não tem a receita dos municípios: os arquivos do Finbra que temos são de despesa (Anexo I-E). A receita é a tabela **"Receitas Orçamentárias" (Anexo I-C)**, de 2019 a 2025. O site do Siconfi tem captcha: download manual pelo Thiago. Até lá, as duas linhas de receita aparecem como "ainda não carregado" e o resto funciona.

## Fora desta versão

Mais de dois municípios; rede estadual; IDHM e Gini; demais dados demográficos.
