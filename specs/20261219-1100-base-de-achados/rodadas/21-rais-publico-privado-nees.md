# Rodada 21 — Emprego em escola: público ou privado? (RAIS no banco do NEES)

Data: 19/12/2026. Fonte: `staging.tb_rais` (NEES, só leitura). Local: não materializado ainda.

## Pergunta
Dá para separar, nos dados de emprego (RAIS/CAGED), os profissionais de escola públicos dos privados?

## Resposta curta
**Dá, com aproximação.** O vínculo na RAIS não traz natureza jurídica, mas o par **CNAE da classe + tipo de vínculo** separa bem o público do privado. Não separa município de estado dentro do mesmo município.

## O que existe
- A tabela local `staging.rais_educacao_municipio` vem de um agregado (`dw.fa_caged_rais_cbo_empregos_ano`) sem CNAE nem natureza jurídica. **Não serve** para separar.
- No NEES, `staging.tb_rais` tem um vínculo por linha (2018–2025), com `cnae_classe_codigo`, `cnae_subclasse_codigo`, `tipo_vinculo_codigo`, `nu_ocupacao_cbo`, `municipio_empregador_codigo` (6 dígitos; Maceió = 270430), horas e remuneração.
- Não tem coluna de natureza jurídica. A tabela de dimensão `tb_rais_natureza_juridica` existe, mas está vazia.

## Regra de classificação (CBO 2311, 2312, 2313, 2321, 2322, 2331)
| CNAE da classe | Vínculo | Leitura |
|---|---|---|
| 84116 (administração pública em geral) | estatutário | rede pública (município ou estado) |
| 84116 | CLT | rede pública com CLT (municípios que contratam assim) |
| 85xx (educação) | CLT | rede privada |
| 85xx | estatutário | federal ou universidade (salário médio ≈ R$ 21 mil em Maceió) |
| 84124 e outros | — | não classificar |

## Conferência com o Censo (Maceió, 2025)
- **Privada:** docentes no Censo 3.738; vínculos ativos 85xx CLT 3.869. Razão ≈ 1,03. **Bate bem.**
- **Pública:** Censo municipal 2.690 + estadual 2.428 = 5.118; RAIS 84116 estatutário 9.219 (1,8×). Hipótese, **não provada**: a RAIS conta pelo município do empregador, e a Secretaria estadual fica em Maceió. Municipal em Maceió (2.690) + todos os docentes estaduais de AL (7.364) = 10.054; razão 0,92. Também entram na conta profissionais que não são docentes de sala (CBO 2312, 2313 incluem funções pedagógicas).
- Consequência: **na capital, o número de "público" mistura município e estado**. Nos demais municípios do interior o problema é menor.

## Pontos de atenção
1. **Quebra de série em 2019→2021.** Em Maceió, em 2019 não há nenhum grupo 84116 para essas CBOs (as redes públicas eram declaradas de outra forma); a partir de 2021 aparecem 10.912 vínculos. **Não comparar antes de 2021.** Outros municípios mostram 84116 já em 2019, então a quebra é local ou de declaração.
2. **2024: o código CNAE vem com espaço na frente** (`" 84116"`). Sem `trim()`, tudo cai em "outros". Com `trim()`, Maceió 2024: 84116 estatutário 8.860; 84116 CLT 4.196; 85xx CLT 3.786.
3. **Salário em 84116 CLT é ruim para análise:** em 2025, dos 4.669 vínculos só 2.171 têm remuneração positiva (média ≈ R$ 1,26 mil). Provável contrato por hora ou sem remuneração declarada. Não usar para salário médio.
4. Municípios sem 84116 nem 85xx na mesma CBO: "OUTROS" cresce (em Maceió 2025: 2.456 estatutários). Podem ser pedagogos em secretarias ou outros órgãos. Não contar como escola.
5. Remuneração: só vale com horas entre 20 e 44, normalizada para 40 h. Mesmo assim, valor nominal do ano (não deflacionado).

## Números de Maceió (vínculos ativos em 31/12, CBOs acima)
| Ano | 84116 estatutário | 84116 CLT | 85xx CLT (privada) |
|---|---|---|---|
| 2021 | 6.241 | 4.671 | 2.859 |
| 2022 | 6.305 | 6.156 | 3.380 |
| 2023 | 9.402 | 3.834 | 3.493 |
| 2024 | 8.860 | 4.196 | 3.786 |
| 2025 | 9.219 | 4.669 | 3.869 |

Leitura: a rede privada em Maceió sobe de forma constante (+35% de 2021 a 2025), mas a série pública oscila demais para ser usada como achado (2021 e 2022 sugerem problema de declaração). **Só a privada é firme.**

## O que isso muda
- A **rede privada** pode virar achado confiável (docentes e salário médio por 40 h, comparado com a capital e com AL).
- A **rede pública**: usar o Censo para contagem e a RAIS só para salário de estatutários 84116, com ressalva de que em Maceió mistura município e estado.
- Para o **salário do professor municipal**, melhor fonte continua sendo o Siope/contexto do orçamento, não a RAIS.
- O dicionário deve trocar o aviso "mistura rede pública e privada" por "separa por CNAE+vínculo, com as ressalvas da rodada 21".

## Pendências
- Materializar localmente (`staging.rais_educacao_publica_privada_municipio`) após confirmação do formato; produção só com autorização.
- Nomes dos CBOs de apoio (515325, 515305, 334110, 331105, 331110) ainda não conferidos.
- Atualizar o item 5 da rodada 20 ("não verificado").
