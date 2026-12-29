# Design: caderno de questões do banco nos anos leves

Status: aprovado pelo Thiago em 28/12/2026.

## Visão geral

O caminho do 5º e do 9º fica como está. Ao lado dele, entra um ramo para a turma de ano leve com componente escolhido: o
servidor monta o caderno do banco antes da resposta e o põe no contexto, com o mesmo bloco `[CADERNO PRONTO DO BANCO DE
QUESTÕES]` (texto ajustado: sem "estação", com a habilidade e os níveis do ano leve). O parceiro leve só cola as folhas,
como o do 5º e do 9º. A ferramenta `banco_questoes` continua disponível para quando não houver caderno.

```
ligacao.texto_do_contexto
  └─ pedido.bloco_do_pedido(selecao, ficha, mensagem)
       ├─ tem estação (5º, 9º) ........ montar(...)        ← sem mudança
       └─ turma leve + componente ...... montar_leve(...)  ← novo (D1)
```

## Decisões

### D1. Onde entra o ramo

`bloco_do_pedido` hoje sai cedo quando `not selecao.tem_estacao`. Passa a:
1. pedido de material (`e_pedido_de_material`, o mesmo reconhecimento de hoje) e `selecao.turma_id` e `selecao.componente`
   presentes;
2. se `selecao.tem_estacao`: caminho atual;
3. senão, se `tipo_do_ano(turma.ano_escolar) == "leve"`: `montar_leve(...)`;
4. senão (conteúdo, 1º e 2º, ou turma não achada): `""`, como hoje.

O cache `_recentes` (mesmo pedido em 10 min devolve o mesmo caderno) vale para os dois ramos, com a chave já existente
(`faixa` vazia no ramo leve).

### D2. Habilidades (R2)

Novo módulo puro `banco_questoes/leve.py` (sem banco, testável):
- `habilidades_da_mensagem(mensagem, componente, numero_do_ano)`: códigos BNCC citados, regex
  `EF\d{2}(MA|LP)\d{2}` e os de bloco (`EF15LP..`, `EF35LP..`, `EF69LP..`, `EF67LP..`, `EF89LP..`), filtrados pelo
  componente. Mantém a ordem da mensagem; no máximo 5.
- Sem código na mensagem: a habilidade da quinzena da vez (`quinzena.modelo.da_vez`, com `indice_da_quinzena` e
  `contexto.turma.inicio_do_ano_letivo(turma_id)`, como o cartão da Home), e, para completar (R2.3), as das quinzenas
  anterior e seguinte. Cada quinzena dá o código da habilidade (`quinzena["habilidade"]`, até o primeiro ponto).
- Uma habilidade da quinzena pode ter mais de um código no texto (ex.: "EF06MA03 e EF06MA04"); vale o mesmo regex sobre o
  campo.

### D3. Níveis (R3)

- `nivel_da_mensagem(mensagem)`: "apoio" (precisa de apoio, dificuldade, mais fáceis, básico), "avancando" (avançando,
  avançados, mais difíceis, desafio) ou `None`. "No caminho" e "intermediário" dão "caminho".
- Sem nível pedido: divisão `3/3/2` da meta, proporcional à quantidade, pelo maior resto (`cotas(q)`; ex.: 10 → 4/4/2,
  8 → 3/3/2, 5 → 2/2/1, 4 → 2/1/1; com 3 ou mais, os três níveis aparecem). Com nível pedido: todas desse nível.
  (Ajuste da tarefa 1: com `round`, 4 questões davam 2/2/0.)
- O caderno sai em ordem de nível (1, 2, 3), e, dentro do nível, revezando as habilidades.

### D4. Escolha das questões (R1, R2.3)

`montar_leve` usa `repositorio.candidatas` (uma ida ao banco por nível, como hoje):
1. para cada nível da cota: candidatas das habilidades escolhidas (as da mensagem, ou a da quinzena da vez), menos usadas
   primeiro; `_distribuir` (o mesmo revezamento sem semente nem texto repetido);
