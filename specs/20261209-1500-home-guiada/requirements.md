# Requirements Document: home guiada do EduTrilha Tutor

> Versão 4 (09/12/2026: atalhos partem das estações), rascunho para aprovação (decisões de 09/12/2026 incorporadas). Nada foi alterado no código.

## Introduction

O Tutor nasceu como uma ferramenta aberta, com muitos recursos à mostra. O
EduTrilha Tutor é um **parceiro de aprendizagem do professor**, e a experiência
deve ser **guiada**: poucas coisas visíveis, todas fáceis de entender, sem que
o sistema pareça incompleto.

Três princípios, ditos pelo Thiago em 09/12/2026, orientam tudo:

1. **Custo mínimo.** O que gasta IA sem ajudar o professor fica fora.
2. **Só o que faz sentido numa experiência guiada.** Recurso que exige
   configuração ou conhecimento técnico não aparece ainda.
3. **O que está visível, o Thiago domina e o professor usa sem formação.**
   Cada botão precisa ter um nome claro e um resultado previsível.

Os recursos retirados **voltam aos poucos**, depois de configurados e
testados, sem refazer a tela. Por isso a retirada é uma **lista de liberação**
(o que aparece), e não uma remoção do código.

**Incluído:** a home (tela depois do login), a caixa de mensagem, a barra de
opções abaixo dela, os atalhos, as ideias e a barra lateral.

**Excluído:** o conteúdo dos recursos retirados, novos recursos, e a
experiência do Administrador, que continua completa.

## Glossary

- **Home**: a tela depois do login, com a saudação e a caixa de mensagem.
- **Professor**: pessoa autorizada que não é Administrador (inclui os gestores).
- **Administrador**: quem configura o Tutor; vê tudo.
- **Recurso_Guardado**: recurso retirado da vista do Professor, mas que continua no código e pode ser liberado.
- **Lista_de_Liberação**: o arquivo único que diz o que o Professor vê.

## Requirements

### Requisito 1: O Professor vê só o essencial

**User Story:** Como professor, quero uma tela simples, para começar a usar sem treinamento.

#### Critérios de Aceitação

1. THE Home SHALL mostrar ao Professor somente os itens da Lista_de_Liberação.
2. THE Tutor SHALL manter a caixa de mensagem, o envio e o anexo de arquivo visíveis, e o menu do **+** SHALL oferecer somente o que tiver conteúdo pronto (hoje, anexar arquivo).
3. THE Tutor SHALL ocultar do Professor o que gasta custo sem ajudar a aprendizagem ou que exige conhecimento técnico (ver tabela abaixo).
4. THE Home SHALL parecer completa: sem espaços vazios, rótulos cortados ou botões que levem a telas vazias.

### Requisito 2: O Administrador não perde nada

**User Story:** Como administrador, quero ver tudo, para configurar e testar antes de liberar.

#### Critérios de Aceitação

1. THE Administrador SHALL ver a Home completa, exatamente como hoje: **nada muda para ele**.
2. WHERE a prévia estiver incluída, THE Tutor SHALL oferecer ao Administrador um botão opcional que mostra a Home como o Professor a vê, desligado por padrão.

### Requisito 3: Liberar aos poucos

**User Story:** Como responsável pelo produto, quero liberar um recurso quando estiver pronto, sem programar.

#### Critérios de Aceitação

1. THE Tutor SHALL guardar a Lista_de_Liberação em um único lugar, com uma linha por recurso.
2. WHEN um recurso for liberado na lista THEN THE Tutor SHALL mostrá-lo ao Professor sem outra alteração.
3. THE Tutor SHALL ter um teste que falhe se a Home do Professor mostrar um recurso fora da lista.

### Requisito 4: Esconder não basta quando há custo

**User Story:** Como administrador, quero que um recurso escondido também esteja bloqueado, para não haver gasto por outro caminho.

#### Critérios de Aceitação

1. IF um Recurso_Guardado gerar custo de IA THEN THE Tutor SHALL recusá-lo também no servidor, para o Professor.
2. IF o Professor tentar chamar um recurso guardado diretamente THEN THE Tutor SHALL responder com recusa clara, e não com erro.

### Requisito 5: Linguagem do professor

