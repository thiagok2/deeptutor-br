# Design: parceiros gestores de Alagoas e consulta ao Observatório

> Proposta de 20/12/2026, depende da aprovação de `requirements.md`. Segue `specs/docs/como-estender-o-fork.md`: a lógica mora em `deeptutor/edutrilha/`; no arquivo do upstream entra só o registro.

## 0. Organização dos arquivos (feita em 20/12/2026)

```
conhecimento/
├── dicionario.md, catalogo.md      (gerados; fora da busca do parceiro desde 21/12/2026)
└── gestor/
    ├── bases.yaml                  manifesto: bases, parceiros, escopo de banco
    ├── comum/     índice por papel, metodologia, repertório e roteiro de PME
    ├── maceio/    2704302-* (8 arquivos)
    ├── murici/    2705507-* (8)
    ├── palmeira/  2706307-* (8)
    └── alagoas/   AL-seduc-* (9)
```

A base do DeepTutor é plana: o script de publicação copia cada pasta (mais `comum`) com os nomes já únicos. O parceiro de Alagoas leva ainda as três sínteses integradas municipais (campo `extras` do manifesto), sem duplicar arquivos no repositório. Pendência: o índice por papel descreve as quatro redes; vale gerar uma versão por parceiro, para o municipal não apontar arquivos que não tem.

## 0b. Uso do `bases.yaml`

É um **manifesto do repositório**, não faz parte de nenhuma base de conhecimento e **não é enviado** a parceiro algum. Dois usos:
1. O **script de publicação** lê o manifesto para saber quais arquivos copiar para cada base do DeepTutor e quais bases anexar a cada parceiro (roda quando os `.md` são regenerados ou o parceiro é criado).
2. O `escopo.py` da ferramenta `observatorio` lê a seção `parceiros.<id>.escopo_banco`, para que o escopo do banco e as bases saiam da mesma fonte. Como o servidor não vê o repositório, na implantação o trecho `escopo_banco` é copiado para a configuração do servidor (decisão de implantação pendente).

Enviar o manifesto ao parceiro só o faria ver o próprio escopo e os outros parceiros, sem utilidade para a resposta.

## 1. Parceiros

| Parceiro | Bases anexadas | Escopo da consulta ao banco |
|---|---|---|
| Maceió | `gestor` (arquivos 2704302-*, comuns; sem dicionário, catálogo e índice por papel desde 21/12/2026) | município 2704302 |
| Murici | `gestor` (2705507-*, comuns) | município 2705507 |
| Palmeira dos Índios | `gestor` (2706307-*, comuns) | município 2706307 |
| Alagoas | `gestor` (AL-seduc-*, sínteses integradas das três redes, comuns) | UF 27 e qualquer município de AL |

**Desde 21/12/2026:** os quatro parceiros têm também a base `gestor-financiamento`, só com regras do dinheiro. O DeepTutor busca em cada base ligada em separado (até três), então regra e dado local não disputam a mesma vaga.

A base é **plana** (spec de achados). Para que cada parceiro receba só o seu recorte, a opção mais simples é **uma base por recorte** (`gestor-maceio`, `gestor-murici`, `gestor-palmeira`, `gestor-alagoas`) mais `gestor-comum` anexada a todos. Os arquivos comuns ficam em uma só base (sem duplicar). Decisão do número de bases fica para a aprovação.

**Quem vê.** Só contas com perfil `GESTOR_ESCOLAR` ou `GESTOR_REDE`. Gestor de escola municipal de Maceió → Maceió; gestor da Seduc ou de escola estadual → Alagoas.

**Escolha do parceiro (pelo perfil).** O fork já guarda o perfil do EduTrilha na conta (`GESTOR_REDE`, `GESTOR_ESCOLAR`, `DOCENTE`; `deeptutor/edutrilha/politica_docente.py`) e já tem o padrão de de/para em `contexto/mapa_parceiros.json` (componente e ano → parceiro). Para o gestor, o de/para é **perfil + rede de vínculo → parceiro** (arquivo irmão, por exemplo `mapa_parceiros_gestor.json`, lido no mesmo ponto). O gestor não vê lista de parceiros nem de bases. **A verificar (T1):** de onde vem a rede de lotação do gestor (campo da conta ou ficha do EduTrilha) e como o mapa é chamado para um perfil que não é docente.

