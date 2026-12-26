# Design: cota do gestor e aviso de conversa longa

> Deriva de `requirements.md` (Requisitos 2 e 3; o 1 foi adiado). 24/12/2026.

## Overview

Duas mudanças pequenas, sem mexer em nenhuma resposta do modelo:

1. **Cota do gestor:** um perfil "gestor" na cota que já existe, com limites maiores que os do professor. A lógica
   continua a mesma: janela de 5 h, semana, medidor, aviso e bloqueio.
2. **Conversa longa:** a tela estima o tamanho do histórico e, passando de ~20 mil tokens, sugere uma conversa nova, com
   um botão e sem bloquear.

## Architecture

A cota já tem tudo para um perfil novo: `Config.perfis` (limites por nome) e `Config.perfil_por_funcao` (perfil do
EduTrilha → nome do perfil). Hoje o perfil do EduTrilha já é passado como `funcao` na verificação
(`avaliar(user.id, perfil_da_conta(user.id), payload)`). Falta só ter o perfil "gestor" e o de/para **no padrão do
código**. Assim vale também sem `cota.json`, como manda o critério 2.3.

O aviso de conversa longa fica só na tela: as mensagens da conversa já estão na memória do navegador. Não há pedido
novo ao servidor nem mudança no que vai para o modelo.

### Design Decisions

| Decisão | Por quê | Requisito |
|---|---|---|
| Perfil "gestor" no padrão do código, não só no `cota.json` | A cota é sempre ligada e o arquivo só ajusta números; sem arquivo, o gestor precisa continuar com o limite dele | 2.3 |
| Limites do gestor = 2× os do professor (800 mil UU por janela, 6 milhões por semana) | Maior que o do professor, como pedido. Dá ~50 perguntas por janela e ~375 por semana no gestor (~16 mil UU cada) | 2.2 |
| Se o `cota.json` der ao gestor menos que ao professor, vale o do professor | "Só pode ser ampliada"; evita erro de digitação travando gestor | 2.2 |
| UU sem peso por modelo | Decisão de 24/12 | 2.5 |
| Estimativa do histórico por caracteres ÷ 4 na tela | As mensagens já estão no navegador; não precisa de pedido novo. O número exato não importa, é só um aviso | 3.1 |
| Lembrar "já avisei" por conversa no `localStorage` | Aparece uma vez por conversa, mesmo recarregando a página | 3.3 |
| Sem resumo automático | Precisão | 3.2 |

## Components and Interfaces

### `deeptutor/edutrilha/cota/config.py`

- `PERFIS_PADRAO = {"padrao": {400 mil, 3 milhões}, "gestor": {800 mil, 6 milhões}}`.
- `FUNCAO_PADRAO = {"GESTOR_REDE": "gestor", "GESTOR_ESCOLAR": "gestor"}`.
- `interpretar()`: parte desses padrões e o arquivo sobrepõe o que trouxer.
- `perfil_da_funcao(funcao)`: devolve o perfil da função, com cada limite **no mínimo** igual ao do perfil "padrao"
  (critério 2.2).
- Novo campo `conversa_longa_tokens` (padrão 20.000), ajustável pelo `cota.json` (critério 3.1, "configurável").

### `deeptutor/edutrilha/cota/api.py`

- A resposta de status que o medidor já lê ganha `conversa_longa_tokens`. Não há rota nova.

### `web/features/edutrilha/cota/AvisoDeConversaLonga.tsx` (novo)

- Recebe as mensagens da conversa aberta (do estado do chat, como o `ChatComposer` já tem) e o limite (do `useCota`).
- Soma os caracteres de todas as mensagens ÷ 4. Passou do limite e ainda não avisou nesta conversa → mostra uma faixa
  discreta acima da caixa de texto, junto do `MedidorDeCota`:
  "Esta conversa já está longa. Para respostas mais rápidas e econômicas, comece uma conversa nova. [Começar conversa
  nova] [Continuar aqui]".
- "Começar conversa nova" usa a mesma ação do botão de conversa nova que já existe. Os dois botões gravam
  `edutrilha:conversa-longa:<sessionId>` e somem.
- Só aparece para quem tem cota (professor e gestor). O administrador não vê.

### `web/components/chat/home/ChatComposer.tsx`

- Uma linha a mais, ao lado do `<MedidorDeCota>` já existente (marcada `// fork (EduTrilha)`).

## Data Models

`cota.json` (opcional, em `data/user/settings/`), com os campos novos:

```json
{
  "perfis": {"padrao": {"janela_uu": 400000, "semana_uu": 3000000},
             "gestor": {"janela_uu": 800000, "semana_uu": 6000000}},
  "perfil_por_funcao": {"GESTOR_REDE": "gestor", "GESTOR_ESCOLAR": "gestor"},
  "conversa_longa_tokens": 20000
}
```

O registro de uso (`usage.sqlite3`) e o estado de cada conta (`cota.json` do usuário) não mudam (critério 2.4).

## Error Handling

- `cota.json` quebrado: valem os padrões do código, inclusive o perfil do gestor (já é o comportamento de hoje).
- Status da cota sem `conversa_longa_tokens` (servidor antigo): a tela usa 20.000.
- Mensagem sem texto (anexo, imagem): conta zero caracteres.

## Testing Strategy

- **Servidor** (`tests/multi_user/test_edutrilha_cota_regras.py` e `_verificacao.py`):
  - gestor sem `cota.json` → 800 mil e 6 milhões; professor → 400 mil e 3 milhões;
  - `cota.json` com gestor menor que o professor → vale o do professor;
  - consumo já registrado continua igual depois da mudança.
- **Tela** (`web/tests/edutrilha-conversa-longa.spec.tsx`):
  - abaixo do limite não aparece; acima aparece;
  - "Continuar aqui" some e não volta na mesma conversa;
  - em outra conversa aparece de novo;
  - administrador não vê.
- **Local:** conversa longa com um professor e com um gestor no Tutor local; print da faixa. Nenhuma bateria de
  perguntas ao modelo é necessária: as respostas não mudam.

## Custo máximo

Com 2×, o pior caso de um gestor que use toda a cota semanal no gpt-4.1 fica em torno de US$ 10 a 12 por semana. Com
poucos gestores no início, o risco é pequeno, e o número pode subir ou descer pelo `cota.json` sem código.
