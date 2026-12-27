# Requisitos: especialistas para todos os anos (5º completo, anos leves) e banco de questões do 5º ano

Status: aprovado pelo Thiago em 27/12/2026, com as respostas abaixo.

## Problema

Hoje só o 9º ano tem especialista (MAT9 e LP9: estações, sequências A–D, mini-simulado) e questões no banco do Tutor
(471 sementes e 1.385 variantes, todas do 9º ano). O professor dos outros anos entra no Tutor e não tem parceiro, conteúdo nem
questões. Com isso, ele não usa a plataforma e não aparece nas contas de uso.

O que existe no EduTrilha (consultado em 27/12/2026):

- Sementes em `trilhas.itens`: 5º ano com 52 LP e 52 MT; 9º ano com 160 LP e 154 MT; 2º ano e 3ª série com 26 + 26.
  **Nenhuma semente** do 1º, 3º, 4º, 6º, 7º e 8º ano.
- Turmas em `tutor_leitura.turma_detalhes` (produção): só 5º e 9º ano, todas com estação em `estacao_resultados`. Nos outros
  anos **não há diagnóstico**. Os níveis dos anos leves (R4) não podem vir do EduTrilha.

## Pedido (Thiago, 27/12/2026)

"Ampliar o especialista em formação para o Ideb para todos os anos: um especial para o 5º, que é ano da prova, e um para cada
ano, para apoio ao professor. Nos anos sem avaliação, algo bem mais leve que montar cada estação. A interação do professor com
a plataforma deve ser menor, mas deve fazer parte." Depois: ampliar o banco de questões, sobretudo do 5º ano, multiplicando
com a nossa sessão (Claude Code), **sem chamadas à API**.

## Três tipos de ano

| Tipo | Anos | Parceiro | Divide a turma | Questões |
| --- | --- | --- | --- | --- |
| Ano de prova | 5º e 9º | completo (4 estações, oficinas, mini-simulado) | sim, estações do EduTrilha | sim |
| Ano leve | 3º, 4º, 6º, 7º, 8º | leve (3 níveis) | sim, 3 níveis | sim |
| Ano de conteúdo | 1º e 2º | só conteúdo ao professor | não | não |

## Requisitos

- **R1. Especialista completo do 5º ano, Mat e LP.** Mesmo formato do 9º: base em `especialistas/base/matematica-5ano/` e
  `lingua-portuguesa-5ano/` (MAT5-01 a MAT5-05, LP5-01 a LP5-05), estações e níveis do Saeb do 5º ano, habilidades e
  descritores, como ensinar por estação, sequências A–D com mini-simulado de no mínimo 10 itens, perguntas rápidas e limites.
  Alma a partir de `almas/_modelo.md`. A metodologia do Igor vale como está (oficina, estação por aluno e componente,
  estimar antes de calcular em Mat). O pacote para o Igor validar (✅/✏️/❌) sai no mesmo formato do 9º.
- **R2. Parceiro leve por ano e componente.** Anos 3º, 4º, 6º, 7º e 8º, Mat e LP: 10 parceiros. Cada um tem a base comum mais
  uma base curta do ano, com:
  1. as habilidades da BNCC do ano (Mat e LP), em linguagem de professor;
  2. os erros mais comuns e como notar cada um;
  3. o que esse ano prepara para o ano de prova (3º e 4º → 5º; 6º, 7º e 8º → 9º), ligado aos descritores do Saeb;
  4. os 3 níveis (R4) e uma atividade curta por nível e por habilidade.
  Sem oficinas, estações nem sequências A–D. A alma sai de um modelo único de parceiro leve, preenchido com ano e componente.
- **R3. O professor do ano leve recebe material pronto.** No ano leve, o professor recebe, sem montar nada:
  1. a sugestão da quinzena: uma habilidade, uma atividade por nível e uma lista curta de questões;
  2. a folha do aluno e a folha de respostas do professor para imprimir, como já existe no 9º ano;
  3. o quiz para a turma e o envio dos alunos para a Prática, com as telas que já existem.
  A interação esperada é menor que no ano de prova, mas cada uma dessas ações fica registrada (R6).
