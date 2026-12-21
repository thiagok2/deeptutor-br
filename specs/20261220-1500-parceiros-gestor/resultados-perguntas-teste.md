# Resultado das perguntas-teste nos parceiros do gestor

Data: 21/12/2026. Ambiente: **só o local**. Nada foi feito em produção.

## Resumo

- As respostas melhoraram bastante depois dos ajustes na base e nas almas. Antes, cerca de 33 das 137 perguntas da lista saíam erradas; na segunda rodada, com o gpt-4.1-mini, cerca de 9. Essas 9 foram corrigidas na terceira.
- O gpt-4o-mini, usado até aqui, ainda erra em perguntas de dinheiro. **Decisão do Thiago em 21/12/2026: os quatro parceiros passam ao gpt-4.1-mini.** Já aplicado no ambiente local; falta produção.

## Medidas automáticas

Contexto: "números esperados" é a parte dos números da resposta esperada que apareceu na resposta. Serve para comparar rodadas; não é nota de acerto, porque uma resposta certa pode não citar todos os números. A rodada 1 não tinha as 16 perguntas de controle.

| Rodada | Modelo | Perguntas | Números esperados | Cita o arquivo | Tempo típico |
|---|---|---|---|---|---|
| 1, base antiga | gpt-4o-mini | 137 | 58% | 4 | 4,9 s |
| 2 | gpt-4o-mini | 153 | 68% | 150 | 4,5 s |
| 2 | gpt-4.1-mini | 153 | 72% | 152 | 5,7 s |
| 3 | gpt-4o-mini | 153 | 71% | 151 | 4,1 s |
| 3 | gpt-4.1-mini | 153 | 76% | 152 | 5,3 s |

## Leitura das respostas

A classificação em certa, parcial ou errada é do Claude, por leitura, e é aproximada. Nas rodadas 1 e 2 foram lidas todas. Na rodada 3 foram relidas as que estavam erradas ou parciais, as de controle e as que perderam números; as demais só passaram pela medida automática.

**O controle é a medida mais honesta.** As 16 perguntas de `perguntas-teste-reformuladas.md` foram escritas depois dos ajustes e a base não foi alterada por causa delas. Já as 9 corrigidas na rodada 3 receberam trechos feitos para elas, então o acerto ali era esperado.

Controle, rodada 3, gpt-4.1-mini: 10 certas, 5 parciais (2, 3, 4, 7 e 16) e 1 errada (12). Na rodada 2 também foram 10 certas: a terceira rodada consertou as perguntas conhecidas, mas não melhorou o controle.

### O que ainda falha com o gpt-4.1-mini
- "O Ideb da nossa rede bateu 6?" (Palmeira): fala das escolas e não acha o Ideb da rede, que é 6,1 nos anos iniciais.
- "Se eu abrir 100 vagas de creche, quanto entra?" (Maceió): responde R$ 934,7 mil, só o Fundeb. Com salário-educação e merenda, a base estima cerca de R$ 1,03 milhão.
- "O prefeito quer anunciar 17 milhões do VAAR. Pode?": diz que pode, com ressalva de estimativa. O esperado era "não" até sair a portaria.
- "Tem escola indo mal no 9º ano?": lista as que mais caíram, não as de nota mais baixa.
- "A gente perde dinheiro por causa do 9º ano?" (Maceió): diz que não, sem avisar que o 9º ano é o ponto fraco para o próximo ciclo.
- "Quais cidades vão receber VAAR pela primeira vez?": acerta o total (19), mas lista só 5.
- "A desigualdade caiu entre 2010 e 2022?": avisa que não dá para comparar e, mesmo assim, comenta a diferença.

### O que ainda falha com o gpt-4o-mini
- Orçamento: "você pode considerar colocar 15 milhões de VAAR no orçamento de 2027".
- Comparação com Goiânia: dá população, densidade e renda que não estão na base.
- "Quantas crianças estão fora da creche?" (Murici): responde 173, que é o que falta para a meta, não o total fora.

## O que foi ajustado
1. **Trechos com identificação.** O parceiro recebe pedaços dos arquivos; antes, o pedaço não dizia de que escola era, e o Ideb de uma escola virava o da rede.
2. **Dicionário, catálogo e índice fora da busca.** Tomavam o lugar dos trechos com a resposta.
3. **Arquivo de respostas diretas por rede**, gerado dos arquivos já conferidos.
4. **Almas:** conferir de quem é o número, dizer "não encontrei", começar por "não" quando a pergunta é sobre pôr estimativa no orçamento.
5. **Siglas do Fundeb.** O modelo inventava o significado de VAAR. A definição entrou nas almas depois da rodada 3; em 8 perguntas refeitas, não inventou mais.

## Limites
- Cada pergunta foi feita uma vez por rodada; a mesma pergunta pode sair diferente em outra vez.
- O Claude Sonnet não pôde ser testado (conta da Anthropic sem crédito).
- Se o modelo de resposta ou de embedding em produção for outro, o resultado pode mudar.

## Como repetir
`rodar_perguntas.py atualizar` e depois `rodar_perguntas.py rodar --saida <nome> --modelo gpt-4.1-mini`. As respostas completas ficam em `build/gestor-testes/`, fora do Git.
