# Design: Quiz gamificado

Status: v1 aprovada em 27/12/2026, com os 3 pontos; no ponto 3, o Thiago decidiu mostrar a lista anônima mesmo com
2 jogadores (por ora, sem a regra dos 3). Requisitos: [requirements.md](requirements.md) (aprovados com as
recomendações).

## Visão geral

O jogo é uma camada por cima do quiz que já existe (spec 20261227-0954). Nada muda nas regras atuais: resposta única,
gabarito depois de confirmar, prazo e encerramento.

- **Servidor:** calcula os pontos **no momento da resposta** e grava junto com a tentativa (D1, D2). A posição na turma
  é uma soma desses pontos (D3). Tudo em `deeptutor/edutrilha/pratica/jogo.py`, novo.
- **Tela do aluno:** os efeitos (reação, intervalo, posição, celebração, som) ficam em
  `web/features/edutrilha/pratica/jogo/`, novo, e o `QuizDoAluno.tsx` passa a chamá-los quando o quiz tem modo jogo
  (D4, D5).
- **Professor:** caixa "Modo jogo" na criação, colunas de pontos na página do quiz e um pódio para projetar (D6).

Sem IA, sem arquivo de imagem ou som baixado de fora: ilustrações em SVG/CSS e sons gerados no próprio navegador.

```
aluno confirma ─► POST /quizzes/{id}/responder
                   ├─ grava a tentativa  ──►  pontos + difícil calculados aqui, na mesma conexão
                   └─ devolve { acertou, gabarito, resolucao, jogo: { ganhou, total, sequencia, dificil } }
tela: reação animada ─► (a cada 3 / metade) intervalo ─► GET /quizzes/{id}/posicao ─► barra da turma
fim: GET /quizzes/{id}/resultado ─► { ..., jogo: { pontos, maior_sequencia, conquistas, posicao } } ─► celebração
```

## D1. Dados (DDL em `jogo_ddl.sql`, idempotente; local agora, produção com ok)

```sql
alter table tutor.pratica_quizzes    add column if not exists modo_jogo boolean not null default true;
alter table tutor.pratica_tentativas add column if not exists pontos smallint;   -- só no quiz com modo jogo
alter table tutor.pratica_tentativas add column if not exists dificil boolean;   -- era difícil no momento da resposta
```

- Os pontos **ficam gravados** na tentativa. Por quê: a dificuldade muda conforme a turma responde. Se o bônus fosse
  recalculado a cada leitura, os pontos de quem já terminou mudariam depois. Gravando, o que o aluno viu ao responder
  é o que vale.
- Nenhuma tabela nova. A posição e as conquistas saem de somas sobre `pratica_tentativas`, que já tem o índice único
  `(quiz_id, estudante_id, questao_id)`.
- Respostas de quiz gravadas antes da DDL (só no banco local) ficam com `pontos` nulo: a soma trata nulo como 100 se
  acertou e 0 se errou.

## D2. Pontos (`jogo.py`)

Na resposta, com a conexão do `gravar_tentativa`:

| Parte | Regra | Exemplo |
|---|---|---|
| Base | 100 se acertou, 0 se errou | 100 |
| Sequência | acertos seguidos **contando este**: +20 × (seq − 1), teto +100 | 3º seguido: +40 |
| Difícil | +50 se acertou e a questão era difícil | +50 |

- **Sequência:** as respostas anteriores do aluno no mesmo quiz, por `criado_em`, contando os acertos seguidos do fim
  para trás. O erro zera e não tira pontos (R1.2, R1.3).
- **Difícil** (R3.1), nesta ordem:
  1. entre as respostas **dos outros** alunos da turma nesta questão, neste quiz: 5 ou mais e acerto abaixo de 40%;
  2. senão, o acerto histórico da questão em todas as tentativas "primeira" do banco (todas as turmas): 20 ou mais e
     abaixo de 40%;
  3. senão, não é difícil.

  O percentual que aparece para o aluno ("só 3 em cada 10") é o da fonte usada. A tela diz "da turma" ou "de quem já
  respondeu esta questão".
- `gravar_tentativa(..., quiz_id=..., jogo=True)` passa a devolver também `pontos`, `sequencia` e `dificil` (um
  `dataclass` `Lance`). Sem `jogo`, nada muda (a prática livre e o quiz sem modo jogo ficam iguais).
- Corrida: o índice único já impede responder a mesma questão duas vezes. Duas questões diferentes do mesmo aluno ao
  mesmo tempo são impossíveis na tela (uma por vez) e, pela sessão única, também de dois aparelhos. Pior caso: um
  bônus de sequência calculado com uma resposta a menos. Aceito.
- Os números (100, 20, teto 100, 50, 40%, 5 e 20 respostas) ficam como constantes no topo de `jogo.py`.

## D3. Posição na turma (R5)

`GET /api/edutrilha/aluno/quizzes/{id}/posicao`: só do aluno da sessão, e só se o quiz tem modo jogo.

```json
{ "pontos": 640, "sequencia": 2, "maior_sequencia": 4,
  "jogaram": 12, "faixa": 25, "acima_de": 8,
  "falta_para_subir": 1,
  "turma": [120, 300, 340, 410, 520, 640, 700, ...] }
```