- **R4. Três níveis nos anos leves.** Os nomes vêm na base do ano (proposta: "precisa de apoio", "no caminho", "avançando").
  Como o EduTrilha não tem diagnóstico desses anos, o nível do aluno sai do desempenho dele na Prática e no quiz do Tutor, por
  componente. Enquanto o aluno não tiver respostas suficientes, ele fica "sem nível" e o material vale para a turma toda.
  O número mínimo de respostas e os cortes ficam no design.
- **R5. Anos de conteúdo (1º e 2º): só para o professor.** Uma base curta por ano e componente: alfabetização e numeramento,
  habilidades da BNCC e atividades para a turma inteira. Sem níveis, sem divisão da turma, sem questões, sem Prática. O
  professor recebe o conteúdo e conversa com o parceiro.
- **R6. Todo professor conta.** Cada uso do professor fica registrado no que já conta uso hoje (painel do admin e painel do
  gestor), com o ano da turma, nos três tipos de ano: conversa com o parceiro, conteúdo aberto, folha impressa, quiz aberto,
  alunos enviados à Prática.
- **R7. O de/para cobre todos os anos.** `contexto/mapa_parceiros.json` ganha as entradas (componente, ano) do 1º ao 9º.
  O professor continua sem escolher o parceiro (decisão 14). A turma de ano leve ou de conteúdo, que não tem estação,
  também precisa achar o componente. Hoje o código devolve "sem especialista" quando a turma não tem faixa.
- **R8. Banco de questões do 5º ano, multiplicado na sessão.** As 104 sementes do 5º ano (52 LP e 52 MT) entram em
  `tutor.questoes` como `EDUTRILHA`. As variantes (meta: ~5 por semente) são **escritas nesta sessão do Claude Code**, em
  arquivos revisáveis no repositório, e carregadas por script, **sem nenhuma chamada à API de IA**. Elas passam pelo mesmo portão
  de qualidade do multiplicador (formato, gabarito único, descritor e nível da semente). O rastro é o mesmo de hoje: id no
  início do enunciado e `semente_id` apontando a semente.
- **R9. Questões dos anos leves, sem semente.** Depois do 5º ano: um lote menor por ano leve e componente, escrito na sessão a
  partir das habilidades da BNCC (R2), marcado como "sem semente" (`semente_id` vazio, com a habilidade BNCC no lugar do
  descritor quando não houver descritor do Saeb). Mesmo portão de qualidade. Meta por ano no design.
- **R10. Regras de sempre.** Aluno sem chat e sem IA na Prática. Nenhum dado protegido do aluno vai à IA. Revisão marcada como
  "revisado pela própria IA" até a revisão humana existir. Teste dos parceiros sempre no gpt-4.1-mini. Nada em produção sem ok.

## Ordem

1. 5º ano completo (R1) e banco do 5º (R8).
2. Anos leves (R2–R4, R9).
3. Anos de conteúdo (R5).

R6 e R7 entram já no passo 1 e crescem a cada passo.

## Fora do escopo

- Ensino médio (3ª série) e componentes além de Mat e LP.
- Diagnóstico dos anos leves no EduTrilha (se existir um dia, substitui R4).
- Questões para 1º e 2º ano.
- Produção: publicar bases, parceiros e questões no servidor, depois, com ok.

## Respostas (Thiago, 27/12/2026)

1. **Turmas dos outros anos:** o EduTrilha vai passar a ter mais anos em breve. Depois faremos um seeder (turmas de
   demonstração dos anos leves e de conteúdo) para testar antes disso. Por ora, R7 é testado com turmas locais.
2. **Nomes dos 3 níveis:** "precisa de apoio", "no caminho", "avançando" (R4).
3. **Validação:** o Igor valida tudo (5º ano e anos leves), mas agora geramos uma versão **sem a validação dele**, marcada
   como "não validada pelo especialista". O pacote para o Igor sai junto.
4. **Ritmo da sugestão:** **quinzenal** (R3: "a sugestão da quinzena").
