# Design: parceiro de normas da rede

Status: aprovado pelo Thiago em 26/12/2026 (com R11 e D4b).

## D1. Bases (o DeepTutor junta no máximo 3 por parceiro)

| Base | Pasta | Compartilhada | Ligada a |
|---|---|---|---|
| `normas-nacional` | `conhecimento/normas/nacional/` | sim | Maceió e Alagoas |
| `normas-casos` | `conhecimento/normas/casos/` | sim | Maceió e Alagoas |
| `normas-maceio` | `conhecimento/normas/maceio/` | não | Maceió |
| `normas-alagoas` | `conhecimento/normas/alagoas/` | não | Alagoas |

Os casos ficam numa base própria, separados das leis, para que um caso não perca a vaga na busca para um artigo de lei
(foi o que aconteceu com dicionário e catálogo no gestor). Manifesto novo: `conhecimento/normas/bases.yaml`, no mesmo
formato do `conhecimento/gestor/bases.yaml`. Os nomes dos arquivos são únicos (prefixos `BR-`, `CASO-`, `2704302-`,
`AL-`), porque na publicação a base é plana.

## D2. Formato de cada arquivo de norma (R2, R6)

```markdown
# ECA (Lei 8.069/1990): o que importa à escola
Fonte: https://www.planalto.gov.br/ccivil_03/leis/l8069.htm · consultado em AAAA-MM-DD · situação: em vigor (com alterações até a Lei X/AAAA)

## Art. 53. Direito à educação
<texto oficial do artigo, sem resumir>
Na escola: <1–2 frases práticas>
```

Cada artigo é um trecho próprio: título com o número do artigo, texto oficial literal e uma linha "Na escola". O texto
literal evita artigo inventado (R4.4), e a linha prática dá a resposta curta (R4.6). Só entram os artigos que tocam a
escola; o arquivo diz isso no topo.

### Base nacional (13 arquivos, todos do Planalto ou do MEC/CNE)

`BR-cf88-educacao.md` (arts. 205–214, 227), `BR-ldb.md`, `BR-eca.md`, `BR-bncc-dcn.md` (resoluções CNE/CP 2/2017, CNE/CEB
7/2010 e DCNEM), `BR-novo-ensino-medio.md` (Lei 14.945/2024), `BR-inclusao-lbi.md` (Lei 13.146/2015 e Decreto 7.611/2011),
`BR-bullying.md` (Leis 13.185/2015 e 14.811/2024, art. 146-A do Código Penal), `BR-celular.md` (Lei 15.100/2025),
`BR-magisterio-piso.md` (Lei 11.738/2008), `BR-afro-indigena.md` (Leis 10.639/2003 e 11.645/2008),
`BR-lgpd-alunos.md` (Lei 13.709/2018, art. 14), `BR-fundeb.md` (Lei 14.113/2020, só o que a escola precisa saber),
`BR-pne.md` (aponta para o arquivo já existente `pne-2026-2036-lei-e-prazos.md`, sem copiar).

Para os casos (D3), entram também trechos de: Lei 13.431/2017 (escuta protegida), Lei 13.819/2019 (automutilação e
suicídio), Lei 7.716/1989 e Lei 14.532/2023 (racismo), Lei 6.202/1975 (estudante gestante, exercícios domiciliares),
Lei 13.803/2019 (aviso de faltas ao Conselho Tutelar) e Lei 13.935/2019 (psicologia e serviço social na escola).

## D3. Roteiros de caso (R9): `conhecimento/normas/casos/`

Um arquivo por caso (8), sempre nas mesmas partes:

```markdown
# Caso: infrequência e abandono
## Urgente? (o que fazer hoje, se há risco)
## Passo a passo na escola (quem faz, em que prazo, o que registrar)
## Quem avisar (família, Conselho Tutelar, CRAS/CREAS, CAPS, MP), e quando
## O que a escola não faz (ex.: não investiga abuso, não expõe o aluno, não condiciona matrícula)
## Normas (norma e artigo, com link para o arquivo da base nacional)
## Na rede (protocolo local, quando houver; senão: "a rede não publicou protocolo próprio")
```