**Configuração.** Cada parceiro é um `partners/<id>/config.yaml` (campos como no parceiro de Matemática: `builtin_tools`, `enabled_tools`, `soul`, `llm_selection`). `builtin_tools` inclui `rag`, `kb_files`, `read_source`, `read_skill`, `ask_user` e a nova `observatorio`. Publicação por script que usa as mesmas rotas da tela, como na spec dos especialistas; o administrador precisa conseguir fazer o mesmo pelo front.

**Alma.** Núcleo comum (rascunho `alma-tutor-gestor.md`) mais parágrafo próprio:
- Maceió, Palmeira: foco na rede municipal, avisos próprios.
- Murici: **primeira regra** é o aviso de rupturas de 2025; nunca apresentar a rede como referência de sucesso.
- Alagoas: compara redes e só afirma sobre município de fora do foco com a ressalva de "exemplo de aprendizado, não foco da base".

## 2. Ferramenta `observatorio`

Mora em `deeptutor/edutrilha/observatorio/` (módulo do fork), como `banco_questoes`:

```
deeptutor/edutrilha/observatorio/
├── ferramenta.py     # BaseTool: nome "observatorio", parâmetros, texto de ajuda para o LLM
├── consultas.py      # catálogo de consultas nomeadas (SQL parametrizado, em um lugar só)
├── escopo.py         # escopo por parceiro; confere código IBGE x nome
├── definicoes.py     # definição e base de cálculo por indicador (lido de conhecimento/dicionario.md)
└── avisos.py         # quebras de série conhecidas (Murici 2025 etc.)
```

**Conexão.** Mesmo padrão já usado em `contexto/avaliacao.py`: `fonte.conexao()`, `psycopg`, `conn.read_only = True`, `statement_timeout`, prazo de conexão. Usuário do banco dedicado, só `SELECT` e só em `observatorio`; criado por quem administra o banco. Nada de credencial no repositório.

**Consultas nomeadas (versão 1).**

| Nome | O que devolve | Parâmetros |
|---|---|---|
| `indicador_municipio` | valor de um indicador por ano (contexto do município) | município, indicador, anos |
| `serie_ideb` | Ideb, aprovação, Saeb por rede e ano | município ou UF, etapa, rede |
| `escola` | ficha de uma escola (Censo, Ideb, posição entre pares) | código INEP |
| `ranking_escolas` | maiores e menores do indicador no recorte | município ou UF, etapa, rede, indicador, n ≤ 20 |
| `comparar_municipios` | um indicador em vários municípios (só no parceiro de Alagoas) | indicadores, municípios |
| `procurar_indicador` | lista indicadores que existem com a definição | texto |
| `procurar_municipio` | código IBGE a partir do nome | nome |

Toda consulta devolve: valores, **unidade, ano, rede, fonte, definição, número de unidades no grupo, aviso**. Linhas limitadas (por exemplo, 50).

**Escopo.** `escopo.py` mapeia o `id` do parceiro para municípios e UF permitidos. A ferramenta recebe o parceiro chamador do contexto da conversa; se o contexto não trouxer o parceiro, a consulta é **negada** (falha fechada). **A verificar (T1):** como obter o `partner_id` dentro de uma `BaseTool` (o `banco_questoes` usa `get_current_user()`; confirmar se há equivalente para o parceiro).

**Rastro.** Registro em log estruturado (parceiro, consulta, parâmetros, tempo, linhas). Sem texto da conversa.

**Definições e avisos.** `definicoes.py` carrega o dicionário já gerado; para indicadores que têm duas bases (creche e pré-escola por idade × por etapa) devolve a base usada. `avisos.py` lista rupturas conhecidas (Murici 2025: Ideb, alfabetização, distorção, educação profissional, despesa) e é a mesma fonte da síntese integrada.

## 2a. Resultado da verificação T1 e T1b (20/12/2026, leitura do código e do banco local)

**T1. Como a ferramenta sabe qual parceiro a chamou: resolvido.**
O upstream guarda, por turno, um contexto do parceiro numa variável de contexto segura para turnos simultâneos (`get_partner_turn_context()` em `deeptutor/services/partners/interaction.py`). Ele traz `partner_id`, `partner_name` e `actor` (a conta que está conversando, de onde se tira o `edutrilha_id` e o perfil). Outras ferramentas já usam o mesmo caminho (`question_bank`, `partner_memory`). A ferramenta `observatorio` lê o `partner_id` dali e **nega a consulta se o contexto vier vazio** (falha fechada, como previsto).

