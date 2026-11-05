# DeepTutor BR — Guia de Desenvolvimento

Este é um fork do [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor), mantido para adicionar
localização pt-BR e customizações próprias, enquanto continua recebendo as atualizações do
projeto original.

## Como rodar (terminal)

Este checkout já está configurado (venv em `.venv/`, workspace em `data/`) — não precisa repetir
`pip install` nem `deeptutor init`:

```bash
cd ~/desenv/workspace/deep-tutor/deep-tutor-br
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
