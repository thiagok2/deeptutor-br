# DeepTutor BR — Guia de Desenvolvimento

Este é um fork do [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor), mantido para adicionar
localização pt-BR e customizações próprias, enquanto continua recebendo as atualizações do
projeto original.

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