2. faltou num nível: completa com as habilidades das quinzenas vizinhas, no mesmo nível (só quando a habilidade veio da
   quinzena, nunca quando o professor citou o código);
3. nunca troca de nível para completar; o que faltar, o bloco diz (R4.2);
4. figuras: `_garantir_figuras` com o nível da cota (sem subir), como hoje.
5. registro: `cadernos.criar(professor_id, título, ids, turma_id)`, como hoje.

### D5. Texto do bloco e das folhas (R3.3, R4)

- O bloco leve reaproveita as regras 0 a 3 do bloco atual, trocando "nível da estação da turma (níveis a–b)" por
  "habilidade(s) X (quinzena N, ou pedida pelo professor), níveis: Precisa de apoio k, No caminho k, Avançando k".
  Quando completou com quinzena vizinha, diz qual. Quando faltou, diz "o banco trouxe k de n; não mudei de nível".
- `cadernos.folhas` ganha o parâmetro opcional `nome_do_nivel: Callable[[int], str] | None`; no ramo leve, passa
  `NOMES_DOS_NIVEIS` (via `NUMERO_DO_NIVEL` invertido). Sem o parâmetro, a folha sai como hoje ("nível 5").
- `folhas_do_banco` (impressão pelos ids) já não depende do ano; usa o mesmo nome quando a questão é de ano leve
  (`tipo_do_ano(q.ano_avaliado) == "leve"`).

### D6. Alma dos parceiros leves

O bloco `_modelo_leve.md` ganha uma linha no início de "Banco de questões": "Se o contexto traz `[CADERNO PRONTO DO BANCO
DE QUESTÕES]`, entregue esse caderno: uma frase de abertura e as duas folhas exatamente como vieram; não pergunte nada
antes. Sem caderno, use a ferramenta como abaixo." Republicar as 10 almas leves (`montar_alma.py` + publicação local; em
produção só com ok, `scripts/publicar_almas.py`).

### D7. Sem custo novo

O único chamado ao modelo é o que `e_pedido_de_material` já faz hoje no 5º e no 9º (classificador curto), que passa a
rodar também nos pedidos dos anos leves (só quando há componente escolhido). Nenhuma escrita além do registro do caderno.

## Propriedades de correção

- P1. Turma de 5º ou 9º com estação: o bloco é igual ao de hoje, byte a byte (teste com um banco falso).
- P2. Turma leve sem componente, turma de 1º/2º, ou mensagem que não é pedido de material: nenhum caderno.
- P3. Toda questão do caderno leve é do ano e do componente da turma, de uma das habilidades escolhidas (ou vizinhas,
  quando a escolha veio da quinzena), sem duas de mesma semente ou texto.
- P4. Sem nível pedido, as cotas são as de `cotas(q)` quando o banco tem questões; com nível pedido, todas desse nível.
- P5. Código citado na mensagem: nenhuma questão de outra habilidade.
- P6. As folhas do ramo leve mostram "Precisa de apoio", "No caminho" ou "Avançando", nunca "nível 1/2/3".
- P7. Nenhum import de cliente de LLM em `leve.py`.

## Erros

- Falha do banco: `bloco_do_pedido` já devolve `""` e registra aviso; o parceiro segue com a ferramenta (falha aberta).
- Quinzena sem dados ou sem início do ano letivo: `inicio_padrao` (1º de fevereiro), como no cartão da Home.

## Testes

- `tests/multi_user/test_edutrilha_caderno_leve.py`: `habilidades_da_mensagem`, `nivel_da_mensagem`, `cotas` (P4),
  escolha com repositório falso (P3, P5, completar com vizinhas), bloco do 5º/9º inalterado (P1), sem caderno (P2), folhas
  com nome do nível (P6), P7.
- Rodar também os testes atuais de pedido, questões na sessão, quinzena e especialistas por ano.
- Conferência local na tela: um professor de 7º ano, MT, pede "faça 8 questões" e "8 questões para quem precisa de apoio
  sobre EF07MA13".
