# Títulos e termos da leitura: requisitos

> Status: aprovado em 01/01/2027 ("pode vamos executar pra fechar... as conversas anteriores devem ser renomeadas pelo
> objetivo"). Vai no mesmo deploy da spec [20270101-1638](../20270101-1638-exemplo-pme-em-pdfs/tasks.md).

## Pedidos do Thiago (01/01/2027)

- "TRADUZIR O TERMO: New conversation..."
- "as conversas no decorrer e especialmente no final devem ser renomeadas para facilitar recuperar, usar"
- "NAO USAR O TERMO COMPANHEIRO.. TALVEZ TUTOR DE LEITURA"
- "as conversas anteriores devem ser renomeadas pelo objetivo"

## O que existe hoje

- A conversa nasce com o marcador interno `New conversation` (em inglês, gravado no banco). O título de verdade é
  gerado uma vez só, depois da primeira resposta, e nunca mais muda.
- Algumas telas mostram o marcador cru em vez de traduzi-lo: o topo do painel da Leitura imersiva
  (`ReadingBar.tsx`), a lista de conversas da coleção (`ReadingFolder.tsx`), a lista do parceiro
  (`PartnerNavigation.tsx`) e a busca rápida (`CommandPalette.tsx`).
- A tradução pt do upstream chama o assistente da leitura de "companheiro" (cerca de 15 textos) e os companions de
  "companheiros".

## R1. Nada de "New conversation" na tela

1. Onde o título da conversa aparece, o marcador interno vira "Nova conversa" (ou "Nova conversa de leitura" na lista
   da coleção).

## R2. Sem "companheiro"

1. Na tradução pt, o assistente da Leitura imersiva passa a ser "Tutor de leitura". Os companions passam a ser
   "parceiros", como já são chamados no fork.
2. Nenhum texto pt da tela usa "companheiro".

## R3. Título pelo objetivo, no decorrer da conversa

1. O título diz o objetivo da pessoa na conversa (o que quer fazer, decidir ou entender), em português, com 4 a 8
   palavras.
2. O título é refeito no decorrer da conversa: depois da 3ª, da 6ª e da 10ª pergunta, e depois a cada 5. Assim, o
   título do fim reflete a conversa inteira.
3. Título dado à mão pela pessoa nunca é trocado.
4. O custo é pequeno: uma chamada curta ao modelo de títulos por renomeação, fora da cota.

## R4. Conversas anteriores renomeadas pelo objetivo

1. Um comando renomeia as conversas que já existem, pelo objetivo, com plano antes (sem `--aplicar`, só mostra quantas
   e quais) e aplicação depois.
2. Ficam de fora as conversas de exemplo (já têm título bom) e as sem resposta.
3. Produção só com ok, depois do deploy.

## Fora

- Mudar o marcador interno no banco (o upstream depende dele).
- Título dado à mão antes desta spec: não há como distinguir do automático. O comando de R4 mostra o plano para o Thiago
  decidir antes de aplicar.
