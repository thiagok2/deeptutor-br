# Rodada 16 — Maceió: rede estadual (anos iniciais, finais e ensino médio)

Escopo: só Maceió. Escolas estaduais localizadas em Maceió, Ideb 2025 contra pares do Brasil (mesma rede, etapa, porte e INSE).

## Posição contra os pares do Brasil (Ideb 2025)

| Etapa | Abaixo | Na faixa | Acima |
|---|---|---|---|
| Anos finais | 29 | 24 | 1 |
| Anos iniciais | 14 | 15 | 2 |
| Ensino médio | 19 | 27 | 1 |

A única escola acima dos pares no ensino médio é o Colégio Tiradentes da Polícia Militar (Ideb 5,8, aprovação 93,5%, 367 matrículas, sem Ideb em 2019). É uma escola de perfil de ingresso próprio; não serve de referência para a rede comum sem essa ressalva.

Ensino médio estadual: 47 escolas com Ideb, mediana 4,0. Mais baixas: Guiomar de Almeida P. (3,0), Eduardo Almeida da Silva (3,2), Aurelina Palmeira (3,3), Irene Garrido (3,4; 1.125 matrículas), Miguel Guedes Nogueira (3,4), Rubens Canuto (3,5; 569 matrículas).

## Série da rede estadual em Maceió (média simples entre escolas, não ponderada)

| Etapa | Edição | Escolas | Ideb médio | Aprovação média | Saeb MT médio |
|---|---|---|---|---|---|
| Anos finais | 2019 | 61 | 4,29 | 88,6% | 243,6 |
| | 2021 | 41 | 4,25 | 90,2% | 238,4 |
| | 2023 | 58 | 4,40 | 92,0% | 240,5 |
| | 2025 | 54 | 4,57 | 95,0% | 242,0 |
| Ensino médio | 2019 | 36 | 3,68 | 85,3% | 260,2 |
| | 2023 | 45 | 3,93 | 91,4% | 258,6 |
| | 2025 | 47 | 4,02 | 93,9% | 256,8 |
| Anos iniciais | 2019 | 33 | 5,25 | 95,1% | 208,5 |
| | 2025 | 31 | 5,77 | 99,1% | 215,6 |

## Leitura

- No ensino médio estadual de Maceió o Ideb sobe (3,68 → 4,02) **só por fluxo**: a aprovação sobe 8,6 pontos e o Saeb MT médio cai ~3 pontos. O mesmo padrão do 5º ano municipal (rodada 08). Seja cauteloso: a composição das escolas muda entre edições (36 → 47), então a queda de 3 pontos pode ser em parte efeito de composição.
- No anos finais estadual o Saeb MT oscila e termina quase igual ao de 2019 (243,6 → 242,0), com aprovação +6,4 pontos. Aqui também o Ideb sobe pelo fluxo.
- Contraste com o estado inteiro (rodada 13): no ensino médio estadual de AL o Saeb MT subiu 255 → 264. Em Maceió, não. A rede estadual da capital está atrás da do estado no aprendizado.
- Aprovação média de 99,1% nos anos iniciais estaduais indica pouca retenção; aprovação perto do teto limita o ganho futuro do Ideb por fluxo.

## Cautelas

- Médias simples de escolas, sem ponderar por matrícula; escolas pequenas pesam igual às grandes.
- Número de escolas com Ideb muda entre edições (ND por participação insuficiente); comparar edições exige atenção à composição.
- 2021 no ensino médio tem só 11 escolas: não usar.
- Causas (políticas, programas) não estão nos dados.

## Não executado nesta rodada

Equidade (localização urbana/rural, deficiência, raça/cor): ainda não rodado; não há afirmação sobre isso. Próxima rodada: 17, conferência independente dos achados principais de Maceió.

## Regras candidatas que esta rodada sugere

- `ideb_sobe_so_por_fluxo` (já existente) deve valer também para ensino médio e rede estadual.
- `rede_da_capital_abaixo_do_estado`: rede estadual da capital com Saeb abaixo da tendência da rede estadual da UF.
- `escola_de_ingresso_seletivo`: sinalizar colégios militares/seletivos para não usá-los como referência de pares.