**User Story:** Como professor sem formação técnica, quero palavras que eu entenda.

#### Critérios de Aceitação

1. THE Tutor SHALL usar nomes de professor nos atalhos e opções (ver proposta).
2. THE Ideias_para_você SHALL sugerir tarefas de professor, em português, e nunca temas técnicos.
3. THE Tutor SHALL não mostrar termos como "conector", "habilidade", "persona" ou "modelo" ao Professor.

### Requisito 6: Explicar, Planejar e Praticar partem das estações

**User Story:** Como professor, quero que os atalhos usem o que eu ensino, e não pedidos soltos.

#### Critérios de Aceitação

1. THE Tutor SHALL montar cada pedido de Explicar, Planejar e Praticar a partir de uma **estação** com suas habilidades.
2. WHILE o EduTrilha não entregar as turmas e estações da pessoa, THE Tutor SHALL usar estações de **exemplo**, tiradas das matrizes de referência da pasta `drive` em texto oficial, e SHALL NOT dizer "sua turma" nos pedidos.
3. WHEN o EduTrilha entregar as estações da pessoa THEN THE Tutor SHALL passar a montar os pedidos a partir delas, sem mudar a tela.
4. THE Tutor SHALL NOT usar dados de estudantes: as planilhas de simulado da pasta `drive` trazem nomes e ficam de fora do Tutor e do repositório.
5. THE Tutor SHALL citar em cada pedido o **nível do aluno** (insuficiente, básico, proficiente ou avançado) e orientar o pedido de acordo; WHEN o EduTrilha entregar os dados da turma THEN o nível virá dela.
6. THE Tutor SHALL mencionar habilidades do currículo de forma sutil, como parte do pedido, e não como chamada solta ao Saeb ou ao IDEB.

## Proposta para decidir (item a item)

**Legenda:** F = fica, S = sai por enquanto (Recurso_Guardado), ? = a decidir.

| Item na tela | O que faz | Proposta | Motivo |
|---|---|---|---|
| **+** (anexar) | abre o menu **Recursos**, com ~15 tipos (livros, leituras, cadernos, histórico, banco de questões, memória, personas, parceiros, habilidades, conectores…) | F, mas só com **Anexar arquivo** | a maioria está vazia ou exige configuração e passa a impressão de sistema incompleto; cada tipo volta quando houver conteúdo |
| Microfone | ditar | S | custo de transcrição; decidido pelo Thiago |
| Enviar | envia | F | |
| Ícone da OpenAI | escolhe o modelo | S | custo; decisão do Administrador |
| **Modo** | muda o jeito de responder | S por enquanto | para o professor só sobrariam Quiz (gerar questões, que o atalho Praticar já cobre) e Trilha; um menu de uma opção confunde; volta com mais modos |
| Varinha (**Habilidades**) | escolhe habilidades prontas | S | termo técnico; volta quando houver habilidades do EduTrilha |
| Plug (**Conectores**) | liga ferramentas externas | S | exige configuração; volta com a integração do EduTrilha |
| Último ícone (**Criar**) | cria habilidade ou persona | S | recurso de quem configura |
| **Parceiros** | colaboração avançada | S | não faz sentido numa experiência guiada |
| **Preferências: Padrão** | perfil de aprendizagem | S | limitar por agora; decidido pelo Thiago |
| Atalhos | Explicar, Resolver, Praticar, Planejar, Pesquisar | F só 3: Explicar, Planejar, Praticar | resumir os atalhos; Resolver e Pesquisar saem |
| **Ideias para você** | sugestão com atualizar | F, com frases fixas de educação | hoje a IA gera cada ideia (custo); frases fixas não gastam |
| Rodapé **Sobre** | página sobre | F | |
| Barra lateral | histórico e páginas | ? | levantar quais itens existem (tarefa 1) |

### Modos (a levantar)

O menu **Modo** lista as capacidades do servidor. Falta a lista completa para
decidir. Proposta de partida: o Professor vê **Conversar** e os poucos modos
que ajudam o planejamento e a prática, e os demais ficam guardados.

### Atalhos

