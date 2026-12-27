# Design: especialistas para todos os anos e banco de questões do 5º ano

Status: aprovado pelo Thiago em 27/12/2026, com o ajuste de D8: criar **e avaliar** as questões é trabalho de IA, feito na
sessão do Claude Code, sem chamada à API.

## Visão geral

Tudo fica no código do fork (`deeptutor/edutrilha/`, `web/features/edutrilha/`, `especialistas/`, `scripts/`). Nenhum
arquivo do upstream é tocado. Nenhuma chamada nova à API de IA: o conteúdo das bases e as questões são escritos nesta sessão
do Claude Code e versionados em arquivos. A única IA em uso continua sendo a conversa do professor com o parceiro.

```
anos.py  (tipo de cada ano: prova | leve | conteudo)          ← ponto único de decisão
   ├─ de/para de parceiros (mapa_parceiros.json, 1º–9º)       ← R7
   ├─ Prática e quiz: filtram pelo ano da turma                ← R3, R8, R9
   ├─ nível do ano leve (pratica/nivel_leve.py)                ← R4
   ├─ cartão da quinzena na Home (sem IA)                      ← R3, R5
   └─ uso do professor (tutor.uso_professor) → painéis         ← R6
especialistas/
   ├─ base/{matematica,lingua-portuguesa}-5ano/                ← R1 (formato do 9º)
   ├─ base/{mt,lp}-{3,4,6,7,8}ano/                             ← R2 (5 arquivos curtos)
   ├─ base/{mt,lp}-{1,2}ano/                                   ← R5 (3 arquivos)
   ├─ quinzenas/<parceiro>.json                                ← R3, R5
   └─ questoes/<ano>/<MT|LP>/*.json                            ← R8, R9 (escritas na sessão)
```

## D1. Tipo de cada ano, num ponto só

`pratica/anos.py` passa a ser o lugar único:

```python
TIPO_DO_ANO = {"1": "conteudo", "2": "conteudo", "3": "leve", "4": "leve", "5": "prova",
               "6": "leve", "7": "leve", "8": "leve", "9": "prova"}
ANOS_COM_PRATICA = ("3", "4", "5", "6", "7", "8", "9")   # prova + leve
def tipo_do_ano(ano_escolar) -> str | None
```

A abertura é **por etapa**: `ANOS_COM_PRATICA` só ganha um ano depois que o banco daquele ano tiver questões. Ordem:
primeiro "5", e os leves um a um, conforme o lote de cada um (R9). A Ficha manda `tipo` junto com `ano` e `pratica`
(`ficha/api.py: _ficha_dict`). A tela pergunta o tipo e nunca testa o ano sozinha.

## D2. Filtro por ano na Prática e no quiz

Hoje tudo assume 9º ano (aviso em `anos.py`). O que muda:

| Onde | Hoje | Passa a |
| --- | --- | --- |
| `pratica/questoes.py` (`BANCO`) | carrega tudo | indexa por (componente, ano) |
| `quizzes.sortear()` | componente, descritores | + `ano`, + `niveis` (opcional) |
| `api_aluno.proxima()` → `_candidatas()` | sem ano | ano da turma do aluno; passa `niveis_da_estacao` a `ordem.ordenar` (D5) |
| `GET /descritores?ano=` | padrão "9º ano" | ano da turma; no ano leve devolve habilidades BNCC (D8) |
| `api_professor` ("só de 9º ano") | recusa | usa `ano_tem_pratica` |
| `banco_questoes/pedido.py` `BANDA`, `montar(ano=)` | bandas do 9º, ano fixo | bandas por (componente, ano); ano da turma |

Bandas do 5º ano, lidas de `tutor_leitura.estacao_resultados` (27/12):
MT 1:(1,2) 2:(3,4) 3:(5,6) 4:(7,9); LP 1:(1,1) 2:(2,3) 3:(4,5) 4:(6,9).

## D3. Componente sem estação (R7)

