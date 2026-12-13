# Requirements Document: roteamento do professor para o especialista

> Versão 0.1, **rascunho** (12/12/2026). Só depois de aprovado vêm `design.md` e `tasks.md`.
> Relacionada: Requisito 6 de `20261210-1700-especialistas` (de/para parceiro) e `20261211-1000-contexto-da-conversa` (dados da turma na conversa).

## Introdução

Nos testes do especialista de Matemática (12/12/2026), o parceiro respondeu bem quando a conversa foi **direto com ele**, e mal quando passou pelo **chat principal com o parceiro selecionado**. Para o professor em produção, o que importa é que **o que ele escreve chegue ao especialista e a resposta do especialista chegue a ele**, sem intermediários que reescrevem, pesquisam ou perdem dados.

## O que foi observado

Evidências do log da sessão do parceiro (`data/partners/parceiro-de-matem-tica-9-ano/sessions/`) e das telas:

| # | Observado | Exemplo |
|---|---|---|
| O1 | A mensagem do professor é **reescrita** antes de chegar ao especialista | "Registre a oficina de hoje: Oficina 1, turma 9ºA, … gancho: escrever o dinheiro" chegou como "Confirme o registro da oficina de Matemática - Sequência A e verifique se há mais detalhes a serem incluídos." Os dados se perderam e ele pediu tudo de novo |
| O2 | O chat principal **pesquisa na web** antes de consultar o especialista | Cabeçalho "Tavily Pesquisando na web", depois "Perguntar ao parceiro" |
| O3 | A resposta aparece **duas vezes**: no chat e na aba lateral do especialista | Painel direito abria sozinho a cada consulta (já corrigido, ver Requisito 6) |
| O4 | A pergunta do professor é **ampliada** | "O que é o Saeb?" chegou como "O que é o Saeb e qual a sua importância na educação brasileira?" |
| O5 | A resposta é reescrita pelo modelo do chat principal, "em voz própria" | Custo e latência dobrados: dois modelos por mensagem |

## Causa (no código)

No `deeptutor/capabilities/subagent/capability.py`, com um parceiro selecionado, o chat principal roda com **uma única ferramenta, `consult_subagent`**, em que **o modelo do chat decide o que perguntar** ao parceiro e depois responde "com a própria voz", sem repassar as palavras dele (texto de `_system_text`). O campo `original_question` (que repassa a mensagem do usuário sem alteração) **já existe**, mas só é preenchido quando o alvo é um grupo de parceiros. As ferramentas `web_search` e `web_fetch` ficam disponíveis no mesmo turno (`coexisting_tools`).

É o desenho do projeto original: o parceiro é "um colega consultado". Para o professor, o parceiro **é** o interlocutor.

## Glossário

- **Especialista**: o parceiro do componente e do ano (ver spec 1700).
- **Rota direta**: a mensagem do professor vai ao especialista e a resposta dele volta, sem outro modelo no meio.
- **Chat principal**: a conversa do Tutor aberta pela Home; **chat do parceiro**: a tela de conversa própria do parceiro (Partners > Chat).

## Requisitos

### Requisito 1: a mensagem chega como o professor escreveu
**Critérios:**
1. O texto enviado ao especialista é **idêntico** ao digitado pelo professor (O1, O4).
2. Os dados de contexto da conversa (turma, estações, alunos, ver spec 1000) chegam ao especialista **sem passar por resumo** de outro modelo.

### Requisito 2: a resposta é a do especialista
**Critérios:**
1. O professor lê a resposta **do especialista**, inteira e no formato dele (tabelas, folhas, itens), sem reescrita por outro modelo (O5).
2. A resposta aparece **uma vez** na tela (O3).

### Requisito 3: o caminho do especialista é fechado
**Critérios:**
1. Nenhuma busca na web acontece **antes ou ao lado** do especialista (O2), a menos que o administrador a habilite explicitamente para aquele especialista.
2. As bases de conhecimento consultadas são só as anexadas ao especialista.

### Requisito 4: custo e tempo de um só modelo
**Critérios:**
1. Cada mensagem do professor gera **uma** chamada ao modelo do especialista (O5).
2. Não há chamada de modelo adicional para "decidir o que perguntar".

### Requisito 5: o histórico da estação funciona nesse caminho
**Critérios:**
1. O que o especialista grava na memória (registro de oficina) é **o mesmo** quando a conversa vem pela rota do professor ou pelo chat do parceiro.
2. Uma conversa nova do mesmo professor **encontra** o registro anterior.
3. Para a produção, o registro de oficina vai a um **armazenamento estruturado no EduTrilha** (a memória do parceiro limita a nota a 240 caracteres e só acumula; ver "pedidos ao EduTrilha").

