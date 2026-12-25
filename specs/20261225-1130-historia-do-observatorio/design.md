# Desenho: a história do Observatório

## Onde mora a história

- **Município:** a aba "Plano de ganho (teste)" vira "Panorama da rede (teste)" (mesma rota `/municipio/:codigo/plano`).
  As outras abas (Resultados, Rede e profissionais, Demografia, Financiamento) ficam como detalhe, sem perder nada.
- **Rede estadual:** a mesma página, com o que existe para o Estado (sem as contas detalhadas, que não foram carregadas).
- **Governança estadual:** a mesma ordem, somando as redes municipais.

## Página da rede (município)

Sumário no topo (âncoras), depois:

1. **Como está o Ideb**
   - 1.1 A rede ao longo do tempo: Ideb da rede (anos iniciais e finais, meta). Linha do tempo do município, onde houver (Maceió).
   - 1.2 As escolas da rede: mapa de calor das escolas pelo Ideb (novo; tamanho = alunos, cor = faixa do Ideb, com o número
     na dica e a contagem na legenda; etapa escolhida em botões). Âncora "ver todas as escolas".
2. **O que ajuda a explicar o Ideb**
   - 2.1 Aprendizado: os níveis do Saeb da rede municipal.
   - 2.2 Aprovação e fluxo: para onde vão os alunos no ano seguinte.
   - 2.3 Participação no Saeb.
   - 2.4 Quem ensina e a estrutura: formação e vínculo dos docentes (temporários), escolas e questionário do Saeb (diretor).
3. **O impacto no dinheiro**
   - 3.1 Dinheiro que depende do resultado: os números do VAAR (recebido, perdido, 2027), o VAAR ano a ano e por quê,
     o ICMS pela nota.
   - 3.2 PDDE: o dinheiro que vai direto para a escola: mapa de calor das escolas pelo PDDE, PDDE da rede ano a ano.
   - 3.3 Quanto entra: guia das receitas, Fundeb, repasses do FNDE (também por aluno), impostos um a um.
   - 3.4 Onde vai: o dinheiro da rede (despesa por tipo e fonte), gasto por aluno e por etapa (creche por criança), por área.
   - 3.5 As regras: mínimos legais, 25% no ensino, Fundeb em salários, com explicação e alerta.
   - 3.6 Quanto dá para ganhar: onde o esforço rende mais, o que aumenta a receita, como o EduTrilha ajuda.
- **Todas as escolas** (fim): em quais escolas agir (Saeb) e o PDDE escola por escola.
- **Outros dados**: links para as abas de detalhe.

## Governança estadual

1. Como está o Ideb: mapa de calor das redes pelo Ideb (novo; tamanho = alunos, cor = faixa do Ideb dos anos iniciais).
2. O que ajuda a explicar o Ideb: quem ganha pelo resultado (Ideb e aprendizado adequado, rede a rede).
3. O impacto no dinheiro: mapa do dinheiro por resultado, números do VAAR, VAAR ano a ano, ICMS pela nota, PDDE travado,
   onde está a maior oportunidade, radar de oportunidade.
4. Quem está agindo: compras de soluções de educação e software (nota interna).

## Como, no código

- `SecoesDaAba` (Contexto.tsx): mostra seções escolhidas de uma aba de detalhe com o mesmo componente e a mesma consulta da
  aba (mesma chave, mesma rota). Assim a história não duplica gráfico: reaproveita.
- `MapaDeCalor` (novo, genérico): treemap com tamanho, faixa de cor, rótulo da faixa, dica e link. Usado no Ideb das escolas,
  no Ideb das redes e, depois, no PDDE.
- Rota nova `GET /contexto/municipios/{ibge}/ideb-escolas`: escola, alunos, Ideb e meta por etapa no último ano.
- `PddeDasEscolas` ganha `parte="mapa" | "lista"`, para o mapa ir à sessão 3.2 e a lista ao fim.
- Miscelânea (R5): componente `OutrosDados` com `<details>` no fim das abas; as seções que vão para lá ficam numa lista em
  `contexto_abas.py` (MISCELANEA), a mesma para tela e ficha.

## Ajuste de 25/12 (pedido do Thiago)

- Nome: "A história da rede" passou a "Panorama da rede" (rótulo da aba, h1 e título da página).
- Papel das abas: as abas de área (Resultados, Rede e profissionais, Financiamento) aprofundam; o panorama resume, chama a atenção e repete de propósito os quadros delas. Cada bloco repetido traz "Ver o detalhe em <aba>", com âncora `#secao-<id>` que a aba de destino rola e abre (inclusive dentro de "Outros dados").
- Miscelânea: CLT, despesa em saúde e valores empenhados continuam fora da tela, por decisão anterior (commits 383f9db e 505d371). Entram só os números do SIOPE (gasto por aluno e com professor por aluno).
