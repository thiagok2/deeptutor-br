# Roteiro 3: levar o especialista para a produção

Versão 1.0 (13/12/2026). Passo a passo completo, na ordem. Tudo é feito pela interface do Tutor, como nos roteiros 1 e 2, exceto o deploy do código.

> **Regra de ouro:** o código pode subir antes do parceiro existir. Sem o parceiro (ou sem atribuição), a turma conversa no chat normal, sem erro. O especialista só passa a atender quando os passos 2 a 5 estiverem prontos.

## 0. O que vai no deploy (código)

Marcado "EduTrilha" no código; conferir na próxima sincronização com o upstream.

- Roteamento: `capabilities/subagent/{capability,tools}.py`, `runtime/agentic/tool_dispatch.py`, `agents/loop/pipeline.py`, `edutrilha/contexto/{parceiro.py,mapa_parceiros.json,ligacao.py}`.
- Streaming da resposta do especialista (evento `answer_delta`, a partir de 200 caracteres).
- Cota sempre ligada e uso do especialista copiado para o professor (`edutrilha/cota/{config,especialista.py}`). Limites padrão (janela de 5h: 400 mil UU; semana: 3 milhões UU) são palpites: **medir uma semana**.
- Interface: chat do parceiro mais largo, painel lateral sem abrir sozinho, "Meu espaço", botões de imprimir (`lib/folhas-impressao.ts`, `app/imprimir/page.tsx`, `AssistantResponse.tsx`).

**Nenhuma variável de ambiente nova.** O `mapa_parceiros.json` vai junto com o código: `MT + 9º ano → parceiro-de-matem-tica-9-ano`.

## 1. Deploy do código
1. Testes verdes (`pytest tests/capabilities tests/agents tests/runtime tests/multi_user`).
2. Push para `origin/develop` e deploy da aplicação (Coolify).
3. Conferir que o Tutor abre e que o chat normal funciona (ainda sem especialista).

## 2. Criar as bases de conhecimento (roteiro 2)
Em **Knowledge bases** > **Create knowledge base** > **Create new**, motor **LlamaIndex**, demais campos no padrão:

| Base | Arquivos (pasta do repositório) |
|---|---|
| `matematica-9ano` | os 8 de `especialistas/base/matematica-9ano/` |
| `comum` | os 4 de `especialistas/base/comum/` |
| `lingua-portuguesa-9ano` | os 8 de `especialistas/base/lingua-portuguesa-9ano/` |

Envie os arquivos **desta versão do repositório** (a `MAT9-04a-sequencia-a.md` foi corrigida: a folha do aluno não leva gabarito). A base de Matemática do ambiente local foi indexada com o texto antigo; não vale copiar de lá.

- Antes: conferir o **modelo de embeddings** e a **chave do provedor** em Settings > Embedding (a indexação falha sem ela). A chave fica só nas configurações de produção, nunca em arquivo versionado.
- Esperar o selo de status ficar pronto nas duas.

## 3. Criar o parceiro
**Passo a passo completo, tela por tela, em `04-criar-parceiro-na-producao.md`** (valores de Matemática e de Língua Portuguesa, ferramentas, bases, habilidades, atribuição e conferência). O resumo abaixo fica só como visão geral.
**Partners > New**, cinco passos:

| Passo | Valor |
|---|---|
| Identity | Name `Parceiro de Matemática 9º ano`; Description e Reply language (Português Brasil) conforme `especialistas/almas/geradas/matematica-9ano.md` |
| Soul | **Write your own**; colar de `# Alma` até o fim do arquivo gerado (sem a linha `---`). Se mudar `_modelo.md`, rodar `python scripts/montar_alma.py` e colar de novo |
| Mind | modelo padrão do sistema; sem backup |
| Library | espaço privado do parceiro; as duas bases do componente; habilidades docx, pdf, pptx, skill-creator, xlsx |
| Review | criar |

**Conferir o id:** o id do parceiro criado precisa ser `parceiro-de-matem-tica-9-ano` (é gerado do nome). Se for outro, corrigir `deeptutor/edutrilha/contexto/mapa_parceiros.json` e subir de novo.

Depois, em **Configure**:
- **Library > Add:** as duas bases (`matematica-9ano` e `comum`).
- **Tools:** deixar `rag` ligado; **desligar `web_search` e `web_fetch`**; **desligar `exec`** se a produção não tiver sandbox em contêiner (o parceiro não precisa dele).
- **Language:** `pt`.

### 3b. Parceiro de Língua Portuguesa 9º ano
Mesmos passos, com estes valores:

| Item | Valor |
|---|---|
| Name | `Parceiro de Língua Portuguesa 9º ano` (o id gerado deve ser `parceiro-de-l-ngua-portuguesa-9-ano`, já no `mapa_parceiros.json`) |
| Description e alma | `especialistas/almas/geradas/lingua-portuguesa-9ano.md` |
| Library | bases `lingua-portuguesa-9ano` e `comum` |
| Tools e Language | iguais às de Matemática |

Conferência: `especialistas/conferencia/lingua-portuguesa-9ano.md` (C01 a C13; começar por C03, C11, C12, C13).

