# Design: Quiz em primeiro lugar na tela do aluno

Status: aprovado em 27/12/2026. Requisitos aprovados em 27/12 com as recomendações:
1. o "caminho mais difícil" é um link discreto com confirmação;
2. a escolha de praticar livre não fica guardada;
3. o quiz não começa sozinho.

## Visão geral

Só a tela muda: nada no servidor, nenhuma DDL e nenhuma IA. A lista `GET /api/edutrilha/aluno/quizzes` já traz o que
é preciso: `estado`, `terminou`, `respondidas`, `questoes`, `fecha_em` e `modo_jogo`.

```
PraticaDoAluno
 ├─ quiz aberto (quizAberto)          → QuizDoAluno (como hoje)
 ├─ há pendente e não escolheu livre  → QuizEmDestaque (o que fecha primeiro)
 │                                       + OutrosPendentes (cartões menores)
 │                                       + RevisarQuizzes (discreto)
 │                                       + link "Quero praticar livre antes" → ConfirmarLivre
 └─ sem pendente, ou escolheu livre   → [FaixaDoQuiz, se escolheu livre] + prática livre (como hoje)
                                         + RevisarQuizzes
```

## D1. Rolagem (R1, já corrigida)

- `app/(publico)/aluno/page.tsx` e `app/(publico)/aluno/pratica/page.tsx` envolvem a página numa caixa
  `h-dvh overflow-y-auto overscroll-contain`.
- O ranking em tela cheia (`Podio.tsx`) passa a usar `h-full overflow-y-auto`.
- Regra para o fork: toda página fora do AppShell precisa da própria área de rolagem, porque o `globals.css` do
  upstream põe `overflow: hidden` no `html` e no `body`. Vai para `specs/docs/como-estender-o-fork.md`.

## D2. O que é "pendente" e a frase do prazo

- **Pendente:** um quiz com `estado === "aberto"` e `!terminou`. A ordem é pelo `fecha_em` mais próximo; empate pelo
  nome.
- `fraseDoPrazo(fecha_em, agora)` é uma função pura, exportada para os testes:
  - fecha no mesmo dia: "fecha hoje às 18h" (com os minutos quando houver: "às 18h30");
  - fecha no dia seguinte: "fecha amanhã às 9h";
  - fecha em até 6 dias: "fecha em N dias";
  - depois disso: "fecha em 05/01".
  - Usa o fuso do navegador do aluno.
- `pendentes(quizzes)` e `fraseDoPrazo` ficam em `QuizDoAluno.tsx`, ao lado da lista que já existe.

## D3. `QuizEmDestaque` (R2)

- Um cartão largo, com o gradiente azul do jogo e o texto branco. Ele traz:
  - a `Ilustracao` com o momento "indo_bem";
  - o título "Seu professor mandou um quiz!" num `<h2>`;
  - o nome do quiz, o componente e "N questões";
  - o prazo de `fraseDoPrazo`, em destaque;
  - "você respondeu X de N", quando já começou;
  - "⭐ N pontos", quando tem modo jogo e já marcou pontos;
  - o botão grande e branco "Começar o quiz" ou "Continuar o quiz", com o foco inicial nele.
- Entra com `et-sobe` (`EstilosDoJogo`). Com `prefers-reduced-motion`, o próprio `EstilosDoJogo` desliga a animação.
- **OutrosPendentes (R2.2):** os outros pendentes vão logo abaixo, em cartões menores com o mesmo botão. O título é
  "Outros quizzes para fazer".
- **RevisarQuizzes (R2.4):** os encerrados e os já feitos vão numa lista compacta "Rever quizzes", em linhas pequenas
  (nome · "Feito: 7 de 10" · "Ver resultado →"), abaixo da prática ou abaixo do destaque. Ela substitui o
  `QuizzesAbertos` de hoje, que sai.

## D4. A prática livre atrás do quiz (R3)

- Estado novo em `PraticaDoAluno`: `livre` (boolean, `useState(false)`). Não vai para o armazenamento do navegador nem
  para o endereço (R3.4).
- `mostrarLivre = pendentes.length === 0 || livre`.
- **Sem a prática livre na tela, ela não é carregada.** A busca da próxima questão só roda com `mostrarLivre`. Assim, o
  aluno com quiz pendente não "gasta" uma questão da ordem dele sem ver.
- **O link** "Quero praticar livre antes" fica pequeno, sublinhado, no fim, depois de "Rever quizzes".
- **ConfirmarLivre:** um modal (`role="dialog"`, `aria-modal`; fecha com Esc, com um clique fora ou com "Fazer o
  quiz").
  - Texto: "O quiz '{nome}' {fraseDoPrazo}. Quer mesmo praticar livre antes de fazer o quiz?"
  - "Fazer o quiz" é o botão principal: abre o quiz.
  - "Praticar livre mesmo assim" é o secundário: põe `livre = true`.
  - O foco começa em "Fazer o quiz".
- **FaixaDoQuiz (R3.3):** com `livre` e pendente, uma faixa `sticky top-0`, âmbar, com "Você tem um quiz para fazer:
  {nome} · Fazer agora →". O link abre o quiz.
- **Fim do quiz (R3.5):** ao voltar do quiz, `carregarInicio()` relê a lista. Sem pendentes, a prática volta ao normal
  sozinha.
- **O link `?quiz=` (R3.6):** continua abrindo o quiz direto, como hoje.

## D5. Testes (vitest)

- `fraseDoPrazo`: hoje, amanhã, 3 dias, data, e os minutos.
- `pendentes`: só abertos e não terminados, na ordem do prazo.
- Com pendente:
  - o destaque aparece com o prazo e o botão, e a prática livre não aparece;
  - a próxima questão não é buscada;
  - "Começar o quiz" abre o quiz.
- O link mostra a confirmação. "Fazer o quiz" abre o quiz; "Praticar livre mesmo assim" mostra a prática e a faixa;
  Esc fecha.
- Dois pendentes: o que fecha primeiro vai no destaque.
- Sem pendente: a prática aparece como hoje, e "Rever quizzes" lista os encerrados.
- Ajustar os testes atuais da prática e do jogo que usam o `QuizzesAbertos`.

## Ordem de entrega

Uma entrega só, com o commit junto do das specs anteriores (todas ainda locais), com ok.
