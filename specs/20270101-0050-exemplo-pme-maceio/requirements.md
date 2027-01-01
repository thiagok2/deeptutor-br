# Requisitos: cenário de exemplo do gestor da rede de Maceió (novo PME e recomposição)

Status: aprovado pelo Thiago em 01/01/2027, com as três propostas das perguntas ("aprovado com as propostas").

## Problema

Pedido do Thiago (01/01): montar exemplos de uso da Leitura imersiva e da Escrita com IA já criados, no contexto do
gestor da rede de Maceió:

- ler a fundamentação para escrever o plano municipal;
- escrever o plano com as nossas referências;
- poder criar coisas novas (conversas, páginas).

Ele quer "um bom cenário de exemplo e de exploração de recursos" e "um documento que seja comum deles".

Hoje as duas ferramentas chegam vazias ao gestor (spec 20261231-2254). Quem abre não sabe por onde começar nem o que
elas fazem com as fontes do Tutor.

## Respostas do Thiago (01/01)

1. **Documento:** os dois. O novo PME 2026–2036 é o documento principal, e o plano de recomposição das aprendizagens
   entra como parte dele.
2. **Onde:** nas contas de gestor da rede de Maceió em produção.
3. **Como:** eu crio tudo e ele confere (por script ou API); ele recebe um roteiro de exploração para percorrer na
   tela.
4. **Conversas de exemplo:** já respondidas, pelo Claude (Sonnet ou outro), onde ele tem mais créditos.

## Por que o novo PME

O PNE 2026–2036 (Lei 15.388/2026, publicada em 15/04/2026) dá aos municípios 15 meses para aprovar o novo plano em
lei, cerca de julho de 2027 (data a confirmar). É um documento de toda a secretaria, com prazo real e dados que já
temos nas bases do gestor:

- `pme-roteiro-novo-plano.md`, `pme-repertorio-de-metas.md` e `pne-2026-2036-lei-e-prazos.md`;
- de Maceió: `metas-pme` (balanço das 19 metas do PME 2015–2025), `sintese-integrada`, `saeb-niveis`,
  `plano-de-ganho`, `financiamento-retrospectiva-perspectivas`;
- `normas-maceio`.

## Glossário

- **Gestor da rede:** conta com papel de gestor da rede municipal de Maceió (secretaria), não o gestor escolar.
- **Coleção:** o conjunto de materiais da Leitura imersiva, lido com o Companheiro ao lado.
- **Minuta:** a página principal da Escrita com IA com o novo PME, e suas subpáginas.
- **Conversa de exemplo:** pergunta e resposta já gravadas no Companheiro da leitura ou no "Perguntar ao Edu" da
  escrita.
- **Cenário:** a coleção, a minuta, as conversas de exemplo e o roteiro, juntos.

## Requisitos

### R1. Coleção de fundamentação na Leitura imersiva

1. THE conta SHALL ter a coleção "Novo PME de Maceió: fundamentação", com os materiais das bases citadas acima.
   Cada material é um `.md` do repositório, convertido em texto legível: sem as linhas internas de "Contexto:" e
   sem os `.anotacao.yaml`.
2. THE coleção SHALL trazer também o texto oficial da Lei 15.388/2026, se estiver disponível em fonte pública oficial
   (Planalto ou DOU). Sem fonte oficial, vale só o nosso resumo (pergunta 1).
3. THE materiais SHALL seguir as regras de sempre: nenhum nome de pessoa física, nenhum dado de aluno, nenhum saldo do
   PDDE, números com fonte.

### R2. Minuta do novo PME na Escrita com IA

1. THE conta SHALL ter a página "Novo PME de Maceió 2026–2036: minuta de trabalho", com subpáginas na ordem do
   roteiro:
   1. comissão e cronograma;
   2. balanço do PME 2015–2025;
   3. diagnóstico;
   4. metas e estratégias;
   5. plano de recomposição das aprendizagens;
   6. financiamento;
   7. monitoramento;
   8. consulta pública.
2. THE minuta SHALL dizer logo no alto que é uma minuta de trabalho gerada com as bases do Tutor. Não é documento
   oficial, e a comissão decide o texto.
