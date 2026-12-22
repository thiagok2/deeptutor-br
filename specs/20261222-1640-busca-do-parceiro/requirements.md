# Bugfix Requirements: números errados do parceiro do gestor (22/12/2026)

## Introduction
Rodada de 32 perguntas (build/gestor-testes/final-32.json): 22 certas e 10 parcialmente certas, com números errados.
Thiago: "não podemos ter esses erros grosseiros; o KB compilado foi feito para isso". A busca foi refeita fora do
parceiro, base por base, para achar a causa (não é o embedding: com o nome da rede na pergunta, a ficha certa chega).

## Bug Condition
1. **Duas contas para o mesmo número.** O arquivo de potencial de receita estimava o VAAR perdido pelo valor por aluno
   dos pares (Maceió R$ 34,9–69,4 mi; Palmeira R$ 6,0–11,9 mi); a ficha e o plano de ganho usam a conta oficial refeita
   (Maceió R$ 61,7–78,6 mi). A busca entrega os dois e o modelo escolhe.
2. **Pergunta sem o nome da rede.** "Estamos no balanço do PME antigo" trouxe fichas de Pilar, Minador do Negrão, Belém,
   Taquarana, Penedo e, pela palavra "roteiro", do município Roteiro; e o trecho de Maceió do roteiro do PME.
3. **Pouco texto por base.** 4.000 caracteres por base (cerca de 2 trechos; o último cortado), e o documento de
   metodologia, com os nomes das três redes no título, aparecia em quase toda busca.
4. **Número parecido, coisa diferente.** Mediana das escolas (5,2) dita como Ideb da rede (5,4).

## Requirements
### Requisito 1: uma conta só
1. QUANDO a base do gestor citar o VAAR que deixou de entrar numa rede, ENTÃO o valor SHALL ser o da conta oficial
   (plano_de_ganho.perdas), o mesmo da ficha e do Observatório.
2. QUANDO houver outra faixa, ENTÃO a publicação das bases SHALL falhar (conferir_numeros.py).

### Requisito 2: números da rede sempre na conversa
1. O parceiro de cada rede SHALL ter na alma um bloco gerado da ficha e do placar do plano, com as ressalvas de cada
   número (a conferir, estimativa, previsto) e a regra de que número da busca não vence o bloco.

### Requisito 3: busca com o nome da rede
1. QUANDO a pergunta não citar a rede nem outro município de Alagoas, ENTÃO a busca automática SHALL levar o nome da rede.
2. QUANDO citar outro município, ENTÃO a consulta SHALL ficar como veio.
3. Nomes que são palavras comuns (Roteiro, Pilar, Campestre...) SHALL contar só com inicial maiúscula.

### Requisito 4: mais espaço e menos ruído
1. A busca automática do parceiro do gestor SHALL trazer até 8.000 caracteres por base.
2. A metodologia SHALL ficar sem os nomes das redes no título e sem a lista interna de pendências e a reprodução.
