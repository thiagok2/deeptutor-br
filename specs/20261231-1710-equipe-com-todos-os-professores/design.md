# Design: Equipe e cota com todos os professores do EduTrilha

Status: aprovado pelo Thiago em 31/12/2026. Requisitos: [requirements.md](requirements.md).

Nada do upstream muda: a rota `GET /api/edutrilha/usuarios` e a tela `/professores` já são do fork.

## D1. Quem é a equipe: uma consulta à view que já existe (R1, R5)

Arquivo novo `deeptutor/edutrilha/ficha/equipe.py`:

```python
FUNCOES_DA_EQUIPE = ("DOCENTE", "GESTOR_ESCOLAR")   # P1

def pessoas_da_equipe(redes: set[str] | None, agora: float | None = None) -> list[PessoaDaEquipe] | None
```

- Uma consulta só, pela `fonte.consultar` que já existe (leitura, prazo curto, nunca levanta):
  `SELECT professor_id, nome_exibicao, funcao, escola_id, escola_nome, rede_id, rede_nome
   FROM tutor_leitura.professor_escolas WHERE funcao = ANY(%s) [AND rede_id = ANY(%s)]`.
  `redes=None` (admin) não filtra a rede.
- Agrupa por `professor_id`: nome, funções, escolas (a primeira é a principal, como hoje) e redes.
  `PessoaDaEquipe` é um `dataclass` congelado, sem CPF, telefone nem e-mail (a view não os tem).
- Guarda o resultado por 5 minutos, por conjunto de redes (dicionário em memória, como o `_cache_escolas` da Ficha).
  Em erro, devolve a última leitura guardada se houver; senão `None`.
- Nenhum dado de aluno: a view `professor_escolas` não tem estudantes.

## D2. A lista junta equipe e contas (R1, R2, R3, R4)

`GET /api/edutrilha/usuarios` (em `ficha/api.py`) passa a montar as linhas assim:

1. `pessoas = equipe.pessoas_da_equipe(redes_do_ator)`; contas = `_contas()` como hoje, indexadas por `edutrilha_id`.
2. Uma linha por pessoa da equipe. Se a pessoa tem conta: `id` da conta, nome da conta, perfil da conta, uso da
   cota, CPF (só admin) e ações, como hoje. Sem conta: `id = "et:<professor_id>"`, nome e função vindos da view,
   `conta = false`, sem uso nem ações.
3. Contas do alcance que não estão na view (por exemplo, gestor da rede, ou vínculo encerrado) entram também, como
   hoje, para ninguém sumir da tela.
4. Campos novos em cada item:
   - `conta: bool`;
   - `situacao`: `"usou"` (tem conta e conversou), `"entrou"` (tem conta, nunca conversou) ou `"nao_entrou"`;
   - `ultimo_uso`: data ISO da última conversa (`painel/numeros._ultimo_uso`, que só olha a data do arquivo do
     histórico: barato) ou `null`;
   - `entrou_em`: `created_at` da conta ou `null`.
5. Ordem (R2, P2): `usou` do `ultimo_uso` mais recente ao mais antigo; depois `entrou` do `entrou_em` mais recente;
   depois `nao_entrou` em ordem alfabética (sem acento, como hoje). Empate: nome.
6. Filtros: `q`, `escola`, `rede` como hoje, valendo para todos. Novo `acesso=todos|acessaram|nao_entraram`
   (`acessaram` = `usou` + `entrou`).
7. `resumo` na resposta, calculado depois de `q/escola/rede` e antes de `acesso` (para dizer "N de M"):
   `{"pessoas": M, "acessaram": N, "usaram_7_dias": K}`.
8. Paginação e `por_pagina` como hoje; o uso da cota continua lido só para a página que aparece.
9. Sem o EduTrilha (`pessoas is None`): a lista é só de contas, como hoje (`integracao: false`), com `situacao`
   calculada do mesmo jeito; o `resumo` conta só as contas.

Gestor da rede: o alcance é o de hoje (`_redes_permitidas`); a consulta já filtra pelas redes dele, então ele nunca
recebe pessoa de outra rede (R1.1). O admin vê todas as redes.

## D3. A tela (R2, R3, R6)

`web/features/edutrilha/identidade/ProfessoresPage.tsx`, no padrão de `brand/tela.ts`:

- `CabecalhoDaPagina` "Equipe e cota" com a etiqueta de destaque "N de M acessaram o Tutor".
- Três quadros pequenos (`QUADRO_DO_NUMERO`, grade de 3): **Pessoas** (M), **Acessaram** (N), **Usaram em 7 dias**
  (K). A explicação longa ("uso é quanto cada um já usou do limite…") vai para uma `Dica`.
- Filtro rápido em três botões (`aria-pressed`): Todos · Acessaram · Ainda não entraram. A busca e os campos de
  escola e rede ficam na mesma linha no computador.
- Situação em etiqueta na linha:
  - `usou`: verde suave, "Usou hoje" / "Usou ontem" / "Usou há N dias";
  - `entrou`: azul suave, "Entrou, ainda sem conversa";
  - `nao_entrou`: cinza, "Ainda não entrou", e a linha com texto mais apagado.
  Quem acessou fica em cima; entre os dois grupos, uma linha fina "Ainda não entraram (X)" separa a lista (só no
  filtro Todos).
- Nome com link para a Ficha só quando há conta; sem conta, nome em texto simples.
- Colunas "Uso" e ações ("Ver como", "Zerar uso") vazias para quem não tem conta.
- Celular (< 640 px): cada pessoa vira um cartão (nome, situação, escola · rede, uso e ações embaixo), sem rolagem
  lateral; feito com as classes `max-sm:` na própria tabela (linhas em bloco), sem duplicar a marcação.

## D4. O que não muda

- Quem abre a tela: admin e gestor da rede (P3).
- O painel do gestor continua com "N professores com conta" (fora desta entrega).
- Nenhuma escrita no banco do EduTrilha; nenhuma tabela nova; nenhuma chamada de IA.

## D5. Testes

- `tests/multi_user/test_edutrilha_equipe_todos.py` (novo), com `equipe.pessoas_da_equipe` simulado:
  - lista junta pessoas sem conta e contas; quem não entrou vem com `conta: false`, sem uso, sem CPF;
  - ordem: usou (mais recente primeiro) → entrou → não entrou (alfabética);
  - filtro `acesso` e `resumo` ("N de M" antes do filtro de acesso);
  - gestor da rede: a consulta recebe só as redes dele;
  - sem EduTrilha: lista só de contas, como hoje;
  - SQL com `funcao = ANY` e só colunas sem dado pessoal sensível (guarda contra CPF/e-mail/telefone no SELECT).
- `tests/multi_user/test_edutrilha_ficha_api.py`: os testes da lista continuam verdes (ajuste só no que mudar de
  formato).
- `web/tests/edutrilha-professores.spec.tsx` (novo): números do topo, filtro rápido, etiquetas de situação, link da
  Ficha só com conta, sem ações para quem não entrou.
- Conferência com o banco local (`edutrilha`, cópia de prod): Maceió deve mostrar 49 pessoas (33 + 17, menos uma com
  as duas funções; conferido no banco local em 31/12).

## D6. Custo e escala

Uma consulta de 50 linhas (Maceió) a cada 5 minutos por conjunto de redes; o `_ultimo_uso` é um `stat` de arquivo por
conta. Para uma rede de milhares de professores, a consulta e a ordenação continuam em memória sem problema; o ponto a
revisar está no `specs/docs/radar-de-escala.md` (anotar: lista da equipe lê a rede inteira a cada 5 min).
