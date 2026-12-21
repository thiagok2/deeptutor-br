# DeepTutor BR — Guia de Desenvolvimento

Este é um fork do [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor), mantido para adicionar
localização pt-BR e customizações próprias, enquanto continua recebendo as atualizações do
projeto original.

## TL;DR — qual seção eu sigo?

**Já tem `.venv/` e `data/` configurados neste checkout?** Pule direto pra
[Como rodar](#como-rodar-terminal) — é só:

```bash
cd /caminho/para/o/checkout
source .venv/bin/activate
deeptutor start --dev
```

**Novo na equipe?** Comece por
[Novo desenvolvedor](#novo-desenvolvedor-montar-o-ambiente-completo-edutrilha-deeptutor-e-observatório).

**Checkout novo / máquina nova (sem `.venv/` ou sem `data/`)?** Siga a sequência completa em
[Setup inicial](#setup-inicial-checkout-novo--máquina-nova) antes de rodar o comando acima.

## Novo desenvolvedor: montar o ambiente completo (EduTrilha, DeepTutor e Observatório)

Roteiro montado a partir da máquina do Thiago; ainda não testado em uma máquina limpa. Corrija aqui o que encontrar.

### O que pedir ao Thiago

| Item | Para quê | Como chega |
|---|---|---|
| Acesso no GitHub a `deeptutor-br`, `sis2tea`, `sis2tea-backend` e `sis2tea-frontend` | código | convite |
| `edutrilha.dump` | banco com EduTrilha de demonstração, Censo, Saeb e finanças | arquivo |
| Pasta de trabalho completa (`edutrilha-workspace.tar.gz`) | repositórios, `observatorio/`, `mcp/` e planilhas do Ideb | arquivo |
| Pasta `data/` do DeepTutor (opcional) | parceiros, bases e configurações. **Contém chaves de API, contas e conversas** | canal seguro |
| Chave da OpenAI própria, com limite de gasto | respostas e indexação | canal seguro |
| Convite no Coolify | só para quem publica ou lê logs do servidor | conta própria |

Não compartilhe o `.env` do Thiago: ele tem senhas de administrador e do banco remoto. Este repositório é **público**: nada de dump, `.env` ou `data/` no Git.

### Programas

Git, Docker, Node.js 22, [`uv`](https://docs.astral.sh/uv/) e PostgreSQL 16 ou mais novo.

### Pastas

**Caminho recomendado: receber a pasta de trabalho completa.** Ela traz os repositórios, `observatorio/`, `mcp/`, os dados baixados e a estrutura certa. `observatorio/` e `mcp/` não estão no Git: só chegam assim.

Quem envia, na pasta que **contém** a pasta de trabalho:

```bash
tar -czf edutrilha-workspace.tar.gz \
  --exclude='.env' --exclude='.venv' --exclude='node_modules' --exclude='.next' \
  --exclude='__pycache__' --exclude='*.dump' --exclude='deeptutor-br/deeptutor-br/data' --exclude='data-backup*' --exclude='data-clean-backup*' \
  --exclude='deeptutor-br/deeptutor-br/build' --exclude='settings.local.json' --exclude='app.log' \
  --exclude='deeptutor-br/drive' --exclude='deeptutor-br/fontes' --exclude='pacote-observatorio.zip' \
  deeptutor-br
# conferir: não pode listar nada
tar -tzf edutrilha-workspace.tar.gz | grep -E '/\.env$|deeptutor-br/deeptutor-br/data/|data-(clean-)?backup|deeptutor-br/(drive|fontes)/'
```

- **Fica de fora de propósito:** `.env` (senhas), `data/` e seus backups (chaves de API, contas e conversas), `drive/` (planilhas de simulado **com nomes de estudantes**) e `.venv`/`node_modules` (não funcionam em outra máquina e são recriados).
- `fontes/` (11 GB) também fica de fora: tem microdados oficiais, que já estão no banco, e um backup de produção.
- `data/`, se for enviada, vai em arquivo separado, por canal seguro. O dump do banco também vai separado.

Quem recebe:

```bash
tar -xzf edutrilha-workspace.tar.gz && cd deeptutor-br
# o Docker do EduTrilha procura edutrilha-*; o Observatório procura sis2tea-*
cd edutrilha-web/sis2tea/repos
mv sis2tea-backend edutrilha-backend && ln -s edutrilha-backend sis2tea-backend
mv sis2tea-frontend edutrilha-frontend && ln -s edutrilha-frontend sis2tea-frontend
```

Depois, `git pull` em cada repositório. Crie um `.env` próprio na pasta de trabalho só se for usar o banco remoto; o modo local não precisa.

<details>
<summary><b>Alternativa: clonar tudo do GitHub</b> (ainda precisa receber <code>observatorio/</code> e <code>mcp/</code>)</summary>

```bash
mkdir deeptutor-br && cd deeptutor-br            # pasta de trabalho, não é repositório
git clone -b develop https://github.com/thiagok2/deeptutor-br.git
mkdir edutrilha-web && git clone https://github.com/thiagok2/sis2tea.git edutrilha-web/sis2tea
cd edutrilha-web/sis2tea/repos
# o Docker procura edutrilha-*; o Observatório procura sis2tea-*
git clone https://github.com/thiagok2/sis2tea-backend.git edutrilha-backend
git clone https://github.com/thiagok2/sis2tea-frontend.git edutrilha-frontend
ln -s edutrilha-backend sis2tea-backend && ln -s edutrilha-frontend sis2tea-frontend
```

Copie `observatorio/` e `mcp/` para a pasta de trabalho, ao lado de `deeptutor-br/` e `edutrilha-web/`.

</details>

### Banco

Quem envia (cerca de 10 GB no banco; o arquivo sai compactado):

```bash
pg_dump -Fc --no-owner --no-privileges edutrilha -f edutrilha.dump
```

Quem recebe, no PostgreSQL da própria máquina:

```bash
createdb edutrilha
pg_restore --no-owner --no-privileges -j 4 -d edutrilha edutrilha.dump
```

### Rodar cada sistema

| Sistema | Comando | Endereço |
|---|---|---|
| DeepTutor | [Setup inicial](#setup-inicial-checkout-novo--máquina-nova) e `deeptutor start --dev` | `localhost:3782`, API na 8001 |
| EduTrilha | em `edutrilha-web/sis2tea`: `cp .env.example .env`, preencher e `docker compose up -d` | `localhost:8000`, API na 8001 |
| Observatório | na pasta de trabalho: `PORTA_API=8002 ./observatorio/rodar_local.sh` | `localhost:5173/observatorio` |

- **Portas em conflito:** DeepTutor e EduTrilha usam a 8001, e o Compose do EduTrilha publica um Postgres na 5432, a mesma do Postgres local. Rode um de cada vez ou mude as portas.
- O Compose tem banco próprio; os dados de demonstração dele são criados pelo passo descrito no README do `sis2tea`. O dump é para o Postgres local.

### Parceiros do gestor no DeepTutor

Com a chave da OpenAI (modelo e embedding) configurada, a partir da raiz deste repositório:

```bash
# sem data/ copiada: cria as bases e os quatro parceiros
P=specs/20261220-1500-parceiros-gestor
.venv/bin/python $P/publicar_bases.py
for b in financiamento maceio murici palmeira alagoas; do
  .venv/bin/deeptutor kb create gestor-$b --docs-dir build/gestor/$b
done
.venv/bin/python $P/rodar_perguntas.py criar
.venv/bin/python $P/rodar_perguntas.py modelo --modelo gpt-4.1-mini

# com data/ copiada: refaz os índices, que guardam caminhos da máquina de origem
.venv/bin/python $P/rodar_perguntas.py atualizar
```

As outras bases copiadas (professores) também precisam ser reindexadas: veja `data/README_RESTORE.md`.

### Cuidado com o push

**Um push na `develop` gera a imagem e pode reiniciar a produção no Coolify** (`.github/workflows/docker-fork.yml`). Trabalhe em outra branch. Para enviar à `develop` sem publicar, ponha `[skip ci]` na mensagem do último commit.

## Setup inicial (checkout novo / máquina nova)

Se você acabou de clonar o repositório — ou está numa máquina onde a `.venv/` e a `data/` ainda
não existem — siga esta seção. Se o checkout já está montado, volte para o
[TL;DR](#tldr--qual-seção-eu-sigo) acima.

### Pré-requisitos

| Requisito | Versão | Observação |
|---|---|---|
| Python | **3.11, 3.12 ou 3.13** | O projeto **recusa 3.14** de propósito (`requires-python = ">=3.11,<3.14"` no `pyproject.toml`) — não há wheels para deps compiladas como `faiss-cpu`. |
| Node.js | **20+** (22 LTS casa com CI) | O `deeptutor start` sobe um frontend Next.js. |
| npm | vem com o Node | — |

> **Atenção:** se o `python3` da sua máquina for 3.14, o `pip install` vai falhar. Use o caminho
> com [`uv`](https://docs.astral.sh/uv/) abaixo — ele provisiona um Python 3.13 isolado sem mexer
> no Python do sistema. Confira com `python3 --version`, `node --version` e `uv --version`.

### Instalação (recomendado: `uv`)

A partir da raiz do projeto:

```bash
# 1. Provisiona um Python 3.13 isolado (não altera o Python do sistema)
uv python install 3.13

# 2. Cria a virtualenv do projeto em .venv (gitignored)
uv venv --python 3.13 .venv

# 3. Instala o backend em modo editável
uv pip install --python .venv/bin/python --editable .

# 4. Instala as dependências do frontend
( cd web && npm ci --legacy-peer-deps )
```

> Venvs criadas pelo `uv` **não** trazem `pip`. Use `uv pip install ...` (como acima), não
> `python -m pip`.

<details>
<summary><b>Alternativa sem <code>uv</code></b> (se você já tem Python 3.11–3.13)</summary>

```bash
python3 -m venv .venv && source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
( cd web && npm ci --legacy-peer-deps )
```

</details>

### Configuração (credenciais e idioma)

A config de runtime vive em `data/user/settings/*.json` (gitignored — contém API keys). Há dois
caminhos, dependendo de onde você está começando:

**Opção A — suas próprias credenciais (checkout limpo).** Rode o assistente interativo:

```bash
.venv/bin/deeptutor init
```

Ele pergunta portas (padrão `8001`/`3782`), provedor LLM (base URL, API key, modelo) e, opcional,
embedding e web search. Só o provedor LLM é obrigatório para o chat funcionar. Depois, ajuste o
idioma para pt-BR em dois lugares: `interface.json` (`"language"` e `"response_language"`) e
`main.yaml` (`system.language`).

**Opção B — reaproveitar uma config existente (migração de outra máquina).** Se você já tem um
`data/user/settings/` de outro ambiente, copie-o por cima. Ele já traz LLM, idioma e KBs
configurados. Só confira que `main.yaml` → `system.language` está em `pt-BR` (a UI usa
`interface.json`, mas os prompts do backend seguem o `main.yaml`).

> **Idioma:** a interface (`interface.json`) e o backend (`main.yaml`) têm chaves de idioma
> separadas. Para tudo em português, as duas precisam estar em `pt-BR`.

Feito o setup, siga para [Como rodar](#como-rodar-terminal).

## Como rodar (terminal)

Com o checkout já configurado (venv em `.venv/`, workspace em `data/`) — não precisa repetir
`pip install` nem `deeptutor init`:

```bash
cd /caminho/para/o/checkout    # a raiz do repositório
source .venv/bin/activate
deeptutor start --dev
```

- `--dev` roda o frontend Next.js com hot-reload. Sem essa flag, `deeptutor start` builda o
  front pra produção e reusa o build.
- Abre em [http://localhost:3782](http://localhost:3782) — o backend sobe junto em
  `http://127.0.0.1:8001`.
- `Ctrl+C` no terminal para backend e frontend juntos.
- **Login:** autenticação está desativada (`data/user/settings/auth.json` →
  `"enabled": false`) — acessa direto, sem tela de login. Pra reativar, edite esse arquivo
  (`"enabled": true`) e reinicie; veja `deeptutor/services/auth.py` para o fluxo de criar
  usuário/senha.
- Na primeira execução, o terminal pode ficar alguns segundos sem imprimir nada (compilando
  bytecode das dependências) — não é travamento, é só esperar.

## Remotes

| Remote | Aponta para | Uso |
|---|---|---|
| `origin` | `thiagok2/deep-tutor-br` | Seu fork — para onde você dá push |
| `upstream` | `HKUDS/DeepTutor` | Projeto original — de onde você puxa atualizações |

## Estratégia de branches

- **`main`** — espelho puro do `upstream/main`. Nunca recebe commit direto, só avança por
  fast-forward a partir do upstream. Fica "livre" só pra isso.
- **`develop`** — branch de integração onde vive o trabalho de customização (tradução pt-BR,
  ajustes de configuração, etc.). É nela que o desenvolvimento do dia a dia acontece.
- **Branches de feature** — nascem a partir da `develop` e voltam pra ela via merge.

```
upstream/main ──▶ main ──▶ develop ◀── feature/xyz
                              ▲
                    (seu trabalho vive aqui)
```

## Sincronizar `main` com o upstream

Sempre que o HKUDS/DeepTutor tiver novidades:

```bash
git checkout main
git fetch upstream
git merge --ff-only upstream/main
git push origin main
```

O `--ff-only` garante que a `main` nunca diverge — se esse comando falhar, é sinal de que algo
foi commitado direto nela por engano.

## Trazer as atualizações do `main` para dentro da `develop`

> **Não faça este merge direto na `develop`.** Use o roteiro com branch descartável, baseline e
> testes em [`SYNC_UPSTREAM_BR.md`](SYNC_UPSTREAM_BR.md). Os comandos abaixo mostram só a ideia.

```bash
git checkout develop
git merge main
git push origin develop
```

Se o upstream mexeu nos mesmos arquivos que você customizou (ex: `web/locales/`, `web/i18n/`),
pode dar conflito aqui — é esperado. Resolva mantendo sua tradução/customização e aceitando as
mudanças de código do upstream.

## Por que merge, e não rebase

A `develop` (e a `custom-pt-br`, que a originou) já foi enviada para o `origin` — rebasear
repetidamente exigiria `push --force` a cada sincronização, o que é arriscado numa branch
compartilhada. Merge preserva o histórico e não precisa de force-push.

## Notas de compatibilidade

- **SDK Anthropic (temperature):** o SDK `anthropic` 1.0+ removeu `temperature`/`top_p`/`top_k`
  do Messages API, e o `messages.stream()` passou a rejeitar esses kwargs — o que quebrava o chat
  com `unexpected keyword argument 'temperature'`. O provider
  (`deeptutor/services/llm/provider_core/anthropic_provider.py`) agora omite esses parâmetros por
  detecção de versão do SDK, e o pin foi fechado para `anthropic>=2.0.0,<3.0.0`. Se você precisar
  subir ou baixar a major do SDK, revise esse gate.

## Histórico

- `custom-pt-br` — branch original onde a localização pt-BR foi desenvolvida (estrutura de
  i18n, traduções de UI e prompts do backend, default de idioma). Mantida como registro
  histórico; o trabalho ativo continua na `develop`.

## Estratégia de `data/` (config vs. dado real de usuário)

`data/` nunca é versionada neste repositório (está no `.gitignore` — contém API keys e outros
segredos). Isso resolve o problema de segredo, mas cria outro: sem histórico, fica difícil saber
o que mudou e o que é seguro reenviar pro servidor sem apagar uso real de aluno.

### Rastreamento local

`data/` tem seu **próprio repositório git**, independente deste (`data/.git`, com seu próprio
`.gitignore` — exclui `parse_cache/`, `user/logs/` e os índices de KB, que não são portáveis e
precisam ser reconstruídos em cada ambiente). O repo principal não enxerga isso, já que `data/`
está totalmente ignorada por ele.

```bash
cd data
git log --oneline        # histórico de mudanças na configuração
git diff                 # o que mudou desde o último commit
git add -A && git commit -m "descrição da mudança"
```

Rode um commit aqui sempre que fizer uma mudança deliberada (criar um Partner, montar uma KB,
ajustar Settings) — isso vira seu registro de "o que precisa ir pro servidor".

### Config vs. dado real — a distinção que importa pro deploy

| Tipo | Exemplos | Regra |
|---|---|---|
| **Config** (você constrói, seguro reenviar) | `partners/*/config.yaml`, `partners/_souls.yaml`, `knowledge_bases/*/raw/` (documentos originais), `user/settings/*.json` | Pode sobrescrever no servidor a qualquer momento — é intencional |
| **Dado real** (se acumula com uso, nunca sobrescrever depois do primeiro deploy) | `system/auth/users.json` (contas), `users/` (dados por usuário, multi-user), `partners/*/sessions/` (histórico de conversa), `partners/*/workspace/memory/` (memória aprendida do partner), `user/chat_history.db`, `memory/` | Depois que o servidor tiver usuário real, um `rsync`/cópia por cima **apaga isso**. Nunca reenviar depois do go-live |
| **Índice de KB** (regenerável, não portável) | `knowledge_bases/*/version-*/` | Nem config nem dado real — recalculado. Sempre reindexar após restaurar em ambiente novo (caminho absoluto, ver `data/README_RESTORE.md`) |

### Deploy: primeira vez vs. depois

- **Primeiro deploy**: servidor está vazio, sem risco — copia tudo (`data/README_RESTORE.md` tem o passo a passo).
- **Deploys seguintes**: envie só a camada de **Config**, nunca a pasta inteira. Exemplo com `rsync`:
  ```bash
  rsync -avz \
    --exclude 'system/auth/users.json' \
    --exclude 'users/' \
    --exclude '*/sessions/' \
    --exclude '*/workspace/memory/' \
    --exclude 'user/chat_history.db' \
    --exclude 'memory/' \
    --exclude '*/version-*/' \
    --exclude 'parse_cache/' \
    --exclude 'user/logs/' \
    data/ usuario@servidor:/caminho/deep-tutor-br/data/
  ```
  Revise essa lista de exclusão sempre que uma nova categoria de dado real aparecer (ex: ao
  ligar `auth_enabled` pra multi-usuário, `data/users/` passa a existir de verdade).
