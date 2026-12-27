# Design: Ajustes do acompanhamento

Status: v1 aprovada em 27/12/2026, com os 3 pontos. D7 (prazo do quiz) acrescentado na aprovação, a pedido do Thiago. Requisitos: [requirements.md](requirements.md), aprovados com as
recomendações:
- (1a) estações primeiro e a prática fechada depois;
- (2) a última avaliação de cada componente;
- (3) sinal quando errou na avaliação e não praticou, ou pratica abaixo de 50%.

## Visão geral

Três mudanças pequenas e independentes, sem DDL e sem IA:

| Ajuste | Servidor | Tela |
|---|---|---|
| EduTrilha na página do aluno (R1) | `repositorio.resultados_do_aluno` lê `tutor_leitura.estacao_resultados`; a rota da página do aluno ganha o bloco `edutrilha` | `PaginaDoAluno.tsx`: bloco "No EduTrilha" e tabela "Avaliação × prática" por descritor |
| Prática recolhível (R2) | rota leve `GET /turmas/{id}/resumo-da-pratica` | `PraticaNoTutor.tsx` envolve a Prática e o Acompanhamento; a `TurmaPage` muda a ordem |
| Descritor com detalhe (R3) | rota `GET /descritores?componente=` (descrição e questões no banco) | `Descritor.tsx` (sigla clicável e modal) usado em todas as telas do acompanhamento |

## D1. EduTrilha na página do aluno (R1)

### Leitura

`repositorio.resultados_do_aluno(estudante_id)`:

```sql
select componente, faixa, nome_da_faixa, nivel, proficiencia, acertos, itens_validos, acertos_por_descritor,
       avaliacao_id, rodada, nome_da_rodada, ano_avaliado, publicada_em, demonstracao
from tutor_leitura.estacao_resultados
where estudante_id = %s
order by componente, publicada_em, rodada
```

- Pelo **aluno**, não pela turma: a evolução inclui avaliações de turmas anteriores do mesmo aluno. O acesso continua
  conferido pela turma do alcance; a rota só chega aqui depois de achar o aluno na turma (como hoje).
- Só `tutor_leitura.*`, pelo pool da Prática. Não precisa de grant novo: a view já é lida pela página da turma.

### Resposta

`GET /api/edutrilha/pratica/turmas/{id}/alunos/{codigo}` ganha:

```json
"edutrilha": {
  "componentes": [{
    "componente": "MT",
    "ultima": { "nome_da_faixa": "Básico", "faixa": 2, "nivel": 4, "proficiencia": 286.0, "acertos": 16, "itens": 26,
                "avaliacao": "3º ciclo", "publicada_em": "2026-11-09", "demonstracao": true },
    "evolucao": [ { "avaliacao": "1º ciclo", "publicada_em": "…", "proficiencia": 250.5, "faixa": 1,
                    "nome_da_faixa": "Abaixo do básico", "nivel": 2 }, … ],
    "por_descritor": { "D28": { "itens": 1, "acertos": 0 }, … }
  }]
}
```

- `ultima`: a avaliação mais recente de cada componente (ponto 2). `por_descritor` também é dela.
- `evolucao`: todas, em ordem de data. Com uma só, a tela não desenha a linha.
- Se a leitura do EduTrilha falhar, vem `"edutrilha": null` e o resto da página continua (R1.5). Nunca 503 por causa
  dela.

### Tela (`PaginaDoAluno.tsx`)

- **"No EduTrilha"** logo abaixo do cabeçalho, um cartão por componente:
  - a estação em destaque, com a cor da faixa já usada na página da turma;
  - o nível, a proficiência e "16 de 26";
  - a avaliação e a data;
  - o selo "demonstração" quando for o caso;
  - com 2 ou mais avaliações, a linha de proficiência (reusa `LinhaDaEvolucao`, que recebe o valor em vez do
    percentual) e a estação escrita em cada ponto.

  Sem avaliação, aparece "Este aluno ainda não tem avaliação no EduTrilha neste componente."
