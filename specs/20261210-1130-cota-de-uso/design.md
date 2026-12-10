# Design Document: cota de uso do professor

> Versão 1 (10/12/2026), rascunho para aprovação. Nada foi alterado no código.

## 1. Visão geral

A cota é uma regra do fork que **lê** o registro de uso que o upstream já
mantém e **barra** a mensagem no ponto em que a política docente já é aplicada.
Quase tudo é código novo do fork; o upstream recebe pouquíssimas ligações.

```
 mensagem do professor
        │
        ▼
 apply_learning_policy  ──(1 linha nova)──►  cota.verificar()   ← barra antes do modelo
        │                                          │ lê
        ▼                                          ▼
   modelo responde ─► registro de uso (usage.sqlite3, já existe) ◄── medicao.uso_desde(t)
                                                   ▲
 medidor na tela ◄── GET /api/edutrilha/cota ──────┘   (mesmo cálculo)
 tela da equipe  ◄── GET /api/edutrilha/cota/equipe
```

Princípio: **uma única função calcula o estado** (`regras.estado`), usada pelo
bloqueio, pelo medidor e pela tela da equipe. Não há três cálculos que possam
divergir.

## 2. Onde mora cada coisa (e o custo no próximo sync)

| Peça | Local | Tipo | Custo no sync |
|---|---|---|---|
| Regras puras, medição, configuração, estado | `deeptutor/edutrilha/cota/` | módulo do fork | nenhum |
| Rotas `/api/edutrilha/cota*` | `deeptutor/edutrilha/cota/api.py` + manifesto `deeptutor/modules/manifests/edutrilha.json` | arquivo novo (ponto de extensão: catálogo de módulos) | nenhum |
| Bloqueio antes do turno | 1 linha em `deeptutor/multi_user/learning_access.py` (`apply_learning_policy`) | ligação | baixo, com teste |
| Cobertura de rotas que gastam IA | teste que lista as rotas e falha se alguma não passar pelo bloqueio | teste | nenhum |
| Medidor, aviso, caixa desativada | `web/features/edutrilha/cota/` + 1 linha no `ChatComposer.tsx` | módulo do fork + ligação | baixo, com teste |
| Tela da equipe | `web/features/edutrilha/equipe/` + rota nova `web/app/(utility)/equipe/page.tsx` + 1 item de menu | arquivos novos + ligação | baixo |
| Textos | `web/overlays/pt-BR.json` | overlay | nenhum |

Cada ligação entra em `specs/docs/como-estender-o-fork.md` com um teste que
falha se um sync a apagar. Contratos e `router_index.json` são regerados pelos
scripts, não à mão.

## 3. Medida

**Fonte:** `usage.sqlite3` de cada conta (tabela `llm_calls`: instante, origem,
tokens de entrada, saída, leitura de cache). Já cobre chat, painéis, criar e
capacidades, porque o registro é feito na camada de chamada ao modelo.

**Unidade interna:** a *unidade de uso* (UU), só para o servidor:

```
UU = entrada_sem_cache × 1  +  entrada_do_cache × 0,1  +  saída × 4
```

Os pesos acompanham a proporção de preço de mercado e ficam na configuração
(`pesos`). A tela nunca mostra UU: mostra porcentagem e perguntas estimadas.

**Perguntas estimadas** = `restante_UU ÷ média_UU_das_últimas_20_respostas`
(com média inicial de exemplo quando o professor é novo). É uma estimativa e a
tela diz "umas".

**Lacuna no registro:** se uma chamada vier sem tokens, usa-se a estimativa por
caracteres que o upstream já tem (`usage_estimation`); nunca zero (Req. 2.4).

**Zerar sem apagar:** o consumo não é apagado do registro (continua valendo
para as estatísticas). O estado da cota guarda `zerado_janela_em` e
`zerado_semana_em`; o uso conta só o que veio **depois** do maior entre o
início do período e a zeragem.

## 4. Estado e configuração

**Configuração** (`data/user/settings/cota.json`, lida a cada verificação com
cache de 30 s; o arquivo mora no volume, como `auth.json`):

```json
{
  "versao": 1,
  "ativa": true,
  "fuso": "America/Maceio",
  "janela_horas": 5,
  "semana_comeca": "segunda",
  "pesos": {"entrada": 1.0, "cache": 0.1, "saida": 4.0},
  "por_mensagem_max_uu": 60000,
  "perfis": {
    "padrao": {"janela_uu": 400000, "semana_uu": 3000000}
  },
  "perfil_por_funcao": {"DOCENTE": "padrao", "GESTOR_ESCOLAR": "padrao", "GESTOR_REDE": "padrao"}
}
```

Os números são **de exemplo, largos**. Eles só são fixados depois de medir uma
semana real (Pergunta 3). `ativa: false` desliga tudo e é o plano de recuo.

**Estado por conta** (`<raiz do usuário>/edutrilha/cota.json`, escrita atômica
com trava de arquivo):

```json
{"versao": 1, "janela_inicio": 1765371000.0,
 "zerado_janela_em": null, "zerado_semana_em": null,
 "extra": {"ate": null, "janela_uu": 0, "semana_uu": 0},
 "avisou": {"janela": null, "semana": null}}
```

