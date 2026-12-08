# Acompanhar o upstream (HKUDS/DeepTutor) com segurança

Roteiro para trazer atualizações do projeto original sem arriscar a `develop`
(que é o que roda em produção). Complementa `README_DEV_BR.md`. Última
aplicação: merge do upstream v1.7.x, em dez/2026.

## Princípios

1. **Nunca fazer o merge direto na `develop`.** Sempre numa branch descartável
   `sync/<tag-ou-data>`, num worktree separado.
2. **`main` espelha o upstream.** Nada do fork vive nela.
3. **O fork guarda o mínimo de diferenças.** Cada arquivo do upstream que o fork
   altera vira um possível conflito. Preferir sobreposições (overlays) a editar
   arquivos do upstream.
4. **Os dados (`data/`) nunca entram no git.** Contêm chaves de API.
5. **Só vai para a `develop` o que passou nos testes** e foi comparado com um
   baseline do upstream puro.

## Onde moram as customizações do fork

| O quê | Onde | Observação |
|---|---|---|
| Textos em português | `web/overlays/pt-BR.json` | Carregado por cima do bundle `pt` do upstream em `web/i18n/init.ts`. A chave é o texto em inglês. |
| Código do idioma | `pt` (único) | `pt-BR` salvo é normalizado para `pt`. Não criar `web/locales/pt-BR`. |
| Prompts em português | `deeptutor/**/prompts/pt/` | A regra de matemática é `{{shared:math_latex}}`. |
| Idioma padrão | `interface_settings.py` e `web/i18n/languages.ts` | Padrão `pt`. |
| Voz desligada por padrão | `web/lib/page-customization.ts` | |
| Marca (Meu Tutor EPT) | `web/components/branding/*`, `SidebarShell.tsx` | |
| Perfil do aluno (nome, série, nascimento, bio) | `identity.py`, `auth.py`, `profile-api.ts`, páginas de registro, perfil e admin | O `_canonical_record` do upstream descarta campos desconhecidos: os 4 campos precisam ser mantidos lá, senão o perfil some na próxima gravação. |
| Política de `exec` nos pipelines de pergunta e pesquisa | `agents/question/pipeline.py`, `agents/research/pipeline.py` | Guardada por `tests/fork/test_exec_policy_in_pipelines.py`. |
| Modelo removido não trava conversa | `services/model_selection/stale_fallback.py` + 4 linhas em `services/session/turns/request_preparer.py` | Guardada por `tests/fork/test_stale_llm_selection.py`. |
| Pin de dependências | `deeptutor/modules/manifests/*.json` | `anthropic>=2,<3` e `opentelemetry-*<1.46` (o FastAPI atual quebra com otel mais novo). |

Testes do upstream que divergem de propósito do fork e foram ajustados: ver
os arquivos em `web/tests/` e `tests/` tocados no commit `0d44949e5`.

## Passo a passo

```bash
# 1. Atualizar o espelho
git fetch upstream
git checkout main && git merge --ff-only upstream/main && git push origin main

# 2. Criar a área isolada
git worktree add ../deeptutor-br-sync -b sync/<nome> develop
cd ../deeptutor-br-sync
git merge --no-commit upstream/main     # rerere reaproveita resoluções antigas

# 3. Resolver conflitos
#    - Textos: pelo overlay, não pelos catálogos web/locales/*
#    - Arquivos gerados: NÃO resolver à mão, regenerar:
#        python scripts/sync_module_requirements.py      (requirements/**)
#        python scripts/build_router_index.py            (deeptutor/api/router_index.json)
#    - Revisar cada ponto da tabela acima
```

### Verificação (todas antes de ir para a `develop`)

1. **Baseline**: um worktree do upstream puro (`deeptutor-br-baseline`) com os
   mesmos testes. A falha que também ocorre no baseline não é regressão do fork.
2. **Backend**: `pytest tests -q` num venv novo (`uv venv .venv-sync` + `uv pip
   install -r requirements.txt`). Comparar a lista de falhas com o baseline.
3. **Frontend** (em `web/`): `npm ci`, `npm run typecheck`, `npm run test:unit`,
   `npm run test:node`. `npm run i18n:audit` reclama das chaves próprias do
   fork (esperado: manter fora dos catálogos do upstream).
4. **Instalação limpa dos requirements**: o venv de teste e a imagem Docker não
   resolvem dependências da mesma forma. No merge de dez/2026 os testes
   passaram e a imagem subiu quebrada (otel incompatível com o FastAPI). Antes
   do push, instalar `requirements.txt` num venv novo e subir o backend, ou
   construir a imagem localmente.
5. **Subir o app local** (`deeptutor start --dev`) e conferir idioma, marca,
   registro/perfil e um chat. As dependências novas pedem `uv pip install -r
   requirements.txt` e `npm ci` no ambiente principal.

### Promoção

```bash
git add -A && git commit -m "chore(sync): merge upstream mantendo customizações do fork"
git tag pre-sync-<nome> develop           # ponto de volta
cd ../deeptutor-br && git merge --ff-only sync/<nome>
git push origin develop pre-sync-<nome>   # a Action publica latest e sha-<commit>
```

Depois do build, reiniciar o serviço no Coolify (`control restart` do serviço)
e conferir `GET /api/auth/status`, `/chat` e os logs.

## Rollback

- Código: a imagem anterior fica em `ghcr.io/thiagok2/deeptutor-br:sha-<commit
  anterior>`. Apontar o serviço para essa tag e reiniciar.
- Git: `pre-sync-<nome>` marca a `develop` anterior.
- Dados: o volume `deeptutor-data` não é tocado pelo deploy. Antes de uma
  mudança que altere formato de dados, copiar o volume.

## Armadilhas já encontradas

- **Seleção de modelo antiga** (`Invalid LLM selection: selected profile/model
  was not found`): o fork agora troca sozinho pelo modelo ativo (ver tabela).
- **Formato de modelos mudou** (`connections` + `profiles`). O modelo antigo não
  foi migrado: reconfigurar em `/settings/quick-setup`.
- **Chave de API**: a OpenAI mostra a chave uma única vez. Uma chave por
  ambiente, colada só na tela de configuração.
- **`data/` do worktree** é separado do `data/` do projeto principal.
- **Video Gen** vem habilitável no upstream; só gera custo se houver modelo de
  vídeo configurado.
- **Arquivos gerados** (`requirements/**`, `router_index.json`): sempre
  regenerar, nunca resolver conflito neles.

## Depois de promover

```bash
git worktree remove ../deeptutor-br-sync && git branch -d sync/<nome>
git push origin --delete sync/<nome>   # só se tiver sido publicada
```