- `jogaram`: alunos com pelo menos uma resposta no quiz (R5.4).
- `faixa`: em que fatia de cima o aluno está, arredondada para cima nas fatias 10, 25, 50 (ou nenhuma). A frase sai na
  tela: "entre os 25% com mais pontos". Fora das fatias, a frase olha para frente (R5.3).
- `falta_para_subir`: acertos que faltam para passar a próxima pontuação acima, contados a 100 por acerto e
  arredondados para cima. É zero para quem está no topo.
- `turma`: só os **pontos**, em ordem, sem id, nome nem código (R9.1). Desenha os pontos anônimos da barra. Vai sempre,
  mesmo com 2 jogadores (decisão de 27/12: por ora, não esconder em turma pequena).
- Uma consulta: `select estudante_id, sum(coalesce(pontos, case when acertou then 100 else 0 end)) ... where quiz_id = %s
  group by 1`. Cache em memória por quiz, de 10 s (R9.2), servindo todos os alunos do quiz.

## D4. Resultado e conquistas (R6)

`GET /quizzes/{id}/resultado` ganha o bloco `jogo` quando o quiz tem modo jogo:

```json
"jogo": { "pontos": 920, "maior_sequencia": 5,
          "conquistas": ["terminou", "sequencia_5", "dificil"],
          "posicao": { ...igual a D3... } }
```

Conquistas fixas, calculadas das tentativas do aluno no quiz (nada gravado):

| Chave | Quando | Nome na tela |
|---|---|---|
| `terminou` | respondeu todas | Chegou à estação final |
| `sequencia_3` / `sequencia_5` | maior sequência ≥ 3 / ≥ 5 | Embalado / Imparável |
| `dificil` | acertou ao menos uma difícil | Desafio vencido |
| `sem_erro` | terminou sem errar | Trilha perfeita |
| `virada` | errou duas seguidas e depois acertou três seguidas | Virada |

## D5. Tela do aluno (`web/features/edutrilha/pratica/jogo/`)

`QuizDoAluno.tsx` continua sendo o roteiro. Com `quiz.modo_jogo`, ele monta as peças abaixo. Sem modo jogo, a tela
fica igual à de hoje.

| Peça | O que faz |
|---|---|
| `TrilhaDoQuiz.tsx` | Troca a barra de progresso por uma **trilha com estações** (uma por questão) e um trenzinho que anda a cada resposta: verde no acerto, cinza no erro. É a metáfora das estações do EduTrilha. |
| `Reacao.tsx` | Depois de confirmar, antes do gabarito: faixa grande no topo do cartão. **Acerto:** "+140" contando, a chama da sequência ("3 seguidas!") e confete. **Difícil:** selo dourado "Só 3 em cada 10 da turma acertaram esta!". **Erro:** frase de ânimo. Some sozinha em ~1,5 s ou com um toque; o gabarito e a resolução aparecem logo abaixo, como hoje (R2.3). |
| `Confete.tsx` | ~40 `span` com `@keyframes` CSS, cores da marca, sem biblioteca. |
| `Intervalo.tsx` | Tela cheia depois da questão 3, 6, 9… e da metade (não depois da última). Mostra a ilustração do momento, os pontos subindo, a sequência e a `BarraDaTurma`, e o botão "Continuar". Chama `GET /posicao`. |
| `BarraDaTurma.tsx` | SVG: uma linha com pontinhos anônimos (os pontos da turma). O ponto do aluno é maior, tem a cor da marca e **desliza** do lugar anterior para o novo. Abaixo, a frase: "Você está entre os 25% com mais pontos (12 já jogaram)" ou "Faltam 2 acertos para subir". |
| `Ilustracoes.tsx` | 5 ilustrações SVG próprias e animadas com CSS: **trem chegando à estação** (indo bem), **foguete** (sequência ≥ 3), **mapa com caminho** (recuperando, acertou depois de errar), **montanha com bandeira** (acertou uma difícil), **troféu** (fim). Escolha fixa pelo momento, com sorteio entre variações de cor e frase. |
| `Celebracao.tsx` | O fim: troféu, pontos totais contando, "acertou 8 de 10", maior sequência, posição e as conquistas entrando uma a uma. Abaixo, "Rever as questões" (a lista de hoje). |
| `mensagens.ts` | Frases fixas por situação (acerto, difícil, erro, sequência, intervalo, fim), ~6 por situação, escolhidas sem repetir seguido (R2.2). |
| `som.ts` | Efeitos curtos gerados com Web Audio (2–3 notas de oscilador: acerto, difícil, fim), **sem arquivo**. Desligado por padrão; um botão 🔈/🔇 no cabeçalho do quiz guarda a escolha em `localStorage` (`et_quiz_som`). |
| `useMovimento.ts` | Lê `prefers-reduced-motion`. Com ele ligado, nada de confete, deslize ou contagem: só a mensagem e o número final (R8.1). |

Peso: nenhuma dependência nova, nenhuma imagem baixada. Os SVGs são componentes React (alguns KB).

