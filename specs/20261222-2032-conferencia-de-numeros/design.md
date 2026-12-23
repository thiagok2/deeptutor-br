# Design: conferência de números antes da resposta sair

## Overview
O loop do DeepTutor já tem dois ganchos que servem aqui, usados hoje por capacidades como `visualize`:
- **guardar a resposta até o fim da rodada** (`_capability_buffers_visible_output` → `defer_visible_output` em
  `loop_host.call_round`): o texto não vai ao gestor enquanto a rodada não for aceita;
- **recusar o fim uma vez** (`_capability_finish_instruction` → `check_finish` / `redirect_finish`): a rodada final é
  descartada, uma instrução entra no histórico e o modelo escreve de novo. O `python_scheduler` só permite um redirect
  por turno; um segundo vira `reject_finish`, por isso a conferência nunca pede um segundo.
- **trocar o texto final** (`_capability_final_text_override`): usado para pôr o aviso no fim (Requisito 3.3).

A conferência entra nesses três ganchos, no `pipeline.py`, ligada por `context.metadata["conferir_numeros"]`. Sem a
chave, nada muda (Requisito 5.2).

```
runtime do parceiro ── metadata["conferir_numeros"] = True (parceiro na lista, fora de grupo)
        │
pipeline ── guarda o material do turno: alma, bloco da busca, resumo das outras redes, resultado de cada ferramenta,
        │   pergunta e histórico
agent_loop ── rodada final guardada (sem streaming)
        │
check_finish ── conferir(resposta, material, rede) ──┬── tudo com fonte → solta a resposta
                                                     ├── sem fonte, 1ª vez → redirect com a lista (segunda chance)
                                                     └── sem fonte, 2ª vez → override: resposta + "Não achei na base: …"
```

## Components and Interfaces

### `deeptutor/edutrilha/conferencia/numeros.py` (novo, sem dependência do DeepTutor)
- `extrair(texto) -> list[Numero]`: `Numero(valor: Decimal, bruto: str, tipo: "reais"|"pct"|"decimal"|"milhar"|"posicao",
  escala: 1 | 1e6 | 1e9, frase: str)`. Ignora o que o Requisito 1.2 lista (regex por link markdown, URL, linha
  `Fonte:`, "Lei", "art.", "Meta", códigos de 7 ou 8 dígitos, anos, inteiros de 0 a 20 sem unidade).
- `indice(material: str) -> Indice`: os números do material, cada um com as linhas onde aparece (para o Requisito 2).
- `conferir(resposta, material, rede, redes_al) -> Resultado`: `Resultado(conferidos: int, sem_fonte: list[SemFonte])`,
  `SemFonte(bruto, frase, motivo: "nao_esta" | "outra_rede", rede_citada | None)`.
  - Igualdade por valor normalizado (`Decimal`, escala aplicada: "1,3 milhão" e "1,3 mi" viram 1.300.000).
  - Arredondamento (1.3): aceita se algum número do material, arredondado às casas do número da resposta, dá o mesmo valor.
  - Conta (1.4): aceita se for soma ou diferença de dois números da resposta já aceitos (resposta tem ~30 números:
    ~900 pares, barato).
  - Outra rede (2.1): a frase é cortada por ". " / quebra de linha; as redes citadas vêm de `busca._cita` (mesma regra
    de nome ambíguo). O número precisa estar numa linha do material que cite uma delas.
- `instrucao(resultado) -> str`: a mensagem da segunda chance, em português:
  "Estes números da sua resposta não estão nas fontes deste turno: 6,7 (frase: …). Reescreva a resposta: troque pelo
  número da base, tire o número ou diga que não encontrou. Não explique a troca."
- `aviso(resultado) -> str`: "Não achei na base: 6,7 (Craíbas). Confira antes de usar."

### `deeptutor/agents/loop/pipeline.py` (fork, poucas linhas, comentário "Fork EduTrilha")
- `self._material_do_turno: list[str]`, zerado no começo do `run`. Recebe: `context.persona_context`, o bloco de
  `_retrieve_kb_seed_block` (já inclui `kb_seed["extra"]`), a pergunta, o histórico (`context.conversation_history`)
  e o texto de cada resultado de `_execute_tool_call`.
- `_capability_buffers_visible_output`: devolve `True` se `metadata["conferir_numeros"]`.
- `_capability_finish_instruction`: se ligada e ainda não usou a segunda chance, roda `conferir`; com número sem fonte,
  marca a segunda chance e devolve `instrucao(...)`. Na segunda passada, guarda o resultado para o override.
- `_capability_final_text_override`: se a segunda passada ainda tem número sem fonte, devolve resposta + "\n\n" + `aviso`.
- Toda passada emite `stream.progress` com `trace_kind: "conferencia_numeros"` e
  `{conferidos, sem_fonte: [...], segunda_chance: bool}` (Requisito 4.1).
- Qualquer exceção na conferência: log e segue sem ela (Requisito 3.4).

### `deeptutor/services/partners/runtime.py`
- No mesmo bloco do `kb_seed`: se o parceiro está em `mapa["conferencia"]` e não é grupo, `metadata["conferir_numeros"] = True`.

