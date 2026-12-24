# Fontes rastreáveis

Cada arquivo da base do parceiro do gestor de Maceió tem uma página no Tutor, em `/fontes/<nome>`. Quando a
resposta termina com "Fonte: X.md", o nome vira link para essa página (abre em outra aba, só para quem está logado).

## Peças

| Onde | O que é |
|---|---|
| `conhecimento/gestor/<pasta>/<nome>.anotacao.yaml` | a leitura crítica do arquivo: título, o que esconder, links, alertas |
| `links-oficiais.yaml` | os únicos endereços oficiais que uma anotação pode citar |
| `prompt-de-leitura.md` | o roteiro para a IA ler um arquivo e escrever a anotação |
| `gerar_fontes.py` | junta `.md` + anotação e grava `web/features/edutrilha/fontes/geradas/` e o `alertas.md` desta pasta |
| `alertas.md` | o que a leitura achou de estranho nos números e no texto; quem decide é o Thiago |

A anotação nunca vai para o modelo: `publicar_bases.py` só publica `*.md`.

## Ver o que está desatualizado

```bash
.venv/bin/python specs/20261224-0154-fontes-rastreaveis/gerar_fontes.py --situacao
```

Cada arquivo do escopo sai como `ok`, `sem anotação` ou `anotação velha` (o `.md` mudou depois da leitura; a conta
é pelo `sha256` guardado na anotação).

## Reler um arquivo com a IA

1. Peça a um agente para seguir `prompt-de-leitura.md` com o arquivo `conhecimento/gestor/<pasta>/<nome>.md`.
   Ele lê o arquivo inteiro e escreve `<nome>.anotacao.yaml` ao lado, com o `sha256` atual do `.md`.
2. Confira a anotação: o que foi escondido é só instrução para o modelo? Os alertas fazem sentido?
3. Regere (abaixo). Trecho que não existe mais no `.md`, link fora da lista ou fora dos formatos do Observatório
   aparecem como aviso no terminal e são ignorados.

Se o `.md` só mudou de número (o texto citado nos trechos continua lá), basta atualizar o `sha256` na anotação.

## Regerar as páginas

```bash
.venv/bin/python specs/20261224-0154-fontes-rastreaveis/gerar_fontes.py
.venv/bin/python -m pytest -q specs/20261224-0154-fontes-rastreaveis
cd web && npx vitest run tests/edutrilha-fontes-pagina.spec.tsx tests/edutrilha-fonte-da-resposta.spec.ts
```

As páginas saem no build do Tutor: depois de regerar, é preciso commit e deploy para chegarem à produção.

## Arquivo novo na base

Para ter página, o arquivo precisa estar no escopo de `gerar_fontes.py` (as bases do parceiro de Maceió em
`bases.yaml`). Sem anotação ele ainda ganha página, com o título original e só os links automáticos (escolas e município); o `--situacao` mostra
que falta a leitura.
