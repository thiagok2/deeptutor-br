# Leitura crítica da ficha do município (exemplo: Maceió)

Arquivo lido: `conhecimento/gestor/municipios-al/2704302-maceio-ficha.md`, gerado por
`specs/20261219-1100-base-de-achados/scripts/base_ampla.py`. O mesmo script gera as 102 fichas: toda mudança vale
para todas. Números de Maceió conferidos no banco local (cópia de produção, esquema `observatorio`).

Cada item tem um número para o Thiago responder ("ok", "não", "muda assim"). Nada foi mudado ainda.

---

## A. Bloco de cada escola

O que existe hoje (158 escolas: 67 só de educação infantil, 91 de ensino fundamental):

```
### Escola Municipal Padre Brandao Lima (Maceió, Inep 27227090)
- No Observatório: página da escola.
- Perfil (Censo 2025): anos iniciais, anos finais; urbana; 729 alunos; 22 turmas (33,1 alunos por turma); 32 professores; Inse 4 de 8; ...
- Infraestrutura (nota de 0 a 10): básica 10,0, pedagógica 0,0, tecnologia 10,0, esporte 0,0, acessibilidade 10,0. Falta: ...
- Professores e trajetória: aulas com formação adequada nos anos iniciais 80%; ...; regularidade dos professores 2,6 de 5; distorção ...
- Ideb dos anos iniciais: 2019: 4,0 · 2023: 6,0 · 2025: 5,9.
- Ideb dos anos finais: 2023: 5,2 · 2025: 4,3.
- Saeb 2025, 9º ano, português: média 237; muito atrás...; faltam 38,0 pontos para o adequado; aprovação 94%; Ideb 4,3; 440 matrículas. A Escola ... está 38,0 pontos abaixo do adequado ...
- (mais três linhas de Saeb no mesmo formato)
```

### A1. Ideb sem a composição da nota
O Ideb aparece só como número. O banco tem as duas partes em cada edição: **aprendizagem** (nota padronizada do
Saeb, de 0 a 10, a partir das médias de português e matemática) e **aprovação** (rendimento). Ideb = aprendizagem ×
aprovação. Sem isso o gestor não sabe se a nota caiu porque os alunos aprenderam menos ou porque reprovaram mais.
**Proposta:** cada edição mostra as duas partes. Ex.: "2025: 5,9 = aprendizagem 6,0 (português 208,9; matemática
222,5) × aprovação 99%".

### A2. Histórico incompleto e buracos sem explicação
- A ficha mostra só alguns anos e **pula o ano sem nota sem dizer nada**. Na Padre Brandão, 2021 some (no banco
  está sem nota e sem motivo). Em Maceió, 31 de 97 escolas ficaram sem Ideb de anos iniciais em 2021.
- **Decidido (Thiago):** de 2019 em diante, mas **sempre as quatro edições** (2019, 2021, 2023, 2025). Ano sem nota
  diz o motivo: "não divulgado pelo Inep (participação abaixo do mínimo)", "a escola não tinha essa etapa", "sem
  dado no Inep". O banco tem o código do Inep (`ND`, `ND*`, `ND**`, `ND***`); a legenda exata precisa ser conferida
  na planilha do Inep antes de escrever o texto.
- 2021 precisa de uma ressalva fixa: ano da pandemia, o próprio Inep pede cautela na comparação.

### A3. Escola com a etapa e sem Ideb, sem motivo
Ex.: Escola Municipal Manoel Pedro dos Santos tem anos finais em 2025 e nenhuma linha de Ideb de anos finais. No
banco, o último Ideb de anos finais dela é de 2011. **Proposta:** dizer "anos finais sem Ideb divulgado desde 2011"
e o motivo, se houver. É informação importante, não ausência.

