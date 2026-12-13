# Requirements Document: especialistas do EduTrilha Tutor

> Versão 0.1, **rascunho de conversa** (10/12/2026). Registra o que o Thiago decidiu e o que falta decidir.
> Nada foi criado na plataforma. Só depois de aprovado este documento, vêm o `design.md` e o `tasks.md`.

## Introdução

O professor conversa com um **especialista**: um parceiro de aprendizagem por componente curricular que o ajuda a
**montar atividades adaptadas à estação dos alunos**, com tom de parceiro e sempre voltado ao Saeb e à base de
conhecimento do projeto. O primeiro será de **Matemática e Língua Portuguesa**, no **9º ano**; depois replicamos aos demais.

## Glossário

- **Especialista**: o nome que usamos para o que a tela chama de **Parceiro** (`Partner` no código). Dois nomes para a mesma coisa.
- **Alma (Soul)**: o jeito de ser do especialista: tom, método, o que nunca faz.
- **Base de conhecimento**: os documentos que ele consulta (matriz do Saeb, escalas, BNCC, material curado).
- **Estação**: o nível do aluno na escala do Saeb (insuficiente, básico, proficiente, avançado; ver spec 058 do EduTrilha).
- **Núcleo comum**: a parte da definição que vale para todos os especialistas; cada componente acrescenta o seu.

## Decisões já tomadas (Thiago, 10/12/2026)

1. **Um especialista por componente curricular**, que sabe trabalhar **todas as estações**. **Começamos pelo 9º ano** (decisão de 10/12/2026), com o que é **genérico** separado do que é **específico** de componente e ano.
2. **Núcleo comum** a todos os especialistas (tom, regras, formato de resposta), mais o que é próprio de cada componente.
3. **Primeiro trabalho: montar atividade**, de preferência **com PDF para imprimir**. Entender o erro de um aluno é secundário. A atividade é **material para os encontros com os alunos** (laboratório, estações), e não uma peça única: vai se construindo **em sequência**, de um encontro ao seguinte, rumo à próxima estação.
4. **100% adaptado à estação e aos alunos**: foca as deficiências e as habilidades da estação.
5. **Tom de tutor parceiro do professor**, sempre.
6. **Norte fixo: o Saeb e a base de conhecimento do projeto.** Pergunta sobre "Saeb" nunca pode virar resposta sobre outro assunto (caso real: a IA respondeu sobre São Sebastião). Isso pede tratamento explícito no especialista.
7. **Dado de aluno:** o Tutor pode identificar aluno, turma e escola; **dado protegido** (laudo, saúde) nunca vai à IA.
8. **Próximos passos de dados:** integrar turmas, alunos e diagnósticos, e o Tutor indicar **atividade individual** a um aluno.
9. **PEI:** o que é específico de um aluno fica no PEI, no EduTrilha. O Tutor **se adapta à parte pedagógica do PEI** (objetivos, estratégias, avaliação adaptada, materiais, o que evitar) e **nunca** recebe laudo, CID, saúde ou anamnese. A fronteira é feita no EduTrilha (view própria, pedido 12), e o PEI **tem prioridade** sobre o cardápio geral de inclusão. Só leitura: o Tutor não escreve no PEI. Ver núcleo, seção 6.
10. **Bases de conhecimento:** a de redação e a de "municípios-teste" foram removidas (só existiam na máquina local).
10. **Poucos recursos de cada vez.** O especialista só ganha o que sabemos dominar e configurar.
11. **O Igor é a referência pedagógica**: revisa a alma e as respostas-modelo, e podemos mandar perguntas a ele a qualquer momento.
12. **Tudo registrado em `.md` e portável** entre a máquina local e a nuvem.
13. **Automatizar e também saber mexer pela tela:** a publicação do especialista é automática (script), mas o Thiago precisa conseguir criar e ajustar o mesmo pelo front. Por isso o script usa as mesmas rotas que a tela, e o documento ensina o caminho manual.
14. **O docente não escolhe parceiro nem base** (decisão anterior, mantida em 11/12/2026). O parceiro certo vem de um **de/para por componente curricular e ano da turma**; as bases ficam anexadas ao parceiro pelo administrador. O docente nunca vê a lista de parceiros ou de bases.

## Requisitos (propostos, a validar)

### Requisito 1: As fontes do especialista são levantadas e validadas

**User Story:** Como responsável pelo produto, eu quero saber de quais documentos o especialista parte, para que ele não responda de memória.

1. THE projeto SHALL levantar o que existe em `docs/` e `drive/` (matrizes do Saeb, escalas de proficiência, BNCC, ReCAL, planilhas) e classificar cada fonte: **entra inteira**, **entra em recorte**, **entra resumida** ou **fica de fora**.
2. THE resumo de cada fonte SHALL ser um `.md` versionado, com a página ou a seção de origem, para o Igor conferir.
3. THE ponto de partida pedagógico (descritores do Saeb, estação do aluno e habilidade da BNCC) SHALL ser proposto a partir dessas fontes e refinado com o Igor antes de virar alma.
4. THE planilhas de simulado SHALL NOT entrar na base (trazem nome de estudante).

### Requisito 2: O especialista responde dentro do escopo

