# Requisitos: parceiro de normas da rede

Status: aprovado pelo Thiago em 26/12/2026 ("não tenho o material, pode procurar e seguir"); lista nacional e nome mantidos.

## Problema

A spec 20261226-1810 (R12) deixou pronta a estrutura: o catálogo `deeptutor/edutrilha/parceiros_normas.json` (vazio), o link
"Normas e regras da rede" nas homes e o servidor que troca o pedido "normas" pelo parceiro da rede da pessoa. Falta o parceiro
em si: alma, bases e a primeira rede no catálogo.

## Pedido (Thiago, 26/12/2026)

"Um parceiro de normas para auxiliar o gestor local de uma rede: especialista em normas educacionais, normas de escola, direitos
e deveres de docentes e discentes; conhece a legislação local relativa ao ensino; tem conhecimento geral (Brasil) e específico
da rede, para o ensino fundamental e o médio; ECA também. Têm acesso o gestor de escola, o gestor da rede e o professor."

## Requisitos

- **R1. Quem usa.** Professor, gestor escolar e gestor da rede daquela rede (e o administrador "como gestor da rede"). O
  catálogo já lista os três papéis; nada muda no código de acesso. Um papel não vê dado de outro: o parceiro não lê turma,
  aluno nem ficha de ninguém, só normas.
- **R2. Duas camadas de conhecimento, sem repetir.**
  - **Base nacional de normas (uma só, comum a todos):** CF/88 (arts. 205 a 214 e 227), LDB (Lei 9.394/1996), ECA (Lei
    8.069/1990), BNCC e DCNs (resoluções do CNE), Novo Ensino Médio (Lei 14.945/2024), educação especial e inclusão (LBI, Lei
    13.146/2015), combate ao bullying e à violência na escola (Leis 13.185/2015 e 14.811/2024), celular na escola (Lei
    15.100/2025), piso e jornada do magistério (Lei 11.738/2008), história e cultura afro-brasileira e indígena (Leis
    10.639/2003 e 11.645/2008), proteção de dados de alunos (LGPD, Lei 13.709/2018, art. 14), Fundeb (Lei 14.113/2020) e PNE.
    Cada norma em arquivo próprio, com o texto dos artigos que importam à escola e a data da versão consultada.
  - **Base da rede (uma por rede):** lei do sistema de ensino, resoluções e pareceres do Conselho de Educação (municipal ou
    estadual), estatuto e plano de carreira do magistério, regimento escolar da rede, calendário e normas de matrícula,
    avaliação e frequência, PME/PEE.
- **R3. Fundamental e médio.** A rede municipal responde por infantil e fundamental; a estadual, sobretudo pelo médio. O
  parceiro municipal usa o Conselho Municipal; o estadual, o Conselho Estadual. Pergunta de outra etapa: responde pela base
  nacional e diz qual conselho regula.
- **R4. Como responde (alma).** Bloco no topo "o pedido é sobre educação?" (regra de todos os parceiros). Depois:
  1. busca primeiro na base, sem internet;
  2. cita a norma e o artigo em cada afirmação ("ECA, art. 56", "Resolução CME nº X/AAAA, art. Y");
  3. separa o que é nacional do que é da rede, e diz quando a rede não tem norma própria sobre o assunto;
  4. não inventa norma nem artigo: se não está na base, diz que não encontrou e aponta quem decide (conselho, secretaria,
     conselho tutelar, Ministério Público);
  5. orienta, não dá parecer jurídico: em caso concreto grave (violência, abuso, suspeita de maus-tratos), diz o dever de
     comunicar ao Conselho Tutelar (ECA, art. 13 e art. 245) e encaminha;
  6. linguagem de escola, curta, com o passo prático ("o que a escola faz agora");
  7. não nomeia aluno nem professor real, mesmo que o usuário cite.
- **R5. Dois parceiros separados.** Maceió (rede municipal: infantil e fundamental, Conselho Municipal) e Alagoas (rede
  estadual: sobretudo ensino médio, Conselho Estadual) são parceiros diferentes, cada um com sua alma, sua base da rede e
  sua linha no catálogo (`municipal` e `estadual`), porque o público e as normas são outros. Só a base nacional (R2) e os
  roteiros de caso (R9) são compartilhados. Maceió primeiro, Alagoas em seguida.
- **R6. Fonte oficial, versão anotada.** Texto legal só de fonte oficial (Planalto, CNE/MEC, Diário Oficial do município e do
  estado, site do conselho). Cada arquivo anota a fonte e a data da consulta. Norma revogada ou alterada é marcada assim.
- **R7. Criado pela tela.** Alma, parceiro e bases em `.md` no repositório; na primeira rodada o Thiago cria pela interface,
  com roteiro de cliques. Depois, uma linha no `parceiros_normas.json`.
- **R8. Teste antes de dar por pronto, no gpt-4.1-mini.** Bateria de 20 perguntas: 10 nacionais (ex.: aluno faltoso, ECA e
  Conselho Tutelar; celular em sala; bullying; inclusão e laudo; direitos do professor), 6 da rede, 2 de outra etapa, 2 fora
  de educação (deve recusar). Acerto = norma e artigo certos, sem artigo inventado.

