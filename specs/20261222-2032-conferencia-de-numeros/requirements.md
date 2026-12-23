# Requirements: conferência de números antes da resposta sair (22/12/2026)

## Introduction
A base compilada do gestor garante que o número certo existe; não garante que o parceiro o use. Na rodada v5 das 32
perguntas (gpt-4.1), duas respostas trouxeram número que não veio da base: Craíbas com Ideb 6,7 (é o de Satuba; a ficha
de Craíbas não chegou na busca) e "Major Isidoro gastou R$ 13.082" (é o gasto de Maceió, com o nome de outra rede).
Thiago: "ter a base de KB era meu trunfo para ele não errar".

Esta feature confere, antes de a resposta chegar ao gestor, se cada número da resposta está no material que o parceiro
recebeu no turno. Número sem fonte volta para o modelo corrigir uma vez; se continuar sem fonte, a resposta sai com o
aviso. A conferência também vira medida automática dos testes.

Escopo: os 4 parceiros do gestor (Maceió, Murici, Palmeira dos Índios, rede estadual de Alagoas), fora de conversa em
grupo. Desenhada para ser ligada depois nos parceiros de Português e Matemática pela mesma chave.

## Glossary
- **Material do turno:** tudo o que o modelo leu no turno: a alma (com o bloco de números da rede), os trechos da busca
  automática, o resumo das outras redes citadas, o resultado de cada ferramenta chamada no turno (busca na base etc.),
  a pergunta e as mensagens anteriores da conversa.
- **Número conferível:** valor em reais (R$ 13.082; R$ 61,7 mi), percentual (85%; 26,8%), decimal (6,1), inteiro com
  separador de milhar (14.873) e posição (63º; 12ª).
- **Número sem fonte:** número conferível da resposta que não está no material do turno, nem é conta simples (soma ou
  diferença) de dois números da própria resposta que têm fonte.
- **Número de outra rede sem fonte:** número numa frase que cita outra rede de Alagoas e que, no material, não aparece
  em nenhuma linha que cite uma das redes daquela frase.
- **Segunda chance:** uma rodada a mais do modelo com a lista dos números sem fonte e a ordem de corrigir ou dizer que
  não encontrou.

## Requirements

### Requisito 1: conferir cada número da resposta
**User Story:** Como gestor, eu quero que todo número da resposta venha da base, para decidir sem medo de número inventado.
1. QUANDO o parceiro do gestor terminar uma resposta, ENTÃO o sistema SHALL extrair os números conferíveis e procurar
   cada um no material do turno.
2. O sistema SHALL ignorar: anos (1990 a 2040), números dentro de link, a linha "Fonte:", número de lei, artigo, meta
   ("Meta 7", "art. 34", "Lei 15.388/2026"), código Inep ou IBGE e inteiros de 0 a 20 sem unidade.
3. O sistema SHALL aceitar o mesmo valor escrito de outro jeito: "R$ 1,3 milhão" = "R$ 1,3 mi"; "61,7 milhões" = "61,7 mi";
   e o arredondamento de um número do material para menos casas (297,9 → 298).
4. O sistema SHALL aceitar a soma ou a diferença de dois números da própria resposta que têm fonte (100% − 85,1% = 14,9 pontos).

### Requisito 2: número de outra rede preso ao nome dela
**User Story:** Como gestor, eu quero que o número de outra rede seja mesmo daquela rede, para a comparação não me enganar.
1. QUANDO uma frase da resposta citar uma rede de Alagoas diferente da rede do parceiro, ENTÃO cada número da frase SHALL
   aparecer, no material, numa linha que cite uma das redes daquela frase (inclusive a rede do parceiro).
2. QUANDO não aparecer, ENTÃO o número SHALL contar como sem fonte.
   (Pega os dois erros da v5: 6,7 só aparece na linha de Satuba; R$ 13.082 só nas linhas de Maceió.)

### Requisito 3: a resposta só chega depois da conferência
1. ENQUANTO a conferência estiver ligada, a resposta final SHALL chegar inteira ao gestor depois de conferida, sem ir
   aparecendo aos pedaços. O status "pensando" continua visível.
2. QUANDO houver número sem fonte, ENTÃO o sistema SHALL dar uma segunda chance ao modelo, com a lista dos números e a
   ordem: tirar o número, trocá-lo pelo da base ou dizer que não encontrou.
3. QUANDO a segunda chance ainda tiver número sem fonte, ENTÃO a resposta SHALL sair com um aviso curto no fim:
   "Não achei na base: 6,7 (Craíbas). Confira antes de usar." Nunca uma terceira rodada.
4. QUANDO a conferência falhar por erro de código, ENTÃO a resposta SHALL sair como sairia sem ela, e o erro SHALL ir ao log.

### Requisito 4: registro e medida
1. O sistema SHALL registrar no histórico do turno (evento de trace) os números conferidos, os sem fonte e se houve
   segunda chance.
2. O `rodar_perguntas.py` SHALL guardar esse registro e mostrar, por rodada, quantas respostas tiveram número sem fonte
   antes e depois da segunda chance.

### Requisito 5: onde vale
1. A conferência SHALL ligar só para os parceiros listados (`mapa_parceiros_gestor.json`, chave `conferencia`), fora de
   conversa em grupo.
2. Sem a chave, o DeepTutor SHALL funcionar como no upstream (streaming e resposta sem mudança).

## Fora do escopo
- Conferir texto sem número (nome de escola, de programa, de tela do Observatório). Links já são conferidos em teste.
- Conferir conta mais longa que soma ou diferença de dois números (média, razão, projeção): conta assim vira número sem
  fonte, e a segunda chance pede para mostrar de onde veio.
- Ligar nos parceiros de Português e Matemática: feature própria depois dos testes severos deles.