**T1b. Onde está o vínculo do gestor com a rede: existe, mas a leitura atual não o traz.**
- No banco do EduTrilha, `identidade.vinculos_escola` guarda o vínculo de cada pessoa por função: `GESTOR_REDE` tem `rede_id` e nenhuma escola (um vínculo ativo por pessoa); `GESTOR_ESCOLAR` tem escola e rede. `identidade.redes` diz se a rede é `ESTADUAL` ou `MUNICIPAL`, a UF, o município e o `codigo_ibge`.
- A consulta atual da ficha (`professor_escolas`, em `ficha/consultas.py`) junta o vínculo à escola com `JOIN`, então **o `GESTOR_REDE` (sem escola) não aparece**. É preciso uma consulta nova, ao lado das três atuais, no mesmo padrão (visões `tutor_leitura.*` mantidas pela equipe do EduTrilha, ou o modo "cru" em desenvolvimento).
- Os dados locais mostram o que falta: só existem as redes Estadual de Alagoas e Municipal de Maceió, e **`codigo_ibge` está vazio** nas duas. Murici e Palmeira não têm rede cadastrada. O mapa perfil+rede → parceiro precisa do `codigo_ibge` preenchido (ou, no pior caso, do par UF + nome do município, conferido contra `observatorio.municipios` pelo nome, nunca por código de memória).

**Consequências para o desenho**
1. **Consulta nova, feita por nós e direto nas tabelas** (decisão de 20/12/2026: é uma consulta simples, está ao nosso alcance e **sem visões**): `gestor_redes` lê `identidade.vinculos_escola` e `identidade.redes` (pessoa, função, rede, esfera, UF, município, `codigo_ibge`, escola). **Implementada** em `deeptutor/edutrilha/gestor/` (`consultas.py`, `rede.py`, `mapa_parceiros_gestor.json`) e testada (7 testes; a consulta rodou no banco local e devolveu os 16 vínculos de gestor). Os dados que faltam (código IBGE de Maceió; redes de Murici e Palmeira) estão em `dados_redes.sql`, **não executado**.
2. **Regra do parceiro** (de/para novo, irmão de `mapa_parceiros.json`): rede `MUNICIPAL` com `codigo_ibge` 2704302 → Maceió, 2705507 → Murici, 2706307 → Palmeira; rede `ESTADUAL` da UF AL → Alagoas. Rede fora das quatro → sem parceiro (ver pendência abaixo).
3. **Quem tem mais de um vínculo.** `GESTOR_REDE` tem um só. `GESTOR_ESCOLAR` pode ter escolas em redes diferentes (por exemplo, municipal e estadual). Proposta: ver **todos** os parceiros que o vínculo indicar, sem escolher na tela da lista geral. Decisão a tomar.
4. **Acesso dado no login, sem apagar o que já existe.** Hoje, a cada login, `politica_docente.conceder_modelo` regrava o "grant" da conta com `save_grant`, que **substitui o arquivo inteiro**. Se um parceiro fosse liberado à mão para o gestor, **o próximo login o apagaria**. A liberação do parceiro do gestor tem de sair da mesma chamada (uma função irmã, `conceder_parceiros_do_gestor`, que monta modelo e parceiros juntos).
5. **A ligação ao chat.** O docente chega ao parceiro por `contexto/ligacao.py` e pelo roteamento da spec `20261212-1400-roteamento-parceiro` (`PERFIS_COM_CONTEXTO = {"DOCENTE"}`: "o gestor ganha o seu depois"). Para o gestor é preciso um ponto equivalente que leve direto ao parceiro (rota direta), sem passar pelo chat principal. É a maior parte do trabalho de código desta spec e não é só configuração; entra como tarefa própria.
6. **Perfil e política.** `POLITICA_POR_PERFIL` já tem as linhas `GESTOR_REDE` e `GESTOR_ESCOLAR`, hoje iguais à do docente (sem busca na web e sem ferramentas no chat principal). Podem continuar assim: o gestor usa o parceiro, não o chat principal.

