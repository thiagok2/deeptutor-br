# Tarefas: Equipe e cota com todos os professores do EduTrilha

Status: aprovado pelo Thiago em 31/12/2026 ("aprovado, pode começar pela tarefa 1 e seguir para as demais"; ele não
estará para dar ok nas paradas: seguir, deixando o commit para o ok dele). Design aprovado em 31/12/2026 ([design.md](design.md)).

Regras desta rodada:
- Só local; nada de commit, push ou deploy sem ok.
- Banco do EduTrilha só leitura (view `tutor_leitura.professor_escolas`); nenhuma tabela nova, nenhuma IA.
- Tudo no fork (`deeptutor/edutrilha/`, `web/features/edutrilha/`); nada do upstream.
- Nomes de professores podem aparecer na tela; nunca CPF fora do admin, nunca dado de aluno.
- Pontos de parada para você: tarefas 3 e 6 (conferência na tela).

## Bloco A: servidor

- [x] 1. Equipe da rede (D1)
  - `deeptutor/edutrilha/ficha/equipe.py`: `FUNCOES_DA_EQUIPE`, `PessoaDaEquipe`, `pessoas_da_equipe(redes, agora)`
    com uma consulta pela `fonte.consultar`, agrupamento por `professor_id`, cache de 5 min por conjunto de redes e
    reserva da última leitura em erro.
  - Testes (`tests/multi_user/test_edutrilha_equipe_todos.py`): agrupa funções e escolas; filtra por rede (admin sem
    filtro); cache e reserva; `None` sem conexão; o SQL só pede colunas sem dado sensível.
  - _Requirements: R1.1, R1.3, R5.1, R5.3 · Design: D1_
  - Feito 31/12: `ficha/equipe.py` (consulta com `funcao = ANY` e `rede_id::text = ANY`; gestor com redes vazias não
    consulta e vê ninguém). No banco local: 49 pessoas (32 docentes, 17 gestores escolares) em 0,11 s. 6 testes.

- [x] 2. A lista junta equipe e contas (D2)
  - `ficha/api.py` (`GET /usuarios`): linhas da equipe + contas do alcance fora da view; campos `conta`, `situacao`,
    `ultimo_uso`, `entrou_em`; ordem usou → entrou → não entrou; filtro `acesso`; `resumo` (pessoas, acessaram,
    usaram em 7 dias) antes do filtro de acesso; sem EduTrilha, só contas como hoje.
  - Uso da cota, CPF (admin) e ações só para quem tem conta; `id = "et:<professor_id>"` para quem não tem.
  - Testes: os casos do D5 (junção, ordem, filtro, resumo, alcance do gestor da rede, sem EduTrilha); os testes antigos
    da lista em `test_edutrilha_ficha_api.py` seguem verdes.
  - _Requirements: R1.1, R1.2, R1.4, R2.1, R2.2, R2.4, R3.1, R4.1, R4.2 · Design: D2_
  - Feito 31/12: `GET /usuarios` reescrita; `id` da conta ou `et:<professor_id>`; `resumo`; `acesso` inválido → 422.
    **Achado:** o gestor da rede via a equipe vazia, porque o alcance vinha só das escolas da ficha (e o vínculo dele é
    com a rede). `_redes_permitidas` passou a usar `catalogo.redes_do_papel` (a mesma fonte do painel do gestor), com a
    ficha como reserva; vale também para abrir a Ficha e zerar a cota. 11 testes novos; os da lista, cota, gestor,
    ver como etc. verdes (138).

- [x] 3. Conferência com o banco local (parada)
  - Rodar a rota no Tutor local como admin e como gestor da rede (secretário demo): Maceió com 49 pessoas, contas
    primeiro, tempo de resposta abaixo de 2 s.
  - _Requirements: R1.1, R5.2 · Design: D5_
  - Feito 31/12 (Thiago ausente; seguido sem parar): Tutor local reiniciado; como secretário demo: 49 pessoas, 3
    acessaram (vêm primeiro, "usou"), 46 "não entrou", nenhum CPF, 0,04 s (0,01 s com cache). Admin não conferido (sem
    senha de admin local).

## Bloco B: tela

- [x] 4. Tela no padrão (D3)
  - `ProfessoresPage.tsx`: `CabecalhoDaPagina` "Equipe e cota" com "N de M acessaram o Tutor"; três números;
    explicação na `Dica`; filtro rápido Todos · Acessaram · Ainda não entraram (`aria-pressed`); etiquetas de
    situação ("Usou hoje/ontem/há N dias", "Entrou, ainda sem conversa", "Ainda não entrou"); separador "Ainda não
    entraram (X)"; link da Ficha e ações só com conta.
  - Testes (`web/tests/edutrilha-professores.spec.tsx`): números, filtro (manda `acesso`), etiquetas, link só com
    conta, sem ações para quem não entrou, aviso sem EduTrilha.
  - _Requirements: R2.3, R2.4, R3.1, R4.1, R4.2, R6.1 · Design: D3_
  - Feito 31/12: tela reescrita no padrão; itens sem `conta` (servidor antigo) contam como com conta; "i" na linha da
    etiqueta. Testes: `edutrilha-professores.spec.tsx` (7) e os antigos (`equipe`, `ficha-telas`, `home-guiada`) verdes.

- [x] 5. Celular (D3)
  - Abaixo de 640 px, cada linha vira cartão (`max-sm:` na própria tabela), sem rolagem lateral.
  - Captura no celular, no tablet e no computador.
  - _Requirements: R6.2 · Design: D3_
  - Feito 31/12: em vez de `max-sm:` (largura da tela), a lista vira cartão pela largura da folha (`@container`
    ≤ 680 px no `theme.css`, classes `et-equipe*`): no tablet com a barra lateral a tabela espremia e cortava o "Zerar".
    Escola e Rede lado a lado no celular; a frase de detalhe dos números some na folha estreita. Conferido em captura
    no computador, no tablet e no celular.

- [ ] 6. Suítes, registro e conferência (parada)
  - pytest dos testes do fork mexidos, vitest do fork e `tsc` verdes (exceto as falhas que já existiam).
  - `specs/docs/radar-de-escala.md`: anotar que a lista da equipe lê a rede inteira a cada 5 min (D6).
  - Thiago confere a tela; commit só desta spec, com ok. Push e deploy em passos separados, cada um com ok.
  - _Requirements: todos · Design: D5, D6_

  - Suítes 31/12: vitest inteiro 2228 de 2231 (as 3 de antes); `tsc` 0; `test:node` 1440 de 1443 (os 3 guardas
    antigos, nenhum caso desta tela); pytest `-k edutrilha` 806 ok. Radar de escala: item 13. Falta: conferência do
    Thiago e commit com ok.