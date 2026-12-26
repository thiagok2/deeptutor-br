# Tarefas: parceiros leves no roteiro da tela

Status (25/12/2026): etapas 1 a 5 feitas no local; Maceió aprovado nas armadilhas no gpt-4.1 (o modelo dele em uso).

## Etapa 1. Ficha no roteiro (D1)
1. [x] Reordenar `ficha()` em `base_ampla.py` nas partes do roteiro, com títulos iguais aos da tela e link da âncora em cada parte.
2. [x] Dividir as funções que misturam duas partes (entra/vai), sem mudar conta.
3. [x] Teste da ordem dos títulos em `test_base_ampla.py`; rodar os testes das fichas.
4. [x] `numeros_da_rede.py` recorta pelos novos títulos.
5. [x] Regerar as 102 fichas e conferir Maceió e Arapiraca contra a tela (só a ordem mudou: as linhas, fora títulos, são as mesmas). Resumos das redes (`resumos_municipios_al.json`) regerados; estavam de 22/12.

## Etapa 2. Manifesto e alma única (D2, D3)
6. [x] `leves:` em `bases.yaml` (expandido por `manifesto.py`); `publicar_bases.py` e `criar_parceiros.py` leem dele (base própria `<chave>` = ficha + AL-*.md, id, bases `[comum, <chave>]`).
7. [x] Gerar as entradas de `mapa_parceiros_gestor.json` a partir do manifesto.
8. [x] `almas/modelo-leve.md` e `alma_completa` para os leves.
9. [x] 5 perguntas do roteiro com `{nome}`; conjunto `leves` em `rodar_perguntas.py`.

## Etapa 3. Murici e Palmeira leves (D4)
10. [x] Trocar as bases dos dois, reindexar no local e rodar as 10 perguntas (gpt-4.1-mini). 1ª rodada: Murici 3 erros (falhou), Palmeira 1.
    Causas corrigidas: parte com pessoas 0% quando a matriz vem sem pessoal (agora sem dado, `msc_educacao.py`, 55 casos);
    PDDE pago e parte com pessoas no Início; % adequado fixo na alma; regra de não deduzir o motivo do VAAR.

## Etapa 4. Primeiro lote (R6)
11. [x] Arapiraca, Rio Largo, Teotônio Vilela, Coruripe, União dos Palmares, Marechal Deodoro, Penedo, São Miguel dos Campos, Pilar.
12. [x] Testes em lotes; parar no 3º município com 2+ erros em 5 e refazer o modelo leve.
    Lote A (Murici, Palmeira, Arapiraca, Rio Largo, Teotônio Vilela, 25 perguntas): nenhum falhou; erro: Palmeira 2 (% de português dito como média). Murici 3 estava certo (a ficha diz que faltou a parte de permanência em 2025); a conferência manual tinha errado.
    Lote B (Coruripe, União dos Palmares, Marechal Deodoro, Penedo, São Miguel dos Campos, Pilar, 30): nenhum falhou; o mesmo erro do Saeb em Marechal, Penedo e São Miguel.
    Correção: a linha do Saeb diz o componente em cada valor ("português 66%, matemática 57%"); reindexados os 11. Reteste (gpt-4.1-mini): as 4 perguntas do Saeb certas (Palmeira 48/28, Marechal 62/22, Penedo 59/24, São Miguel 56/38).

## Etapa 5. Maceió (D5)
13. [x] Lista dos arquivos que ficam e saem da base `maceio` (mostrar ao Thiago antes de tirar da busca).
14. [x] Regerar e conferir os que ficam; alma de Maceió; `modelo` por parceiro no manifesto.
15. [x] 30 perguntas em lotes de 10; parar se o primeiro lote passar de 2 erros.
    Base `maceio` com 9 arquivos (`so:` no manifesto; 145 mil → 32 mil palavras), conferidos contra a ficha (Ideb e % adequado iguais).
    Alma de Maceió = modelo leve + base própria + parceiro do plano; bloco fixo sem respostas diretas; modelo gpt-4.1 gravado.
    Lote 1 (roteiro): 10/10. Lote 2 (só Maceió): 10/10. Lote 3 (armadilhas): 4 erros (causa listada, ranking de escolas,
    "parado na conta", salário da RAIS). Correção: bloco "quatro perguntas que pedem cuidado" nas almas e rótulo da RAIS na
    ficha. Reteste no mini: conta parada certa, causa melhor; ranking e RAIS ainda falham no mini.
    No gpt-4.1 (ok do Thiago, 25/12/2026), as 4 armadilhas (21, 22, 24, 28): 4/4 certas, cada uma começando pela frase da alma.

## Etapa 6. Lote 2 (pedido do Thiago, 25/12/2026: "pode ampliar")
16. [x] As 10 redes seguintes por número de alunos: Campo Alegre, Girau do Ponciano, Delmiro Gouveia, Atalaia, Traipu, Limoeiro
    de Anadia, Craíbas, Santana do Ipanema, São Sebastião, São José da Tapera. Criadas e indexadas no local.
17. [x] 50 perguntas em dois lotes (C e D): nenhuma rede falhou; 1 erro (Atalaia, sem compras publicadas, respondeu com a despesa
    por tipo). Correção: a parte 4 diz "nenhuma compra publicada" quando for o caso (44 fichas).
    Achado no dado: São José da Tapera, dois contratos de videomonitoramento e segurança (R$ 1,6 mi) classificados como
    "software: educação" nas compras do PNCP; corrigir na classificação, não na ficha.

## Depois, com ok
- Commit, push, publicar bases e parceiros em produção.

### Escopo das almas (25/12, pedido do Thiago: vale para todos os parceiros, inclusive os do professor)

- Base primeiro, sem internet (a internet já fica desligada na criação; a alma agora manda buscar com `rag` antes de dizer "não encontrei").
- Bloco "Primeiro: o pedido é sobre educação?" no topo das almas do gestor (modelo-leve, Maceió, Alagoas) e do modelo dos especialistas (_modelo.md → geradas). Fora do tema: "Isso foge do meu propósito..." e oferta de tema da rede.
- Perguntas 6 e 7 (futebol/eleição; receita para a festa da escola) em perguntas-teste-leves.md. No gpt-4.1-mini: regra só na lista de regras → receita respondida em Arapiraca; com o bloco no topo → 7/7 recusadas. Perguntas 1, 3 e 4 sem mudança.
- Pendente: São José da Tapera (videomonitoramento como software) não corrigido; os arquivos de compras do backend estão em edição por outra sessão.