Ficam **três**: Explicar, Planejar e Praticar (decidido pelo Thiago:
resumir). **Resolver** parece de estudante e **Pesquisar** gera custo de busca
na web; ambos ficam guardados. Cada atalho abre um cartão com pedidos prontos:
esses pedidos serão reescritos com exemplos de professor.

### Ideias para você

Hoje cada ideia é **gerada pela IA** em segundo plano, o que gasta a cada
visita. A proposta é uma **lista fixa de frases sobre educação**, escritas por
nós, sorteadas a cada clique no botão de atualizar:

- sem chamada ao modelo e sem custo;
- sempre sobre ensino e aprendizagem (planejar aula, avaliar, acompanhar a turma, trilhas do saber);
- em português claro, com a frase pronta para ir à caixa de mensagem;
- a lista fica em um único arquivo, e o Thiago revisa o texto antes de entrar.

## Decisões tomadas

1. Microfone: **sai** (custo).
2. Preferências: **sai** por agora.
3. Atalhos: **só três**.
4. Ideias: **frases fixas de educação**, sem custo.
5. Pesquisa na web: **sai** (segue o princípio de custo mínimo).

## Decisões abertas (do Thiago)

1. **Prévia** (botão opcional, desligado por padrão, que mostra ao Administrador a tela do Professor): inclui ou não? Não muda nada para o Administrador se ficar desligada.
2. Quais **modos** o Professor vê? (depende da lista a levantar na etapa do design)
3. Revisar as 30 frases abaixo: cortar, trocar ou reescrever.

## Anexo: 30 frases para "Ideias para você" (rascunho para revisão)

Cada frase vai inteira para a caixa de mensagem. Onde falta um detalhe (série,
tema), o Tutor pergunta em vez de adivinhar.

**Planejar**
1. Monte um plano de aula de 50 minutos sobre frações para o 5º ano.
2. Planeje uma sequência de 4 aulas para ensinar interpretação de texto.
3. Sugira uma aula introdutória sobre o ciclo da água para o 4º ano, com atividade em grupo.
4. Organize um plano de recuperação para alunos com dificuldade em leitura.
5. Crie um roteiro de projeto interdisciplinar de um mês sobre consumo consciente.
6. Monte uma trilha de estudo de 4 semanas sobre números decimais.

**Explicar**
7. Explique frações com exemplos do dia a dia que um aluno do 5º ano entenda.
8. Como explicar a ideia principal de um texto para quem ainda lê com dificuldade?
9. Dê três jeitos diferentes de explicar a multiplicação a um aluno que não entendeu.
10. Explique a diferença entre fato e opinião com exemplos de notícias.
11. Como mostrar a importância da leitura a alunos que não gostam de ler?
12. Explique porcentagem usando situações de compra e desconto.

**Praticar**
13. Crie 5 questões de interpretação de texto com gabarito comentado.
14. Monte uma lista de 10 exercícios de tabuada em níveis de dificuldade crescentes.
15. Faça um jogo de perguntas e respostas sobre geografia do Brasil para a turma.
16. Elabore uma atividade rápida de 10 minutos para fixar a aula de hoje.
17. Crie um quiz de 8 perguntas sobre gêneros textuais.
18. Prepare um ditado com palavras de difícil ortografia e uma correção comentada.

**Avaliar e acompanhar**
19. Monte uma prova de 10 questões de matemática para o 6º ano, com gabarito.
20. Crie uma rubrica para avaliar uma redação de forma clara e justa.
21. Sugira como dar um bom retorno a um aluno que foi mal na avaliação.
22. Como acompanhar a evolução da turma sem aumentar a papelada?
23. Escreva uma avaliação diagnóstica curta para o início do ano letivo.
24. Como transformar o resultado de uma prova em um plano de reforço?

**Dia a dia da escola**
25. Sugira atividades para uma aula com poucos recursos, sem computador.
26. Como organizar a sala para trabalho em grupo sem perder o controle da turma?
27. Escreva um bilhete para as famílias explicando a próxima atividade da turma.
28. Dê ideias para manter a atenção dos alunos nos últimos 15 minutos da aula.
29. Como adaptar uma atividade para um aluno que precisa de mais apoio?
30. Sugira formas de trabalhar leitura em todas as disciplinas, e não só em português.