JSON porque é o nosso armazenamento de objetos (decisão de 10/12/2026): fácil
de ler, de copiar e de migrar depois para o banco do EduTrilha.

## 5. Regras (função pura, a parte mais testada)

`estado(agora, uso_janela, uso_semana, estado_conta, config, funcao) → Estado`

- **Semana:** começa na segunda 00:00 no fuso configurado; `renova_em` = próxima segunda 00:00. (Pergunta 2.)
- **Janela:** se não há janela ou `agora ≥ janela_inicio + horas`, a próxima mensagem **abre** uma; `renova_em = janela_inicio + horas`. (Pergunta 1.)
- **Limite efetivo** = limite do perfil + `extra` enquanto `agora < extra.ate`.
- **Bloqueado** quando `uso_janela ≥ limite_janela` ou `uso_semana ≥ limite_semana`; `motivo` é o que renova **mais tarde** entre os estourados (o professor só volta quando os dois liberam).
- **Resposta em andamento termina** (Req. 3.2): a verificação é só no início do turno; o excesso de uma resposta entra no uso e bloqueia a seguinte.
- **Por mensagem:** estimativa do que a mensagem vai pesar (conversa atual + anexos, em UU de entrada) acima de `por_mensagem_max_uu` recusa com orientação ("o anexo é grande; envie um trecho").
- Administrador e conta sem perfil de cota: `Estado.livre = true`.

## 6. Bloqueio

**Ponto único:** `apply_learning_policy` (upstream) já é o gargalo de todo turno
de conta com política docente (chat, painéis do Edu, modos). Entra uma linha:

```python
from deeptutor.edutrilha.cota import verificar_turno
verificar_turno(payload)   # levanta PermissionError com texto amigável
```

O `PermissionError` já vira mensagem na tela (`request_preparer`). O texto traz
qual limite e quando renova; a tela também consulta o medidor, então a caixa já
está desativada antes de o professor tentar.

**Rede de segurança:** o Requisito 5.3 exige que nenhuma rota que gasta IA
fique de fora. A Fase 0 mapeia as entradas de chamada ao modelo (Co-Writer,
leitura, quizzes, vídeo, áudio). Para as que **não** passam por
`apply_learning_policy`, escolhe-se: (a) o professor não alcança a rota (já
bloqueada por `allowed_surfaces`), ou (b) a rota chama `verificar_turno`.
Um teste percorre as rotas e falha para uma nova rota não classificada. Se
existir um ponto único na camada de chamada ao modelo (`usage_frame`), ele vira
a segunda trava; isso se decide na Fase 0 com o código na mão.

## 7. API

| Rota | Quem | O que faz |
|---|---|---|
| `GET /api/edutrilha/cota` | qualquer logado | estado da própria conta: limites em %, restante em perguntas, renovações, consumo da última resposta, avisos pendentes |
| `GET /api/edutrilha/cota/equipe` | admin, gestor de rede, gestor escolar | lista de professores com os dois usos, última atividade, bloqueado ou não; filtro por escola (gestor escolar) vem da Ficha |
| `POST /api/edutrilha/cota/{id}/zerar` | idem | corpo `{alvo: "janela"|"semana"|"ambas"}`; confirma no servidor; registra |
| `POST /api/edutrilha/cota/{id}/extra` | admin | `{janela_uu, semana_uu, ate}` |
| `GET /api/edutrilha/cota/historico` | admin | zeragens e extras |

Permissão **no servidor**: função da conta vem do EduTrilha a cada login
(`edutrilha_role`); a escola do gestor escolar vem da Ficha. Sem a Ficha, só o
administrador passa. Zerar e extra gravam no log de auditoria que o
multiusuário já tem (`multi_user/audit.py`).

## 8. Tela do professor

`MedidorDeCota` (fork), ao lado do medidor de contexto, no `ChatComposer`:

```
 ◔ 38% da janela · 12% da semana          [ ? ]
```

Aberto:

```
 Janela de 5 horas        ███████░░░░░░░  38%   umas 45 perguntas · renova às 15h20
 Semana                   █░░░░░░░░░░░░░  12%   umas 310 perguntas · renova segunda, 0h
 Última resposta usou 2% da janela.
 O que pesa mais: anexos grandes e conversas muito longas. Conversa nova gasta menos.
```

- 80%: cor de alerta e uma frase única. 100%: caixa desativada com o motivo e
  a hora; o histórico continua legível.
- Atualiza ao fim de cada resposta e a cada 60 s com a aba visível. Status
  desconhecido não dispara nada que gaste (mesma regra da home guiada).
- O medidor de contexto (a %) continua sendo da conversa; o da cota é da conta.
  Para não confundir, o rótulo do medidor de contexto vira "Memória da conversa".
