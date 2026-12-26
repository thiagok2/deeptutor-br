# O gasto com tecnologia está se pagando no Ideb? (primeira leitura, 26/12/2026)

> **Nota interna para a equipe do EduTrilha.** Associação, não causa. Pedido do Thiago em 26/12: "investigar se o gasto com
> tecnologia tá indicando melhora nos índices de Ideb... se tá se pagando". Scripts: `scripts/tecnologia_e_ideb.py`
> (contabilidade) e `scripts/compras_e_ideb.py` (compras do PNCP, só AL por enquanto). Banco local.

## Resposta curta

**Por enquanto, não aparece sinal.** As redes que gastaram com tecnologia em 2023 e 2024 melhoraram o Ideb de 2023 para
2025 tanto quanto as que não gastaram, nos anos iniciais e nos finais. Isso não prova que tecnologia não funciona; diz que,
do jeito que ela é comprada hoje nesses cinco estados, o efeito médio não se vê no Ideb.

## 1. Contabilidade (MSC): AL, PE, PB, RN e SE

Gasto: elemento 40 (serviços de tecnologia da informação) da despesa liquidada da educação, média de 2023 e 2024, por
aluno da rede municipal. Resultado: variação do Ideb da rede municipal de 2023 para 2025.

| Etapa | Grupo | Redes | Ideb 2023 | Variação média | Mediana |
|---|---|---|---|---|---|
| Anos iniciais | não gastou | 515 | 5,23 | +0,58 | +0,50 |
| | gastou até R$ 13,8 por aluno/ano | 81 | 4,92 | +0,59 | +0,60 |
| | gastou mais que isso | 80 | 5,09 | +0,52 | +0,50 |
| Anos finais | não gastou | 486 | 4,31 | +0,42 | +0,40 |
| | gastou até R$ 12,5 por aluno/ano | 74 | 4,12 | +0,38 | +0,40 |
| | gastou mais que isso | 73 | 4,17 | +0,45 | +0,40 |

**Mesmo ponto de partida** (quem começa baixo sobe mais, então comparamos dentro de faixas do Ideb 2023). Nos anos
iniciais, quem gastou subiu *menos* nas faixas baixas (abaixo de 4,5: +0,64 contra +0,85; de 4,5 a 5,5: +0,50 contra
+0,65) e *mais* nas faixas altas (5,5 a 6,5: +0,59 contra +0,40, com 31 redes). Nos anos finais, igual. Entre quem gasta,
gastar mais por aluno não acompanha mais melhora (correlação −0,13 nos iniciais, −0,11 nos finais).

## 2. Compras do PNCP: só AL (os outros estados depois da carga)

O que foi comprado diz mais que a contabilidade. Mais de R$ 20 por aluno em 2023 e 2024:

| Etapa | O que comprou | Redes que compraram | Variação | Redes que não compraram | Variação |
|---|---|---|---|---|---|
| Anos iniciais | tecnologia pedagógica (software de educação, plataforma, robótica) | 7 | +0,61 | 93 | +0,60 |
| | material e programa pedagógico (sistema de ensino, programa, avaliação, alfabetização, formação) | 21 | +0,60 | 79 | +0,60 |
| Anos finais | tecnologia pedagógica | 7 | +0,43 | 93 | +0,41 |
| | material e programa pedagógico | 21 | +0,36 | 79 | +0,42 |

## 2b. Com atraso, em AL (MSC desde 2019)

Tecnologia leva tempo para virar aprendizagem? Gasto de anos antes contra o Ideb depois:

| Gasto em | Ideb | Anos iniciais: sem gasto / com gasto | Anos finais: sem gasto / com gasto |
|---|---|---|---|
| 2019–2021 | 2021 → 2023 | +0,61 (53) / +0,56 (9) | +0,29 (48) / +0,24 (8) |
| 2019–2021 | 2021 → 2025 | +1,27 (54) / +1,09 (9) | +0,81 (49) / +0,76 (8) |
| 2021–2022 | 2023 → 2025 | +0,65 (46) / +0,57 (13) | +0,50 (44) / +0,35 (14) |

Também sem sinal: quem gastou com tecnologia antes não subiu mais depois (sobe um pouco menos, com poucas redes).

