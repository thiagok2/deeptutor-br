# Requisitos: parceiros gestores de Alagoas e consulta ao Observatório

> Rascunho de 20/12/2026, **para aprovação**. Nada foi criado na plataforma nem no código. Só depois de aprovado este documento seguem o `design.md` e o `tasks.md` (que já estão como proposta, para ver o conjunto). Sucede, para o público gestor, a ideia de `specs/20261210-1700-especialistas` (parceiros do professor).

## Introdução

Quatro **parceiros** (o que o código chama de `Partner`) atendem gestores públicos e pesquisadores: um por município de foco (Maceió, Murici, Palmeira dos Índios) e um **geral de Alagoas** (Seduc e comparações entre redes). Cada um consulta a base de conhecimento `gestor` (arquivos de `conhecimento/gestor/`) e, **quando a base não cobre a pergunta**, pode **consultar o banco do Observatório** por uma ferramenta própria, somente leitura e com escopo.

## Glossário

- **Parceiro**: agente configurado (alma, bases, ferramentas). Sinônimo de "especialista" na spec de 10/12.
- **Alma**: jeito de ser do parceiro. Rascunho em `specs/20261219-1100-base-de-achados/alma-tutor-gestor.md`.
- **Núcleo comum**: a parte da alma igual nos quatro; cada parceiro acrescenta um parágrafo seu (escopo, redes, arquivos).
- **Base de conhecimento**: arquivos `.md` indexados. Aqui, `gestor` (nome já decidido na spec de achados).
- **Consulta ao Observatório**: ferramenta do Tutor que lê `observatorio.*` do banco do EduTrilha.
- **Escopo**: conjunto de municípios (código IBGE) e redes que cada parceiro pode consultar.

## Decisões já tomadas (Thiago, 20/12/2026)

1. **Quatro parceiros**: Maceió, Murici, Palmeira dos Índios e Alagoas (geral).
2. **Consulta ao banco** faz parte do parceiro: é acionada **quando a base de conhecimento não responde**.
3. O Tutor **já enxerga a base de dados** do Observatório em produção.
4. O parceiro geral de Alagoas **pode consultar os outros municípios** (não só os três do foco).
5. Foco da base: Maceió, Murici, Palmeira e Estado; demais municípios só como exemplo de aprendizado (decisão anterior, mantida).
6. **O parceiro vem do perfil do usuário**: a conta vinculada ao EduTrilha tem perfil (`GESTOR_REDE`, `GESTOR_ESCOLAR`, `DOCENTE`) e, dele e do vínculo com a rede, sai o parceiro. O gestor não escolhe parceiro nem base (mesma regra do professor, decisão de 11/12/2026).
7. **Os arquivos ficam organizados por diretório** em `conhecimento/gestor/`: `comum/`, `maceio/`, `murici/`, `palmeira/` e `alagoas/`, mais o manifesto `bases.yaml` (feito em 20/12/2026).
8. **Sem internet, por ora** (decisão de 20/12/2026): nenhum parceiro do gestor consulta a internet até melhorarmos a base de conhecimento e o banco. Reavaliar depois das rodadas de teste.
9. **Tratamento:** "você", tom respeitoso e direto (20/12/2026).
10. **Nome na tela:** "Parceiro do Gestor · Maceió", "· Murici", "· Palmeira dos Índios" e "· Alagoas" (aprovado em 20/12/2026).
11. **Só conta com papel de gestor vê estes parceiros**, seja gestor de escola ou de secretaria (perfis `GESTOR_ESCOLAR` e `GESTOR_REDE`). Docente não vê.
12. Regras gerais de segurança do projeto, mantidas: credencial só na configuração do servidor (nunca no repositório ou na alma); banco só leitura; nome de aluno ou professor nunca vai à IA.

## Requisitos

### Requisito 1: Quatro parceiros com núcleo comum

**User Story:** Como gestor, quero conversar com um parceiro do meu município, para receber respostas só da minha rede, sem mistura de números.

1. THE projeto SHALL ter quatro parceiros: Maceió, Murici, Palmeira dos Índios e Alagoas.
2. THE alma SHALL ter um núcleo comum aos quatro e um parágrafo específico de cada um (escopo, redes, avisos próprios; no de Murici, o aviso de rupturas de 2025).
3. EACH parceiro municipal SHALL receber só as bases do seu município, mais as bases comuns (metodologia, regras das receitas, repertório e roteiro de PME). Mudança de 21/12/2026, a revisar pelo Thiago: dicionário, catálogo e índice por papel saíram da busca, porque tomavam o lugar dos trechos com a resposta (`resultados-perguntas-teste.md`).
4. O parceiro de Alagoas SHALL receber os arquivos da Seduc e as três sínteses integradas municipais, para comparar redes.
5. WHEN a pergunta fugir do escopo do parceiro, THEN ele SHALL dizer isso e indicar o parceiro certo, sem responder com números de outra rede.
6. THE parceiro SHALL ser escolhido pelo **perfil do usuário** (e pelo vínculo dele com a rede), e não pelo usuário. Gestor de escola ou de secretaria da rede municipal de Maceió → parceiro de Maceió; de Murici → Murici; de Palmeira → Palmeira; gestor da Seduc ou de escola estadual (de qualquer município) → Alagoas.
7. IF a conta não tiver vínculo com uma das quatro redes, THEN THE Tutor SHALL NOT abrir um parceiro por padrão (decisão a tomar: mensagem de "acesso não habilitado" ou parceiro de Alagoas).
8. THE conta com perfil `DOCENTE` SHALL NOT ver estes parceiros; THE conta com `GESTOR_ESCOLAR` ou `GESTOR_REDE` SHALL ver só o parceiro que o vínculo indica, nunca a lista.

