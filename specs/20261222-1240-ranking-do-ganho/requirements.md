# Requisitos: ranking das redes pelo ganho com o resultado

Pedido do Thiago em 22/12/2026: um ranking dos municípios (redes municipais) do estado por ganho proporcional: quem conseguiu transformar a política de educação em dinheiro, e quanto isso pesa para a rede. Ampliar o que já existe ("Redes que já ganham", na aba Redes municipais do plano de ganho do estado) e implementar.

## Para quem e para quê

- **Gestor da rede municipal:** ver quem, no mesmo estado e com a mesma regra, já ganha pelo resultado, e comparar com a própria rede.
- **Equipe do EduTrilha:** mostrar redes de referência, que melhoraram e passaram a receber.

## Onde

Na aba "Redes municipais" do plano de ganho do estado (`/observatorio/uf/<uf>/plano-municipal`), no lugar da tabela "Redes que já ganham". A tabela da perda ("Onde está a maior oportunidade") continua como está.

## A tabela

1. **Todas as redes municipais do estado**, não só as que receberam: quem não recebeu também aparece quando se ordena pelo resultado.
2. **Ordenar por qualquer critério**, clicando no cabeçalho. A posição (1º, 2º...) segue a ordem escolhida. Começa por VAAR por aluno.
3. **Critérios, todos relativos:**

| Coluna | Medida |
|---|---|
| VAAR por aluno, 2025 e 2026 | R$ por aluno (o que entrou nos dois anos ÷ alunos que contam no VAAR) |
| VAAR 2026, do gasto com educação | % do gasto com educação liquidado em 2025 |
| Mudança do VAAR desde 2023 | R$ por aluno, de 2023 para 2026 (sobe ou cai) |
| Ideb anos iniciais | valor de 2025 e mudança desde 2019 |
| Ideb anos finais | valor de 2025 e mudança desde 2019 |
| Aprendizado adequado, 5º ano | % de 2025 (média de português e matemática) e mudança desde 2019 em p.p. |

4. **Ao lado de cada número**, o que dá contexto sem virar critério: o total recebido em reais (menor) e as partes do VAAR de 2026 (aprendizagem, permanência).
5. **Comparar:** em cada linha, o botão "Comparar", que abre o mesmo modal da comparação de municípios.
6. **Sem dado:** "—", e a rede vai para o fim quando se ordena por aquele critério.
7. **(i)** em cada critério, com o que é e de onde vem.
8. **Sem cor de bom ou ruim** nos números; só a barra do critério ordenado.

## Fora do escopo

- Ranking de escolas (o Observatório não faz).
- Nota única que junte os critérios: cada critério ordena sozinho.
- Rede estadual (fica na aba do estado).