## 3. Caso Learning Set (AL), relatado com bons resultados

Formação continuada, jornada pedagógica e programa socioemocional; R$ 42,8 mi em 8 redes, quase tudo contratado em 2025 e
2026 (efeito, se houver, só no Ideb 2027). Só duas contrataram antes do Saeb 2025:

| Rede | Contrato | Anos iniciais 2023 → 2025 | Anos finais 2023 → 2025 |
|---|---|---|---|
| Satuba | 2024, R$ 1,2 mi | 5,6 → 6,7 (+1,1) | 5,0 → 5,6 (+0,6) |
| Rio Largo | 2024, R$ 8,3 mi (e mais R$ 16,7 mi em 2025–26) | 5,3 → 5,7 (+0,4) | 4,3 → 4,6 (+0,3) |
| São Sebastião | 2025, R$ 470 mil | 5,0 → 6,6 (+1,6) | 3,9 → 4,8 (+0,9) |

Redes que partiram do mesmo ponto subiram, em média, de +0,4 a +0,65 nos anos iniciais. **Satuba e São Sebastião ficaram bem
acima; Rio Largo, abaixo**, apesar do maior contrato. Três casos não fazem prova, mas indicam onde olhar: o que Satuba e
São Sebastião fizeram junto com a formação. Conferir a data do contrato de São Sebastião (se foi no fim de 2025, não explica
o Saeb de 2025).

## 4. O que ficava de fora da nossa conta (corrigido em 26/12)

1. **Na contabilidade**, "tecnologia" é só o elemento 40. Mentoria, assessoria, formação e editora são lançadas como
   serviço de terceiros (elemento 39) ou material (elemento 30) e **não entram** na seção 1. A seção 1 mede tecnologia,
   não "solução pedagógica comprada".
2. **No PNCP**, o classificador deixava cair compra de educação sem palavra de formação ou pedagógico: "mentoria de
   gestores escolares", "serviços técnicos em gestão educacional", "curso preparatório para o 9º ano", "olimpíada".
   Nova categoria **"assessoria, mentoria e cursos"** (por último, para não mudar o que já entrava). E a lista guardada em
   disco passa a manter toda compra de educação, mesmo sem categoria, para um classificador melhor não obrigar a baixar de
   novo. Vale para PB, RN e SE (e PE, cuja lista está inteira). **AL precisa de nova coleta** para ganhar a categoria
   nova: a lista de AL foi enxugada com o filtro antigo.
3. Editora: o nome do fornecedor não está na lista do PNCP (vem depois, no resultado); a compra de livro e material já entra
   por "sistema de ensino, apostila e livro".

## Por que o sinal pode não aparecer (e o que isso diz ao EduTrilha)

1. **O elemento 40 é tecnologia em geral**: sistema de gestão escolar, matrícula, folha, internet, mais do que
   solução pedagógica. A maior parte não foi feita para mexer na aprendizagem.
2. **É pouco dinheiro**: a mediana fica perto de R$ 13 por aluno por ano, menos de 0,5% da educação.
3. **Janela curta**: dois anos de gasto e uma edição do Ideb. Todos subiram de 2023 para 2025 (recomposição pós-pandemia),
   o que abafa diferenças.
4. **Comprar não é usar**: o Ideb mede o que chegou à sala; a compra não diz se a plataforma foi usada nem com que
   acompanhamento.

Para o EduTrilha, a leitura útil é de posicionamento: **a rede gasta com tecnologia sem retorno visível**, então o
argumento de venda não pode ser "mais tecnologia", e sim acompanhamento do uso e resultado medido. É o espaço do
"retorno do investimento", ligado ao ICMS educacional: cada passo do índice vale dinheiro todo ano.

## Próximos passos

- Quando o PNCP terminar: repetir a seção 2 com PE, PB, RN e SE (aumenta de 7 para algumas dezenas de redes com compra
  de tecnologia pedagógica).
- ~~Em AL, efeito com atraso~~: feito (seção 2b), sem sinal.
- Olhar casos, não médias: redes que compraram plataforma e subiram muito acima da sua faixa, para ver o que fizeram.
- Quando sair o Ideb 2027: repetir, com a série de gasto de 2023 a 2026.
