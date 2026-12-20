# Rodada 05: municípios de Alagoas parados ou em queda, e onde as medidas divergem

Data: 19/12/2026. Banco local, só leitura. Saeb 5º ano matemática municipal 2019 e 2025; alfabetização 2025 (Criança Alfabetizada); população IBGE 2022. Posição entre os 101 a 102 municípios de AL.

## Parados ou em queda no Saeb 5º ano (variação 2019 a 2025 de 0 ou menos)
Messias -20 (226 para 207; posição 89 de 101), Paripueira -10 (posição 99), Roteiro -6, Mata Grande -5, Olho d'Água do Casado -1, Matriz de Camaragibe -1, Maceió 0, Pariconha 0, Santa Luzia do Norte 0. Nove municípios. **Nenhum com Ideb ou Saeb alto: quase todos já estavam na metade de baixo em 2019.** Messias é o único que perdeu terreno de forma clara, e estava em 2019 acima da mediana estadual (203).

## Onde Saeb e alfabetização divergem muito (mais de 40 posições)
| Município | Saeb 5º MT 2025 (posição) | Alfabetizados 2025 (posição) |
|---|---|---|
| Mata Grande | 197 (98ª) | 78% (27ª) |
| Pariconha | 208 (88ª) | 73% (40ª) |
| Olivença | 223 (63ª) | 92% (11ª) |
| Mar Vermelho | 221 (65ª) | 79% (24ª) |
| Coqueiro Seco | 241 (31ª) | 47% (101ª) |
| Lagoa da Canoa | 239 (32ª) | 52% (86ª) |
| Atalaia | 242 (26ª) | 56% (80ª) |
| Traipu | 242 (29ª) | 58% (75ª) |
Duas medidas do mesmo município, em séries diferentes (2º e 5º ano), que andam em direções opostas, são motivo de cautela: pode ser diferença real entre etapas, ou ruído de município pequeno, ou origem diferente do dado. O dicionário avisa que a alfabetização de 2025 tem origem não confirmada.

## Duplo recorte útil
- **Atalaia** (37 mil habitantes): Saeb 183 para 242 (+60) e alfabetização só 56%. **Traipu**: 184 para 242 (+59), alfabetização 58%. Ambos têm salto de aprendizagem no 5º ano que **não** aparece no 2º ano. Os saltos da rodada 02 (Ibateguara, União dos Palmares) aparecem nas duas medidas; estes dois, só em uma.
- Isso sugere uma classificação nova de achado: **"salto confirmado em duas etapas"** contra **"salto só no 5º ano"**.

## Regras candidatas
- `queda_clara`: variação menor que -10 pontos no Saeb 5º em 4 anos, partindo de acima da mediana do estado (Messias).
- `divergencia_de_medidas`: diferença de mais de 40 posições no estado entre Saeb 5º e alfabetização; o texto cita as duas medidas e **não escolhe uma**.
- `salto_em_uma_so_medida` vs `salto_confirmado_em_duas`.

## Próxima rodada
06: infraestrutura e corpo técnico (comparacao_escola) dos municípios dos extremos, para ver se há algo observável nas escolas (biblioteca, equipe pedagógica, alunos por turma). E rodada 07: salário dos profissionais (RAIS) dos saltadores contra os demais.