3. THE números SHALL vir das bases, com fonte e ano. O que falta SHALL ficar marcado como "[a comissão completa]",
   com o dado que faltaria.
4. THE metas e estratégias SHALL ter três metas escritas por inteiro, como modelo (pergunta 2), na ficha do roteiro:
   texto, indicador, fonte, valor-base com ano, alvo, prazo, responsável e monitoramento. As outras metas ficam com o
   valor-base e as perguntas para a comissão.
5. THE plano de recomposição SHALL usar o Saeb por níveis e o plano de ganho de Maceió: escolas prioritárias por
   faixa, sem nomear pessoas, com ações de um ano ligadas às metas de aprendizagem do PME.

### R3. Conversas de exemplo já respondidas

1. THE coleção SHALL ter de 6 a 8 conversas de exemplo no Companheiro. São perguntas que um gestor faria, por
   exemplo:
   - "Qual o prazo do novo PME?"
   - "Quais metas do PME 2015–2025 não foram alcançadas?"
   - "O que o PNE muda na meta de aprendizagem?"
2. THE minuta SHALL ter de 3 a 4 conversas de exemplo no "Perguntar ao Edu", por exemplo:
   - "reescreva a estratégia 1.2 com responsável e prazo";
   - "o que falta para fechar a meta 5".
3. THE respostas SHALL ser geradas pelo Claude (Sonnet ou outro modelo da Anthropic, resposta 4), com o mesmo
   caminho da ferramenta: as fontes da coleção e as regras das almas, com fonte em toda resposta.
4. THE geração SHALL acontecer uma vez só. As contas recebem cópias, sem gastar IA de novo nem a cota do gestor.
5. THE custo estimado SHALL ser apresentado antes de rodar. A rodada só acontece com ok.

### R4. Contas, repetição e produção

1. THE cenário SHALL ir para todas as contas de gestor da rede de Maceió em produção (resposta 2). As contas são
   listadas no design, a partir do banco, só por leitura.
2. THE criação SHALL poder ser repetida sem duplicar. Se a pessoa já mexeu na minuta ou na coleção, nada dela é
   sobrescrito, e uma conta nova de gestor pode receber o cenário depois.
3. Cada conta SHALL ter a sua cópia, porque as duas ferramentas do upstream são por pessoa. "Comum" quer dizer o mesmo
   ponto de partida para todos, e não edição conjunta (pergunta 3).
4. Antes de escrever em produção: backup do volume de dados, ensaio completo no local e ok do Thiago em cada passo.

### R5. Roteiro de exploração e criação de coisas novas

1. THE minuta SHALL ter uma página "Comece aqui". Ela explica em poucas linhas o que há no cenário e propõe de 6 a 8
   ações para o gestor fazer sozinho, por exemplo:
   - abrir a coleção e perguntar ao Companheiro;
   - selecionar um trecho e pedir explicação;
   - criar uma página para uma meta nova;
   - pedir ao Edu para reescrever uma estratégia;
   - anexar um documento da própria secretaria;
   - ler um livro do Tutor.
2. THE spec SHALL ter um roteiro para o Thiago (`roteiro.md`) com os mesmos passos e o que conferir em cada um.

## Fora de escopo

- Edição conjunta de um mesmo documento por várias pessoas.
- Professores, gestores escolares e outros municípios: ficam para depois, reaproveitando o que esta spec fizer.
- Mudar o que as ferramentas fazem.

## Perguntas

1. **Lei na íntegra.** Incluir o texto oficial da Lei 15.388/2026 (PDF ou página do Planalto) na coleção, além do
   nosso resumo? Proposta: sim, se a fonte oficial estiver no ar. A lei é pública.
2. **Quanto escrever da minuta.** Três metas completas como modelo e as outras com valor-base e perguntas? Ou todas as
   metas completas? Proposta: três completas (educação infantil, aprendizagem pelo Saeb e tempo integral). Assim o
   exemplo mostra o padrão e deixa trabalho real para a comissão e para o Edu.
3. **"Comum" a todos.** Basta cada gestor ter a própria cópia do mesmo ponto de partida? Proposta: sim, por agora.
   Para um documento realmente compartilhado, o caminho seria um livro do Tutor (o livro já é compartilhado e só
   leitura para quem não edita), numa spec à parte.
