# Rodada 09: as escolas de Maceió contra escolas de perfil parecido

Data: 19/12/2026. Banco local, só leitura. Fontes: `comparacao_posicao` e `comparacao_grupo` (edição 2025, regra `v1-2025`), `ideb_da_instituicao`, `censo_da_instituicao` (matrículas 2024), `instituicoes`. Foco na rede municipal, anos iniciais (86 escolas com Ideb); resumo das demais etapas no fim.

## Como funciona a comparação que já existe na base
- **Grupo de pares:** mesma rede, mesma etapa, mesmo porte (1 a 4) e mesmo nível socioeconômico (INSE, 2 a 5), dentro do estado e dentro do Brasil. Há também uma versão "ampliada" quando o grupo é pequeno (menos de 10 escolas).
- **Veredito, não posição:** a tabela guarda `ABAIXO` (abaixo do primeiro quartil do grupo), `NA_FAIXA` (entre os quartis) ou `ACIMA` (acima do terceiro quartil), mais o tamanho do grupo. Nos indicadores em que "menos é melhor" (alunos por turma e por professor), o veredito já vem orientado: `ABAIXO` significa pior.
- Só existe a edição 2025; a série no tempo vem do Ideb por escola (2019 e 2023).

## Resultado, Ideb 2025, anos iniciais, rede municipal de Maceió
| Contra | Abaixo dos pares | Na faixa | Acima | Sem grupo |
|---|---|---|---|---|
| Escolas de Alagoas com mesmo perfil (INSE e porte) | 32 de 86 (37%) | 52 | 0 | 2 |
| Escolas do Brasil com mesmo perfil | 10 de 86 (12%) | 70 | 6 (7%) | 0 |

- Se o desempenho fosse parecido com o dos pares, o esperado seria cerca de 25% abaixo e 25% acima. **Contra Alagoas, 37% estão abaixo e nenhuma acima; contra o Brasil, 12% abaixo e 7% acima.**
- A diferença entre as duas comparações é reveladora: o grupo de Alagoas inclui as escolas dos municípios com Ideb atípico (9 a 10, rodadas 02, 06 e 07), o que sobe o primeiro e o terceiro quartis (terceiro quartil de 6,6 a 7,2 nos grupos alagoanos). **Contra Alagoas, Maceió parece pior do que contra o Brasil, em parte por causa desse efeito.** O veredito justo cita os dois e explica.

## Escolas em destaque (positivo), acima do Brasil entre as de perfil parecido
| Escola (Inep) | Matrículas anos iniciais 2024 | Ideb 2019 | 2023 | 2025 | INSE |
|---|---|---|---|---|---|
| Arnon Afonso Farias de Melo (27036090) | 201 | 5,0 | 4,9 | 6,2 | 3 |
| Professora Silvia Celina Nu... (27230074) | 273 | 5,2 | 5,7 | 6,4 | 3 |
| Tereza de Jesus (27038645) | 219 | 5,8 | 6,3 | 6,5 | 4 |
| Dom Antônio Brandão (27036120) | 255 | 5,9 | 6,4 | 6,5 | 4 |
| César Augusto de Oliveira (27230104) | 191 | 6,0 | 5,4 | 6,6 | 4 |
| Zaneli Caldas (27036049) | 255 | 6,3 | 6,4 | 6,6 | 4 |
Três delas (Silvia Celina, Tereza de Jesus, Dom Antônio Brandão) subiram a cada edição desde 2019. Arnon ficou parada de 2019 a 2023 e saltou em 2025 (4,9 para 6,2). César Augusto oscilou (6,0, 5,4, 6,6). Os dois últimos casos devem ser lidos com cautela.

## Escolas em destaque (negativo), abaixo do Brasil entre as de perfil parecido
Deraldo Campos 4,2 (era 4,6), Marilúcia Macedo 4,5 (era 5,4, queda de 0,9), Pedro Café 4,5 (era 5,0), Pedro Barbosa Júnior 4,7, Olavo Bilac 4,7, Neide de Freitas 4,8 (62 alunos), Cícera Lucimar de Sena 4,9 (era 6,0, queda de 1,1), Claudinete Batis 5,0, Sagrado Coração 5,2 (subiu de 4,5), Sérgio Luiz Pessoa Braga 5,2. **As maiores quedas desde 2019:** Cícera Lucimar (-1,1) e Marilúcia Macedo (-0,9). Sagrado Coração e Neide de Freitas subiram, mas continuam abaixo.