- `contexto/selecao.py`: `de_dict()` passa a aceitar `componente` sem `faixa`.
- `contexto/parceiro.py`: `_componente()` já usa `selecao.componente` primeiro. Nada muda além disso.
- Tela (`ContextoDaConversa.tsx`, `selecao.ts`): turma **sem faixas** mostra dois botões, "Matemática" e "Língua
  Portuguesa", no lugar das estações. Escolher um deles manda `{turma_id, componente}`.
- `mapa_parceiros.json` ganha 16 entradas: 5º, leves e conteúdo, MT e LP. `todos_os_especialistas()` já concede todos no login.

Teste local: o EduTrilha ainda não tem turmas desses anos (resposta 1). Uma tarefa cria **turmas de demonstração locais**
(3º, 4º, 6º, 7º, 8º, 1º e 2º, com `demonstracao = true`) só no banco local `edutrilha`. O seeder oficial fica para depois.

## D4. Bases e almas

**5º ano (R1):** mesmo caminho do 9º.
- `especialistas/fontes/{matematica,lingua-portuguesa}-5ano-metodos.md`: escritos na sessão, seguindo a metodologia do Igor.
- `scripts/montar_documento_especialista.py MT 5 / LP 5`: generalizar o que hoje é fixo do 9º (`FOCO_ESTACAO`, `ESCALA_MT`,
  `TEMA_MT`, `PRATICA_LP`, `_estacao_do_nivel`) para um dicionário por ano. Gera `pacote-igor/04-matematica-5ano.md` e
  `05-lingua-portuguesa-5ano.md`.
- `scripts/montar_base.py`: `PREFIXO` ganha `MAT5-` e `LP5-`. Gera `base/matematica-5ano/` e `base/lingua-portuguesa-5ano/`
  (01, 02, 03, 04a–d, 05).
- `almas/parametros.json`: duas entradas novas. A alma é gerada por `montar_alma.py` com `_modelo.md`, como no 9º.

**Ano leve (R2):** pasta `base/{mt,lp}-<n>ano/` com 5 arquivos curtos (prefixo `MT4-`, `LP4-` etc.):
1. `-01-habilidades-bncc.md`: códigos e texto de professor;
2. `-02-erros-comuns.md`: erro, como notar, como intervir;
3. `-03-ponte-para-a-prova.md`: ligação de cada habilidade com os descritores do Saeb do 5º ou do 9º;
4. `-04-niveis-e-atividades.md`: os 3 níveis e uma atividade por nível e por habilidade;
5. `-05-quinzenas.md`: as sugestões da quinzena (D6), em texto.
Alma: novo `almas/_modelo_leve.md`. Mesmas travas do `_modelo.md` (bloco de fonte, recusa fora do tema), sem estações nem
oficinas. `parametros.json` ganha o campo `modelo` (`_modelo.md` por padrão). `montar_alma.py` lê esse campo.

**Ano de conteúdo (R5):** `base/{mt,lp}-{1,2}ano/` com 3 arquivos: habilidades BNCC (alfabetização ou numeramento),
atividades para a turma inteira e quinzenas. Alma com `_modelo_conteudo.md`: sem níveis, sem questões, sem Prática.

**Sem validação (resposta 3):** cada arquivo de base e cada alma nova abre com
`> Versão preliminar, ainda não validada pelo especialista pedagógico.` O pacote para o Igor sai junto, no formato ✅/✏️/❌.
Publicar na tela segue os roteiros 01 e 02 (pela interface, como antes).

## D5. Nível do ano leve (R4)

Novo `pratica/nivel_leve.py`, função pura, testável sem banco:

```python
def nivel_do_aluno(tentativas: list[Tentativa], componente: str) -> Literal["apoio", "caminho", "avancando"] | None
```

- Usa as **últimas 20 respostas** do aluno no componente (Prática e quiz, de `tutor.pratica_tentativas`).
- Com **menos de 10 respostas** devolve `None` ("sem nível").
- Cortes por taxa de acerto: abaixo de 50% "precisa de apoio"; de 50% a 75% "no caminho"; acima de 75% "avançando".
- Nomes de tela num só lugar (`NOMES_DOS_NIVEIS`).