### Requisito 2: Base de conhecimento primeiro, banco depois

**User Story:** Como gestor, quero respostas revisadas quando existem e, quando não existem, um dado do banco claramente marcado.

1. WHEN a base cobrir a pergunta, THE parceiro SHALL responder dela e citar o arquivo.
2. IF a base não cobrir, THEN THE parceiro SHALL usar a consulta ao Observatório, e SHALL NOT responder de memória.
3. THE resposta que vier do banco SHALL dizer que é **consulta direta ao banco, sem revisão de texto**, qual indicador, município, rede, ano e **o que o indicador conta** (do dicionário).
4. IF nem a base nem o banco tiverem o dado, THEN THE parceiro SHALL dizer que não encontrou e indicar que dado ou documento resolveria.
5. THE regra de recusar causa, tratar avisos de ruptura como prioridade e separar fato, hipótese e desconhecido SHALL valer também para respostas vindas do banco.

### Requisito 3: A consulta é segura

1. THE ferramenta SHALL abrir a conexão **somente leitura**, com prazo de conexão e de execução, e SHALL ler só o schema `observatorio`.
2. THE ferramenta SHALL oferecer **consultas nomeadas e parametrizadas**, e SHALL NOT aceitar SQL livre na primeira versão.
3. THE ferramenta SHALL limitar linhas por resposta e SHALL recusar consulta fora do catálogo.
4. THE escopo SHALL ser aplicado **no código da ferramenta**, a partir de qual parceiro chamou, e não pela alma: o parceiro de Murici só obtém Murici; o de Alagoas obtém o Estado e qualquer município.
5. THE ferramenta SHALL NOT expor nome de estudante ou professor, nem tabela fora da lista permitida.
6. THE credencial SHALL ficar só na configuração do servidor; nenhum arquivo do repositório, alma ou resposta SHALL conter usuário, senha ou conexão.
7. EACH consulta SHALL ser registrada (parceiro, consulta nomeada, parâmetros, tempo, número de linhas), sem o texto da conversa.

### Requisito 4: A resposta do banco não repete os erros já vistos

1. THE ferramenta SHALL devolver, junto de cada valor, a definição do indicador (do dicionário) e a **base de cálculo** quando houver mais de uma (por exemplo, creche por idade da criança, e não por etapa).
2. WHEN houver quebra de série conhecida (Murici 2025), THE ferramenta SHALL devolver o aviso junto do valor.
3. THE escolas pequenas e grupos com poucas escolas SHALL vir com o número de unidades, para o parceiro ressalvar.
4. THE ferramenta SHALL usar **nome do município para achar o código IBGE** e SHALL NOT aceitar código de memória sem conferir o par código/nome.

### Requisito 5: Os parceiros são testados

1. THE perguntas-teste (`perguntas-teste-maceio.md` e `perguntas-teste-murici-palmeira-estado.md`) SHALL ganhar a indicação do parceiro de destino.
2. THE conjunto SHALL ganhar perguntas que a base **não cobre** (para exercitar o banco) e perguntas de **escopo errado** (para exercitar a recusa).
3. THE testes SHALL rodar antes e depois de qualquer mudança de alma, de base ou de consulta.

### Requisito 6: Sem internet por ora

**User Story:** Como responsável pelo produto, quero que os parceiros do gestor respondam só da base e do banco enquanto a base é melhorada, para que cada número seja rastreável e as lacunas apareçam.

1. THE parceiros do gestor SHALL NOT ter busca na web, leitura de página (`web_fetch`) nem ferramenta carregada sob demanda (`load_tools`, `call_tool`) que alcance a internet.
2. THE conta de gestor SHALL ter a busca na web desligada também no chat principal (a política por perfil já faz isso para as contas vinculadas).
3. IF a base e o banco não responderem, THEN THE parceiro SHALL dizer que não encontrou e o que resolveria (lacuna registrada, não preenchida pela internet).
4. THE lacunas que o parceiro disser **não encontrar** SHALL ser guardadas (pergunta, parceiro, data) para melhorar a base. É assim que a internet será reavaliada.
5. THE reavaliação (se vier) SHALL ser outra decisão, com a proposta já registrada em `design.md` (texto legal em domínios oficiais, resposta marcada como consulta externa).
6. THE verificação de que nenhum parceiro (inclusive os de professor) usa a internet SHALL constar das tarefas (T3).

## Fora do escopo desta spec

- SQL livre pelo parceiro (fica para depois de medir o uso das consultas nomeadas).
- Dado de aluno, turma ou professor; PEI.
- Publicação das bases no DeepTutor (já tratada na spec `20261219-1100-base-de-achados`).
- Demais municípios com parceiro próprio.

## Pendências

- Confirmar como a ferramenta sabe **qual parceiro** a chamou e de onde vem o vínculo do gestor com a rede (ver `design.md`, tarefa T1).
- Decidir o que fazer com conta sem vínculo (Requisito 1.7).
- Verificar, em produção, que nenhum parceiro tem internet (Requisito 6, T3).
- Decidir quem revisa a alma (o Igor revisou a pedagógica de sala de aula; para gestão, outra pessoa).
