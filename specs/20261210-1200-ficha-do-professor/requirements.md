# Requirements Document: ficha do professor

> Versão 1 (10/12/2026), rascunho para aprovação. Nada foi alterado no código.
> **Decisão de 10/12/2026 (Thiago): a Ficha é uma consulta direta ao banco do EduTrilha** (views `tutor_leitura`), não uma API. O requisito 1 (API) e a validade de 24 h do requisito 2 valem assim: consulta direta, cache curto em memória (10 min) e cópia em JSON só como reserva por até 24 h se o banco cair. Banco inacessível = sem ficha (`None`), nunca erro. Implementação: `deeptutor/edutrilha/ficha/`; SQL para a equipe: `views_tutor_leitura.sql`.

## Introduction

O EduTrilha sabe mais sobre o professor do que o login informa: **escola,
formação, turmas e estações**. O Tutor precisa desses dados para três coisas:
a visão do gestor escolar na cota de uso, os atalhos da home guiada (hoje com
exemplos) e o tom das respostas.

A **Ficha_do_Professor** é a cópia de leitura desses dados, buscada no
EduTrilha por **API** e guardada em **JSON** (nosso armazenamento de objetos).
É **uma peça só**, usada pelas três frentes.

Regra de ouro (Thiago, 10/12/2026): **dados de alunos podem ficar guardados
conosco e no EduTrilha, mas nunca vão para a IA; para a IA vão só
identificadores.**

**Incluído:** o contrato com o EduTrilha, a busca, a cópia, o que pode ir para a IA e como o Tutor usa a ficha.
**Excluído:** gravar qualquer coisa no EduTrilha; o conteúdo pedagógico das estações; a edição dos dados pelo professor.

## Glossary

- **Ficha_do_Professor**: dados do professor vindos do EduTrilha (escola, formação, turmas, estações).
- **Fonte_da_Ficha**: o jeito de buscar (hoje API; amanhã pode ser o banco do EduTrilha).
- **Dado_Pessoal**: tudo que identifica uma pessoa (nome, CPF, e-mail, data de nascimento, foto); vale para professor e aluno.
- **Identificador**: código opaco (UUID) que não revela quem é a pessoa sozinho.
- **Contexto_para_IA**: o que o Tutor envia ao modelo a partir da ficha.
- **Máscara**: a substituição reversível de dado pessoal por identificador, feita antes do modelo e desfeita só na tela.

## Requirements

### Requisito 1: Buscar no EduTrilha pela API

**User Story:** Como responsável pelo produto, quero um caminho único e oficial para os dados do professor.

#### Critérios de Aceitação

1. THE Tutor SHALL buscar a ficha na API do EduTrilha, pelo identificador do professor, com a mesma conta de serviço do login.
2. THE Tutor SHALL isolar a busca atrás de uma **Fonte_da_Ficha**, de modo que trocar a API pelo banco do EduTrilha mude um único arquivo.
3. THE contrato (campos, tipos, erros) SHALL ficar escrito em documento e ser entregue à equipe do EduTrilha (ver design §3).

### Requisito 2: Cópia guardada em JSON, com validade

**User Story:** Como professor, quero entrar mesmo se o EduTrilha estiver lento.

#### Critérios de Aceitação

1. THE Tutor SHALL guardar a ficha em um arquivo JSON por professor, com a data da busca e a versão do formato.
2. THE cópia SHALL ser considerada fresca por **7 dias** (decisão de 10/12/2026: 24 h é curto; os dados mudam pouco); WHEN o professor entrar com a cópia mais velha que isso THEN THE Tutor SHALL usá-la mesmo assim e buscar de novo em segundo plano, **sem atrasar o login**.
3. IF o EduTrilha falhar THEN THE Tutor SHALL continuar reutilizando a última cópia, por até 30 dias, e registrar a falha.
4. IF não houver cópia nenhuma THEN THE Tutor SHALL funcionar como hoje (sem estações reais, sem escola), nunca bloquear a entrada.
5. THE Administrador SHALL poder forçar a atualização da ficha de um professor.

### Requisito 3: Dados pessoais nunca vão para a IA

**User Story:** Como responsável legal pelos dados, quero garantia de que nada pessoal chega ao modelo, sem atrapalhar o professor.

