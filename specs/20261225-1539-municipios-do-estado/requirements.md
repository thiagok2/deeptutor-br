# Requisitos: os municípios do estado como ponto de partida

Status: aprovado pelo Thiago em 25/12/2026 ("o ok pode seguir").

## Problema

Do Brasil se chega bem ao estado (mapa e lista), mas do estado não se chega bem aos municípios. A página que abre ao clicar
no estado (Início) mostra só a rede estadual e os cartões das abas. A lista de municípios existe, mas está no fim da aba
Resultados, depois dos gráficos do estado. O mapa de calor das redes municipais existe, mas está na aba "Governança estadual
(teste)" e só funciona onde há plano da rede (hoje, Alagoas).

## Pedido (Thiago, 25/12/2026)

"Navegando do Brasil, indo pra um estado, vi dificuldade de lá ir para os municípios... está faltando um caminho fluido.
O ideal seria uma tabela e uns gráficos para ele ser o ponto de partida. Um gráfico de mapa de calor também seria uma boa,
por tamanho e Ideb."

## O que já existe (para reaproveitar)

- `MapaDeCalor` (spec 20261225-1130): quadrados por peso, cor por faixa, clique abre o lugar; `FAIXAS_DO_IDEB` e `faixaDoIdeb`.
- `ListaDeFilhos` (aba Resultados): busca por nome, Ideb, edição, variação, escolas.
- Banco: `observatorio.ideb_do_municipio` (Ideb por rede e etapa) e `observatorio.contexto_municipio` com
  `matriculas_anos_iniciais_municipal` e `matriculas_anos_finais_municipal` (Censo 2025, todos os 5.570 municípios).
  Não precisa de carga nova.

## Requisitos

- **R1. Os municípios no alto do Início do estado.** Logo abaixo do título e das abas, antes dos números da rede estadual,
  um bloco "Os municípios de {estado}" com o mapa de calor (R2), o resumo por faixa (R3) e a tabela (R4). Quem chega pelo
  Brasil vê os municípios sem rolar.
- **R2. Mapa de calor das redes municipais.** Um quadrado por município: tamanho = matrículas da rede municipal na etapa
  (Censo 2025); cor = faixa do Ideb de 2025 da rede municipal (as mesmas faixas da Governança). Botão para escolher anos
  iniciais ou anos finais (iniciais de partida). Na dica: Ideb de 2025, o da edição anterior e as matrículas. Clicar abre
  o Início do município. Município sem Ideb aparece em cinza, com "sem Ideb" na legenda (cor nunca sozinha).
- **R3. Resumo por faixa.** Um gráfico de barras curto: quantos municípios e quantos alunos estão em cada faixa do Ideb.
  Ex.: "38 municípios, 41% dos alunos, abaixo de 5". Clicar numa faixa filtra a tabela.
- **R4. Tabela dos municípios.** Todos os municípios do estado, `w-full`, com busca por nome. Colunas: município (link),
  matrículas da etapa, Ideb 2025, variação desde a edição anterior, escolas com Ideb. Ordem de partida: por nome (sem
  ranking); o usuário pode ordenar pelas colunas. No celular, as colunas de apoio somem e a tabela rola de lado.
- **R5. Vale para os 27 estados.** Não depende do plano da rede. Onde faltar dado, mostra "—" e diz por quê.
- **R6. Leve.** Uma rota nova (`/ufs/{sigla}/municipios`) que devolve, por município, as matrículas e o Ideb das duas
  etapas de uma vez; o botão de etapa não faz nova consulta. Abre bem em 360px.
- **R7. Regras de sempre.** Sem "melhor" ou "pior", cor sempre com texto, fonte no botão "Fonte" (Inep: Ideb e Censo
  Escolar 2025), sem "matéria".

## Ajuste depois de ver a tela (Thiago, 25/12/2026)

"Eu pensei nisso em uma nova página que não fosse aba... ela teria um link nessa área onde está. Sobre as cores: no tom que
está, fica parecendo que está tudo bem. Melhor usar verde, amarelo, azul, e com relação ao Ideb média nacional."

- **R1 (novo texto).** O mapa, o resumo e a tabela ficam numa página própria, fora das abas: `/uf/{sigla}/municipios`, com
  migalhas Brasil › estado › Municípios. No alto do Início do estado fica só uma chamada (cartão inteiro clicável) com o
  número de municípios, a conta das faixas nos anos iniciais e o link.
- **R2 (cor nova).** A cor compara o Ideb da rede municipal com o Ideb do Brasil na rede municipal, mesma etapa e mesma edição:
  verde = acima da média do Brasil; azul = na média (até 0,2 para mais ou para menos); amarelo = abaixo; cinza = sem Ideb.
  A régua aparece escrita na tela ("Ideb do Brasil na rede municipal, anos iniciais, 2025: 6,1"). A tabela ganha a coluna
  "Comparado ao Brasil" (cor + texto + diferença).

## Mapa do estado (Thiago, 25/12/2026)

"Uma forma de apresentação comum é o recorte dos municípios em mapa... se usarmos Ideb devemos usar a média nacional como
recorte da coloração. Cada estado teria seu recorte e veríamos geograficamente como está cada município. Na tela Municípios,
acima do gráfico 'O Ideb de cada rede municipal', é o melhor local." Escolhas deixadas ao Claude ("pode ir avançando").

- **R8. Mapa geográfico.** Na página dos municípios, acima do mapa de calor, o mapa do estado com o contorno de cada município,
  pintado pela mesma régua (Ideb comparado com o do Brasil). Clicar abre o município; a faixa escolhida destaca no mapa e
  filtra a tabela. Município sem contorno (criado depois da malha) fica avisado e continua na tabela.
- **R9. Caminho do dado.** A malha do IBGE vai inteira para a staging, compacta para o `observatorio`, e o backend serve um
  estado por vez. Não vai para o .md do gestor (é desenho, não indicador).

## Fora desta spec

- Tirar o mapa da Governança (fica como está).
- Rede estadual por município e população como tamanho (dá para trocar depois, o dado existe).
- Texto no .md do gestor: não há indicador novo, só um caminho de navegação para números que já existem.