## Evolução 2019 a 2025 (82 escolas com Ideb nas duas edições)
Variação média de +0,29. 31 subiram 0,5 ou mais, 8 caíram 0,5 ou mais, e as demais ficaram estáveis. A melhora média existe, mas é pequena e vem, como na rodada 08, de aprovação mais alta.

## O que as outras variáveis indicam
Por escola, contra o Brasil de perfil parecido (91 a 104 escolas com dado):
| Indicador | Pior que os pares | Na faixa | Melhor que os pares |
|---|---|---|---|
| Matemática (Saeb) | 27 | 75 | 1 |
| Português (Saeb) | 20 | 78 | 5 |
| Aprovação | 60 | 44 | 0 |
| Alunos por professor | 29 | 57 | 5 |
| Alunos por turma | 21 | 56 | 14 |
| Infraestrutura (índice 0 a 100) | 25 | 52 | 14 |
| Técnicos e apoio (total) | 5 | 63 | 23 |
- **Aprovação:** 60 de 104 escolas ficam abaixo dos pares do Brasil (média 92,7% contra 98,5% na faixa). É o indicador mais desfavorável de Maceió e contraria a leitura da rodada 08 de que a aprovação "sobe e salva o Ideb": ela subiu, mas ainda está atrás.
- **Equipe de apoio** (técnicos): é o ponto positivo (23 acima contra 5 abaixo).
- **Aprendizagem:** quase nenhuma escola acima dos pares em matemática (1) e poucas em português (5).

## Dentro de Maceió, o que separa as melhores das piores escolas
Escolas municipais divididas em terços pelo Ideb 2025 (29, 29 e 28 escolas):
| Terço do Ideb | Ideb | Infraestrutura | Alunos por turma | Alunos por professor | Técnicos | Aprovação |
|---|---|---|---|---|---|---|
| Menor | 4,2–5,5 | 66,2 | 23,1 | 21,8 | 4,8 | 94,4% |
| Meio | 5,5–5,9 | 69,8 | 23,2 | 22,0 | 4,3 | 96,3% |
| Maior | 5,9–6,8 | 63,6 | 22,8 | 20,5 | 5,7 | 98,2% |
**Infraestrutura, tamanho de turma e alunos por professor não distinguem as melhores das piores escolas de Maceió.** A diferença está em aprovação (que compõe o Ideb) e, de leve, em equipe de apoio (5,7 contra 4,8, diferença pequena e sem teste). Não se deve prometer que melhorar a estrutura da escola melhora o Ideb; os dados de Maceió não mostram isso.

## Outras etapas, de relance
- **Anos finais, rede municipal:** 17 escolas, média 4,31, mediana 4,30. Nenhuma das 17 atingiu a meta (15 com meta calculada, nenhuma atingiu).
- **Anos finais, rede estadual:** 54 escolas, média 4,57; 9 de 54 atingiram a meta.
- **Anos iniciais, rede estadual:** 31 escolas, média 5,77; 15 atingiram a meta.
- **Ensino médio, rede estadual:** 47 escolas, média 4,02; 12 de 47 atingiram a meta.
- Anos iniciais, municipal: 28 de 86 atingiram a meta.

## Regras candidatas
- `escola_acima_dos_pares_br` / `escola_abaixo_dos_pares_br`: veredito do Brasil com o mesmo perfil, com o tamanho do grupo.
- Citar sempre os dois pares (estado e Brasil) e dizer quando discordam, explicando o efeito dos municípios atípicos no grupo do estado.
- `escola_em_queda`: queda de 0,8 ponto ou mais no Ideb entre duas edições; `escola_em_alta_sustentada`: subida de 0,5 ou mais em cada uma de duas edições seguidas, sem queda intermediária.
- `escola_pequena`: menos de 100 alunos; avisar volatilidade (Neide de Freitas, 62 alunos).
- Cobertura do Saeb por escola não existe (IDs anonimizados): avisar que o Ideb vale para os alunos avaliados.

## Limites
- Só a edição 2025 tem veredito; a série vem do Ideb por escola e não do veredito.
- O INSE é o do Inep e pode faltar (2 escolas sem grupo estadual).
- Infraestrutura é um índice 0 a 100 da própria base (não é qualidade pedagógica) e o Censo diz se o item existe, não se funciona.
- Não foram vistos desempenho por raça, sexo ou deficiência, nem rotatividade de professores por escola.

## Próxima rodada
10: contexto de Maceió, financiamento (gasto por aluno, VAAR), salário dos profissionais (RAIS), formação docente e tempo integral, contra as capitais.