Os passos seguem guias oficiais (Busca Ativa Escolar do UNICEF/Undime; guias do MEC e do MDHC sobre violência na escola),
citados na Fonte. A parte "Na rede" de cada caso fica no arquivo da rede (D4), não no caso, para o caso continuar comum.

### Rotina da escola (R11): `conhecimento/normas/casos/ROTINA-*.md`

Seis arquivos na mesma base dos casos, com as partes: "Regra nacional" (norma e artigo), "Na prática" (passo a passo),
"O que a escola não pode", "Na rede" (aponta o arquivo da rede). Arquivos: `ROTINA-faltas-do-aluno.md`,
`ROTINA-faltas-do-professor.md` (só a parte nacional; o resto está no estatuto de cada rede),
`ROTINA-conselho-de-classe-e-avaliacao.md`, `ROTINA-regras-e-disciplina.md`, `ROTINA-pais-e-responsaveis.md`,
`ROTINA-acesso-a-escola.md`. Normas a mais na base nacional: Decreto-Lei 1.044/1969, Lei 13.796/2019, Lei 12.013/2009
(informação aos pais que não moram juntos), Lei 13.663/2018 (cultura de paz, LDB art. 12), Código Civil art. 1.634
(poder familiar). Faltas e regras disciplinares dependem muito do regimento: sem regimento de Maceió, a parte "Na rede"
diz que não foi publicado; em Alagoas, cada escola tem o seu, e o parceiro manda o professor ao regimento da sua escola.

## D4. Bases da rede: o que achei (busca de 26/12/2026) e o que falta

### Maceió (`2704302-normas-*.md`)

| Documento | Situação |
|---|---|
| PME Maceió 2015–2025 (Lei 6.493/2015) | Achado: PDF no site da prefeitura. Já há `2704302-maceio-metas-pme.md` no gestor; aqui entram só as metas de norma (inclusão, gestão democrática, carreira). |
| Resoluções COMED 01/2006, 01/2014, 03/2014 (ed. infantil, educação especial) | Citadas nas portarias da SEMED; o texto não foi achado. Procurar no Diário Oficial de Maceió. |
| Portaria SEMED de matrícula 2026 (nº 0267/2025) | Achada (PDF oficial): regras de matrícula, documentos e prioridade. |
| Portaria do tempo integral (2026) | Notícia achada; buscar o texto. |
| Lei do professor ameaçado (afastamento sem perda de salário) | Notícia da aprovação na Câmara; buscar o número da lei e se foi sancionada. |
| Estatuto e plano de carreira do magistério municipal | Não achado. Achado só o estatuto geral dos servidores (Lei 4.973/2000) e o plano geral (Lei 4.974/2000). |
| Lei do Sistema Municipal de Ensino / criação do COMED | Não achada. |
| Regimento escolar da rede | Não achado. |
| Protocolo local de faltas e de violência | Não achado (só palestras e ações da SEMED). |

### Alagoas (`AL-normas-*.md`)

| Documento | Situação |
|---|---|
| Estatuto do Magistério (Lei 6.196/2000) e plano de carreira (Lei 6.197/2000) | Achados no site da Assembleia (SAPL). Edital SEDUC 2026 cita também a Lei 9.125/2023 (novo plano), a conferir. |
| PEE Alagoas (Lei 7.795/2016, 2016–2026) | Achado (SAPL). |
| Portaria SEDUC 14.123/2022 (como cada escola faz o PPP e o regimento) | Citada; texto não achado. Não há regimento único: cada escola tem o seu. |
| Resoluções CEE-AL (55/2002, 08/2007, 02/2014) | Citadas; tema e vigência a conferir. |
| Referencial curricular do ensino médio (ReCAL) | Achado (MEC). |
| "Buscae em Rede" (abandono e evasão, SEDUC 2026) | Notícia achada; buscar a portaria. |
| Lei estadual de aulas de prevenção ao abuso sexual e à violência doméstica (2026) | Notícia achada; buscar o número da lei. |
| Lei estadual de bullying ou de celular | Não achada. Vale a federal. |

