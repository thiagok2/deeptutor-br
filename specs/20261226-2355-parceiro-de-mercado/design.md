# Design: parceiro especialista em mercado

## D1. Identidade

- id `especialista-em-mercado`, nome "Especialista em mercado (equipe EduTrilha)", idioma pt.
- Ferramentas como os parceiros do gestor (`BUILTIN` de `specs/20261220-1500-parceiros-gestor/criar_parceiros.py`), sem MCP.
- Modelo: o mesmo perfil dos parceiros do gestor em produção (`model-gpt-5-4-gestor`). Testes de bateria, se houver, no
  gpt-4.1-mini.

## D2. Acesso (R1)

Partner criado pelo administrador e sem concessão fica só na conta dele (`_admin_partner_summary` em
`deeptutor/api/routers/multi_user.py` só o oferece para conceder; nada concede sozinho). Não entra em
`mapa_parceiros_gestor.json`, `mapa_parceiros.json` nem `parceiros_normas.json`.

## D3. Base `mercado` (R2)

Todos os `.md` de `conhecimento/mercado/`. Troca da base igual à dos parceiros do gestor: apagar e recriar a base, depois
tirar e pôr o ativo no parceiro (o parceiro guarda cópia).

## D4. Alma (R3, R4)

`alma.md` nesta pasta, com o bloco de recusa no topo. Regras: base primeiro; fato com fonte e ano, leitura marcada;
valor homologado; comparar redes por aluno; nunca nome de pessoa; dizer o estado e o período coberto; quando faltar o
estado, dizer que a base ainda não tem.

## D5. Publicação

`publicar.py` nesta pasta: cria ou atualiza a base `mercado` e o parceiro (`--url`, token só por `DEEPTUTOR_TOKEN`,
sem `--executar` só mostra o plano). Serve ao tutor local e à produção.
