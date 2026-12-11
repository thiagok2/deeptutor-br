# Design: fluxo de dados do especialista

> Rascunho (10/12/2026). Decisão do Thiago: o **resumo das turmas é carregado antes** (a professora tem poucas turmas). O resto é consultado sob demanda.

## Princípios

1. O Tutor só lê o que a professora já pode ver pedagogicamente no EduTrilha. A fronteira é feita no EduTrilha (views `tutor_leitura`), nunca por pedido ao modelo.
2. Identidade e escopo vêm da **sessão**, no servidor. O modelo nunca informa o id da professora.
3. Somente leitura. Se o EduTrilha cair, usa o último dado em cache, diz a idade dele e avisa.

## Carregado ao abrir a conversa (cache de 10 min, reserva de 24 h)

- Ficha da professora (escola, formação, componentes).
- **Resumo das turmas**: turma, escola, estação do grupo, nº de alunos.

## Consultado na hora (ferramentas fechadas, só leitura)

| Ferramenta | Quando | Origem |
|---|---|---|
| `pei_pedagogico(aluno)` | a professora escolhe um aluno; nunca em lote | view `tutor_leitura.pei_pedagogico` (pedido 12) |
| `historico_da_estacao(turma)` | ao montar o próximo encontro | **só** o caderno de encontros do Tutor (o EduTrilha ainda não registra atividades de verdade) |

## Caderno de encontros (Tutor)

Por turma e estação: sequência, encontro, folhas geradas, o que a professora aprovou ou descartou. Sem dado protegido. Permite retomar ("no encontro 2 vocês fizeram frações") e não repetir atividade.

## O que do EduTrilha vale ler hoje

Turmas, professores, estações (`turma_faixas`) e resultados das avaliações. Os dados de aulas e atividades existentes no banco são de teste (carga em 3 dias) e não entram. PEI não existe ainda: é a única demanda nova de desenvolvimento (pedido 12). A ligação descritor↔habilidade pode ser derivada dos itens (`itens_habilidades`), sem preencher `descritores_habilidades`.

## Fora do escopo agora

Atividade individual por aluno com estação do aluno (depende da integração de alunos e diagnósticos).

## Retorno do Igor (10/12/2026): decisões de formato e conteúdo

Fonte: comentários do Igor no Drive e quatro áudios do WhatsApp (10/12), já aplicados no pacote. O essencial do que ele disse, para o caso de dúvida:
- **Modelo dele (presencial):** avaliação diagnóstica e 3 ciclos; entre ciclos, cerca de 6 encontros semanais de 2 aulas geminadas (1h40), em 5 a 6 semanas; Português e Matemática têm 4 a 5 aulas por semana, 2 delas para essa preparação (revisão, recuperação, recomposição).
- **Folha de atividade:** duas versões, a do aluno só com a resposta final e a do professor com a resolução.
- **Bloom:** os itens das avaliações e das atividades devem subir de complexidade pelos verbos das habilidades e dos descritores (identificar, interpretar, inferir, testar), no mesmo conteúdo; combina com as adaptações de inclusão.
- **Adaptações:** não exigem laudo. O professor percebe, avisa a coordenação e os responsáveis; a coordenação aciona o assistente social e os profissionais.
- **Marcações:** ✅ nas seções 1, 2, 4, 5, 6 e 7 do núcleo; ✏️ na seção 3; Matemática: estações Insuficiente, Proficiente e Avançado ✅, Básico "✅❌" (confirmar), Sequência A ✏️; Português: estação Insuficiente ✅. O resto ele ainda vai ler.
- **Ideb:** para ele não precisa de texto, "é bastante batido na rede".

1. **O framework é independente da infraestrutura.** O Igor descreve o modelo presencial do programa dele (diagnóstica + 3 ciclos; até 6 encontros de 1h40; laboratório e contraturno). O Tutor não fixa nada disso. A unidade é o **módulo** (40 a 50 min, funciona sozinho); a escola junta módulos como quiser. O que vale: partir da estação, ter a próxima como destino e trabalhar as competências que faltam. A segmentação em módulos também **mede** o que cada atividade entregou.
   **Estação** = o conjunto de estudantes num nível, com destino ao seguinte (a trilha). Não é lugar nem horário.