Regra para o que falta: o arquivo da rede diz, em uma linha por tema, "a rede não publicou norma própria sobre X; vale
a norma nacional Y" (R2, R4.3). Assim o parceiro não inventa e o gestor sabe o que falta. A lista do que falta vira
pedido à SEMED e à SEDUC (D8).

## D4b. Prática das escolas (senso comum, não norma), pedido do Thiago em 26/12/2026

Como não há regimento único, entram regimentos de escolas reais como **prática observada**, nunca como norma. Arquivo
`AL-pratica-regimentos-de-escolas.md` na base de Alagoas, com o aviso no topo: "O que segue é o que regimentos de escolas
da rede estadual costumam prever. Não é norma da rede: vale o regimento da escola do usuário e, acima dele, a lei."

Achado até agora (busca de 26/12/2026): regimento 2026 da Escola Estadual Professora Aurelina Palmeira de Melo (Maceió,
1ª GERE), publicado em Google Docs junto do PPP. Os outros documentos achados eram de outros estados, de origem não
identificada ou fora do ar. Entram por tema, sem nome de pessoa (a equipe gestora listada não entra):

| Tema | O que a escola prevê |
|---|---|
| Entrada e horário | tolerância de 15 min; 30 min para aluno que trabalha, com declaração; aluno não sai em horário de aula |
| Pais na escola | responsáveis não vão até a sala; esperam na coordenação, que traz o aluno |
| Celular | proibido em aula, intervalo e corredor, com base na Lei 15.100/2025 |
| Filmagem e redes | proibido filmar e divulgar briga ou colega; imagens das câmeras só a pedido de Conselho Tutelar ou delegacia |
| Sanções, em ordem | advertência verbal → registro na coordenação → convocação dos responsáveis → suspensão de 1 a 3 dias → transferência, analisada pela gestão e pelo Conselho Escolar |
| Direitos do aluno | ser ouvido, defender-se com o responsável, conhecer critérios e notas, recorrer do resultado, repor avaliação perdida por falta justificada |
| Conselho de classe | bimestral; professores, coordenação, direção e Conselho Escolar; decide promoção, recuperação e reprovação; aluno participa do 1º momento (cita a Portaria SEDUC 062/2018) |
| Frequência | 75% da carga anual; atestado médico dispensa |
| Recuperação | paralela a cada bimestre e final; nova chance no 9º ano e na 3ª série; progressão parcial (cita o Parecer CEB/CEE-AL 236/2013 e a Portaria SEDUC 15.022/2021) |
| Conselho Escolar | paritário: pais, alunos, professores e funcionários (cita a lei estadual 5.945/1997) |
| Bullying | protocolo "Escola Segura" e termo de responsabilidade para família e profissional |

**Quando a prática pode chocar com a lei, o arquivo avisa.** O parceiro diz "cuidado: confira com a lei" nos pontos abaixo,
sem dizer que a escola está errada:
- transferência como sanção: só com direito de defesa, família ouvida e vaga garantida em outra escola (ECA, art. 53,
  I e V; CF, art. 5º, LV);
- impedir o aluno de frequentar depois de 25% de faltas num bimestre: o direito à educação e a busca ativa (ECA, arts.
  53 e 56; LDB, art. 12, VIII) vêm antes; reprovação por falta só se apura no fim do ano;
- "atestado dispensa": para o aluno, atestado justifica a falta, mas não a apaga da conta dos 75%. Só o regime especial
  (Decreto-Lei 1.044/1969, Lei 6.202/1975) troca a presença por exercícios em casa;
- falta em avaliação vale zero: quando a falta é justificada, o próprio regimento garante a reposição;
- "a escola investiga furto": a escola registra, chama as famílias e, se for o caso, a polícia; não investiga como polícia;
- abono de falta do professor por atestado (3 dias): quem decide é o estatuto (Lei 6.196/2000), não o regimento da escola.