As questões dos anos leves usam `nivel` 1, 2 e 3 em `tutor.questoes`. `proxima()` e `sortear()` recebem o nível do aluno como
`niveis_da_estacao`. O aluno "sem nível" recebe questões dos três níveis. A página da turma (professor) mostra quantos alunos
há em cada nível, sem nome em ranking. O nível é calculado na leitura e não é gravado, então não precisa de DDL.

## D6. Sugestão da quinzena (R3, R5), sem IA

- `especialistas/quinzenas/<parceiro>.json`: uma lista de 20 quinzenas (ano letivo de cerca de 40 semanas). Cada quinzena tem
  `habilidade`, `titulo`, `atividade_por_nivel` (`{apoio, caminho, avancando}`; no ano de conteúdo, só `turma`) e
  `questoes` (ids do banco; vazio no ano de conteúdo). O JSON é gerado a partir de `-05-quinzenas.md` por script, e os dois
  ficam iguais.
- Quinzena atual: `(hoje − início do ano letivo) // 14`, limitada a 0..19. O início do ano letivo vem de
  `pedagogico.anos_letivos`, e sem esse dado usa 1º de fevereiro.
- `GET /api/edutrilha/quinzena?turma_id=&componente=` devolve a quinzena atual. Só docente, e só turma do próprio professor.
- Cartão **"Sugestão da quinzena"** na Home (ao lado de `AtalhosDoContexto`), só para turma leve ou de conteúdo. Botões:
  - **Ver atividades**: abre o texto, sem IA;
  - **Imprimir folhas**: `POST /api/edutrilha/quinzena/caderno` cria o caderno com `cadernos.criar()` e devolve as folhas
    (aluno e professor). Abre o `/imprimir` que já existe;
  - **Criar quiz** e **Enviar à Prática**: usam as rotas que já existem (`criar_quiz` com as questões da quinzena, `liberar`).
  - **Conversar com o parceiro**: abre o chat com a turma e o componente já escolhidos. É o único botão com IA.
- No ano de conteúdo só aparecem "Ver atividades" e "Conversar".

## D7. Todo professor conta (R6)

Nova tabela `tutor.uso_professor` (DDL própria, `uso_ddl.sql`, aplicada só no local até o ok):

```sql
id bigserial, professor_id text, turma_id text, ano_escolar text, tipo_ano text,
acao text check (acao in ('conversa','conteudo','folha','quiz','pratica')), criado_em timestamptz default now()
```

- **conversa**: registrada em `contexto/ligacao.py` quando o turno traz uma turma. No máximo 1 por professor, turma e dia,
  para não crescer a cada mensagem.
- **conteudo**: "Ver atividades" do cartão.
- **folha**: criação do caderno, tanto pela quinzena quanto pelo chat (`cadernos.criar`).
- **quiz** e **pratica**: em `criar_quiz` e `liberar`.
- Função única `uso/registrar.py: registrar(...)`, que falha aberta (erro não derruba a ação).
- Painéis: bloco **"Uso por ano"** no admin (`painel/numeros.py`) e no gestor (`painel/gestor.py`, dentro do alcance), com
  professores ativos em 30 dias e ações por tipo de ano e por ano.

## D8. Questões escritas na sessão (R8, R9)

**Carga sem API.** As variantes ficam em `especialistas/questoes/5ano/{MT,LP}/<semente>.json`, no esquema de `Questao`.
Novo `scripts/carregar_questoes.py`:
1. importa as sementes do 5º (`scripts/importar_sementes.py --ano "5º ano"`, que já existe);
2. lê os JSON e roda o **portão local**: os passos 1 a 4 de `multiplicador.portao` (esquema, figura e SVG, similaridade,
   renderização). Esses passos viram `portao_local()` em `multiplicador.py`. O `portao()` atual chama `portao_local()` e depois
   os passos de IA, sem mudar o comportamento atual;
3. grava `portao = {"modo": "sessao", "checagens": [...], "revisao": "sessao-claude"}` e `REVISADO_IA`;
4. reprovadas: relatório na saída e nada gravado.

