# Tarefas: caderno de questões do banco nos anos leves

Status: aprovado pelo Thiago em 28/12/2026.

Regras desta rodada:
- Só o banco local; nada em produção nem commit sem ok.
- Sem chamada de API nova (D7); testes sem rede.
- O 5º e o 9º ficam como estão (P1). Nenhum arquivo do upstream alterado.
- Pontos de parada para você: tarefas 5 e 7.

## Bloco A: o núcleo

- [x] 1. Módulo puro `deeptutor/edutrilha/banco_questoes/leve.py` (D2, D3)
  - `habilidades_da_mensagem(mensagem, componente, numero_do_ano)`, `habilidades_da_quinzena(quinzena)` (vários códigos no
    campo), `nivel_da_mensagem(mensagem)` e `cotas(quantidade, nivel)`.
  - Testes: regex dos códigos (inclui EF15LP, EF35LP, EF69LP, EF67LP, EF89LP), filtro por componente, nível pedido e cotas
    (10 → 4/4/2, 8 → 3/3/2, 5 → 2/2/1; com nível, tudo nele) (P4), sem import de cliente de LLM (P7).
  - _Requirements: R2.1, R2.2, R3.1, R3.2 · Design: D2, D3_
  - Feito 28/12: `banco_questoes/leve.py` e `tests/multi_user/test_edutrilha_caderno_leve.py` (8 testes). MT da Tutor = MA no
    código BNCC. Cotas pelo maior resto (4 → 2/1/1, em vez de 2/2/0).

- [x] 2. `montar_leve` em `banco_questoes/pedido.py` (D4)
  - Por nível da cota: `repositorio.candidatas` das habilidades escolhidas e `_distribuir`; completar com as quinzenas
    vizinhas só quando a escolha veio da quinzena; nunca muda de nível; `_garantir_figuras` no nível; `cadernos.criar`.
  - Ordem do caderno: nível 1, 2, 3, revezando as habilidades.
  - Testes com repositório falso: P3 (ano, componente, habilidades, sem semente ou texto repetido), P5 (código citado),
    completar com vizinhas, falta dita no bloco.
  - _Requirements: R1.1, R1.2, R2.3, R4.2 · Design: D4_
  - Feito 28/12: `pedido.escolher_leve` (escolha + resumo para o bloco; o texto é a tarefa 3). 6 testes com repositório falso
    (cotas e ordem, vizinhas sem mudar de nível, código citado e falta, nível pedido, figura, sem habilidade).
    Desvio do D4.4: `_garantir_figuras` não é usado nos anos leves, porque completa com outros descritores e põe até 6
    figuras (furaria P5 e as cotas); no lugar, no máximo uma troca por nível, por questão com figura da mesma habilidade e
    nível.

- [x] 3. Bloco e folhas (D5)
  - Texto do bloco leve (habilidade, quinzena N ou pedida, níveis por nome e quantidade, vizinhas usadas, falta).
  - `cadernos.folhas(..., nome_do_nivel=None)`; ramo leve passa os nomes; `folhas_do_banco` usa o nome quando a questão é
    de ano leve.
  - Testes: P6 (folha leve com nome do nível; folha do 9º igual à de hoje).
  - _Requirements: R3.3, R4.1, R4.3 · Design: D5_
  - Feito 28/12: `pedido.montar_leve` e `_texto_do_bloco_leve` (habilidade e quinzena, vizinhas, níveis por nome e quantidade,
    falta sem mudar de nível nem de habilidade). Mudança no D5: em vez do parâmetro `nome_do_nivel`, `cadernos.folhas` escolhe
    o rótulo pelo ano da questão (`_rotulo_do_nivel`); assim a impressão pelos ids e o `montar_caderno` da ferramenta também
    mostram o nome nos anos leves, e o 5º e o 9º seguem com "nível N". 4 testes (P6, 9º igual, bloco, bloco vazio).