### Requisito 6: o professor não administra parceiros
**Critérios:**
1. O professor **não vê** lista de parceiros, bases de conhecimento nem a tela de configuração do parceiro (decisão 14 da spec 1700).
2. O parceiro vem do **de/para** (componente e ano da turma ativa; Requisito 6 da spec 1700). Sem de/para, a mensagem "ainda não há especialista para essa turma".
3. **Feito em 12/12/2026:** o painel lateral do chat principal deixou de abrir sozinho (`SessionViewerPanel.tsx`).

### Requisito 7: o que passou nos testes continua passando
**Critérios:**
1. Os casos C01 a C13 de `especialistas/conferencia/matematica-9ano.md` passam **pelo caminho do professor**, e não só no chat direto do parceiro.

## Decisões (Thiago, 12/12/2026)

1. **O professor conversa no chat principal**, com o parceiro configurado, **automático ou manual**, e **quase obrigatório ao selecionar uma turma**: escolhida a turma, o chat já fica com o especialista (pelo de/para); se o de/para não decidir, o Tutor pede a escolha antes de seguir.
2. **Versão 1 local, curta (30 a 60 minutos), e depois subir para a produção** fazendo os passos de lá. A versão 1 é a correção mínima (Requisitos 1, 2, 3 e 6). A rota direta com um só modelo (Requisitos 4 e 5.3) fica para a versão 2.
3. **Alteração no fork** em `capabilities/subagent/` e no `pipeline.py`: aceita como alteração nossa, marcada com "EduTrilha", conferida a cada sync com o upstream (assumido; o Thiago pediu para seguir).

Refinamento (12/12/2026): a visão do professor **hoje não seleciona parceiro**, e passará a selecionar. Começamos **flexível**, mas com o parceiro **já pré-selecionado**. Induzir o parceiro pelo componente da turma fica para depois, porque pode limitar (professor com mais de um componente, ou que quer outro especialista).

## Estado da versão 1 (12/12/2026)

Feito no código, com testes (1.661 testes passando):
- `capability.py`: com parceiro, **a mensagem do professor segue sem reescrita** (`original_question`), **uma consulta por turma de conversa** e o texto do sistema manda **apresentar a resposta do parceiro como veio**.
- `capability.py` e `pipeline.py`: com parceiro, **sem `web_search` e `web_fetch`** ao lado (novo `coexisting_tools_for`); os outros subagentes seguem como antes.
- Testes novos em `tests/capabilities/test_subagent_capability.py`.

Ainda por fazer na versão 1: o **vínculo da turma ao parceiro** (decisão 1) e a conferência dos casos C01 a C13 por esse caminho (Requisito 7).

- **A resposta do parceiro é a resposta do turno**: `final_text_override` publica o texto do parceiro assim que a consulta termina, **sem nova rodada do modelo do chat** (atende aos Requisitos 2 e 4 já na versão 1). O texto do modelo do chat não aparece (`buffers_visible_output_for`).
- Com parceiro, o chat principal perde as ferramentas de notas e do espaço (`write_note`, `search_notes`, `workspace_*`, `workspace_export`).

Achado no teste de 12/12: sem isso, o modelo do chat criava notas, dizia "registrado com sucesso" e **parafraseava** a resposta do parceiro, perdendo o aviso de registros duplicados.

- **Vínculo turma → parceiro (feito em 12/12/2026, com testes):** `deeptutor/edutrilha/contexto/parceiro.py` e `mapa_parceiros.json` (par componente + ano da turma → parceiro). Em `ligacao.aplicar`, o **servidor** define `consult_partner_id` pela turma selecionada e **descarta** o que o navegador mandar. Turma com um só componente resolve sozinha; com dois, resolve quando há estação escolhida; sem par no mapa, o chat segue **sem especialista** (flexível). Hoje só existe Matemática, 9º ano.
- **Pendente na produção:** o administrador precisa **atribuir o parceiro aos docentes** (atribuição de parceiro a usuário ou grupo), e o id do parceiro em `mapa_parceiros.json` deve ser o do parceiro criado lá. Teste de ponta a ponta com uma conta de docente real fica para o primeiro passo da produção.

Falta: o modelo do chat ainda roda **uma rodada** para decidir consultar o parceiro (a rota direta da versão 2 elimina essa chamada).

## Fora do escopo
- Grupos de parceiros (discussão entre vários), que seguem como no projeto original.
- Registro estruturado de oficinas (pedido ao EduTrilha, em andamento à parte).