- **Modal "Como usar melhor"** (abre pelo aviso de 80%, pela tela de limite e pelo medidor):

  ```
  Como fazer o seu uso render mais
  1. Comece uma conversa nova a cada assunto. Conversas longas pesam mais em cada resposta.
  2. Anexe só o trecho que importa, não o livro inteiro. Um PDF grande custa mais do que a pergunta.
  3. Seja específico: série, estação e o que você quer (plano de 50 min, 5 exercícios).
  4. Peça tudo de uma vez em vez de várias mensagens curtas ("dê explicação e 3 exercícios").
  5. Use os atalhos Explicar, Planejar e Praticar: já trazem o pedido bem montado.
  6. Reaproveite: copie a resposta pronta em vez de pedir de novo.
  Esta resposta pesou mais por: [anexo grande | conversa longa | pedido muito aberto]
  ```

  A linha final vem do que mediu o consumo da resposta (entrada grande por anexo, histórico longo, saída longa). Textos no overlay, editáveis sem código; o admin pode ver quantos abriram o modal (mede se ajuda).
- Prévia do admin mostra o medidor como o professor vê, sem aplicar o limite.

## 9. Tela da equipe

`/equipe` (fork): tabela com professor, escola (quando houver Ficha), uso da
janela e da semana, última atividade, estado; ação **Zerar** (janela, semana ou
ambas) com confirmação em duas etapas e **Dar mais** (admin). Linhas do
Administrador não aparecem. Filtro por escola; ordenação por uso. Exibe só
nome e função (sem dados de aluno).

## 10. Evolução e upstream

- Perfis de cota diferentes: só `perfis` e `perfil_por_funcao` (Req. 8).
- Trocar o armazenamento do estado para o banco do EduTrilha: mudar `estado.py`, nada mais.
- Liberar recursos: `home-guiada.ts` + `politica_docente.py` (Req. 7), sempre depois da cota ativa.
- Se o upstream criar uma cota própria, `ativa: false` desliga a nossa e as ligações se removem pelo registro do `como-estender-o-fork.md`.

## 11. Riscos e como foram tratados

| Risco | Tratamento |
|---|---|
| Rota que gasta IA fora do bloqueio | Fase 0 mapeia; teste falha para rota nova não classificada |
| Medida diferente do custo real | pesos em configuração; uma semana de medição antes de fixar limites |
| Estado corrompido ou arquivo sumido | leitura tolerante: cria estado vazio e registra; nunca bloqueia por erro (falha aberta com log e alerta ao admin) |
| Duas mensagens simultâneas furam o limite | aceito: o excesso é de uma resposta e a seguinte bloqueia; sem trava global |
| Professor não entende o bloqueio | texto com limite, hora e o que ainda funciona (Req. 4.7) |
| Relógio e fuso | tudo em UTC no estado; fuso só para a semana e para exibir; teste de virada de semana |

## 12. Alinhamento com a governança de IA que o EduTrilha já tem (achado de 10/12/2026)

O banco do EduTrilha já tem um esquema `ia`:

| Tabela | O que guarda |
|---|---|
| `ia.cotas_ia` | cota por escopo e usuário: `limite_tokens`, `limite_requisicoes`, janela (**DIA, SEMANA ou MES**), consumo, `reinicia_em`; hoje vazia |
| `ia.execucoes_ia` | registro de cada execução: solicitante, tokens de entrada e saída, custo estimado, resultado (SUCESSO, RECUSA, ERRO, FALLBACK), motivo de recusa (inclui **COTA_EXCEDIDA**); hoje com 6 linhas |
| `ia.agentes_ia` | agentes com finalidade, base legal e papéis autorizados (já existe "Assistente pedagógico do professor") |
| `ia.gateways_ia` | provedores, país de processamento e se vedam uso para treinamento (Anthropic e OpenAI ativos, ambos vedando) |

Isso importa por três motivos: **governança (LGPD)**, **consistência** com o
que a escola vê no EduTrilha, e **não duplicar** um conceito que a equipe já
modelou. Mas a janela do EduTrilha não tem "5 horas", e o Tutor precisa
decidir a cota **na hora**, sem ida à rede.

**Proposta (a decidir):**

1. **A cota é aplicada no Tutor** (rápida, em tempo real, com janela de horas e semana), como no design acima.
2. **O Tutor informa cada execução ao EduTrilha** (`ia.execucoes_ia`, pela nova API, em lote e sem travar a resposta), com solicitante, tokens, resultado e, quando recusar por limite, o motivo `COTA_EXCEDIDA`. Assim a rede enxerga o uso do Tutor no mesmo lugar do uso do resto do portal.
3. **Os limites podem vir de `ia.cotas_ia`** quando existirem (janela SEMANA hoje; a janela de horas continua do Tutor). Sem registro lá, vale o `cota.json`.
4. **O Tutor se cadastra como agente** em `ia.agentes_ia` (finalidade, base legal, papéis DOCENTE, GESTOR_ESCOLAR, GESTOR_REDE) para a rede saber o que ele faz.
5. **A tela da equipe** no Tutor mostra o uso do Tutor; o EduTrilha mostra o consolidado.

**Pergunta ao Thiago:** a fonte da verdade dos limites fica no Tutor
(`cota.json`) ou migra para `ia.cotas_ia`? Minha recomendação: começar no Tutor
e reportar ao EduTrilha, e migrar os limites depois que a janela de horas
existir lá.
