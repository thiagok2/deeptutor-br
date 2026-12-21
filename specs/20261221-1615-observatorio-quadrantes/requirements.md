# Requisitos: quadrantes de escolas e estados no Observatório

Pedido do Thiago em 21/12/2026. Protótipo com dados reais: `prototipo.html` (gerado por `gerar_prototipo.py`). Aprovado pelo Thiago em 21/12/2026.

## O que a pessoa vê

1. **Na página do município**, as escolas da rede em quatro quadrantes, por etapa.
   - Visão principal: aprendizado (nota de Português e Matemática) e evolução desde 2023.
   - Segunda visão: aprendizado e aprovação.
2. **Na página inicial**, os estados nos quadrantes de aprendizado e aprovação, com o Brasil como divisa.
3. Tamanho do ponto: alunos na etapa. Passar o mouse mostra o nome e os números; clicar abre a escola ou o estado.
4. Abaixo do gráfico: quantas estão em cada quadrante e a tabela completa.

## Regras

- A divisa da nota é o resultado da própria rede, não uma nota inventada. A da evolução é zero.
- Rede com menos de 8 escolas com nota mostra lista, não quadrante.
- Escola sem nota em 2025, ou sem 2023 na visão de evolução, fica fora e a tela diz quantas são.
- Os nomes dos quadrantes descrevem o número ("nota baixa, mas subindo"), nunca a escola ("ruim").
- Aviso: escola pequena oscila muito de uma edição para outra.

## O que os dados mostraram

- **Aprovação separa pouco em várias redes:** nos anos iniciais, 84% das escolas de Arapiraca e todas as de Murici têm 99,5% ou mais. Em Maceió e entre os estados ela separa bem.
- **Português contra Matemática não serve:** quem vai bem em uma vai bem na outra (em Maceió, 75 de 86 escolas ficam na diagonal).
- **Rede pequena é o comum:** metade dos municípios do país tem até 3 escolas municipais com nota por etapa; 1.228 têm 8 ou mais nos anos iniciais.
