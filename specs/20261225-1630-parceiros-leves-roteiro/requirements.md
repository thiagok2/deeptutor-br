# Requisitos: parceiros leves no roteiro da tela, e Maceió como o melhor parceiro

Status: aprovado pelo Thiago em 25/12/2026, com as respostas abaixo.

## Problema

Hoje há 4 parceiros do gestor (Maceió, Murici, Palmeira dos Índios e Alagoas). Os três municipais têm, além da ficha da rede,
uma pasta própria com 21 ou 22 arquivos, feitos em 20/12 por cerca de 20 scripts com as três redes escritas no código. Esses
arquivos vieram antes do Panorama da rede: ainda falam em "plano de ganho", não têm o que entrou depois (Saeb 2025, receitas desde
2019, compras, gasto com pessoas) e, quando divergem da ficha, a IA pode misturar as duas versões. Para levar o parceiro a mais
redes, esse modelo não serve: é pesado de gerar, de conferir e de manter.

A ficha de cada rede (102, geradas por `base_ampla.py`) já usa as mesmas contas da tela, mas segue uma ordem própria, diferente
da história que o Panorama conta. A IA tem os números certos, mas não conta a história na sequência da tela.

## Pedido (Thiago, 25/12/2026)

"Me assustei com os 21 arquivos. Prefiro alinhar os parceiros a um roteiro que vemos na tela, algo que faça sentido e alinhado à
base que temos. Devemos criar parceiros leves. O parceiro Maceió deve ser um gênio, o melhor possível." Expandir para as redes
grandes do estado, em especial as que teriam recursos para adquirir o EduTrilha, com calma.

## Requisitos

- **R1. A ficha segue o roteiro da tela.** A ficha de cada rede passa a ter as partes na mesma ordem e com os mesmos títulos da
  tela, cada uma com o link para o lugar exato:
  1. Início: os números principais do último ano (Ideb, Saeb, aprovação, VAAR, professores, matrículas, técnicos, gasto com pessoas);
  2. Panorama, 1. Como está o Ideb (1.1 a rede ao longo do tempo; 1.2 as escolas da rede);
  3. Panorama, 2. O que ajuda a explicar o Ideb (2.1 aprendizado; 2.2 aprovação, fluxo e participação no Saeb; 2.3 quem ensina e a estrutura);
  4. Panorama, 3. O impacto no dinheiro (3.1 dinheiro que depende do resultado; 3.2 PDDE; 3.3 quanto entra; 3.4 onde vai; 3.5 as regras; 3.6 quanto dá para ganhar);
  5. Panorama, 4. O que a prefeitura compra;
  6. Para aprofundar: o que só as abas Resultados, Rede e profissionais, Demografia e Financiamento têm (séries longas, itens), sem repetir o que já veio acima;
  7. Cada escola da rede, no fim.
  Os números continuam vindo das mesmas funções da tela (caminho do dado). Nada novo entra na ficha sem estar na tela.
- **R2. Parceiro leve.** Um parceiro de rede municipal tem só duas bases: a comum (regras de financiamento, PNE/PME, metodologia)
  e a da rede (a ficha da rede mais os arquivos do estado `AL-*.md`). Nenhuma pasta própria de arquivos. Criar um parceiro leve é
  configuração: uma entrada no manifesto (`bases.yaml`), a alma a partir de um modelo único e a indexação.
- **R3. Alma única, por modelo.** A alma de todo parceiro leve sai do mesmo modelo, preenchido com o nome e o código da rede. Diz
  ao modelo de IA: quem lê é a secretaria (gestor da rede); responder seguindo o roteiro da tela (R1); dar o número com o ano e
  a fonte; mandar o link da tela quando o assunto é detalhe (impostos um a um, séries longas).
- **R4. Maceió, o melhor parceiro.** Maceió continua com uma base própria além da ficha, mas refeita no roteiro (R1): fica só o
  que é de Maceió e não cabe na ficha (por exemplo, bairros, metas do PME, contratos do portal da prefeitura, coortes), com os
  dados de hoje e sem repetir a ficha. Cada arquivo que fica é conferido contra a tela. O alvo é medido: acertar uma bateria
  maior de perguntas (R7).
- **R5. Murici e Palmeira dos Índios viram leves, já.** As pastas de 21 e 22 arquivos saem da busca (ficam no Git, fora das bases).
  Grande e desatualizado não serve; o mais simples é alinhar.
- **R6. Primeiro lote, com critério escrito.** Redes municipais com mais alunos e mais receita (capacidade de adquirir o EduTrilha).
  Primeiro lote (confirmado): Arapiraca, Rio Largo, Teotônio Vilela, Coruripe, União dos Palmares, Marechal
  Deodoro, Penedo, São Miguel dos Campos e Pilar. Coruripe está entre as redes com resultado a conferir: entra, e o parceiro diz isso.
  A expectativa é ampliar depois, em novos lotes: criar um parceiro leve precisa ser barato o bastante para isso.
- **R7. Teste antes de dar por pronto, sempre no gpt-4.1-mini.** Cada parceiro leve responde 5 perguntas do roteiro (uma por
  parte do Panorama), e a resposta bate com a tela (número, ano e link). Maceió responde 30. Bateria completa da IA, não.
- **R8. Regras de sempre.** O leitor é o gestor da rede. Sem ranking de escolas. Sem saldo em conta do PDDE (o repasse é o
  principal). Sem nome de pessoa física. Compras de educação entram; impostos um a um, só o link. Status nunca só por cor.

## Fora do escopo

- Produção (publicar bases e parceiros no servidor): depois, com ok.
- O parceiro do estado (Alagoas): continua como está nesta spec.
- Redes fora de Alagoas.

## Respostas (Thiago, 25/12/2026)

1. Murici e Palmeira: "o que for mais simples; tê-los grandes mas desatualizados não serve, melhor alinhar" (R5).
2. Primeiro lote: "está bom, mas minha expectativa é ampliar" (R6).
3. Coruripe: "ok" (R6).