### A4. Falta a trajetória: a escola está melhorando ou não?
Hoje o gestor tem que comparar os números sozinho. **Proposta:** uma frase por etapa, por regra fixa (sem IA):
- tendência de 2019 a 2025 e do último ciclo (2023→2025): subiu, estável (menos de 0,3 de diferença) ou caiu;
- **o que puxou** a mudança: aprendizagem ou aprovação;
- queda grande (0,7 ou mais num ciclo) ganha destaque.
Em Maceió, de 2023 para 2025: anos iniciais 48 subiram, 26 estáveis, 10 caíram (8 por aprendizagem); anos finais 6
subiram, 3 estáveis, 3 caíram muito (2 por aprovação). Ex. da Padre Brandão, anos finais: "caiu de 5,2 para 4,3; a
aprovação ficou parecida (96% → 94%), quem caiu foi a aprendizagem (português 269,5 → 237,0; matemática 257,3 →
236,3). Queda grande em um ciclo: vale conferir a participação no Saeb".

### A5. "Adequado" do Saeb atribuído ao Saeb
O texto diz "corte de adequado do Saeb". O Saeb não define "adequado": os cortes usados (5º ano: 200 em português e
225 em matemática; 9º ano: 275 e 300) são uma convenção externa, usada pelo Todos pela Educação e pelo QEdu (a
**conferido**: Todos pela Educação, 2006, a partir de correspondência com o Pisa;
[definições do TPE](https://todospelaeducacao.org.br/wordpress/wp-content/uploads/2025/04/definicoes-de-aprendizagem-adequada-e-aprendizagem-abaixo-do-basico.pdf)). **Proposta:** dizer de onde vem o corte, uma vez, no começo da seção das escolas, e
mostrar o número do corte na linha ("adequado a partir de 275").

### A6. Grupos do EduTrilha sem explicação (a análise fica: decisão do Thiago)
"Muito atrás, com muito espaço para subir", "no caminho", "por pouco do adequado", "por pouco do próximo nível" e "já
no adequado" são faixas nossas (5 e 25 pontos do corte). "Entre as que mais rápido podem virar" é leitura nossa.
"Próximo nível" não diz qual nível (o Saeb tem níveis de 25 em 25 pontos). **Decidido (Thiago):** a análise "perto de chegar / muito atrás" é
importante e fica. Muda só a forma: explicar as faixas uma vez no começo da seção (distância até o corte do Todos pela
Educação: até 5 pontos = perto; mais de 25 = muito atrás) e, na linha, o dado e o corte ("faltam 2,5 para 225: perto
de chegar").

### A7. Notas de infraestrutura (índice nosso)
"Básica 10,0, pedagógica 0,0..." é índice do EduTrilha com pesos nossos. "Acessibilidade" inclui sala de
professores. Solto, parece dado oficial. **Proposta:** tirar as notas e listar o que é dado do Censo: "Tem: ...
Falta: ..." (a linha "Falta" já existe).

### A8. Indicadores oficiais sem definição
- **Regularidade dos professores (2,6 de 5):** indicador do Inep (IRD), sobre a permanência dos professores na escola
  ao longo dos anos (definição a conferir na nota técnica). Rótulo novo: "permanência dos professores (Inep, 0 a 5)".
- **Inse 4 de 8:** nível socioeconômico do Inep, de I (mais baixo) a VIII. Dizer isso.
- **Aulas com formação adequada:** % das aulas dadas por professor com formação na área (Inep, grupo 1).
- **Distorção idade-série:** % de alunos com 2 anos ou mais de atraso.
**Proposta:** uma pequena legenda no começo da seção, com link oficial (lista conferida de links).
- O rótulo "Professores e trajetória" mistura professores com atraso dos alunos: separar.

### A9. Repetição
- Em cada linha de Saeb, a frase final repete o que a linha já disse ("faltam 38,0 pontos" duas vezes).
- Aprovação, Ideb e matrículas repetem nas linhas de português e matemática da mesma etapa.
- Números com duas precisões ("média 209" e depois "média 208,8").
**Proposta:** uma linha por etapa: "5º ano (289 alunos): português 208,9 (adequado a partir de 200: já está);
matemática 222,5 (faltam 2,5 para 225)". Ideb e aprovação ficam na linha do Ideb.

### A10. Escolas de educação infantil (67)
Hoje: perfil, notas de infraestrutura, regularidade e "sem Ideb nem Saeb: não se aplica". O perfil começa por
"urbana" (não diz "educação infantil"). **Proposta:** dizer "creche e pré-escola" no perfil e mostrar o que importa
para essa etapa e o Censo tem: vagas por etapa, tempo integral, alunos por turma, itens de infraestrutura próprios da
educação infantil (se o banco tiver: parque, banheiro infantil). Pergunta para o Thiago: tem mais algo da educação
infantil que deveria entrar?

### A11. Nomes
Vêm do Censo sem acento e com maiúsculas trocadas: "Brandao", "Cmei", "Silva Ii". **Proposta:** corrigir só as
maiúsculas (Cmei → CMEI, Ii → II); acento não (dá para errar nome próprio).

---

## B. Seções gerais da ficha

### B1. Frase do VAAR perdido (R$ 61,7 mi a R$ 78,6 mi)
Soma a parte de aprendizagem de 2026 como "deixou de receber", e o arquivo de participação no Saeb diz que ela não
viria. Aparece 3 vezes. Precisa de uma regra só (alerta já registrado no plano de ganho).

### B2. "É estimativa, não promessa" e "Recurso do EduTrilha que ajuda"
A primeira repete em quase toda linha das oportunidades; bastaria uma vez no começo da seção. A segunda é propaganda
dentro de um arquivo de dados: o modelo pode repetir como recomendação neutra. **Proposta:** a ressalva vai uma vez;
o "recurso que ajuda" sai do `.md` (o parceiro já sabe o que o EduTrilha oferece pelas instruções dele) ou vai numa
seção própria, separada dos números. Decisão do Thiago.

### B3. Contas do VAAR por aluno
"R$ 15 por ano para cada aluno a mais aprovado" e "R$ 1.084 por aluno que deixa de abandonar" são estimativas nossas,
com regra que o gestor não vê. **Proposta:** uma linha "como calculamos", com link para o arquivo de método.

### B4. Grupos de escolas que somam mais que o total
Os grupos do Saeb somam 171 (13 + 7 + 60 + 22 + 69) para 91 escolas, porque uma escola entra em mais de um grupo
(uma vez por ano e disciplina). O texto não diz isso. **Proposta:** dizer "uma escola pode estar em mais de um grupo,
por ano e disciplina".

### B5. "Com quem aprender": sempre Arapiraca
As quatro linhas dão Arapiraca. "Renda e número de alunos parecidos": Arapiraca tem 27 mil alunos, Maceió 47 mil.
Para a capital quase não há rede parecida. **Proposta:** dizer isso para Maceió (e outras sem par próximo), em vez de
apresentar Arapiraca como "parecida".

### B6. Mediana que não informa
"VAAR que deixou de entrar por aluno: mediana R$ 0" (mais da metade das redes não perdeu). Mostrar quantas perderam,
não a mediana.

### B7. Fontes sem link
"Fonte: Siope.", "Fonte: Inep.", "Fonte: Censo Demográfico 2022, IBGE." etc. **Proposta:** link oficial da lista
conferida (`links-oficiais.yaml`); "Fonte: Inep." genérico vira o link do indicador certo (Ideb, Saeb, indicadores
educacionais). Fonte sem página oficial na lista fica sem link, sem inventar.

### B8. Ainda dos alertas já registrados
Renda com três números sem dizer a medida (R$ 1.606 média por habitante, R$ 837 mediana por pessoa, R$ 960 em outro
arquivo); "Todos os indicadores desta ficha têm dado" (forte demais); instrução ao modelo no meio do texto ("Quando
indicar uma tela ao gestor, use estes links").

---

## C. Como o bloco da escola ficaria (rascunho, dados reais da Padre Brandão)

```
### [Escola Municipal Padre Brandão Lima](observatório) (Maceió, Inep 27227090)
- Perfil (Censo 2025): anos iniciais e anos finais; urbana; 729 alunos em 22 turmas (33 por turma); 32 professores;
  288 em tempo integral; nível socioeconômico 4 de 8 (Inep).
- Ideb dos anos iniciais: 2019: 4,0 · 2021: sem Ideb (sem dado no Inep) · 2023: 6,0 · 2025: 5,9.
  2025 = aprendizagem 6,0 (português 208,9; matemática 222,5) × aprovação 99%.
  Trajetória: subiu desde 2019 (+1,9), puxado pela aprendizagem; estável no último ciclo.
- Ideb dos anos finais: 2019: sem Ideb (a escola não tinha a etapa) · 2021: idem · 2023: 5,2 · 2025: 4,3.
  2025 = aprendizagem 4,6 (português 237,0; matemática 236,3) × aprovação 94%.
  Trajetória: caiu 0,9 no último ciclo; a aprovação ficou parecida, quem caiu foi a aprendizagem. Queda grande.
- Saeb 2025, 5º ano: português 208,9 (adequado a partir de 200: já está); matemática 222,5 (faltam 2,5 para 225).
- Saeb 2025, 9º ano: português 237,0 (faltam 38 para 275); matemática 236,3 (faltam 64 para 300).
- Professores: aulas com formação adequada 80% (anos iniciais) e 71% (anos finais); permanência dos professores 2,6 de 5.
- Alunos com atraso de 2 anos ou mais: 14,9% (anos iniciais), 30,5% (anos finais).
- Infraestrutura (Censo 2025): falta biblioteca ou sala de leitura, quadra de esportes e internet para os alunos.
```

(O motivo de 2019/2021 nos anos finais está suposto no rascunho: precisa vir do banco.)

---

## D. Perguntas para o Thiago
1. A7: tirar as notas de infraestrutura de vez?
2. B2: "recurso do EduTrilha que ajuda" sai do `.md` ou vai para uma seção separada?
3. A4: os limites da trajetória (0,3 estável, 0,7 queda grande) servem?
4. A10: o que mais mostrar das escolas de educação infantil?
5. O arquivo `2704302-maceio-escolas-municipais.md` também tem blocos por escola, gerados por outro script. Aplicar
   as mesmas regras lá, ou deixar a ficha como o lugar do detalhe por escola?

---

## E. Dados que o banco já tem e a ficha não usa (para discutir antes de gerar)

Levantados no banco local para as 158 escolas municipais de Maceió. Exemplo: Padre Brandão Lima (27227090).

| # | Dado | Fonte | Cobertura em Maceió | O que mostra na Padre Brandão | Opinião |
|---|---|---|---|---|---|
| E1 | Aprovação, reprovação e abandono por ano (2019 a 2025) | Inep, rendimento | 91 de 91 do fundamental | abandono nos anos finais subiu para 3,8% em 2025; 2020 e 2021 com 100% de aprovação (pandemia) | **entra**: explica a parte "aprovação" do Ideb e o abandono, que pesa no VAAR |
| E2 | Aprovação por série | Inep | 91 | 8º ano caiu de 97,7% para 86,4% (2023→2025) | **entra só quando destoa** (série 10 pontos abaixo da etapa) |
| E3 | Matrículas ano a ano desde 2019 | Censo Escolar | 140 de 158 com 2019 | cresceu de 160 para 729 alunos; abriu os anos finais em 2021 | **entra**: explica o Ideb ausente ("não tinha a etapa") e mudanças bruscas |
| E4 | Alunos da educação especial | Censo | 158 | 119 de 729 (16%; média da rede 9,9%) | **entra**: contexto importante do resultado |
| E5 | Alunos por turma por etapa | Inep (ATU) | 158 | anos finais com 40 por turma (a média da escola, 33, esconde isso) | **entra**, no lugar da média geral |
| E6 | Horas de aula por dia | Inep (HAD) | 158 | de 4,4 para 6,4 horas nos anos finais (2023→2025) | **entra** junto com tempo integral |
| E7 | Esforço docente alto (professor com muitas turmas, escolas e alunos) | Inep (IED) | 158 | 81% dos professores dos anos finais | **entra** com explicação (decisão do Thiago) |
| E8 | Professores com ensino superior | Inep (DSU) | 158 | 100% | **entra** numa linha curta (decisão do Thiago) |
| E9 | Equipe: psicólogo, bibliotecário, apoio pedagógico | Censo | 158 | sem psicólogo desde 2025; sem bibliotecário | **entra** com "declarado pelo Censo" (decisão do Thiago) |
| E10 | Gestão democrática: conselho escolar, grêmio | Censo | 158 | conselho sim, grêmio não | **entra** numa linha curta (decisão do Thiago) |
| E11 | Computadores para alunos, internet para alunos | Censo | 158 | 1 computador para 729 alunos; sem internet para os alunos | **entra** dentro de "Infraestrutura" (dado do Censo, sem nota) |
| E12 | Transporte escolar público | Censo | 158 | 612 de 729 (estranho para escola urbana) | **entra (decisão do Thiago)**, com a ressalva de que o PNATE de Maceió foi R$ 35 mil em 2025 (ver F2) |
| E13 | Itens próprios da educação infantil: parque, banheiro infantil, sala de repouso, material infantil | Censo | 67 CMEIs | — | **entra** nos CMEIs (responde A10) |
| E14 | Composição do Ideb (aprendizagem × aprovação, médias de português e matemática) | Inep, Ideb | 91 | ver A1 | **entra** (pedido do Thiago) |

### Problemas de qualidade do dado encontrados no caminho
- **Salas utilizadas:** a Padre Brandão declarou 78 salas em 2025 (eram 11 em 2024) para 22 turmas. Em Maceió, 2 escolas
  têm salas acima do dobro das turmas. Regra proposta: número fora do razoável não entra, ou entra com "a conferir".
- **Ideb 2021 "vazio":** em parte das escolas a linha de 2021 existe só com a meta antiga, sem nota e sem código de
  motivo (caso da Padre Brandão). Pela regra do banco, sem motivo e sem valor fica ambíguo: o texto deve dizer
  "sem nota divulgada" sem inventar o motivo.
- **Legenda ND do Inep** (ND, ND*, ND**, ND***): não achei a legenda oficial na busca. Até conferir na planilha do
  Inep, o texto diz só "não divulgado pelo Inep".
- **Regularidade docente:** a definição exata (anos considerados, escala) não foi confirmada; o texto usa só "indicador
  do Inep, de 0 a 5, sobre a permanência dos professores na escola" até conferir a nota técnica.

---

## F. Segunda rodada: a página do plano, transporte e merenda, e indicadores da literatura

### F1. Página do plano (Plano de ganho do Observatório) e o que a ficha herda dela
A página mostra VAAR recebido e perdido, as alavancas de receita, "onde o esforço rende mais" e "em quais escolas
agir". A ficha copia isso nas seções de oportunidades e escolas. Pontos:

1. **Falta dizer qual condição do VAAR falhou.** O banco (`vaar_da_rede`) diz que Maceió não cumpriu a condição III
   (redução das desigualdades) em 2025 e 2026, com mudança de aprendizagem de −0,36 e −0,38; para 2027, todas as
   condições cumpridas. A ficha fala em "partes não recebidas", mas não diz **por quê** nem o que cada condição exige
   (I gestor escolhido por critério técnico; II 80% dos alunos no Saeb; III redução das desigualdades; IV ICMS
   educacional; V currículo alinhado à BNCC). **Proposta:** uma linha por ano com as condições e a que falhou, com o
   link oficial do Inep sobre os indicadores do VAAR.
2. **"Em quais escolas agir" olha só a distância do Saeb.** **Proposta:** juntar a trajetória do Ideb (A4), o
   abandono (E1) e o número de alunos, para separar "perto e subindo" de "perto mas caindo".
3. **A frase pronta de cada escola vem da tabela do plano** (`plano_da_escola.fala`) e é a origem da repetição de A9.
   **Proposta:** a ficha usa os números, não a frase.
4. **"Recurso que ajuda: Avaliação e Tutor" é igual em todas as escolas**: não informa nada. **Proposta:** sai do
   bloco da escola (ver B2).
5. **As alavancas em reais** (R$ 15 por aluno aprovado, R$ 1.084 por abandono evitado) precisam da linha "como
   calculamos" (B3), senão o modelo repete como valor oficial.

### F2. Transporte e merenda (pedido do Thiago)
- **O que já está no banco, por município e ano (2019 a 2025):** o que a União mandou para merenda (PNAE) e para
  transporte (PNATE), pelo Portal da Transparência. Maceió em 2025: merenda R$ 8,8 mi; transporte R$ 35 mil.
- **O que o Censo diz por escola:** alunos que usam transporte escolar público (612 de 729 na Padre Brandão) e se a
  escola oferece alimentação escolar.
- **Conflito a mostrar, não a esconder:** R$ 35 mil de PNATE não pagam transporte para centenas de alunos; ou o
  município paga quase tudo com recurso próprio, ou o Censo está mal preenchido. Para o gestor é uma pergunta útil:
  "quanto a rede gasta com transporte e quem paga?".
- **Onde está o gasto do próprio município (a buscar):** a merenda tem subfunção própria nas contas públicas
  (Alimentação e Nutrição, no Siconfi, por função e subfunção); o transporte escolar em geral não tem subfunção
  própria e fica misturado no ensino fundamental, então pode exigir o detalhe do Siope ou a prestação de contas do
  FNDE. **Proposta:** carregar a subfunção de alimentação do Siconfi e verificar no Siope se há linha de transporte
  antes de prometer esse número. Até lá, a ficha mostra o repasse da União e o número de alunos transportados, com o
  aviso de que o gasto próprio não está medido.

### F3. Indicadores que a literatura usa para analisar escola e rede

Já estão no banco e a ficha não usa:

| Indicador | Por que importa | Nível |
|---|---|---|
| Complexidade de gestão da escola (Inep, 1 a 6) | escola grande, com muitas etapas e turnos é mais difícil de gerir; contextualiza o resultado | escola |
| Resultado comparado com escolas de mesmo nível socioeconômico | a literatura (efeito escola) pede comparar com escolas parecidas, não com a média; Maceió já tem esse cálculo em `desvios-recuperacao-projecao.md` | escola |
| Taxas de rendimento por ano e aprovação por série | onde a trajetória trava (E1, E2) | escola e rede |
| Condições do VAAR e qual falhou | F1 | rede |
| Fundeb em salários (mínimo 70%), impostos em educação (mínimo 25%), Fundeb que sobrou (máximo 10%) | cumprimento legal; erro aqui tem consequência | rede |
| Gasto por aluno e despesa com professores por aluno (Siope) | quanto a rede investe e onde | rede |
| Crianças do Bolsa Família com frequência acompanhada | a frequência é condição do programa; mostra a busca ativa | rede |

Não estão no banco (precisariam ser carregados; para decidir se vale):

| Indicador | Fonte | Por que importa |
|---|---|---|
| Participação no Saeb por escola | Inep, resultados do Saeb | o VAAR exige 80%; escola com baixa participação derruba a rede |
| Distribuição dos alunos por nível do Saeb, por escola | Inep, resultados do Saeb por escola | média esconde quantos estão muito abaixo; é o que a condição III do VAAR mede |
| Taxas de transição (promoção, repetência, evasão de um ano para o outro) | Inep | a evasão entre anos não aparece no abandono do ano |
| Professores efetivos e temporários | Censo Escolar, microdados de docentes | rotatividade e vínculo afetam a aprendizagem; tema forte na literatura |
| Forma de escolha do diretor | Censo Escolar (gestor) | é a condição I do VAAR |
| Questionários do Saeb (diretor, professor) | Inep, microdados do Saeb | clima, práticas, recursos; muito usado na literatura |