- **"Avaliação × prática por descritor"** troca a lista "Acerto por descritor" de hoje. É uma tabela por componente:

  | Descritor | Na avaliação | Na prática | |
  |---|---|---|---|
  | D28 (clicável, D3) | 0 de 1 | 2 de 5 (40%) | ⚠ |

  - As linhas são a união dos descritores das duas fontes.
  - Ordem: primeiro as com sinal, depois as erradas na avaliação, depois o resto, por código.
  - **Sinal** ⚠ (ponto 3): `acertos < itens` na avaliação **e** (`feitas == 0` na prática **ou** acerto < 50%). O
    texto do sinal fica no `title` e no leitor de tela: "Errou na avaliação e ainda não praticou" ou "… e acerta
    pouco na prática".
  - A coluna da prática segue o período escolhido na página (como hoje); o cabeçalho diz o período.

## D2. Prática recolhível na página da turma (R2)

### Ordem nova da `TurmaPage` (ponto 1a)

Cabeçalho → números (escola e período) → **Estações** → **Alunos** → **Prática no Tutor** (fechada).

As estações e a tabela de alunos são a trilha. A prática vem depois, como ferramenta.

### `PraticaNoTutor.tsx` (novo, em `features/edutrilha/pratica/`)

- É um cartão com o título "Prática no Tutor" e um botão de abrir e fechar (`aria-expanded`).
- **Fechado**, mostra a linha de resumo: o selo de status, "2 quizzes abertos" e "34 respostas nos últimos 7 dias",
  com o link "Banco de questões".
- **Aberto**, monta `PraticaDaTurma` e, no 9º ano, o `Acompanhamento`, iguais a hoje. Fechado, eles **não são
  montados**: não fazem as buscas, e a página da turma fica mais leve.
- A escolha fica em `localStorage` (`et_turma_pratica_aberta`), valendo para todas as turmas daquele navegador.
  Começa fechado.
- Com `?novo_quiz=1` (vindo de "Montar quiz" no banco), abre sozinho e não grava a escolha.

### Resumo leve

`GET /api/edutrilha/pratica/turmas/{id}/resumo-da-pratica` devolve
`{ "pronta": bool, "quizzes_abertos": n, "respostas_7d": n, "nono_ano": bool }`:
- `pronta`: código ativo e ao menos uma liberação (a mesma regra do selo de hoje, movida para o servidor);
- duas contagens simples, pelos índices que já existem.

O alcance é o de sempre (403 fora dele).

## D3. Descritor com detalhe (R3)

### Servidor

`GET /api/edutrilha/pratica/descritores?componente=MT&ano=9º ano` devolve
`[{ "codigo": "D28", "descricao": "…", "questoes": 41 }]`:
- `descricao` vem de `tutor_leitura.descritores` (a leitura que `api_aluno._nomes_dos_descritores` já faz, movida
  para `repositorio.descritores` e usada pelos dois lados, com o mesmo cache);
- `questoes` conta no banco em memória.

A rota é do professor e pede alcance (403 sem turma).

### Tela

- **`Descritores.tsx`** traz o provedor `DescritoresProvider` e o hook `useDescritor(componente, codigo)`. A lista de
  cada componente é buscada **uma vez por página**, só quando alguma sigla daquele componente aparece.
- **`Descritor.tsx`**: a sigla vira um botão discreto (pílula azul de hoje, com sublinhado ao passar o mouse e `title`
  com a descrição curta, R3.4). Ao clicar, abre o **modal**, que mostra:
  - o código, o componente e a descrição inteira;
  - **o acerto no contexto**, que vem por props de quem chama: `contexto={{ rotulo: "Na turma (30 dias)", certas,
    feitas }}`, com "N de M", o percentual e a cor da faixa (<50 rosa, ≤70 âmbar, >70 verde);
  - na página do aluno, uma segunda linha: `avaliacao={{ rotulo: "No EduTrilha (3º ciclo)", acertos, itens }}`;
  - "41 questões no banco" e o botão "Ver no banco de questões" (`/banco-de-questoes?componente=MT&descritor=D28`).
    O banco passa a ler esses dois parâmetros da URL.