- **R9. Aconselha nos casos difíceis da escola.** Além de citar a norma, o parceiro diz o que fazer, passo a passo: quem
  age, em que prazo, quem avisar e o que registrar. Um roteiro por caso, na base nacional, completado pelo protocolo da
  rede quando houver:
  1. **Infrequência e abandono:** busca ativa, contato com a família, aviso ao Conselho Tutelar das faltas acima do
     limite (LDB, art. 12, VIII; ECA, art. 56), Busca Ativa Escolar;
  2. **Desistência e transferência:** o que a escola registra, matrícula garantida e retorno do aluno (ECA, art. 53; LDB);
  3. **Bullying e cyberbullying:** prevenção, acolhimento das partes, registro, família, quando vira crime (Leis
     13.185/2015 e 14.811/2024);
  4. **Violência contra a criança ou o adolescente (incluindo suspeita de abuso e maus-tratos):** dever de comunicar ao
     Conselho Tutelar, escuta protegida, não investigar nem expor o aluno (ECA, arts. 13 e 245; Lei 13.431/2017);
  5. **Violência na escola (briga, ameaça, agressão a professor):** proteção imediata, registro, quando chamar a polícia,
     medidas pedagógicas e disciplinares conforme o regimento;
  6. **Discriminação e racismo:** acolhimento, registro e responsabilização (Lei 7.716/1989 e alterações);
  7. **Automutilação e risco de suicídio:** acolhimento, família, rede de saúde e notificação (Lei 13.819/2019);
  8. **Gravidez na adolescência, trabalho infantil e uso de drogas:** direitos do aluno (incluindo regime de exercícios
     domiciliares) e encaminhamento à rede de proteção.
  Cada roteiro cita a norma e o artigo e aponta a rede de proteção (Conselho Tutelar, CRAS, CREAS, CAPS, Ministério
  Público). Em risco imediato, a primeira frase da resposta é a ação urgente. Os artigos citados aqui serão conferidos no
  texto oficial antes de entrar na base (R6).
- **R10. Casos na bateria.** A bateria do R8 passa a ter 24 perguntas: as 20 do R8 mais 4 de caso (abandono, bullying,
  suspeita de abuso, agressão a professor), conferindo os passos, a norma e o encaminhamento.

- **R11. Rotina da escola (pedido do Thiago, 26/12/2026).** Além dos casos difíceis, o parceiro orienta nos temas do
  dia a dia, com o mesmo formato (norma e artigo + passo prático + o que vale na rede):
  1. **Faltas do aluno:** quando a falta é justificada, quando é abonada (não conta) e quando só pode ser compensada;
     frequência mínima de 75% (LDB, art. 24, VI); regime especial por doença (Decreto-Lei 1.044/1969) e gestação (Lei
     6.202/1975); escusa por crença religiosa (Lei 13.796/2019); serviço militar; o que diz o atestado; compensação de
     ausências pelo regimento;
  2. **Faltas do professor:** abono e justificativa pelo estatuto da rede (Maceió e Alagoas, cada um o seu);
  3. **Conselho de classe e avaliação:** quando o aluno é levado ao conselho, direito de saber os critérios e de contestar
     e recorrer do resultado (ECA, art. 53, III; LDB, art. 24, V), recuperação, revisão de nota, prazos do regimento;
  4. **Descumprimento de regras pelo aluno:** medidas pedagógicas e disciplinares do regimento, em ordem; direito de
     defesa e de ser ouvido, com a família avisada; o que a escola não pode fazer (expor, humilhar, negar matrícula ou
     transferir sem garantir vaga); quando vira ato infracional e chama Conselho Tutelar ou polícia;
  5. **Relação com os pais e responsáveis:** direito de ser informado sobre frequência, rendimento e proposta da escola
     (LDB, art. 12, VII; ECA, art. 53, parágrafo único), pais separados (os dois têm direito à informação), guarda e quem
     pode buscar o aluno, reunião e registro de conversa difícil, participação no conselho escolar;
  6. **Acesso à escola:** quem pode entrar e em que momentos (pais, visitantes, prestadores, Conselho Tutelar, polícia,
     imprensa), entrada e saída do aluno, saída antecipada e retirada por terceiros, regras de segurança e o que a escola
     pode exigir (identificação, horário, autorização da direção).
  Quando a regra é do regimento ou da rede e não foi publicada, o parceiro diz isso e dá a regra nacional (R4.3).
  A bateria (R10) ganha 6 perguntas de rotina, uma por tema: 30 no total.

## Fora do escopo

- Produção (publicar bases e parceiro no servidor): depois, com ok.
- Outras redes além de Maceió e Alagoas.
- Análise de caso individual com dado de aluno do EduTrilha.

## Perguntas ao Thiago

1. **Material local de Maceió:** você tem (ou consegue) o regimento escolar, as resoluções do Conselho Municipal (COMED) e o
   estatuto do magistério? Se não, eu busco no Diário Oficial e no site da prefeitura e mostro o que achei antes de entrar na
   base.
2. **Base nacional:** a lista do R2 está boa, ou quer incluir/tirar alguma norma?
3. **Protocolos locais:** Maceió ou Alagoas têm protocolo próprio para algum desses casos (ex.: fluxo de infrequência
   com o Conselho Tutelar, protocolo de violência escolar)? Se não souber, eu procuro.
4. **Nome na tela:** "Normas e regras da rede · Maceió" está bom?