## 4. Atribuir o parceiro aos docentes
**Admin > Usuários** > usuário (ou grupo) > **Parceiros**: marcar o parceiro. Sem isso o professor não o enxerga e o chat cai no modo normal. Repetir para cada docente piloto.

## 5. Conferência na produção
Com uma **conta de docente real**:
1. Selecionar a turma do 9º ano com Matemática: o chat deve mostrar "Perguntar ao parceiro" e a resposta deve vir **aos poucos**.
2. Selecionar Língua Portuguesa: com o parceiro de LP criado e atribuído, vai a ele; sem ele, o chat segue normal, sem erro.
3. Pedir uma oficina com as duas folhas: devem aparecer os botões **Folha do aluno** e **Folha do professor**, e cada um abre a impressão certa (a do aluno sem gabarito).
4. Rodar à mão **C03, C11, C12 e C13** de `conferencia/matematica-9ano.md` e anotar em `conferencia/resultados/AAAA-MM-DD-matematica-9ano.md`.
5. No Admin, ver se o consumo da docente aparece na **cota**.
6. Rodar os demais casos (C01 a C13) quando houver tempo.

## 6. Cuidados
- **Privacidade:** o bloco de contexto da turma fica no histórico da sessão do parceiro (códigos pseudônimos). Revisar antes de ampliar o piloto. Dado protegido (laudo, CID, saúde) nunca vai à IA.
- **Registro de oficina:** hoje é nota curta na memória do parceiro (240 caracteres, só acrescenta). É frágil; o registro estruturado entra nos pedidos ao EduTrilha.
- **Tempo:** a resposta de uma oficina completa leva cerca de 1m45s, com uns 65s até o texto começar. Medir e reduzir depois.
- **Voltar atrás:** desatribuir o parceiro (passo 4) devolve o chat normal na hora, sem novo deploy.

## 6b. PEI do aluno citado (spec `20261213-1000-pei-do-aluno`)
- O PEI lê a **tabela direto** (colunas liberadas ao `tutor_app` em `tutor_questoes.sql`, bloco do PEI); não precisa de view nem de modo especial. O modo `EDUTRILHA_FICHA_RELACOES` foi **removido**: em produção, **apague essa variável** do serviço no Coolify.
- Colar de novo a alma de **Matemática e de LP** (item novo: "Aluno citado pelo nome").
- Conferir o caso **C14** nas duas conferências, com um aluno que tenha PEI, um que não tenha e um primeiro nome repetido.
- Revisar a retenção do bloco do PEI no histórico da sessão do parceiro antes de ampliar o piloto.

## 6c. Banco de questões (spec `20261213-1400-banco-de-questoes`)
Ordem, no banco de **produção** do EduTrilha (o desenvolvimento já está pronto):
1. As concessões do `tutor_app` (`specs/20261213-1400-banco-de-questoes/tutor_questoes.sql`): criar no esquema `tutor` e ler `trilhas.itens` (incl. `gabarito`) e `trilhas.descritores`.
2. Criar as tabelas: `specs/20261213-1400-banco-de-questoes/tutor_banco_ddl.sql`.
3. Importar as sementes: `.venv/bin/python scripts/importar_sementes.py` (idempotente; esperado 240 LP e 231 MT).
4. Multiplicar (uma vez, de fora da produção, com modelo forte; é leitura por todos os professores depois): `scripts/multiplicar_questoes.py --componente MT --max-sementes N --alvo 5 --perfil <perfil>` e o mesmo para LP. Retomável.
5. Deploy do código (a ferramenta `banco_questoes` vem nele) e, em **cada parceiro**, em Configure > Mente, **marcar `banco_questoes`** nas ferramentas integradas.
6. Colar de novo a alma de Matemática e de LP (seção "Banco de questões").
7. Conferir **C15, C16 e C17** nas duas conferências.
- Sem as tabelas ou sem a ferramenta marcada, o especialista segue criando as questões sozinho (falha aberta).
- **Figuras:** saem na impressão (a página /imprimir busca o SVG no servidor). No chat aparece o marcador `[[figura:ID]]` até imprimir. Conferir visualmente uma folha com figura de Matemática e uma de LP (charge).

## 7. Automatizar a conferência (depois)
- [ ] Script que envia cada mensagem ao parceiro (API de turno) e guarda resposta e ferramentas.
- [ ] Verificações mecânicas: sem web, sem LaTeX ou `$`, sem oferta de fecho fora da entrega de folha, gabarito do mini-simulado conferido por conta, habilidades esperadas (C01, C02).
- [ ] Casos de julgamento (tom, adaptação, recusa): avaliação por modelo mais amostra revisada por pessoa.
- [ ] Rodar a cada mudança de alma ou base, e antes de cada subida.

## 8. Depois
- [ ] Registro de oficina estruturado e dados pedagógicos dos alunos (pedidos ao EduTrilha).

## 9. Trocar o usuário do banco pelo `tutor_app` (menor privilégio)
No serviço do Tutor no Coolify: `EDUTRILHA_DB_USER` e `EDUTRILHA_DB_PASSWORD` do `tutor_app`; **apagar** `EDUTRILHA_FICHA_RELACOES`; reiniciar. Conferir: widgets da turma, página da turma, PEI (C14) e o banco de questões (C15).
