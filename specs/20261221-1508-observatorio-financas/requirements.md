# Requisitos: finanças da educação no Observatório

Situação: revisto em 21/12/2026 com o pedido do Thiago (sem comparação entre municípios, dados estruturados, telas no design). **Requisitos e design aprovados em 21/12/2026.**

## Objetivo

Mostrar no Observatório os dados de finanças que alimentam a base do gestor. Dois ganhos:

1. **Validar:** ver a série na tela mostra erro que um texto esconde. Ex.: creche em Maceió a R$ 2.563 por criança; Arapiraca com -4% em ensino em 2019.
2. **Consultar:** qualquer município de Alagoas passa a ter o dado, mesmo sem `.md`.

## Ponto de partida

- A página do município já tem a aba **Financiamento**: gasto por aluno, despesa, limites legais, VAAR e PIB. A aba lê uma tabela de valores (`observatorio.contexto_municipio`) e um dicionário com fonte, cálculo e cuidado de cada indicador.
- Os dados novos estão em `staging` (visão `v_financas_educacao` e tabelas do FNDE), só no banco local.
- Os limites legais aparecem hoje com pouca história: o Fundeb em pessoal só tem 2024.

## Requisitos

1. **Mínimos legais, 2019 a 2025:** ensino (25%), Fundeb em pessoal (70%), Fundeb não aplicado (até 10%), VAAT em educação infantil e em capital.
2. **Receita do Fundeb por ano:** cota do município e complementação da União, o que é o Fundeb, o que o faz mudar e quanto ele representa do gasto com educação.
3. **Precatório do Fundef:** valor e ano, separado do Fundeb, com o aviso de que não se repete.
4. **Gasto por etapa:** creche, pré-escola, fundamental, EJA, especial, merenda, transporte e administração, explicando o que há em administração quando ela for grande.
5. **Gasto por criança na creche e na pré-escola, e por aluno do fundamental**, deixando claro que é **por ano**.
6. **Repasses do FNDE por ano:** merenda, salário-educação, transporte.
7. **Dinheiro do ICMS que vem pela educação**, por ano, em forma fácil: quanto o município recebe de cada R$ 100 divididos.
8. **Sem comparação entre municípios.** Cada número se compara só com o limite da lei e com o próprio município em outros anos. Decisão do Thiago: municípios têm tamanhos diferentes, e valor em reais não se compara. Se a comparação voltar um dia, será só em percentual.
9. **Marcar o que é suspeito:** aviso no próprio número quando o valor foge do plausível, por regras escritas no design. O número continua visível, como a fonte publicou.
10. **Explicação em todo indicador:** o que é, o que faz mudar, fonte e cuidado ao ler, em linguagem simples.
11. **Dados estruturados:** cada número é uma linha no banco, com município, ano, indicador, unidade e fonte. Nada fica escrito só na tela ou só no `.md`.
12. **Mesmo número nos dois lugares:** o valor da tela e o do `.md` saem da mesma fonte, e um teste compara os dois.

## Regras

- Ano sem dado fica vazio, nunca zero. No Siope, zero pode ser "não informado".
- Estimativas de ganho **não** entram: o Observatório é aberto e mostra só dado publicado e contas simples.
- Só leitura, sem login e sem dado pessoal, como hoje.
- Primeiro no banco local. Produção só com autorização do Thiago.

## Fora desta entrega

- Outros Estados (falta carregar o Siope).
- PDDE por escola.
- Alterar dado pela tela.

## Critérios de aceite

1. Murici mostra 56,2 milhões de precatório em 2024 e 26,8% em ensino em 2025.
2. Maceió mostra a creche com aviso de valor suspeito; Palmeira não mostra precatório recebido.
3. Um município sem `.md`, como Arapiraca, mostra as mesmas seções.
4. Município de outro Estado abre como hoje.
5. Nenhum valor das três redes difere entre a tela e o `.md`.
6. Os testes do Observatório passam.

## Decisões do Thiago

1. Comparação entre municípios: **não entra** (21/12/2026).
2. O aviso de valor suspeito aparece **para todos**, com texto neutro (21/12/2026).
3. Primeiro os itens 1 a 5; depois os repasses e o ICMS (21/12/2026).