2. **Folha com duas versões:** a do aluno traz só o gabarito com a resposta final; a do professor traz a resolução detalhada.
3. **Taxonomia de Bloom** na construção de itens e de atividades: o mesmo descritor/habilidade em níveis crescentes de complexidade, a partir dos verbos (identificar, interpretar, inferir, testar). Entra no núcleo e nas Partes 4 a 6.
4. **Banco de questões: já existe no EduTrilha** (`trilhas.itens`, com `nivel_cognitivo` em Bloom, descritor, nível da escala, fonte, revisão por outra pessoa e nota pedagógica). Hoje, no 9º ano, há 52 itens ativos de demonstração e 26 rascunhos de IA revisada em cada componente. O trabalho é **ampliar e revisar** o banco e criar a view de leitura do Tutor (sem expor gabarito a quem não deve). Nada de banco paralelo.
5. **Adaptações não dependem de laudo.** Fluxo da escola: professor → coordenação pedagógica → assistente social → profissionais; responsáveis sempre informados. O Tutor nunca diagnostica nem sugere hipótese clínica.
6. **Ideb:** conceito consolidado nos documentos oficiais. O texto está em `especialistas/fontes/ideb-para-professor.md`, com fontes do Inep e os limites do banco (`trilhas.parametros_do_ideb`). O especialista explica **apenas** a partir dele; fora disso, diz que não tem. Meta de escola vem do banco (`trilhas.metas_da_escola`), não de memória.
7. **Assistente para criar PEI** (sugestão do Igor): ideia futura, fora do escopo atual.

8. **ReCAL como protagonista (Alagoas).** O planejamento do especialista parte das habilidades e dos DesDP do ReCAL; o Saeb entra como a forma de medir. Cada sequência cita primeiro as habilidades do ReCAL. Em 10/12 comparamos as sequências com o PDF e corrigimos:
   - Matemática A citava EF09MA01 a 04 (números reais), que não têm relação com a sequência. Decimais, frações e gráficos são de anos anteriores no ReCAL (EF05MA02, EF05MA03, EF06MA01, EF06MA07/08, EF05MA24/25, EF06MA31/32); EF09MA22 é o destino.
   - Matemática B: EF09MA07 (velocidade, densidade demográfica) não é coberta; entram EF06MA13 e EF07MA18 (balança de pratos, DesDP).
   - Matemática C: não cobre a demonstração (EF09MA13) nem Tales (EF09MA14). Acrescentados GeoGebra e triângulos com régua (DesDP).
   - Matemática D: EF09MA09 pede resolução por **fatoração**; o módulo 3 passou a ensiná-la.
   - Língua Portuguesa: EF09LP04 a 06 (sintaxe) não correspondiam às sequências B e D. Agora: EF89LP33, EF89LP29, EF09LP11 (B); EF09LP01, EF89LP03/04/14/15 (C); EF69LP05, EF89LP37, EF69LP48 (D). Para a sequência A o ReCAL não tem habilidade própria de localizar informação; as mais próximas são EF69LP20 e EF69LP23.
   - Lição: não citar código de habilidade sem conferir o texto no PDF (`scripts/extrair_recal.py`).