### `deeptutor/edutrilha/gestor/mapa_parceiros_gestor.json`
- Nova chave `"conferencia": ["parceiro-do-gestor-maceio", "parceiro-do-gestor-murici",
  "parceiro-do-gestor-palmeira-dos-indios", "parceiro-do-gestor-alagoas"]`.

### `specs/20261220-1500-parceiros-gestor/rodar_perguntas.py`
- Guarda os eventos `conferencia_numeros` em `item["conferencia"]`; no fim da rodada imprime: respostas com número sem
  fonte antes da segunda chance, depois dela, e a lista.

### Como ficou na implementação (22/12)
- `numeros.py`: `extrair`, `indice`, `dono`, `conferir`, `instrucao`, `aviso` e a classe `Redes` (acha os 102 nomes;
  nome que é palavra comum só com maiúscula; apelido "Palmeira").
- **Dono do número** (troca a regra da "linha que cita a rede"): cada número da resposta ganha um dono, a rede mais
  perto antes dele na frase ("(Craíbas: 5,9)", "Flexeiras está à frente, com 108%"). Na base, o dono de cada ocorrência
  sai do parêntese aberto, da oração ou do começo da linha ("Satuba, comparada com Craíbas (...): Ideb 6,7" → Satuba).
  O número vale se, na base, tem o mesmo dono, ou está numa linha sem rede, ou é do estado (mediana, menor, maior), ou,
  quando o dono é a rede do parceiro, é de outra rede citada na resposta ("R$ 1.459 contra R$ 877"). Diferença menor
  que os dois números aceitos também vale ("0,2 ponto a favor"). Sem isso, um 6,7 de uma escola de Palmeira validava
  o 6,7 inventado para Craíbas.
- `turno.py` (`ConferenciaDoTurno`): o material é a lista de mensagens que o loop manda ao modelo (alma, histórico,
  busca, resultado das ferramentas), sem o que o modelo escreveu neste turno e sem a instrução da segunda chance.
  `agent_loop.py` chama `pipeline._comecar_conferencia` logo depois de montar as mensagens (uma linha do fork).
- Mapa: `"conferencia": {"modo": "corrigir", "parceiros": [...]}`. Só para teste local:
  `DEEPTUTOR_CONFERENCIA_MODO=registrar` (força o modo) e `DEEPTUTOR_CONFERENCIA_DUMP=<pasta>` (grava resposta,
  material e resultado de cada conferência, para ajustar a regra sem chamar o modelo).
- Caminho `DEEPTUTOR_CHAT_ENGINE=typescript-native` não tem a conferência (não é usado aqui).

## Decisões
- **Sem streaming na resposta do gestor.** O texto aparece inteiro, alguns segundos depois. Com gpt-4.1 a resposta leva
  3 a 9 s; a segunda chance soma uma rodada (cerca de 13 mil tokens de entrada) só quando há número sem fonte.
- **Uma segunda chance só**, pelo limite do próprio loop e pelo custo; depois, aviso visível em vez de esconder.
- **O número precisa estar no material do turno, não na base inteira.** Assim o parceiro só fala do que leu; um número
  certo que ele "lembrou" de outra conversa também volta para conferir.
- **Código da conferência fora do loop** (`deeptutor/edutrilha/conferencia/`), testável sozinho e reaproveitável nos
  parceiros de Português e Matemática.

## Riscos
- **Falso alarme** (número certo marcado como sem fonte): conta de mais de dois números, número escrito por extenso,
  unidade diferente ("R$ 13 mil" contra "R$ 13.082"). Custo: uma rodada a mais e, no pior caso, um aviso indevido.
  Medido na tarefa 6 (meta: no máximo 1 aviso indevido em 32 respostas).
- **Gestor esperando sem texto na tela.** Mitigado pelo status "pensando" que o chat já mostra.
- **Upstream mexer no loop.** Os ganchos usados já existem e são públicos para capacidades; o fork só lê a chave nova.

## Error Handling
Exceção em `extrair`/`conferir`: log com o partner_id, resposta solta sem conferência. Material vazio (falha na busca):
confere contra alma e pergunta; tudo o que não estiver ali volta como sem fonte.

## Testing Strategy
- `tests/multi_user/test_edutrilha_conferencia_numeros.py`:
  - extração: R$, mi/milhão/milhões, %, decimal, milhar, ordinal; ignora ano, link, Fonte, Lei, art., Meta, código Inep.
  - os dois erros da v5 com o material real daquele turno (montado a partir das fichas): 6,7 de Craíbas e R$ 13.082 de
    Major Isidoro saem como sem fonte (motivo `outra_rede`).
  - as respostas certas da v6 (ampla:14, ampla:8, ampla:9) com o material delas: zero sem fonte.
  - arredondamento 297,9 → 298; diferença 100 − 85,1 = 14,9.
- `tests/agents/chat/test_kb_seed_context.py`: com `conferir_numeros`, a rodada fica guardada;
  número sem fonte gera um redirect; a segunda passada com número sem fonte põe o aviso; sem a chave, streaming normal.
- As 32 perguntas com a conferência ligada, comparando com a v6 (28 certas, 4 parciais, 0 número inventado).
