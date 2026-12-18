# Observatório: contexto do território (Demografia e Financiamento) — Requisitos (rascunho)

Status: **aguardando aprovação dos requisitos** (design e tasks escritos já, mas só valem depois da aprovação).

## 1. Pedido
Mostrar no Observatório (público, sem login) os dados de contexto que carregamos na spec 20261217-1700, em áreas novas por
território: município, estado (UF) e Brasil. Duas áreas primeiro, **Demografia e contexto social** e **Financiamento**.
Depois de ver as telas e ajustar, gerar o `.md` de conhecimento com mais maturidade (o dicionário já existe em
`conhecimento/dicionario.md`). Os dados que os planos de educação (PME e PEE) costumam citar têm de estar acessíveis aqui.

## 2. Requisitos

### R1. Duas áreas novas por território
Lugar (decidido pelo usuário em 17/12/2026): **abas novas na página do município e na do estado** (`/observatorio/municipio/:codigo`
e `/uf/:codigo`), ao lado da aba que hoje existe e é a mais acadêmica (Ideb, Saeb, rendimento, escolas). A ordem proposta é:
**Educação** (a atual), **Demografia**, **Financiamento**, e as próximas áreas do catálogo (Aprendizagem, Trajetória, Profissionais,
Rede e oferta) como novas abas depois. Cada aba tem endereço próprio (`.../demografia`, `.../financiamento`) para compartilhar o
link. O Brasil (`/observatorio`) mostra só as referências.
O visitante escolhe município ou estado e vê **Demografia e contexto social** e **Financiamento**, cada uma com grupos de
indicadores. Brasil entra como referência, nunca como tela principal.
- Demografia e contexto social: população por idade e faixas da escola (0–3, 4–5, 6–14, 15–17, 18–24), nascidos vivos,
  cor ou raça, rural e urbana, renda, domicílios, escolaridade e analfabetismo por cor, deficiência e autismo, programas
  sociais (CadÚnico, Bolsa Família, BPC).
- Financiamento: despesa em educação, saúde e assistência, gasto por aluno (três medidas, lado a lado e explicadas),
  despesa sobre o PIB, aplicação mínima em ensino e Fundeb em remuneração, VAAR (condições e valores), PIB.

### R2. Comparar com o estado e o Brasil, e ver a série
Todo indicador do município mostra, quando existir, o valor do estado e do Brasil no mesmo ano, e a série de anos
disponível. Percentual do estado é o do estado (contexto_uf), nunca a média dos municípios.

### R3. Cada número explica a si mesmo
Todo indicador tem um botão de informação com nome, unidade, fonte, anos, como se calcula e cuidado, lidos do dicionário
(`observatorio.dicionario`). Dinheiro vem rotulado "R$ do ano, sem correção pela inflação" até existir o campo corrigido
(tarefa 8 da spec 1700).

### R4. Vazio nunca vira zero
Sem dado, a tela diz "sem dado" e por quê quando se sabe (suprimido, o município não declarou, ano não publicado). Nenhum
status depende só de cor.

### R5. Sem ranking e sem juízo
Não há lista ordenada de municípios nem escolas, nem selo de bom ou ruim. Posição relativa só como o resto do
Observatório já faz (faixa em relação a parecidos, spec 20261216-1720).

### R6. Funciona bem no celular
Mesmo padrão da spec 067: carrega rápido, gráficos legíveis em tela pequena, sem depender de passar o mouse.

### R7. Mesmo dado, mesma conta nas telas e no `.md`
Quais indicadores aparecem em cada grupo fica numa configuração única, usada pelas telas e, depois, pelo gerador de `.md`.
Falha se um indicador configurado não existir no dicionário.

### R8. Fora do escopo desta spec
Telas de Aprendizagem, Trajetória, Profissionais e Gestão (os dados já estão na base; entram numa próxima spec depois de
ver estas duas). Correção pela inflação, gasto estadual das outras UFs e Siconfi do Brasil (spec 1700, segunda rodada).
Mudar Dockerfile, deploy ou infra: não.

## 3. Pré-condição
Os dados precisam estar na base de produção (tarefa 9 da spec 1700, só com confirmação). Sem isso as telas funcionam só
no banco local.

## 4. Decisões
Resolvidas: o lugar (abas dentro das páginas do município e do estado, ver R1). Os nomes das áreas e as abas seguem o catálogo
`conhecimento/catalogo.md`, gerado de `segmentos.py`.
A confirmar:
1. Nomes das abas: "Demografia" e "Financiamento" (a área se chama "Demografia e contexto social" no catálogo) estão bons?
2. Gasto por aluno: uma medida em destaque (Tesouro, liquidado) e as outras atrás de "ver outras medidas", ou as três lado a lado?
   Recomendo a primeira.