- O modal usa `<dialog>` nativo (`showModal`): fecha com Esc, com o clique fora e com "Fechar", devolve o foco à sigla
  e não precisa de biblioteca. Se o componente de diálogo do projeto já existir no fork, uso ele.
- **Onde entra:**

  | Tela | Contexto do acerto |
  |---|---|
  | Visão geral | turma no período |
  | Questões | turma no período |
  | Página do aluno | aluno no período e EduTrilha |
  | Página do quiz | aquele quiz |
  | Banco de questões | sem acerto; só a descrição e as questões |

## D7. Prazo do quiz (R4)

Só tela (`acompanhamento/Quizzes.tsx`, formulário `NovoQuiz`). A rota já recebe `fecha_em`.

- O campo "Prazo" (`datetime-local`) vira o grupo **Prazo**, com três escolhas em pílulas (`role="radiogroup"`):
  - **1 dia** (padrão): abertura + 24 h;
  - **1 semana**: abertura + 7 dias;
  - **Outra data**: mostra um `<input type="date">` (o calendário do navegador), com `min` no dia da abertura. O
    prazo é esse dia às 23h59, no horário local.
- Embaixo, a frase calculada: "Fecha em sex., 03/01, às 23h59". Se a data ficar antes da abertura, aparece o aviso e o
  botão "Criar" fica desligado.
- "Abre em" continua como está ("agora" por padrão). Mudou a abertura com "1 dia" ou "1 semana" marcado: o prazo anda
  junto.
- O "Reabrir por 7 dias" da página do quiz não muda.

## D8. Vários assuntos na liberação (R5)

- **Servidor:** `POST /turmas/{id}/liberacoes` passa a aceitar `descritores: list[str]`, além do `descritor` de hoje,
  que continua valendo. Grava uma liberação por assunto numa transação e pula os que já estão liberados. A resposta
  diz quantos foram liberados e quantos já estavam.
- **Tela (`PraticaDaTurma.tsx`):** o `<select>` de assunto vira as pílulas marcáveis do quiz, com a contagem de
  questões. Os assuntos já liberados aparecem com ✓ e desligados. O botão diz "Liberar N assuntos". "Todos os assuntos"
  e "por estação" ficam como estão.
- Nada muda para o aluno: a prática já lê a lista de liberações.

## D9. Link e QR Code do quiz (R6)

- **Link:** `{origem}/aluno?codigo=UA9XJK&quiz={id}`, em que `origem` é o endereço que o professor está usando.
  - `EntrarAluno` lê `codigo` e `quiz`: preenche o código e já busca os nomes.
  - Depois de escolher o nome, vai para `/aluno/pratica?quiz={id}`.
  - Com sessão aberta, `/aluno` já leva à prática e passa o `quiz` adiante.
  - `PraticaDoAluno` abre o quiz pelo `?quiz=` se ele estiver na lista do aluno. Se não estiver (de outra turma ou
    agendado), mostra "Este quiz ainda não abriu ou não é da sua turma." e segue para a prática.
- **QR:** `GET /api/edutrilha/pratica/quizzes/{id}/qr.svg?origem=https://…`, rota do professor e no alcance.
  - O servidor monta o link com o código ativo da turma e gera o SVG com `qrcode` (`qrcode.image.svg`, sem PIL).
  - `origem` só aceita `http(s)://host[:porta]`, sem caminho; qualquer outra coisa dá 400. Assim a rota não vira gerador
    de QR para qualquer endereço.
  - Sem código ativo, dá 409 com a mensagem da R6.4. Sem o pacote `qrcode`, dá 501, e a tela mostra só o link.
- **Tela:** botão "🔗 Link e QR Code" na página do quiz. Abre um `<dialog>` com:
  - o QR grande;
  - o link, com o botão "Copiar";
  - "Abrir em tela cheia", para projetar o QR sozinho e grande.
- `qrcode` já está em `requirements/modules/partners.txt` e no ambiente local. Nenhuma dependência nova no `web`.

## D10. Ranking do quiz (R7)

