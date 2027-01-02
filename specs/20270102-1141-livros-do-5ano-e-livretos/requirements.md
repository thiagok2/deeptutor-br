# Requisitos: livros do 5º ano e livretos dos anos sem prova

Status: aprovado pelo Thiago em 02/01/2027 com as três propostas ("aprovado com as propostas").

## Problema

O professor do 9º ano já tem quatro livros publicados: série e questões, em Língua Portuguesa (LP) e Matemática (MT). Os
outros anos do fundamental não têm nenhum. Repetir o processo do 9º sairia caro e daria livros longos demais: o de LP tem
33 mil palavras e custou US$ 3,67; o de MT tem 56 mil e custou US$ 12,42.

Pedido do Thiago (02/01):

- o 5º ano deve ser **mais curto** que o 9º, alinhado ao livro de LP do 9º e mais simples;
- os anos sem prova devem ter **livretos**, bem simples;
- os livros novos devem **reaproveitar as partes introdutórias** dos que já existem;
- usar **ao máximo a sessão local**.

## Glossário

- **Livro da série:** ensina o professor a trabalhar os descritores do ano, pelas quatro estações.
- **Livro de questões:** montado por script com questões do banco, gabarito e resolução. Não usa IA.
- **Livreto:** livro curto de um ano sem prova, com o essencial para a aula.
- **Parte comum:** trecho escrito uma vez e usado em vários livros.
- **Sessão local:** o Claude Code escreve o texto nesta máquina, e um script monta o livro no Tutor. Não usa API paga.
- **Estações:** Insuficiente, Básico, Proficiente e Avançado. Valem no 5º e no 9º.
- **Níveis:** Precisa de apoio, No caminho e Avançando. Valem do 3º ao 8º, menos no 5º. O 1º e o 2º não usam nem um nem
  outro.

## Requisitos

### R1. Livros da série do 5º ano (LP e MT)

1. Cada livro SHALL ter cerca de 8 mil palavras (tolerância de 20%). _Era 12 mil (LP) e 14 mil (MT); baixou em 02/01/2027,
   quando o Thiago pediu texto mais simples e objetivo._
2. Cada livro SHALL cobrir todos os descritores do ano: 15 em LP e 28 em MT.
3. Para cada descritor, o livro SHALL dizer o que o aluno precisa saber fazer, o erro mais comum e o que ele revela, e
   trazer uma atividade curta com variação por estação e uma linha "Adaptação:".
4. O livro SHALL seguir o tom e a ordem do LP 9º: estações e oficina, blocos de descritores, neurodivergência e fechamento.
5. O livro SHALL NOT trazer questão de prova completa; elas ficam no livro de questões.
6. Livros e livretos SHALL usar frase curta, palavra comum e instrução direta: o leitor é formado, mas lê pouco.

### R2. Livros de questões do 5º ano (LP e MT)

1. Os livros SHALL ser montados pelo script do 9º, com as regras de `livros/selecao.json` e até 8 questões por descritor.
2. Enunciado, alternativas, gabarito e figura SHALL ser copiados do banco sem alteração.
3. Descritor sem questão aprovada SHALL aparecer na lista "sem questões", nunca ser preenchido na hora.

### R3. Livretos dos anos sem prova

1. SHALL haver um livreto por ano e componente: 1º, 2º, 3º, 4º, 6º, 7º e 8º, em LP e MT (14 livretos).
2. Cada livreto SHALL ter cerca de 3 mil palavras (tolerância de 20%) e no máximo 5 capítulos. _Era 4 mil; baixou pelo
   mesmo motivo do R1.1._
3. O livreto SHALL trazer o que ensinar no ano, os erros comuns e como agir, atividades simples e um resumo das quinzenas.
   As quinzenas completas continuam com o parceiro.
4. Do 3º ao 8º, as atividades SHALL usar os 3 níveis, não as estações. No 1º e no 2º, SHALL usar "ajuda e desafio na mesma
   atividade", como na base.
5. O livreto SHALL NOT tratar o ano como ano de prova. Do 3º ao 8º, cabe no máximo uma página de ponte para a prova.

### R4. Partes comuns

1. As partes comuns SHALL ser escritas uma vez, condensadas dos livros do 9º, e guardadas em `livros/comuns/`.
2. SHALL haver uma versão para o 5º ano (estações e oficina) e outra para os livretos (aula sem dividir a turma).
3. A parte de neurodivergência SHALL seguir `neurodivergencia-na-sala.md`, aprovado em 02/01.
4. Exemplo ou descritor do 9º ano SHALL NOT sobrar em livro de outro ano.

### R5. Conteúdo fiel às bases

1. Todo conteúdo SHALL vir das bases do ano e da base comum. O que faltar SHALL ser anotado, não inventado.
2. O livro ou livreto SHALL dizer que é versão preliminar enquanto a base do ano não for validada pelo especialista pedagógico.
3. Nenhum livro SHALL trazer nome ou dado de aluno, professor ou escola.

### R6. Escrita na sessão local

1. O texto SHALL ser escrito no Claude Code e guardado em arquivos no repositório, para poder ser revisto e refeito.
2. Um script SHALL montar o livro no Tutor a partir desses arquivos, sem chamar IA.
3. Montar de novo SHALL trocar só o próprio livro, sem tocar nos outros.
4. A API paga SHALL ser usada só nas capas, com o botão que já existe (cerca de US$ 0,04 cada).

### R7. Conferência e publicação

1. O LP 5º SHALL ser o piloto da série, e o LP 3º, o piloto dos livretos. Os demais só começam com o ok do Thiago em cada
   piloto.
2. Um teste SHALL conferir, em cada livro, o tamanho, a cobertura dos descritores ou habilidades e a ausência de sobras do 9º.
3. Os livros SHALL chegar à produção escondidos, com ok. A publicação é do Thiago, pela ficha.

## Fora do escopo

- Ensino médio (ainda não tem base) e livro do gestor.
- Livro de questões dos anos sem prova.
- Mudar os quatro livros do 9º ou o gerador de livros do DeepTutor.

## Custo previsto

| Item | Custo |
|---|---|
| Textos, na sessão local | US$ 0 de API (consome o limite do plano do Claude) |
| 18 capas | US$ 0,70, ou US$ 1,45 com uma refação de cada |
| **Total** | **até US$ 1,50** |

Pela API, os textos custariam de US$ 9 a 14, estimativa feita a partir do custo real do LP 9º.

## Decisões (02/01)

1. **2º ano:** só o livreto.
2. **Livretos:** um por ano e componente (14).
3. **Bases preliminares:** publicar com o aviso de versão preliminar, sem esperar a revisão do Igor.
