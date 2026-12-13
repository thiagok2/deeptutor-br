# Requirements: banco de questões do Tutor (sementes do EduTrilha, multiplicadas)

> Versão 0.2 (13/12/2026): perguntas abertas respondidas pelo Thiago. `design.md` e `tasks.md` escritos para aprovação.
> Relacionada: `20261213-1000-pei-do-aluno` (adaptação), `20261210-1700-especialistas` (oficina, mini-simulado) e a impressão das folhas (13/12).

## Introdução
O caso clássico **não é o aluno usando o Tutor, é o professor**: ele pede a oficina ao especialista e **imprime** a folha do aluno e a do professor. Hoje o especialista **escreve** os itens do mini-simulado, sem revisão nem calibragem. O EduTrilha já tem itens de prova (`trilhas.itens`) que servem de **norte**. O Tutor precisa de **muito mais itens** do que o diagnóstico, e deve poder **imprimir** (prioridade) ou **usar pelas funções do próprio Tutor** (o aluno resolve, no futuro).

## O que existe (levantado em 13/12/2026, banco de desenvolvimento do EduTrilha)
- `trilhas.itens`: múltipla escolha, **9º ano: 240 de LP e 231 de MT**. Cada item tem código estável (`MT9-3FA2C1`), descritor do Saeb, **nível da escala**, **degrau de Bloom**, texto-base, enunciado, 4 ou 5 alternativas, gabarito, **figura em SVG** (com descrição para leitor de tela), **nota pedagógica** (o erro de cada distrator), versão, revisor e situação (RASCUNHO, REVISADO, ATIVO, APOSENTADO).
- No 9º ano: **314 ATIVOS** (todos marcados como demonstração, dados fictícios) e **157 RASCUNHOS** escritos pela IA e salvos por pessoa (`IA_REVISADA`). Cobertura de 21 descritores de LP e 27 de MT, de 2 a 24 itens por descritor.
- No Tutor (DeepTutor): o `question_bank` é o **caderno do aluno** (questões que ele respondeu), não um banco de itens; há o **gerador de questões** (`agents/question`: planeja e gera por tópico, tipo e dificuldade, com esquema `question_id / options / correct_answer / explanation`), o modo **mimic** (gera a partir de uma prova de referência), a tela de **quiz** (aluno responde) e o caderno de questões.

## Decisões (Thiago, 13/12/2026)
1. O especialista **mistura**: itens do banco no mini-simulado e atividades novas no resto da oficina.
2. **Os itens do EduTrilha são sementes.** O Tutor **multiplica**: na ordem de **5 itens do Tutor para cada item de diagnóstico**.
3. **Rastro entre os dois sistemas por identificador no início do enunciado.** Item importado do EduTrilha leva o id dele; item novo do Tutor leva um id próprio (e, se nasceu de uma semente, aponta para ela).
4. **Revisão:** criar a **estrutura de revisão** agora; por ora, **tudo vale como "revisado pela própria IA"**, inclusive os rascunhos do EduTrilha, **marcado como tal**.
5. **Prioridade é imprimir** (folha do aluno, folha do professor com gabarito). A opção de o aluno resolver no Tutor vem depois, mas o banco já nasce compatível.
6. O **professor escolhe**: imprimir ou usar pelas funcionalidades do Tutor.

## Requisitos
1. **Identificador visível:** todo item começa com `[ID]`. Formatos propostos: item do EduTrilha `[MT9-3FA2C1]`; variante de uma semente `[T-MT9-3FA2C1-3]` (3ª variante da semente); item novo sem semente `[T-MT9-N-7K2Q]`. Vale na folha do aluno (pequeno), na do professor, no caderno e em qualquer exportação.
2. **Banco do Tutor:** guarda cada item com: id, origem (EDUTRILHA, TUTOR_VARIANTE, TUTOR_NOVO), id da semente, componente, ano, descritor, nível da escala, Bloom, texto-base, enunciado, alternativas, gabarito, nota pedagógica, figura (SVG e descrição), situação de revisão e datas.
3. **Revisão (estrutura):** situação por item: `IMPORTADO` (do EduTrilha, com a situação de lá), `GERADO_IA`, `REVISADO_IA`, `REVISADO_PESSOA`, `APOSENTADO`. Por ora, tudo entra como `REVISADO_IA`. A folha do professor mostra a situação de cada item. Quem revisa (pessoa) e quando ficam registrados quando existir.
4. **Multiplicação (meta de 5 por semente; menos se a qualidade não sustentar):** a partir de uma semente, gerar variantes que **mantêm o descritor, o nível e o Bloom**, mudam contexto, números e texto-base, e **trocam os distratores com intenção** (cada erro típico continua representado). **Gabarito conferido** por uma segunda passada (em Matemática, por conta; em LP, pela evidência no texto) antes de entrar no banco. Sem cópia de item de prova externa.
5. **Uso pelo especialista:** ao montar o mini-simulado (e atividades), consultar o banco pelo **descritor, nível e Bloom da estação**, **sem repetir** itens já usados na estação; se faltar, gerar variantes na hora. A resposta cita os ids.
6. **Imprimir:** a folha do aluno (enunciados, texto-base, figura, alternativas, espaço de resposta, ids) e a do professor (gabarito, resolução, nota pedagógica, situação de revisão). Mesmos botões já existentes.
7. **Usar no Tutor (depois):** o mesmo item abre como questão no quiz do Tutor e o resultado volta ao caderno do aluno. O formato do banco já respeita o esquema do quiz do DeepTutor (`question_id`, `options`, `correct_answer`, `explanation`).
8. **Gabarito protegido:** o gabarito e a nota pedagógica só aparecem na folha do professor e para o especialista; nunca na folha do aluno.
9. **Figuras:** itens com SVG saem na impressão com a figura e, no mínimo, a descrição.

## Decisões complementares (Thiago, 13/12/2026)
7. **O banco do Tutor mora no Postgres do EduTrilha**, no esquema `tutor` (que já existe, vazio), com o papel `tutor_app` com escrita só nele.
8. **O Tutor lê as sementes direto das tabelas** (`trilhas.itens`, `trilhas.descritores`), **sem criar views** para isso. Exige concessão de `SELECT` ao `tutor_app` (ver `design.md` §6). Vale também para o PEI (spec `20261213-1000-pei-do-aluno`).
9. **Itens de demonstração podem ir à folha** (misturam bem).
10. **O fator de multiplicação é regra geral de meta (5 por semente), para todos os anos.** Se a qualidade cair, **aceita-se menos de 5**: a qualidade manda (portão de qualidade, requisito 4).

## Recomendação sobre a lógica do DeepTutor
- **Aproveitar:** o **esquema da questão** (compatível com o quiz e o caderno), a **tela de quiz** e o **caderno** (para o uso futuro do aluno), o `question_bank` do aluno e o **laço de gerar um item por vez com reparo de esquema**.
- **Não usar como está:** o gerador `agents/question` completo (explora, planeja, gera por tópico; 2,4 mil linhas) foi feito para "gerar N questões de um tema", não para **multiplicar semente mantendo descritor, nível e Bloom e conferindo gabarito**. Recomendo uma capacidade enxuta de **multiplicação** que reusa o laço de um item e o esquema, e acrescenta a restrição por semente e a conferência do gabarito.
- **Antes de decidir:** um teste pequeno (3 sementes × 5 variantes em MT e LP) para medir **custo, tempo e acerto do gabarito**.
