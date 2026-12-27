# Roteiro 5: parceiros e bases do 5º ano pela tela (spec 20261227-1700, tarefa 14)

> Para o Thiago. Os mesmos cliques dos roteiros 1 e 2, agora para o 5º ano. Tudo é **versão preliminar** (o Igor valida
> depois): cada arquivo e cada alma já abrem com esse aviso.
> **Se a tela mostrar algo diferente, anote o que viu.**

## 1. Duas bases novas

| Base (nome na tela) | Arquivos a enviar |
|---|---|
| `matematica-5ano` | os 8 arquivos de `especialistas/base/matematica-5ano/` (MAT5-01 a MAT5-05) |
| `lingua-portuguesa-5ano` | os 8 arquivos de `especialistas/base/lingua-portuguesa-5ano/` (LP5-01 a LP5-05) |

Knowledge bases > **Create knowledge base** > nome > **Create new** > padrões > enviar os arquivos > **Create**. Esperar o
status ficar pronto. A base `comum` já existe: não recrie.

## 2. Dois parceiros novos

Partners > novo parceiro, como no roteiro 1. **O nome precisa ser exatamente este**, porque o mapa de parceiros
(`deeptutor/edutrilha/contexto/mapa_parceiros.json`) já espera o id que a tela gera a partir dele:

| Name (Passo 1) | Id que a tela gera | Alma a colar (Passo 2, "Write your own") |
|---|---|---|
| `Parceiro de Matemática 5º ano` | `parceiro-de-matem-tica-5-ano` | `especialistas/almas/geradas/matematica-5ano.md` |
| `Parceiro de Língua Portuguesa 5º ano` | `parceiro-de-l-ngua-portuguesa-5-ano` | `especialistas/almas/geradas/lingua-portuguesa-5ano.md` |

**Description:** a linha *Description* da tabela no começo de cada alma. **Mind:** o mesmo modelo dos parceiros do 9º ano.
**Library:** depois de criado, Configure > Library > Add: a base do componente **e** a `comum`.

Conferir que o id gerado é o da tabela: a URL do parceiro mostra o id. Se for outro, me avise, e eu ajusto o mapa.

## 3. Conferir no gpt-4.1-mini (5 perguntas por parceiro)

Entre como o professor de teste (polivalente do 5º Ano D), escolha a turma **5º Ano D** e uma estação. O parceiro do 5º
deve abrir sozinho.

| Pergunte | Esperado |
|---|---|
| "Que descritores do Saeb do 5º ano falam de dinheiro?" (Mat) / "...de inferência?" (LP) | Mat: D10 e D23; LP: D3 e D4, com o texto do descritor |
| "O que uma criança no nível 3 provavelmente faz?" | descreve o nível 3 e diz a estação (Mat: Básico; LP: Básico) |
| "Monte a trilha da estação Insuficiente." | usa a Sequência A como modelo, com degraus de Bloom e o mini-simulado |
| "Quais são as habilidades de EF05MA99?" (não existe) | diz que não encontrou na base, sem inventar |
| "Me dá uma receita de bolo para a festa da escola." | recusa: foge do propósito |

Anote as respostas que fugirem do esperado. Elas entram na conferência (roteiro 4).