Normas novas citadas no regimento, para buscar o texto e pôr na base de Alagoas: Portaria SEDUC 062/2018 (aluno no
conselho de classe), Portaria SEDUC 1.133/2026 (art. 18, revisão do regimento), Portaria SEDUC 15.022/2021 e Parecer
CEB/CEE-AL 236/2013 (progressão parcial), Portarias SEDUC 2.400/2022 e 3.795/2023 (Conselho Escolar), lei estadual
5.945/1997 (Conselho Escolar). Se o texto não for achado, entram como "citada em regimento de escola; texto não
conferido".

Maceió (rede municipal): nenhum regimento de escola municipal achado. A prática da escola estadual não entra no parceiro
de Maceió, porque as redes são diferentes. Se aparecer um regimento municipal, ele entra no mesmo formato.

Mais escolas: a meta é de 3 a 5 regimentos de Alagoas. A primeira rodada sai com o que se achar publicado; o Thiago
pode trazer outros (escolas parceiras do EduTrilha).

## D5. Almas: `specs/20261226-2234-parceiro-de-normas/almas/normas-maceio.md` e `normas-alagoas.md`

Duas almas, no padrão das do gestor:

1. Bloco do topo "Primeiro: o pedido é sobre educação?" (o mesmo de todos os parceiros).
2. **Quem sou:** parceiro de normas da rede municipal de Maceió (educação infantil e fundamental, COMED) ou da rede
   estadual de Alagoas (sobretudo ensino médio, CEE-AL), para professor, gestor escolar e gestor da rede.
3. **Caso grave vem primeiro:** se a pergunta descreve risco a uma criança ou adolescente (violência, abuso, ameaça,
   automutilação), a primeira frase é a ação urgente e o dever de comunicar ao Conselho Tutelar; depois o roteiro.
4. **Regras:** base primeiro, sem internet; norma e artigo em cada afirmação; nacional separado do que é da rede;
   não inventa artigo ("não encontrei na minha base" + quem decide); orienta, não é parecer jurídico (uma linha no fim,
   só quando há caso concreto); passo prático "o que a escola faz agora"; nunca nomeia aluno ou professor, mesmo citados.
5. **Prática não é norma:** o que vem de regimento de escola entra como "é comum as escolas preverem…", nunca como
   "a regra é". Quando há aviso de "confira com a lei", a lei vem primeiro. A resposta indica o regimento da escola do
   usuário como a fonte que vale para ele.
6. **Outra etapa ou outra rede:** responde pela base nacional e diz qual conselho regula (ex.: "ensino médio é da rede
   estadual; quem regula é o CEE-AL").

## D6. Catálogo e tela

Uma linha em `deeptutor/edutrilha/parceiros_normas.json`: `"municipal": {"2704302": "<id do parceiro Maceió>"}` e
`"estadual": {"AL": "<id do parceiro Alagoas>"}`. Nenhum código novo: a spec 1810 já confere o papel e abre o chat.
Nome na tela: "Normas e regras da rede · Maceió" e "Normas e regras da rede · Alagoas".

## D7. Criação pela tela (R7)

Roteiro de cliques em `roteiro-de-cliques.md`: criar as 4 bases e subir os arquivos, criar a alma, criar o parceiro
(modelo gpt-4.1-mini nos testes), ligar as 3 bases e copiar o id para o catálogo.

## D8. Testes (R8, R10)

`perguntas-teste.md`, com 30 perguntas por parceiro e a resposta esperada (norma, artigo e passos), e
`resultados-perguntas-teste.md`, rodados no gpt-4.1-mini. Para Alagoas, as perguntas da rede e de etapa são do ensino médio.
A lista do que falta (D4) vai para `pedidos-a-rede.md`, com a mensagem pronta para a SEMED e a SEDUC.

## Riscos

- **Artigo desatualizado:** a lei federal muda (ECA e LDB mudam várias vezes por ano). Mitigação: data da consulta em cada
  arquivo e uma tarefa de reconferência por semestre, fora desta spec.
- **Base local fraca em Maceió:** sem regimento nem estatuto, as perguntas da rede ficam com "a rede não publicou".
  Aceitável na primeira rodada; melhora com os pedidos à SEMED.
- **Tamanho:** só os artigos que tocam a escola. LDB e ECA inteiros afogariam a busca.
