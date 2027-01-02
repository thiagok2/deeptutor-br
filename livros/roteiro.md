# Roteiro: como fazer os livros do professor

Spec: `specs/20261228-0851-acervo-dos-livros/`. Escrito em 28/12/2026 para a primeira rodada (9º ano). É também a base da
conversa com o Igor sobre o processo.

Tudo é feito no **ambiente local**, entrando como **admin**. Os nomes entre aspas são os da tela.

## Parte 1: bases de conhecimento (uma vez por rodada)

### 1.1 Base dos esqueletos: `livros-esqueletos` (não espera nada)

1. Barra lateral → "Bases de conhecimento" → "Nova base de conhecimento".
2. Nome: `livros-esqueletos`. Criar.
3. "Enviar documentos": os arquivos de `livros/gerado/esqueletos/`, que já têm o nome que aparece na hora de escolher:
   `mt-9ano-serie-esqueleto.md` e `lp-9ano-serie-esqueleto.md`. São cópias de `livros/9ano/<livro>/esqueleto.md`; se o
   esqueleto mudar, copie de novo.
4. Esperar a indexação terminar.

> Os esqueletos dos livros de questões não sobem: esses livros são montados pelo script.

### 1.2 Neurodivergência na base `comum` (não espera nada)

1. "Bases de conhecimento" → `comum` → "Enviar documentos".
2. Enviar `especialistas/base/comum/neurodivergencia-na-sala.md`.
3. Esperar a indexação.

> A base `comum` dos parceiros não muda aqui. Ela só recebe o arquivo quando o Thiago decidir reindexá-la.

### 1.3 Bases de questões (espera a conversa das questões terminar)

1. No terminal, na raiz do `deeptutor-br`, refazer os .md com as questões mais novas:
   ```
   set -a; . ./.env; set +a
   .venv/bin/python livros/scripts/questoes_para_livros.py base --ano "9º ano" --componente MT
   .venv/bin/python livros/scripts/questoes_para_livros.py base --ano "9º ano" --componente LP
   ```
2. "Nova base de conhecimento" → `livros-questoes-mt-9ano` → "Enviar documentos": todos os arquivos de
   `livros/gerado/questoes-mt-9ano/`.
3. O mesmo para `livros-questoes-lp-9ano`, com `livros/gerado/questoes-lp-9ano/`.
4. Esperar a indexação.

> Quando chegarem mais questões, apague os documentos da base, rode o passo 1 de novo e suba outra vez.

## Parte 2: livro da série (gerado pela IA)

Antes de tudo, anote no `livros/catalogo.md` a data e o modelo que vai usar.

1. **Trocar o modelo.** "Configurações" → "Modelos" → escolher o modelo melhor (`gpt-4.1` ou `claude-sonnet-5-5`). No
   primeiro livro (MT 9º), faça os passos 2 a 7 com cada um dos dois modelos, anote as duas estimativas e escolha antes
   do passo 8.
2. **Criar o livro.** "Toda a aprendizagem" → "Livros" → "Novo livro".
3. **"Intenção de aprendizado":** colar o texto de `livros/9ano/<livro>/intencao.md`.
4. **"Fontes de conhecimento":**
   - bases: a do componente (`matematica-9ano` ou `lingua-portuguesa-9ano`) e `comum`;
   - arquivo: o esqueleto do livro, dentro da base `livros-esqueletos` (ex.: `mt-9ano-serie-esqueleto.md`).
5. **"Profundidade":** "Padrão".
6. **Proposta:** ler título e descrição. O leitor tem de ser o professor. Se não for, ajuste o texto antes de
   "Confirmar proposta e criar estrutura".
7. **"Revisar a estrutura dos capítulos":** conferir contra o esqueleto, capítulo por capítulo (MT: 9; LP: 8), na mesma
   ordem e com os mesmos títulos. Se faltar, sobrar ou estiver fora de ordem, corrija ali mesmo. Em "Tipo de
   conteúdo", use **teoria** ou **conceito**; evite derivação, história e prática.
   **Anote a estimativa** (capítulos, blocos, tempo) no catálogo.
8. **"Confirmar estrutura e iniciar compilação"** com geração completa (se aparecer a opção de gerar só ao abrir, deixe
   desligada).
9. **Esperar terminar** e conferir se todas as páginas ficaram prontas (nenhuma com erro ou pendente).
10. **Anotar o gasto real.** Eu levanto o consumo de tokens do período e calculo o valor em dólar para o catálogo.
11. **Voltar o modelo** para o `gpt-4o-mini`.

## Parte 3: livro de questões (montado, sem IA)

Espera a conversa das questões terminar.

1. Refazer a base (parte 1.3, passo 1). O livro usa a mesma seleção.
2. Montar:
   ```
   .venv/bin/python livros/scripts/questoes_para_livros.py livro --ano "9º ano" --componente MT
   .venv/bin/python livros/scripts/questoes_para_livros.py livro --ano "9º ano" --componente LP
   ```
   Cada comando substitui só o livro de questões daquele componente.
3. Para conferir a seleção antes, use `relatorio` no lugar de `livro`. Ele grava
   `livros/gerado/selecao-<comp>-9ano.md`.
4. Conferir na tela por amostra: figuras, gabaritos, a página "Como usar este livro" e a dos descritores sem questão.

## Parte 4: revisão e registro

1. Ler cada livro com o olhar do professor: o que serve, o que sobra, o que falta.
2. Anotar no catálogo: situação (`gerado` → `revisado`), estimativa, gasto e observações.
3. Levar ao Igor os pontos de conteúdo pedagógico (atividades por estação, linha "Adaptação:", mini-simulado).
4. Publicar para os professores é da spec `20261228-0008-livros-publicados`. Nada aqui publica.

## Cuidados

- **Figura de questão nunca é refeita pela IA.** Para trocar uma figura, ponha o arquivo em
  `livros/figuras/<comp>-<ano>/<id>.svg` e monte de novo.
- **Questão de fora** entra por `livros/questoes-externas/` (ver o LEIAME), com fonte e licença.
- **Modelo trocado vale para todos** no ambiente local enquanto estiver ativo. Volte ao mini no fim.
- **Livro da série gerado de novo** custa de novo. Antes de refazer o livro inteiro, prefira corrigir a página pela tela.