- **DDL** (`ajustes_ddl.sql`, local agora e produção com ok, antes do deploy):
  `alter table tutor.pratica_quizzes add column if not exists ranking_para_alunos boolean not null default false;`
- **Servidor:**
  - `Quiz.ranking_para_alunos` em `ler`, `criar` e `para_tela`;
  - `PedidoQuiz.ranking_para_alunos: bool = False`;
  - `POST /quizzes/{id}/ranking {"para_alunos": bool}` liga e desliga depois de criado, a qualquer momento;
  - `GET /quizzes/{id}/podio` vira o ranking completo: `ranking` com lugar, nome, pontos, acertos e maior sequência de
    todos que jogaram. O pódio da tela são os 3 primeiros dessa lista. Empate de pontos: mais acertos, depois o nome.
  - Aluno: `resultado` do quiz ganha `ranking` **só** quando há modo jogo, a configuração está ligada e o quiz está
    encerrado. Traz `{ "primeiros": [{lugar, nome_curto, pontos}] (até 5), "meu_lugar": 12, "jogaram": 28 }`.
    `nome_curto` é o primeiro nome mais a inicial do último sobrenome, montado no servidor. O id e o código de quem
    aparece nunca saem.
- **Tela do professor:**
  - na criação, a caixa "Os alunos veem o ranking (top 5) quando o quiz fechar";
  - na página do quiz, o mesmo interruptor;
  - o botão "🏆 Pódio" vira **"🏆 Ranking em tela cheia"**: o pódio animado no alto e a lista completa embaixo, com
    rolagem automática se não couber.
- **Tela do aluno:** na `Celebracao`, quando vier `ranking`, um cartão "Ranking da turma" com o top 5 (o próprio aluno
  destacado se estiver lá) e "Você ficou em 12º de 28". Ao rever um quiz encerrado, o ranking aparece da mesma forma.

## D4. Privacidade e escala

- Os dados do EduTrilha só aparecem na tela do professor e só para aluno da turma do alcance. Nada vai ao modelo nem
  à tela do aluno.
- `resultados_do_aluno` lê poucas linhas por aluno (uma por avaliação e componente). O resumo da prática faz 2
  contagens. Os descritores ficam em cache por componente. Nada pede índice novo.
- Com a prática fechada por padrão, a página da turma faz menos buscas do que hoje.

## D5. Testes

- **pytest:**
  - `resultados_do_aluno` vira o bloco `edutrilha` (última por componente, evolução em ordem, `null` quando a leitura
    falha);
  - o resumo da prática: `pronta`, as contagens e o 403;
  - `/descritores`: a descrição, a contagem no banco e o 403 sem turma;
  - o cookie do aluno não abre nenhuma das rotas novas.
- **vitest:**
  - `PraticaNoTutor` começa fechado com o resumo, abre e guarda a escolha, e abre sozinho com `novo_quiz`;
  - a ordem da `TurmaPage` (estações antes da prática);
  - o modal do descritor abre com a descrição e o acerto do contexto, fecha com Esc, e o atalho leva ao banco
    filtrado;
  - a tabela "Avaliação × prática" com e sem o sinal;
  - a página do aluno sem avaliação no EduTrilha.

## D6. Entregas

1. **Prática recolhível, prazo do quiz e vários assuntos:** resumo, `PraticaNoTutor`, a nova ordem, o prazo (D7) e a
   liberação de vários assuntos (D8).
2. **Descritor com detalhe:** a rota, o provedor, o modal e a troca em todas as telas.
3. **EduTrilha na página do aluno:** a leitura, o bloco e a tabela com o sinal.
4. **Link e QR Code do quiz** (D9).
5. **Ranking do quiz** (D10).

Commits por entrega, com ok.

## Pontos que pedem ok

1. **A evolução pelo aluno, não pela turma** (D1): inclui avaliações de turmas anteriores do mesmo aluno.
2. **A prática fechada é uma escolha do navegador** (D2), valendo para todas as turmas, e não uma escolha por turma.
3. **A tabela "Avaliação × prática" substitui a lista "Acerto por descritor"** da página do aluno (D1), em vez de ficar
   ao lado dela.