Visual: azul e verde da marca, dourado só para "difícil". Alternativas com o formato de hoje (letra e texto), sem
cores ou formas por alternativa: o estilo é do EduTrilha, não de produto existente.

## D6. Professor (R7)

- **Criação:** a caixa "Modo jogo (pontos, sequência e posição para os alunos)" vem marcada em `NovoQuiz`.
  `PedidoQuiz.modo_jogo: bool = True`. O modo não muda depois da primeira resposta (mesma regra das questões).
- **Página do quiz:** com modo jogo, a tabela de alunos ganha as colunas **Pontos** e **Maior sequência** e os ícones
  das conquistas, e passa a vir ordenada por pontos. `_visao_do_quiz` usa a mesma soma da D3, com os nomes (o professor
  já vê os nomes).
- **Pódio para projetar:** botão "Pódio" na página do quiz abre `/turma/[id]/quiz/[quiz]/podio`. Tela cheia, fundo da
  marca, 3º, 2º e 1º entrando em sequência, com **nome**, pontos e a ilustração do troféu. É só do professor (rota
  autenticada, alcance de sempre). É o professor que decide se projeta (ponto 1 aprovado). Com menos de 3 que
  terminaram, mostra quantos houver.

## D7. Rotas novas e mudadas

| Rota | Muda |
|---|---|
| `POST /api/edutrilha/aluno/quizzes/{id}/responder` | + `jogo: {ganhou, total, sequencia, dificil: {acerto, fonte} \| null}` |
| `GET /api/edutrilha/aluno/quizzes/{id}/posicao` | nova (D3); 404 se o quiz não tem modo jogo |
| `GET /api/edutrilha/aluno/quizzes/{id}/proxima` e `GET /quizzes` | o `quiz` ganha `modo_jogo` |
| `GET /api/edutrilha/aluno/quizzes/{id}/resultado` | + `jogo` (D4) |
| `POST /api/edutrilha/pratica/turmas/{id}/quizzes` | aceita `modo_jogo` |
| `GET /api/edutrilha/pratica/quizzes/{id}` | + `pontos`, `maior_sequencia`, `conquistas` por aluno |
| `GET /api/edutrilha/pratica/quizzes/{id}/podio` | nova: os 3 primeiros com nome e pontos (professor) |

Tudo dentro dos prefixos que já estão no `server.json`: nenhuma mudança de manifesto nem de proxy.

## D8. Privacidade e escala

- Nenhuma rota do aluno devolve nome, código ou id de outro aluno. A lista `turma` da D3 é só de números. O teste confere isso varrendo as respostas por chaves e por formato de uuid.
- A posição custa uma soma por quiz, em cache por 10 s. Com 40 alunos e 10 questões, são 400 linhas pelo índice do quiz.
  A meta é abaixo de 300 ms; a medição entra nas tarefas, com dados sintéticos, como na spec anterior.
- O cálculo da difícil é mais uma consulta por resposta: o acerto dos outros nesta questão do quiz (pelo índice do quiz)
  e, se faltar, o histórico da questão (pelo índice `pratica_tentativas_questao_idx`).

## D9. Testes

- **pytest (`test_edutrilha_jogo.py`, banco falso):**
  - pontos: base, sequência com teto, erro zera sem tirar, difícil pelas duas fontes, limites de 5 e 20;
  - posição: faixa, `falta_para_subir`, lista anônima (também com 2 jogadores);
  - conquistas (as 6), incluindo `virada`;
  - rotas: quiz sem modo jogo não tem `jogo` e `/posicao` dá 404;
  - nenhuma resposta do aluno traz nome ou uuid;
  - o pódio é só do professor (401 com cookie de aluno, 403 fora do alcance).
- **vitest:**
  - reação de acerto, difícil e erro;
  - o intervalo aparece depois da 3ª e da metade, e não depois da última;
  - a barra destaca o aluno;
  - com "reduzir movimento", não há confete;
  - o som começa desligado;
  - a celebração mostra as conquistas;
  - o quiz sem modo jogo fica como hoje.
- Medição com dados sintéticos no banco local (turma apagada no fim).

## D10. Entregas

1. **Servidor:** DDL local, `jogo.py` (pontos, difícil, posição, conquistas), mudanças nas rotas e testes.
2. **Aluno:** trilha, reação, confete, intervalo, barra da turma, ilustrações, celebração, som, reduzir movimento.
3. **Professor:** caixa na criação, colunas e pódio.

Commits por entrega, com ok. DDL em produção à parte, com ok, junto com a `acompanhamento_ddl.sql`, que ainda não foi
para produção.

## Pontos que pedem ok

1. **Pontos gravados na resposta** (D1/D2), em vez de recalculados: o que o aluno viu é o que vale, mesmo que a questão
   deixe de ser difícil depois.
2. **Os números** (100 + 20 por sequência com teto 100 + 50 na difícil; difícil abaixo de 40% com 5 respostas da turma
   ou 20 do histórico). Podem ser ajustados depois sem DDL.
3. **A lista anônima de pontos** na barra da turma (D3) só com 3 ou mais jogadores. Alternativa mais fechada: nunca
   mandar a lista e desenhar só a faixa.