**Avaliação por IA na sessão (ajuste do Thiago, 27/12).** Os passos 5 e 6 do portão (resolvedor e juiz) continuam sendo
de IA, mas rodam **nesta sessão do Claude Code**, não pela API:
1. **Criação:** eu escrevo as variantes do lote nos JSON.
2. **Resolvedor cego:** um subagente da sessão recebe o lote **sem gabarito** (o script `scripts/lote_cego.py` gera
   `lote-<n>.cego.json`). Ele resolve cada questão e grava `lote-<n>.resolucao.json` com a alternativa escolhida e
   "ambígua: sim/não". Contexto separado: ele não vê o que eu escrevi como gabarito.
3. **Juiz:** um segundo subagente recebe semente e variante com gabarito e confere os mesmos `CRITERIOS` do multiplicador
   (mesmo descritor, nível e Bloom, dificuldade parecida, distratores plausíveis, adequada ao ano). Ele grava
   `lote-<n>.juiz.json`.
4. **Carga:** `carregar_questoes.py` só grava a variante que passou no portão local, foi resolvida com o mesmo gabarito
   sem ambiguidade e foi aprovada pelo juiz. O `portao` guarda os três resultados (`modo: "sessao"`).
5. **Reprovadas:** eu reescrevo e a variante volta ao passo 2, no máximo 2 vezes. Depois disso, fica de fora.

Os critérios saem de `multiplicador.CRITERIOS`, com o ano como parâmetro. Assim o 9º ano e o 5º usam as mesmas regras.
Nenhum código do fork chama a API para isso (P6).

**Volume e ritmo.** 104 sementes × 5 = cerca de 520 variantes do 5º ano. Lotes de cerca de 10 sementes. Depois do primeiro
lote, você confere uma amostra antes dos seguintes. Questões com figura recebem SVG escrito à mão, como no 9º.

**Anos leves (R9).** `especialistas/questoes/<n>ano/{MT,LP}/*.json`, com `origem = TUTOR_NOVO` e `semente_id` vazio.
`descritor_codigo` recebe o código BNCC (ex.: `EF04MA07`) e `nivel` vai de 1 a 3. Meta inicial: **30 por ano e componente**
(10 por nível), ou seja, 300 no total. Cobrem as habilidades das 20 quinzenas. Ids: `N<ano>-<COMP>-<nnn>`.

**Textos fixos do 9º no multiplicador** (`SIST_GERADOR`, `adequado_9ano`): ficam como estão, porque esta spec não chama o
multiplicador.

## Propriedades de corretude

- P1 (R7): para todo (componente, ano) de 1 a 9 em MT e LP, `parceiro_da_selecao` devolve um parceiro do mapa.
- P2 (R3, R8): uma turma do ano X nunca recebe na Prática ou no quiz uma questão de outro ano.
- P3 (R4): `nivel_do_aluno` devolve `None` com menos de 10 respostas, e os cortes caem exatamente em 50% e 75%.
- P4 (R5): turma de 1º ou 2º ano não tem Prática nem quiz (403), e o cartão não mostra botões de questão.
- P5 (R6): cada ação gera exatamente um registro, e a conversa gera no máximo um por dia.
- P6 (R8): nenhum caminho de `carregar_questoes.py` ou `lote_cego.py` importa o cliente de LLM (teste confere o import).
- P8 (R8): `carregar_questoes.py` recusa variante sem resolução cega concordante ou sem aprovação do juiz.
- P9 (R8): `lote-<n>.cego.json` não contém o campo `gabarito` nem a nota pedagógica.
- P7 (R10): rotas do aluno continuam sem IA; a rota da quinzena recusa conta de aluno.

## Arquivos do upstream

Nenhum.

## Riscos

- **Volume de escrita na sessão:** 520 + 300 questões são muitas rodadas. Mitigação: lotes, e a amostra conferida por você.
- **Bandas do 5º:** vêm de dados de demonstração e podem mudar quando houver dado real. Ficam num dicionário só.
- **Calendário letivo:** sem `anos_letivos` preenchido, a quinzena começa em 1º de fevereiro.
