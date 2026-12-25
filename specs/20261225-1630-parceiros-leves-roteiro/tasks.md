# Tarefas: parceiros leves no roteiro da tela

Status (25/12/2026): etapas 1 a 4 feitas no local (11 parceiros leves); etapa 5 (Maceió) aguarda o ok da lista da tarefa 13.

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
13. [ ] Lista dos arquivos que ficam e saem da base `maceio` (mostrar ao Thiago antes de tirar da busca).
14. [ ] Regerar e conferir os que ficam; alma de Maceió; `modelo` por parceiro no manifesto.
15. [ ] 30 perguntas em lotes de 10; parar se o primeiro lote passar de 2 erros.

## Depois, com ok
- Commit, push, publicar bases e parceiros em produção.