1. WHEN a pergunta citar o Saeb, um descritor, uma estação ou uma habilidade, THE especialista SHALL responder a partir da base, e não de conhecimento geral.
2. IF a base não cobrir a pergunta, THEN THE especialista SHALL dizer que não encontrou, e não inventar.
3. THE especialista SHALL ter um conjunto de perguntas de conferência (incluindo ambíguas, como "Saeb"), executado a cada mudança de alma ou de base.

### Requisito 3: A atividade sai adaptada à estação

1. THE atividade SHALL partir da estação (e, adiante, do aluno ou do grupo), das habilidades e dos descritores dela.
2. THE especialista SHALL produzir a atividade num formato que vire **PDF para imprimir** quando o professor pedir.
3. THE atividade SHALL fazer parte de uma **sequência** para o grupo de alunos: cada encontro retoma o anterior e prepara o próximo, rumo à próxima estação.
4. THE texto SHALL manter o tom de parceiro do professor.

### Requisito 4: Tudo é portável entre local e nuvem

1. THE definição de cada especialista (alma, configuração, lista de bases e documentos fonte) SHALL viver em arquivos do repositório, e não só na tela do administrador.
2. THE publicação SHALL ser repetível contra qualquer instância (local ou nuvem) por uma rotina única, usando a API de administração do Tutor (almas, parceiros e bases têm rotas próprias).
3. THE índice das bases SHALL ser refeito em cada ambiente, porque não é portável.
4. THE dado de uso (conversas, memória) SHALL NOT ser sobrescrito por uma publicação.

### Requisito 5: Textos sugeridos e rodadas de inferência

1. THE sugestões da Home SHALL ser ligadas ao escopo e à etapa do professor, e geradas **fora da tela** (rodadas de inferência), sem chamar o modelo ao abrir a Home.
2. EACH rodada SHALL gerar candidatos por etapa e estação; o Thiago marca os que um professor usaria; os escolhidos ficam em arquivo versionado.

### Requisito 6: o parceiro certo vem do de/para, não de uma escolha do docente

**User Story:** Como professor, eu quero abrir o Tutor e já falar com o especialista da minha turma, sem escolher parceiro nem base.

1. THE sistema SHALL manter um **de/para** entre **(componente curricular, ano)** e **parceiro**. A chave **não** inclui a estação: a oficina regular tem as quatro estações na mesma sala, e a estação entra como **contexto**, não como critério.
2. THE componente e o ano SHALL vir da **turma ativa** do professor (turmas da Ficha, no EduTrilha). Se o professor leciona mais de um componente na turma, o **componente ativo** da conversa define o parceiro.
3. IF não houver parceiro para o par (componente, ano), THEN THE Tutor SHALL dizer que **ainda não há especialista para essa turma**, e não oferecer uma lista de parceiros nem cair num parceiro de outro ano.
4. THE bases de conhecimento SHALL ser anexadas ao parceiro pelo administrador; o docente não as vê nem as escolhe.
5. THE de/para SHALL viver em arquivo versionado (`especialistas/mapa-parceiros.json`, a criar) e ser editável pela administração, como o resto da definição.
6. Na primeira rodada, o Thiago **escolhe o parceiro à mão** (administrador). A resolução automática vem com a integração das turmas.

## Perguntas em aberto

1. Quais documentos de `docs/` e `drive/` entram, e em que forma? (Requisito 1)
2. O ponto de partida pedagógico: como combinar descritor, estação e habilidade da BNCC numa atividade? (perguntas ao Igor)
3. Que forma tem o "PDF para imprimir": folha do aluno, folha do professor com gabarito, ou as duas?
4. Que identificação de aluno a atividade individual usará (nome na tela, código para o modelo, ou nome também)?
5. O Parceiro "Tutor de Redação" (ENEM) sai também?

6. Como a sequência de encontros é registrada: por grupo de alunos, por turma, ou numa nota do professor? (ver o que a Ficha e os diagnósticos oferecem)

## Estrutura dos arquivos (genérico x específico)

Pacote para validação do Igor, em `especialistas/pacote-igor/`:

- `00-leia-primeiro.md`: roteiro e perguntas para o Igor.
- `01-nucleo-comum.md`: **GENÉRICO**, vale para todos (identidade, tom, estrutura do encontro, estação, norte no Saeb, inclusão e neurodiversidade, limites).
- `02-matematica-9ano.md` e `03-lingua-portuguesa-9ano.md`: **ESPECÍFICOS**, **um só documento por componente e ano**. Partes 1 a 3 são referência (banco do EduTrilha + ReCAL); Partes 4 a 6 são propostas pedagógicas (como ensinar por estação, sequências de encontros com folhas para imprimir, verificação rápida).

Como são produzidos:

- `scripts/montar_documento_especialista.py` junta o banco do EduTrilha (Saeb) e o PDF do ReCAL, e acrescenta as partes pedagógicas.
- `scripts/extrair_recal.py` lê a tabela do ReCAL (habilidade, objeto do conhecimento e DESDP).
- `especialistas/fontes/<componente>-<ano>-metodos.md`: as partes pedagógicas, **escritas por nós**, editáveis.
- Para atualizar: edite o arquivo de conteúdo e rode o script (instruções no topo dele). Os `.md` de `pacote-igor/` são gerados; não editar à mão.