- [x] 4. Ramo em `bloco_do_pedido` (D1)
  - Turma leve + componente sem estação → `montar_leve`; estação → caminho atual; conteúdo ou sem turma → `""`.
  - Habilidade da quinzena com `inicio_do_ano_letivo(turma_id)` e `indice_da_quinzena`, como o cartão da Home.
  - Testes: P1 (bloco do 5º/9º igual, byte a byte, com banco falso), P2 (sem componente, 1º/2º, mensagem que não é pedido).
  - Rodar os testes atuais: pedido, questões na sessão, quinzena, especialistas por ano, banco de questões.
  - _Requirements: R1.1, R1.3, R1.4, R5 · Design: D1, D7_
  - Feito 28/12: `bloco_do_pedido` chama `_bloco_leve` quando não há estação; o caminho com estação não mudou. `_bloco_leve`
    só segue com turma leve + componente MT/LP, testa essas condições antes do classificador (`e_pedido_de_material`), usa o
    cache de 10 min e a quinzena da vez (início do ano letivo ou 1º de fevereiro). 3 testes (ramo leve, P2, P1 com os mesmos
    argumentos de `montar`). Testes `edutrilha` da pasta multi_user: 658 passaram.

- [x] 5. **Parada:** você vê um caderno de exemplo.
  - Gerar localmente (script curto, sem modelo) os cadernos de "faça 8 questões" (7º MT, quinzena da vez) e "8 questões
    para quem precisa de apoio sobre EF04LP03" (4º LP) e mostrar as folhas.
  - Feito 28/12: os dois exemplos saíram certos (7º MT: 8 de 8, 3/3/2; 4º LP: 3 de 8, aviso de falta). Varredura
    das 200 quinzenas (5 anos × 2 componentes × 20, "faça 10 questões"): nenhuma falta, repetição, questão fora da
    habilidade ou nível fora de ordem; vizinhas em 163; figura em 29 (só MT leve tem figura, 35 habilidades).
    Corrigido o plural do bloco ("das habilidades", "questões").

## Bloco B: o parceiro

- [x] 6. Alma dos parceiros leves (D6)
  - Linha nova no início de "Banco de questões" em `especialistas/almas/_modelo_leve.md`; regenerar as 10 almas leves
    (`scripts/montar_alma.py`) e publicar só no local.
  - Teste: as 10 almas geradas contêm a linha; as do 5º e do 9º não mudam.
  - Feito 28/12: `montar_alma.py` mudou só as 10 leves (+2 linhas cada); 5º e 9º iguais. Publicadas no local
    (`data/partners/<id>/.../SOUL.md`, iguais à gerada do "# Alma" em diante); antigas em `build/almas-antes/local-20261228/`.
    Para produção, `publicar_almas.py` (spec 1700) só tem o 9º no mapa: acrescentar os 10 leves na tarefa 8.
  - _Requirements: R4.1 · Design: D6_

- [x] 7. **Parada:** conferência na tela (local), com backend reiniciado.
  - Professor de 7º ano, MT: "faça 8 questões" e "8 questões para quem precisa de apoio sobre EF07MA13"; professor de 4º
    ano, LP: um pedido sem quantidade. Conferir: folhas coladas como vieram, `[ID]`, nomes dos níveis, impressão.
  - O teste com o modelo do parceiro é uma conversa por pedido (3 a 4 no total), no modelo que o parceiro já usa.
  - _Requirements: R1, R3, R4_
  - 28/12: sem turmas de 7º e 4º no banco local para entrar como professor; o usuário aceitou sem a conferência na
    tela (vai pedir ao EduTrilha um seeder). Fica valendo a conferência dos exemplos da tarefa 5 e os testes.

## Fechamento

- [ ] 8. Commit (com ok). Produção: deploy (push em `develop` + reinício pelo Coolify, que o workflow não faz) e
  publicação das 10 almas leves (`specs/20261227-1700-especialistas-por-ano/scripts/publicar_almas.py`), só com ok.
  - _Requirements: R5_
  - 28/12: commit 69fbb5a15 e push em `develop`. Deploy e almas em produção ficam com a outra janela.

## Status

- 28/12: requisitos, design e tarefas aprovados; tarefas 1–7 feitas (7 aceita sem tela); próxima 8 (commit e produção, com ok).
