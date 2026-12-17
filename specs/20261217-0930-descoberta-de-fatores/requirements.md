# Requisitos: o que acompanha o sucesso e o fracasso no Ideb (Alagoas)

## Objetivo
Investigar, de forma sistemática e repetível, o que as escolas com melhor e pior resultado têm em comum, o que falta de
básico em cada uma e onde cada escola está no município e no estado. Os achados ficam em tabelas e viram arquivos `.md`
para a base de conhecimento do gestor. Primeiro Alagoas; o mesmo comando deve rodar depois para outro estado ou o Brasil.

## O que já existe (Alagoas, 2025)
| Etapa | Escolas com Ideb | Municipais | Estaduais |
|---|---|---|---|
| Anos iniciais | 866 | 820 | 46 |
| Anos finais | 520 | 424 | 96 |
| Ensino médio | 239 | 0 | 232 |

Censo 2012 a 2025, indicadores do Inep (2023 a 2025; nível socioeconômico 2021 e 2023) e Ideb por escola desde 2005.

## Perguntas
1. O que distingue o quarto de cima do quarto de baixo no Ideb, **entre escolas em condição parecida**?
2. O que distingue as escolas que **mais melhoraram** (2019 a 2025) das que pioraram ou ficaram paradas?
3. Quanto da diferença entre escolas está **entre municípios** e quanto está dentro do mesmo município?
4. Que itens básicos faltam, em quais escolas?

## Fatores investigados (lista fechada, definida antes de calcular)
| Grupo | Fatores | Por que é plausível |
|---|---|---|
| Professores | formação adequada, permanência na escola, alunos por turma e por professor | quem ensina e em que condição |
| Jornada | alunos em tempo integral | mais tempo de aula |
| Aprendizagem | biblioteca ou sala de leitura, laboratórios, internet para aprendizagem, computadores por aluno, material pedagógico | recurso de uso direto em aula |
| Conforto | salas climatizadas, refeitório, quadra, água potável, banheiro | permanência e concentração |
| Equipe | coordenação, apoio pedagógico, psicologia e assistência social | apoio a professor e aluno |
| Gestão | conselho, grêmio, associação de pais, complexidade de gestão | participação e dificuldade de gerir |
| Inclusão | atendimento especializado, acessibilidade | alunos que ficam para trás |

**Contexto, usado para comparar iguais e nunca como recomendação:** nível socioeconômico, rede, etapa, porte, zona urbana ou rural.

**Sinais, não causas:** distorção idade-série anda junto com a aprovação, que entra na conta do Ideb.

Um fator fora da lista só entra com a justificativa escrita aqui.

## Requisitos
1. **Resultado medido:** Ideb, matemática, português e variação do Ideb, separados por etapa. Aprovação só como descrição.
2. **Comparar iguais:** cada fator é medido dentro de grupos de mesma etapa, rede e nível socioeconômico.
3. **Força do achado:** diferença em pontos de Ideb, quantas escolas de cada lado e margem de erro. Cada fator recebe um
   selo: **firme** (mesma direção em 2023 e 2025, margem que não cruza zero, ao menos 30 escolas de cada lado),
   **indício** ou **não apareceu**. O que não apareceu também é registrado.
4. **Sem causa:** o texto diz "acompanha", nunca "causa".
5. **Itens básicos:** lista por escola do que falta (água potável, energia, esgoto, banheiro, cozinha, alimentação,
   internet, computador, biblioteca ou sala de leitura, sala de professores, banheiro acessível, atendimento
   especializado onde há aluno da educação especial), sempre como "declarado ao Censo".
6. **Posição:** para cada escola, etapa e edição do Ideb, a posição no município e no estado, na mesma rede e entre todas
   as públicas, com o total de escolas ("12ª de 85"). Empates dividem a posição.
7. **Tabelas:** fatores testados, achados, itens ausentes e posições, no esquema `observatorio`, com o estado, a data da
   rodada e a versão do método. Rodar de novo dá o mesmo resultado.
8. **Markdown gerado, nunca escrito à mão:** um arquivo do estado, um por município, um por tema de achado. Todo número
   vem das tabelas e diz o ano e a fonte.
9. **Repetível:** um comando com o estado como parâmetro.

## Rodada por município (incluída em 17/12, depois da primeira leitura)
**O que motivou.** Na rede municipal de Alagoas, a parte da diferença de Ideb entre escolas que está **entre municípios**
foi de 82% nos anos iniciais e 88% nos anos finais em 2025 (nos anos iniciais, era 42% em 2009). No fundamental, os
fatores firmes entre escolas não se mantêm dentro do mesmo município. Para comparar: Ceará 72%, Pernambuco e Bahia 50%.

10. **Comparar municípios:** o que distingue os do topo, os que mais subiram e os do fim, entre municípios de porte e
    nível socioeconômico parecidos, com os mesmos fatores somados pelos alunos, mais itens básicos ausentes.
11. **Maceió em destaque:** onde está, como mudou desde 2005 e quem, em condição parecida, está à frente.
12. **Trajetória:** quando cada grupo de municípios se descolou.

Os mesmos cuidados valem: com 102 municípios os grupos são pequenos, e o selo deve refletir isso. A hipótese de uma
política estadual que liga recursos dos municípios ao resultado em educação **não está nos dados**: só entra em texto
depois de confirmada em fonte oficial.

## Cuidados que vão escritos nos `.md`
- Escola pequena ou com pouca participação no Saeb não tem Ideb e fica fora; o arquivo diz quantas são.
- 2021 foi ano de pandemia.
- O Censo diz se o item existe, não se funciona.
- Programas e políticas de cada rede não estão nos dados e podem explicar parte das diferenças.

## Decisões para aprovar
- **A. Posição com nome de escola** vai para as tabelas e para os `.md` do gestor. A tela aberta continua sem ranking.
- **B. Onde rodar:** banco local. Produção só depois de você ver os achados.
- **C. Onde ficam:** código em `sis2tea-backend/scripts/observatorio/`; `.md` em `deeptutor-br/conhecimento/AL/`.

## Fora desta rodada
- Outros estados e o Brasil.
- Mostrar achados na tela.
- O tutor gestor que lê a base.
- Dados de fora do Censo e do Inep (programas, orçamento, IDH).

## Critérios de aceite
1. Cada fator da lista aparece na tabela com selo, mesmo os que não apareceram.
2. Três achados conferidos à mão contra o banco.
3. A escola 27013928 mostra posições e itens ausentes conferidos.
4. O `.md` de Maceió é legível por um gestor sem conhecimento técnico.
5. Rodar duas vezes dá o mesmo resultado.
