# Design: ver como uma pessoa

## A regra que mantém o código simples
Um módulo, `deeptutor/edutrilha/ver_como.py`, e **uma** pergunta que o resto do código faz:

```python
conta_da_tela() -> str | None
# não administrador: a própria conta
# administrador vendo como alguém: a conta da pessoa
# administrador sem "ver como": None
```

Toda leitura do EduTrilha que hoje usa `get_current_user().id` para achar **perfil, política, Ficha ou parceiro** passa
a usar `conta_da_tela()`. Escrita (histórico, memória, cadernos, cota) continua com a conta real. Os testes de guarda
listam os pontos de leitura, para um sync com o upstream não esconder um caminho que esqueceu da regra.

## Servidor
- `ver_como.py`: `iniciar(admin_id, conta_id)`, `encerrar(admin_id)`, `sortear(admin_id, grupo)` (`professor` = docente
  com turmas; `gestor`), `pessoa_vista(admin_id)` e `conta_da_tela()`. Guarda em
  `data/system/edutrilha/ver_como/<admin_id>.json` (`{"conta", "desde"}`), validade de 8 h. Auditoria em
  `multi_user.audit` (início, fim, sorteio).
- Rotas (só administrador), em `/api/edutrilha/ver-como`: `GET` (quem está sendo visto), `POST {conta_id}`,
  `POST /sortear {grupo}`, `DELETE`.
- Ligações (cada uma uma linha):
  - `multi_user/learning_access.learning_policy_for_user`: administrador → política da pessoa vista (ou nenhuma).
  - `api/routers/auth.py` status: `perfil` da tela e o campo `ver_como` (nome e perfil), para a faixa.
  - `edutrilha/politica_docente.perfil_da_conta` fica como está; quem muda é quem chama (passa `conta_da_tela()`).
  - `contexto/ligacao.py`, `contexto/api.py`, `ficha/api.py` (`/ficha`, `/meu-parceiro`): trocam a conta real por
    `conta_da_tela()` e o teste `is_admin` por "sem conta da tela".

## Tela
- `useListaGuiada`: o administrador sem "ver como" vê tudo; vendo como alguém, a lista do perfil da pessoa (vem do
  status, não mais do navegador). Sai `PREVIA_KEY`/`definirPrevia`.
- `GuiadaComposer`: "Ver como professor" e "Ver como gestor" chamam o sorteio.
- Faixa `FaixaVerComo` no alto, com sortear outro e voltar.
- Lista de usuários do admin: botão "Ver como" nas contas ligadas ao EduTrilha.
- Depois de iniciar, sortear ou encerrar, a tela recarrega (perfil, Ficha e parceiro vêm todos do servidor).
