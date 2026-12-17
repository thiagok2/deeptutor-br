# Requisitos: parâmetros de comparação de escolas e municípios

## Objetivo
Saber, com uma comparação justa, se uma escola ou um município está bem ou mal. Os números ficam calculados em tabelas, e a tela e a futura base de conhecimento leem os mesmos valores.

## Situação
No Censo, o "município" é a média simples das escolas e o "estado" é a média dessas médias. Uma escola de 40 alunos pesa o mesmo que uma de 1.900.

## Requisitos

### Escola
1. **Grupo de parecidas:** mesma rede, etapas e porte, em dois recortes: o **estado** e o **Brasil**. Um estado em situação ruim não pode ser a única régua.
2. **Porte (alunos da escola):** até 50, 51 a 200, 201 a 500, 501 a 1000, mais de 1000.
3. **Etapas:** indicadores da escola inteira usam a combinação que ela oferece (AI, AF, EM); Ideb e aprovação usam cada etapa separada.
4. **Régua do grupo:** quantidade de escolas, mediana, quarto inferior e quarto superior.
5. **Posição:** em cada recorte, cada escola fica "abaixo" (quarto inferior), "na faixa" ou "acima" (quarto superior). "Abaixo" significa pior, também quando o número menor é o melhor.
6. **Grupo pequeno:** com menos de 10 escolas, juntar o porte vizinho e avisar na tela. Se ainda assim faltar, não classificar.
7. **Quantidades** (alunos, professores, turmas, equipe): sem posição e sem cor.

7a. **Meta do Ideb (régua fixa, 16/12):** além da posição, escola e município mostram a meta e se a atingiram. Vale a oficial do Inep; sem ela (2023 em diante), a estimada do EduTrilha, identificada como tal.

### Município e estado
8. **Razões pelo total:** alunos por professor e por turma = total de alunos dividido pelo total de professores ou de turmas.
9. **Infraestrutura:** percentual de alunos em escolas que têm cada item.
10. **Ideb:** valor oficial do Inep para município e estado. A média dos municípios do estado deixa de ser usada no Ideb.
11. **Posição do município:** entre os municípios com porte de rede parecido, na mesma rede, no estado e no Brasil.

### Tabelas
12. Tudo fica no esquema `observatorio`, gerado por script que pode ser rodado de novo, sem tocar em outros esquemas.
13. Cada linha guarda ano, grupo, quantidade de escolas e versão da regra, para que um número possa ser explicado depois.
14. A tela lê as tabelas e diz com quem a escola está sendo comparada e quantas são. Sem as tabelas, a página abre sem a comparação.

## Proposta consolidada (aprovada em 17/12)

### Alcance no tempo
| Dado | Anos | Onde |
|---|---|---|
| Ideb e meta | 2007 a 2025 | Brasil inteiro |
| Censo, série | 2012 a 2025 | só Alagoas |
| Posições e parâmetros | 2025 | Brasil inteiro |

15. **Meta por ano no município:** em cada edição e etapa, quantas escolas atingiram a meta, de quantas tinham Ideb e meta. Mesma conta para estado e Brasil. Meta do Inep até 2021 e estimada em 2023 e 2025, com a mudança marcada no gráfico. Lista das escolas do ano que não atingiram.
16. **Infraestrutura:** os cinco grupos que o índice atual já usa (básico, pedagógico, tecnologia, esporte e convivência, acessibilidade), cada um de 0 a 10. O índice continua como resumo. Sem uma classificação de "nível" à parte.
17. **Alertas de essenciais:** água, energia, esgoto, banheiro, cozinha. Água potável e banheiro só existem de 2019 em diante.
18. **Demanda contra oferta:** aluno de educação especial sem sala de atendimento ou sem banheiro acessível.
19. **Corpo técnico:** profissionais por 100 alunos, total e por setor, comparado entre escolas parecidas, com alerta de setor sem ninguém. Na série, o que o Censo informar (gestão só a partir de 2020).
20. **Série do município (AL):** por ano, alunos por turma e por professor, índice e técnicos por 100 alunos. Sem posição nos anos anteriores.

## Indicadores e sentido

| Indicador | Melhor quando |
|---|---|
| Ideb, aprendizagem (matemática e português), aprovação | maior |
| Índice de infraestrutura | maior |
| Alunos por turma | menor |
| Alunos por professor | menor |

## Cobertura
- Censo 2025 e Ideb: Brasil inteiro. Série de anos anteriores: só Alagoas.
- Escolas sem anos iniciais, anos finais ou médio ficam fora desta versão.
- Rede privada: a definir no design, conforme o que houver de dado.

## Fora desta versão
- A base de conhecimento em `.md` para o parceiro gestor (próxima spec, lendo estas tabelas).
- Nível socioeconômico na formação dos grupos: melhoraria a justiça da comparação, mas o dado ainda precisa ser localizado.

## Decisões (16/12)
- **A.** Alunos por turma e por professor: menor é melhor.
- **B.** A comparação se completa com outras cidades e estados (recorte Brasil). Urbana e rural não se separam nesta versão.
- **C.** A média dos municípios do estado sai da tela.

## Ordem
Primeiro os cálculos no banco, conferidos e validados pelo usuário. Só depois a tela.

## Critérios de aceite
1. Na escola 27013928, o banco mostra o grupo (estaduais de AL, anos finais e médio, 201 a 500 alunos), quantas são e a posição em cada indicador, no estado e no Brasil.
2. Uma razão de município confere com a soma feita direto no Censo.
3. O Ideb do estado confere com o publicado pelo Inep.
4. Rodar o script duas vezes dá o mesmo resultado.
