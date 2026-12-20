# Rodada 17 — Maceió: rede municipal, escola por escola (desenho e inventário)

Pedido do usuário (19/12): Maceió precisa de detalhamento especial da educação municipal, analisando cada escola. A decisão de estrutura está em `requirements.md` (seção Arquivos).

## Inventário da rede municipal (Censo 2025, unidades em atividade)

| Tipo | Unidades | Matrículas | Média por unidade | Alunos por turma (média das unidades) |
|---|---|---|---|---|
| Com ensino fundamental (anos iniciais e/ou finais) | 91 | 44.483 | 489 | 23,4 |
| Só educação infantil (CMEI e creches) | 67 | 14.832 | 221 | 17,5 |

Total 158, o mesmo número da rodada 08. Todas as unidades, exceto uma escola rural de ensino fundamental, são urbanas.

## O que cada tipo permite dizer

- **Fundamental (91):** Ideb (2019 a 2025), Saeb, aprovação, comparação com pares (rodadas 09 e 15), infraestrutura, porte, EJA. Algumas escolas não têm Ideb em uma ou mais edições (ND por poucos participantes ou escola nova): o bloco deve dizer "sem Ideb" e nunca preencher.
- **CMEI e creches (67):** não existe Ideb nem Saeb. Só dá para descrever oferta (creche e pré-escola), tamanho, tempo integral, turmas, docentes e infraestrutura. O bloco **não afirma nada sobre aprendizagem**. O agente deve dizer isso quando perguntado.

## Infraestrutura (contagem de unidades com o item, Censo 2025)

| Item | Fundamental (de 91) | Infantil (de 67) |
|---|---|---|
| Internet | 89 | 65 |
| Biblioteca ou sala de leitura | 70 | 29 |
| Quadra de esportes | 36 | 3 |
| Parque infantil | 3 | 29 |
| Banheiro acessível | 54 | 26 |
| Rampa | 40 | 33 |
| Esgoto da rede pública | 38 | 39 |
| Salas climatizadas (alguma) | 51 | 39 |
| Alimentação escolar | 91 | 67 |

Leituras com cautela:
- Só 38 de 91 escolas de fundamental e 39 de 67 CMEI declaram esgoto da rede pública. Pode refletir a cobertura de esgoto da cidade ou o preenchimento do Censo; não afirmar causa.
- Só 3 de 91 escolas de fundamental declaram parque infantil, o que importa para o 1º ano e a pré-escola dentro de escolas de fundamental (várias têm pré-escola).
- Só 36 de 91 têm quadra: item de equidade entre escolas, não de resultado (rodada 09 mostrou que infraestrutura não separa melhor e pior Ideb).

## Trajetória do Ideb por escola (anos iniciais, 2019 → 2025), a partir da lista da rodada

Maiores altas: Padre Brandão Lima 4,0 → 5,9; José Correia Costa 4,7 → 6,0; Escola rural de EF 4,1 → 5,5; Antônio Semeão Lamenha 4,4 → 5,4; Arnon Afonso Farias 5,0 → 6,2; Silvia Celina 5,2 → 6,4; Maria de Lourdes de M. 5,1 → 6,4; Luiz Pedro (várias unidades) com altas de 0,3 a 1,0.
Maiores quedas: Cícera Lucimar 6,0 → 4,9; Marilúcia Macedo 5,4 → 4,5; Selma Bandeira 5,6 → 4,9; Marechal Floriano Peixoto 6,4 → 5,6; Marcos Soriano 6,1 → 5,4; Pedro Café 5,0 → 4,5; Deraldo Camelo 4,6 → 4,2.
Mais altas em 2025: Monsenhor Antônio Assis 6,8 (6,9 em 2019, estável), Zaneli Caldas 6,6, César Augusto 6,6, Dom Antônio Brandão 6,5, Tereza de Jesus 6,5.

Conferência: estes números vieram da lista consultada nesta rodada e coincidem com as escolas já citadas nas rodadas 09 e 15. Ainda é preciso, na fase de geração, refazer cada bloco por consulta única (não por transcrição manual).

## Anos finais municipais (Ideb 2019 → 2025), da mesma lista

Escolas com anos finais: Pompeu Sarmento 3,9 → 4,1; José Haroldo 5,1 → 4,6; Hevia Valeri 4,3 → 3,7; Zumbi dos Palmares 4,3 → 4,2; Jaime Amorim Miranda 4,7 → 4,4; Padre Pinho 4,2 → 3,4; João Sampaio 3,7 → 4,8; Arnon 4,3 → 5,0; Pio X 3,8 → 4,4; Antídio Vieira 4,4 → 4,7; Silvestre Péricles 4,1 → 4,5; Padre Brandão Lima (2025) 4,3; Katia Pimentel (2025) 4,0; Elizabeth Anne Lyra (2025) 4,2. Nenhuma passa de 5,0.

## Decisão de desenho do bloco por escola

Cada bloco (um por escola) terá, nesta ordem, cabeçalho de identificação repetido, depois só o que existir:
1. Identificação: nome, INEP, localização, etapas oferecidas, matrículas por etapa, tempo integral.
2. Resultado (só fundamental): Ideb por edição, Saeb MT e LP por edição quando houver, aprovação, veredito contra pares do Brasil e de Alagoas, com os dois citados e a diferença explícita.
3. Trajetória em linguagem direta (subiu, caiu, oscilou, estável) com a ressalva de fluxo versus aprendizado.
4. Infraestrutura e pessoal: itens ausentes relevantes e comparação com a mediana da rede municipal de Maceió.
5. Ressalvas aplicáveis (sem Ideb em alguma edição, escola de poucos alunos, escola que mudou de perfil).

## Próximos passos (rodada 18)

- Fixar as regras de bloco e rodar a geração em esboço **apenas para 5 escolas** de Maceió (duas em alta, duas em queda, uma CMEI) para o usuário validar tom e tamanho (um bloco cabe em ~1 a 2 chunks).
- Depois, conferência independente (antiga rodada 17 do plano): refazer ao menos 3 achados principais por consulta distinta.
- Não rodados ainda: equidade (urbana/rural quase não se aplica na rede municipal de Maceió: 1 escola rural), raça/cor e educação especial por escola.