> **Nota (acesso de leitura):** a leitura direta exige que o papel de leitura do Tutor (`tutor_app`) tenha `SELECT` em `identidade` (pedido 16 em `specs/docs/pedido-ao-edutrilha-acesso-do-tutor.md`). Confirmar em produção se já vale; sem ele, `redes_do_gestor` devolve lista vazia (nega) e ninguém recebe parceiro. A mesma regra vale para a ferramenta `observatorio`, que também lê as tabelas `observatorio.*` direto.

## 2b. Internet: sem uso, por ora (decisão de 20/12/2026)

**Situação verificada em 20/12/2026 (arquivos locais; confirmar em produção):**

| Onde | Internet hoje |
|---|---|
| Parceiro de Matemática 9º ano | **não**: `builtin_tools` e `enabled_tools` (só `reason`) não trazem busca na web nem `web_fetch`; `mcp_tools` vazio |
| Parceiro de Língua Portuguesa 9º ano | **não**, com uma atenção: tem `load_tools` (carrega ferramentas MCP e de linha de comando sob demanda), mas `mcp_tools` está vazio, então não há o que carregar |
| Chat principal, contas vinculadas (docente e gestor) | **não**: a política do fork (`learning_access.py`) força `enable_web_search: False`, `tools: []`, `knowledge_bases: []` |
| Chat principal, conta administradora | **sim**: `web_search` está em `enabled_optional_tools` (`interface.json`) e há filtro de domínios em `system.json` (listas vazias) |

O que não sei: se a produção tem a mesma configuração do arquivo local; se algum parceiro criado só pela tela difere do `config.yaml` local. Por isso a tarefa T3.

**Decisão:** os quatro parceiros do gestor nascem sem `web_search`, `web_fetch`, `load_tools` e `call_tool`; a política de perfil (`GESTOR_ESCOLAR`, `GESTOR_REDE`) mantém a busca da conta desligada. O parceiro responde da base, depois do banco, e diz "não encontrei" quando não há dado. Cada "não encontrei" vira um registro (pergunta, parceiro, data) que alimenta a melhoria da base.

**Para depois (não implementar agora):** se a reavaliação mostrar lacuna de texto legal, liberar só `web_fetch` com lista de domínios oficiais (Planalto, Inep, MEC, diários oficiais), resposta marcada "consulta externa, não revisada" com URL e data, sem nome de pessoa na pergunta. O `web_search_source_filtering` já existente no upstream tem `trusted_domains`, o que pode servir de base.

## 3. Arquivos do upstream alterados

| Arquivo | Motivo |
|---|---|
| `deeptutor/tools/builtin/__init__.py` | registrar `observatorio` (como `banco_questoes`, comentário `# fork EduTrilha`) |

Teste que falha se um sync apagar o registro, como nas demais alterações do fork. Ajuste correspondente na lista de `como-estender-o-fork.md`.

## 4. Fluxo da resposta

1. O parceiro busca na base (`rag`).
2. Se achar, responde e cita o arquivo.
3. Se não achar, escolhe uma consulta nomeada e chama `observatorio`.
4. Responde com: conclusão, número, **"consulta direta ao banco"**, definição, ressalvas, o que não se sabe.
5. Se nem a base nem o banco cobrem, diz que não encontrou.

Na alma entra a regra de ordem (base primeiro). O código garante o resto (escopo, só leitura, limites).

## 5. Riscos

| Risco | Mitigação |
|---|---|
| Número do banco lido sem definição leva a conclusão errada (como creche × pré-escola) | definição e base de cálculo vêm junto, na ferramenta |
| Parceiro de município vê outro município | escopo no código, falha fechada |
| Resposta do banco ganha o mesmo peso de um texto revisado | rótulo obrigatório e alma exige |
| Indicador pronto problemático (tempo integral do ensino médio estadual passa de 100%) | `avisos.py` marca como "não usar" |
| Consulta lenta ou pesada | prazo, limite de linhas, consultas nomeadas |
| Parceiro acionado por professor | roteamento por perfil (T1) |
| Internet traz número sem rastro ou fonte não oficial | sem internet por ora; reavaliar depois (seção 2b) |

## 6. Testes

- Unitários: escopo (permitido/negado), código IBGE × nome, limite de linhas, recusa de consulta fora do catálogo, definição presente na resposta.
- Integração com banco de teste: cada consulta nomeada devolve o esperado para Maceió (valores já recalculados: 86 escolas, média 5,67; 28 de 85 na meta).
- Perguntas-teste: as 85 atuais, com parceiro de destino, mais perguntas fora da base e de escopo errado.
