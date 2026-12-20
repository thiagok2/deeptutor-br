# Rodada 13: ensino médio da rede estadual e institutos federais de Alagoas

Data: 19/12/2026. Banco local, só leitura. Fontes: `ideb_do_territorio` (UF, rede estadual, ensino médio), `comparacao_posicao` (escolas estaduais de AL), `ideb_da_instituicao`, `instituicoes`. Estes são os arquivos de "estado" e "federal" do piloto; Maceió fica em arquivo próprio.

## Ensino médio, rede estadual de Alagoas (UF inteira)
| Edição | Ideb | Aprovação | Saeb matemática | Saeb português | Posição entre as 27 UFs |
|---|---|---|---|---|---|
| 2017 | 3,3 | 85,5% | 248 | 248 | 16ª |
| 2019 | 3,6 | 86,6% | 255 | 261 | 17ª |
| 2021 | 3,5 | 86,7% | 250 | 257 | 22ª |
| 2023 | 4,0 | 95,1% | 259 | 259 | 11ª |
| 2025 | 4,2 | 97,3% | 264 | 265 | 13ª |
- **Destaque positivo com duas fontes concordando:** a nota do Saeb subiu (matemática +9 pontos, português +5, de 2019 a 2025) **e** a aprovação subiu 10,7 pontos. Diferente de Maceió (rodada 08), aqui o Ideb sobe com aprendizagem junto do fluxo. A posição entre as UFs foi da 22ª (2021) para a 11ª–13ª.
- **Salto de aprovação entre 2021 e 2023** (86,7% para 95,1%) acontece de uma vez, em um ano em que o sistema voltou do ensino remoto. Pode ser mudança de regra de promoção ou recuperação; os dados não dizem. Texto: "salto de aprovação em uma edição, sem explicação nos dados".
- Posição em 2025: ainda abaixo de metade do ranking (13ª de 27), então o avanço é de patamar baixo (Ideb de 4,2; meta da rede ainda não vista nesta rodada).

## Escolas estaduais de Alagoas contra pares do Brasil (todas as etapas, 232 escolas com Ideb)
| Indicador | Pior que os pares | Na faixa | Melhor |
|---|---|---|---|
| Ideb | 62 | 157 | 13 |
| Matemática (Saeb) | 95 | 127 | 10 |
| Português (Saeb) | 112 | 108 | 12 |
| Aprovação | 34 | 125 | 75 |
| Alunos por turma | 89 | 76 | 5 |
| Infraestrutura | 57 | 74 | 39 |
- **Aprovação acima dos pares em 75 escolas** (média 99,8%) é o ponto forte, mas é também o que mais se parece com o padrão de "Ideb sobe pelo fluxo"; não há como separar, nos dados, se isso reflete aprendizagem. As provas (matemática e português) estão abaixo dos pares em 95 e 112 escolas, e acima em 10 e 12.
- **Turmas grandes:** 89 escolas com mais alunos por turma que os pares (média 37,4 contra 22,6 das melhores). Ponto negativo recorrente na rede estadual alagoana.
- **Infraestrutura:** 39 acima e 57 abaixo; média das abaixo, 62 de 100.

## Institutos federais de Alagoas
18 estabelecimentos federais em atividade no cadastro: 16 campi do IFAL (dois em Maceió: Maceió e Benedito Bentes), mais o Colégio de Aplicação Telma Vitória e a Escola Técnica de Artes da UFAL, ambos em Maceió.
- **Pouco Ideb divulgado:** em 2025 só 7 têm Ideb (Arapiraca 5,9; São Miguel dos Campos 5,3; Viçosa 5,0; Murici 4,9; Batalha 4,8; Satuba 4,5; Marechal Deodoro 4,2). Os campi de Maceió (Maceió e Benedito Bentes), Coruripe, Maragogi, Penedo, Piranhas, Rio Largo, Santana do Ipanema e Palmeira dos Índios não têm Ideb em 2025 (sem divulgação por número de participantes ou por falta de ensino médio regular).
- **Aprovação (rendimento), 2025:** Maceió 76,7% (era 82,3% em 2019), Piranhas 77,4%, Penedo 80,1%, Coruripe 86,5%, Satuba 87,8%, Rio Largo 88,2%; Arapiraca 97,7%, São Miguel dos Campos 99,0%, Viçosa 97,2%. **O campus Maceió tem a menor aprovação e ela caiu 5,6 pontos desde 2019.**
- **Sem série comparável:** poucos campi têm Ideb em duas edições (só Viçosa: 4,6 em 2019, 5,1 em 2023, 5,0 em 2025). Batalha (4,9 para 4,8) e Palmeira dos Índios (4,6 em 2019, sem Ideb depois, aprovação 73% em 2019, 64% em 2023, 85% em 2025).
- **Cuidado:** instituto federal mistura ensino médio integrado, técnico e outras modalidades; o Ideb refere-se ao ensino médio regular e pode cobrir só parte dos alunos. Comparar com o estadual sem ressalva é injusto, e o arquivo de federais deve comparar institutos entre si e com a média nacional dos institutos.

## Regras candidatas
- `ideb_sobe_com_nota_e_fluxo`: Ideb sobe, Saeb sobe e aprovação sobe (positivo forte). Distinto de `ideb_sobe_so_por_fluxo`.
- `salto_de_aprovacao`: aprovação sobe mais de 8 pontos em uma edição.
- `ensino_medio_estadual_turmas_grandes`: mais de 35 alunos por turma na média das escolas do grupo.
- `federal_sem_ideb`: campus sem Ideb divulgado; o texto diz isso e mostra o rendimento no lugar.
- `campus_com_aprovacao_em_queda`: aprovação do campus cai mais de 5 pontos entre 2019 e 2025 (Maceió).

## Próximo passo
Consolidar as regras candidatas das 13 rodadas em um único documento e desenhar o `design.md`.