9. **Já respondido pelo nosso conteúdo** (não perguntar ao Igor): agrupamento das estações (QEdu, `trilhas.faixas_de_estacao`); rodadas por ano (4: diagnóstica e 3 ciclos, a primeira no início de fevereiro e cerca de 2 meses entre elas, pelo áudio dele e pela plataforma do MEC); fluxo do Ideb (aprovação do Censo, nota técnica do Inep); regra "metade dos itens" (régua, regra dele); Bloom obrigatório no item (campo `nivel_cognitivo` já existe e ele pediu o uso); itens sobem do fácil ao difícil nas atividades (ele pediu "elevação gradativa").
10. **"Ordem decrescente" respondida pelas planilhas dele** (`drive/…SIMULADO IDEB 2025…xlsx`, 9º ano): a prova tem 26 itens em 2 blocos de 13 e o caderno **sobe de nível** (começa pelo nível 1). O que decresce é a **quantidade por nível**: Português 5, 5, 4, 3, 3, 3, 1, 2 (níveis 1 a 8); Matemática 5, 4, 4, 3, 3, 2, 2, 2, 1 (níveis 1 a 9). Confirma que as folhas devem subir do fácil ao difícil. A tabela da régua (Português 5, 4, 4, 3, 3, 3, 2, 2) difere um pouco da planilha real.
11. **Saveal/IDEAL não aparecem** no ReCAL, nos documentos do Saeb nem nas escalas da pasta `drive/`. Só há menção na reunião de 01/12 e na régua. Incluir uma explicação exige fonte oficial; hoje não há.
12. **Ideb, ReCAL e Saveal/IDEAL não vão ao Igor**: são documentação oficial, com base de conhecimento própria em `especialistas/fontes/` (`ideb-para-professor.md`, `recal-introducao.md`, `saveal-e-ideal.md`), conferida com a fonte. Cada texto tem seção de dúvidas de professor (iniciante e experiente), e `saveal-e-ideal.md` traz o quadro Saeb/Ideb/Saveal/IDEAL/IQEAL. A série nacional do Ideb foi conferida no flyer do Inep; os números de Alagoas vieram de resumo e estão marcados a conferir. As matrizes de LP e MT do Saveal (Avaliação Somativa 2024: 2º, 5º, 8º e 2ª série EM, sem 9º ano) estão em `drive/Saveal/` e resumidas em `saveal-e-ideal.md`. Os padrões de desempenho do Saveal (só 2º ano) também estão lá; cortes de 5º, 9º e EM circulam em material genérico do CAEd (SEAMA 2019) e não são do Saveal. Falta trocar as duas notícias do Saveal pelos comunicados/atos oficiais da Seduc e achar o IQEAL com pesos.
13. **Itens de Murici (resposta do Igor, 10/12/2026):** eram de **provas anteriores do CAEd**, **não autorais**, e ele acredita que não tem mais os dessa prova (apagou muita coisa ao cortar o vínculo; vai verificar). O **CAEd** é a plataforma que ele usa desde o fim da pandemia, a mesma que opera o Saveal. Consequências: esses itens **não entram** no nosso banco como autorais (direitos do CAEd); o banco continua sendo o `trilhas.itens` do EduTrilha, com itens nossos.
14. **Estação Básico de Matemática: confirmado ✅** (Igor, "pode usar", em 11/12/2026). Sem pendência de pergunta aberta com ele; resta a revisão dele dos arquivos (LP Básico/Proficiente/Avançado, sequências e folhas), marcada nos próprios arquivos.

## O que aprendemos com as fontes externas (síntese de 11/12/2026)

Resumo do que as fontes oficiais e públicas mostraram. O detalhe está nos textos de `especialistas/fontes/` e no inventário `fontes.md` desta pasta; **aqui fica só o que muda decisões**.

1. **A nossa régua do 9º ano é a do mercado.** Os cortes das quatro estações (MT: 225, 300, 350; LP: 200, 275, 325) são os mesmos que os sistemas do CAEd usam em outros estados. Os nomes diferem: o CAEd diz "Adequado", nós "Proficiente". **Comparar sempre por pontos**: em LP a numeração dos níveis do CAEd difere da do Saeb (ver `fontes.md`).
2. **Saveal: o que é oficial e o que não é.** Há matrizes de 2024 (2º, 5º, 8º ano e 2ª série EM, **sem 9º ano**) e padrões de desempenho **só do 2º ano**. Os cortes de 5º, 9º e EM que circulam são de material genérico do CAEd (rodapé "SEAMA 2019"), **não do Saveal**. A fórmula do IDEAL atual e o IQEAL com pesos seguem sem fonte lida.
3. **Saveal 8º ano não inclui o que é do 9º:** faltam D10 (Pitágoras), D31 (equação do 2º grau) e D35. Para esses temas, a régua é o Saeb.
4. **Ideb e Saeb:** a série nacional está conferida; a meta de 2023 e 2025 não existe (vale a Nota Informativa); Alagoas está marcado "a conferir".
5. **O banco de itens deve copiar o formato, não os itens.** Item de Saeb: enunciado curto, uma pergunta, quatro alternativas, **cada distrator é um erro típico**; a revista do CAEd acrescenta a "sentença descritora" e a frase "quem marcou C possivelmente desenvolveu esta capacidade". Itens de terceiros não entram no banco (direitos).
6. **O Igor** já confirmou Matemática (4 estações) e Língua Portuguesa Insuficiente; revisa o restante nos arquivos do Drive. Os itens de Murici eram do CAEd e não voltam.
7. **Orientação de leitura de resultados** (proficiência não é nota, olhar a distribuição por padrão, avaliação transversal, participação de 80% ou mais) está em `ideb-para-professor.md`.
8. **O observatório de dados fica fora do escopo** do Tutor e do EduTrilha (decisão do Thiago).
9. **Ainda sem fonte oficial lida:** IQEAL com pesos (PDF do MEC/Fundeb de Alagoas, bloqueado para nós), Revista do Professor e itens do Saveal (seção Coleções do portal), cortes do Saveal 5º/8º/9º/EM, matriz do 9º ano do Saveal.