Abordagem (decisão de 10/12/2026): em vez de proibir o professor de citar alunos, o Tutor **substitui** os dados sensíveis por identificadores antes de enviar ao modelo e **devolve** os nomes só na tela.

#### Critérios de Aceitação

1. THE Tutor SHALL classificar **cada campo** da ficha como "pode ir para a IA" ou não, e o padrão de um campo novo SHALL ser "não".
2. THE Tutor SHALL substituir, em **todo** texto enviado ao modelo, nomes de alunos (e do próprio professor), CPF, e-mail, telefone e matrícula por identificadores (por exemplo `ALUNO_7F3A`), usando os dados que já conhece da turma do professor e padrões gerais (CPF, e-mail).
3. THE substituição SHALL cobrir **todas as réplicas** do dado: nome completo e primeiro nome, maiúsculas e minúsculas, com e sem acento, abreviações (`Maria S.`), e o mesmo dado em mensagem atual, histórico, anexos, resumos, memória, títulos e notas.
4. THE substituição SHALL respeitar limites de palavra, para que `Ana` não altere `Mariana` nem `banana`, e SHALL tratar primeiro os nomes mais longos.
5. IF dois alunos tiverem o mesmo primeiro nome THEN THE Tutor SHALL usar identificadores distintos e SHALL NOT trocar o primeiro nome isolado (ambíguo), avisando o professor para usar o nome completo.
6. THE Tutor SHALL fazer a substituição no **último passo antes da chamada ao modelo** (um ponto único), de modo que nenhuma rota, anexo ou histórico guardado a contorne.
7. THE Tutor SHALL devolver os nomes **só na tela**, trocando o identificador pelo nome na resposta exibida; o texto guardado e o enviado à IA continuam com o identificador.
8. THE Tutor SHALL poder guardar os dados dos alunos para a tela, em arquivo separado da parte enviada à IA.
9. IF um identificador de aluno não existir na ficha do professor THEN THE Tutor SHALL mostrá-lo como "aluno não encontrado" e nunca inventar nome.
10. THE Tutor SHALL ter testes que falham se qualquer nome, CPF ou e-mail dos dados de teste aparecer no texto que vai ao modelo, inclusive em réplicas (histórico, anexo, variações de acento e caixa).

### Requisito 4: O que a ficha alimenta

**User Story:** Como professor, quero que o Edu conheça minha escola, minhas turmas e minhas estações.

#### Critérios de Aceitação

1. THE home guiada SHALL montar os atalhos Explicar, Planejar e Praticar a partir das **estações** do professor, trocando os exemplos de hoje.
2. THE cota SHALL usar a **escola** para limitar a visão do Gestor_Escolar.
3. THE Tutor SHALL poder usar **formação** e **etapa/componente das turmas** para ajustar o tom e o nível, sem mencionar dados pessoais.
4. IF o professor não tiver estações THEN THE Home SHALL manter os atalhos genéricos atuais.

### Requisito 5: Privacidade e transparência

#### Critérios de Aceitação

1. THE Tutor SHALL guardar só o necessário (mínimo de campos) e SHALL mostrar ao professor, na página de perfil, o que o Edu sabe sobre ele.
2. THE arquivos da ficha SHALL ter permissão privada, como os demais arquivos de conta.
3. WHEN uma conta for desativada THEN THE Tutor SHALL apagar a ficha em até 30 dias.

## Perguntas em aberto

1. **Resolvida:** acesso direto ao banco por views de contrato (decisão de 10/12/2026). O pedido à equipe do EduTrilha está em `specs/docs/pedido-ao-edutrilha-acesso-do-tutor.md`; a API deixou de ser o caminho.
1b. **Resolvida em 10/12/2026:** o banco do EduTrilha (Postgres) foi consultado em modo leitura; os campos reais estão no design §3. As conexões Oracle do MCP não eram o banco certo.
2. Estações: o EduTrilha tem faixas por turma e componente (`trilhas.grupos`). Entram só as da rodada atual ou também o histórico?
3. **Formação** não existe no banco; há `cargo`, `especialidade` e `tags`. O EduTrilha cria o campo ou usamos esses?
4. **Resolvida:** pode, e o banco já modela vários vínculos (`vinculos_escola`); o gestor escolar vê professores com vínculo ativo na escola dele.
