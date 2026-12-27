"""Normas federais da base nacional (spec 20261226-2234, D2): onde está o texto, quais artigos entram e a linha
"Na escola" de cada um. As linhas foram escritas depois de ler o texto baixado (baixar_normas.py --mostrar)."""

NORMAS = {
    "cf": {
        "arquivo": "BR-cf88-educacao.md", "sigla": "CF/88",
        "titulo": "Constituição Federal de 1988: o que importa à escola",
        "url": "consti/1988/constituicao-1988-5-outubro-1988-322142-normaatualizada-pl.html",
        "resumo": "A Constituição diz que a educação é direito de todos e dever do Estado e da família (art. 205), "
                  "dá os princípios do ensino (art. 206), o que o Estado deve garantir (art. 208) e a prioridade "
                  "absoluta da criança e do adolescente (art. 227).",
        "artigos": ["5:LV", "205", "206", "208", "210", "211", "214", "227", "229"],
        "na_escola": {},
    },
    "ldb": {
        "arquivo": "BR-ldb.md", "sigla": "LDB",
        "titulo": "LDB (Lei 9.394/1996): o que importa à escola",
        "url": "lei/1996/lei-9394-20-dezembro-1996-362578-normaatualizada-pl.html",
        "resumo": "A Lei de Diretrizes e Bases organiza a educação: deveres da escola (art. 12) e do professor "
                  "(art. 13), gestão democrática (art. 14), frequência mínima de 75% e recuperação (art. 24), "
                  "currículo (arts. 26 e 26-A), ensino fundamental (art. 32) e médio (arts. 35 e 35-A) e "
                  "educação especial (arts. 58 e 59).",
        "artigos": ["2", "3", "4", "5", "6", "7-A", "12", "13", "14", "23", "24", "26", "26-A", "32", "34",
                    "35", "35-A", "58", "59", "67"],
        "na_escola": {},
    },
    "eca": {
        "arquivo": "BR-eca.md", "sigla": "ECA",
        "titulo": "ECA (Lei 8.069/1990): o que importa à escola",
        "url": "lei/1990/lei-8069-13-julho-1990-372211-normaatualizada-pl.html",
        "resumo": "O Estatuto da Criança e do Adolescente dá a prioridade absoluta (art. 4º), o direito ao "
                  "respeito e à dignidade (arts. 15 a 18-B), o direito à educação na escola (arts. 53 a 58), "
                  "o dever de comunicar ao Conselho Tutelar (arts. 13, 56 e 245) e o que o Conselho Tutelar faz "
                  "(art. 136).",
        "artigos": ["3", "4", "5", "13", "15", "16", "17", "18", "18-A", "18-B", "53", "53-A", "54", "55",
                    "56", "57", "58", "70", "70-A", "70-B", "98", "101", "103", "104", "105", "136", "232", "245"],
        "na_escola": {},
    },
    "bullying": {
        "arquivo": "BR-bullying.md", "sigla": "Lei 13.185/2015",
        "titulo": "Bullying: Programa de Combate à Intimidação Sistemática (Lei 13.185/2015)",
        "url": "lei/2015/lei-13185-6-novembro-2015-781868-normaatualizada-pl.html",
        "resumo": "Define bullying e cyberbullying (arts. 1º a 3º) e diz o que a escola deve fazer: prevenir, "
                  "capacitar, orientar as famílias, dar assistência à vítima e ao agressor, preferindo medidas "
                  "que responsabilizem e mudem o comportamento em vez de punir (arts. 4º e 5º).",
        "artigos": ["1", "2", "3", "4", "5", "6", "7"],
        "na_escola": {},
    },
    "violencia_escolas": {
        "arquivo": "BR-violencia-nas-escolas.md", "sigla": "Lei 14.811/2024",
        "titulo": "Violência nas escolas (Lei 14.811/2024) e crimes ligados à escola (Código Penal)",
        "url": "lei/2024/lei-14811-12-janeiro-2024-795244-normaatualizada-pl.html",
        "resumo": "A Lei 14.811/2024 cria medidas de proteção contra a violência nas escolas, pede protocolos "
                  "locais e exige certidão de antecedentes de quem trabalha com crianças. Também pôs no Código "
                  "Penal o crime de intimidação sistemática (bullying), no art. 146-A (veja BR-codigo-penal-escola.md).",
        "artigos": ["1", "2", "3", "4", "5", "6"],
        "na_escola": {},
    },
    "cp": {
        "arquivo": "BR-codigo-penal-escola.md", "sigla": "Código Penal",
        "titulo": "Código Penal (Decreto-Lei 2.848/1940): crimes que aparecem na escola",
        "url": "declei/1940-1949/decreto-lei-2848-7-dezembro-1940-412868-normaatualizada-pe.html",
        "resumo": "Só os crimes que a escola encontra: intimidação sistemática (bullying e cyberbullying, art. "
                  "146-A), ameaça (art. 147), dano (art. 163) e desacato (art. 331). Ato de adolescente que é "
                  "crime chama-se ato infracional e segue o ECA (arts. 103 a 105); criança (até 12 anos "
                  "incompletos) recebe só medidas de proteção.",
        "artigos": ["146-A", "147", "163", "331"],
        "na_escola": {},
    },
    "cc": {
        "arquivo": "BR-codigo-civil-familia.md", "sigla": "Código Civil",
        "titulo": "Código Civil (Lei 10.406/2002): pais, guarda e responsabilidade",
        "url": "lei/2002/lei-10406-10-janeiro-2002-432893-normaatualizada-pl.html",
        "resumo": "Quem responde pelo dano causado pelo filho menor (art. 932), guarda unilateral e "
                  "compartilhada (arts. 1.583 e 1.584), direito do pai ou mãe sem a guarda de supervisionar "
                  "(art. 1.589) e deveres dos pais (art. 1.634).",
        "artigos": ["932", "1583", "1584", "1589", "1634"],
        "na_escola": {},
    },
    "celular": {
        "arquivo": "BR-celular.md", "sigla": "Lei 15.100/2025",
        "titulo": "Celular na escola (Lei 15.100/2025)",
        "url": "lei/2025/lei-15100-13-janeiro-2025-796892-normaatualizada-pl.html",
        "resumo": "Proíbe o uso de celular e aparelhos portáteis pelos alunos em aula, recreio e intervalos, "
                  "com exceções (uso pedagógico, acessibilidade, saúde, perigo). Regulamentada pelo Decreto "
                  "12.385/2025.",
        "artigos": ["1", "2", "3", "4"],
        "na_escola": {},
    },
    "escuta": {
        "arquivo": "BR-escuta-protegida.md", "sigla": "Lei 13.431/2017",
        "titulo": "Escuta protegida da criança e do adolescente vítima ou testemunha de violência (Lei 13.431/2017)",
        "url": "lei/2017/lei-13431-4-abril-2017-784569-normaatualizada-pl.html",
        "resumo": "Define as formas de violência (art. 4º), o dever de quem sabe de comunicar (art. 13) e que a "
                  "criança é ouvida só por profissional, na escuta especializada ou no depoimento especial "
                  "(arts. 7º e 8º). A escola acolhe e comunica; não faz entrevista de investigação.",
        "artigos": ["4", "5", "7", "8", "10", "11", "13", "14"],
        "na_escola": {},
    },
    "lbi": {
        "arquivo": "BR-inclusao-lbi.md", "sigla": "LBI",
        "titulo": "Inclusão: Lei Brasileira de Inclusão (Lei 13.146/2015)",
        "url": "lei/2015/lei-13146-6-julho-2015-781174-normaatualizada-pl.html",
        "resumo": "Educação inclusiva em todos os níveis (art. 27), o que o poder público deve assegurar "
                  "(art. 28, como profissional de apoio e atendimento educacional especializado, sem cobrança "
                  "a mais nas escolas privadas).",
        "artigos": ["27", "28"],
        "na_escola": {},
    },
    "piso": {
        "arquivo": "BR-magisterio-piso.md", "sigla": "Lei 11.738/2008",
        "titulo": "Piso salarial e jornada do magistério (Lei 11.738/2008)",
        "url": "lei/2008/lei-11738-16-julho-2008-578202-normaatualizada-pl.html",
        "resumo": "Piso nacional do professor da educação básica pública e a jornada: no máximo 2/3 da carga "
                  "horária com alunos, o resto para planejamento (art. 2º, § 4º).",
        "artigos": ["1", "2", "5"],
        "na_escola": {},
    },
    "lgpd": {
        "arquivo": "BR-lgpd-alunos.md", "sigla": "LGPD",
        "titulo": "Dados de alunos: LGPD (Lei 13.709/2018), art. 14",
        "url": "lei/2018/lei-13709-14-agosto-2018-787077-normaatualizada-pl.html",
        "resumo": "Dados de crianças e adolescentes são tratados no melhor interesse deles; dado de criança "
                  "pede consentimento de um dos pais (art. 14).",
        "artigos": ["14"],
        "na_escola": {},
    },
    "suicidio": {
        "arquivo": "BR-automutilacao-suicidio.md", "sigla": "Lei 13.819/2019",
        "titulo": "Prevenção da automutilação e do suicídio (Lei 13.819/2019)",
        "url": "lei/2019/lei-13819-26-abril-2019-788025-normaatualizada-pl.html",
        "resumo": "A escola notifica ao Conselho Tutelar, em sigilo, caso suspeito ou confirmado de violência "
                  "autoprovocada (automutilação, tentativa de suicídio) de aluno (art. 6º).",
        "artigos": ["1", "2", "3", "6"],
        "na_escola": {},
    },
    "racismo": {
        "arquivo": "BR-racismo.md", "sigla": "Lei 7.716/1989",
        "titulo": "Racismo e injúria racial (Lei 7.716/1989, com a Lei 14.532/2023)",
        "url": "lei/1989/lei-7716-5-janeiro-1989-356354-normaatualizada-pl.html",
        "resumo": "Injúria racial é crime de racismo (art. 2º-A); recusar ou impedir matrícula por preconceito "
                  "é crime (art. 6º); praticar ou incitar discriminação é crime (art. 20).",
        "artigos": ["1", "2-A", "6", "20", "20-C"],
        "na_escola": {},
    },
    "gestante": {
        "arquivo": "BR-regime-especial-doenca-gestante.md", "sigla": "Lei 6.202/1975",
        "titulo": "Regime especial: aluno doente (Decreto-Lei 1.044/1969) e aluna gestante (Lei 6.202/1975)",
        "url": "lei/1970-1979/lei-6202-17-abril-1975-357541-normaatualizada-pl.html",
        "resumo": "A aluna gestante, a partir do 8º mês e por 3 meses, faz exercícios em casa, com atestado "
                  "médico, e tem direito aos exames finais. Veja também o Decreto-Lei 1.044/1969 (aluno com "
                  "doença), no arquivo BR-regime-especial-doenca.md.",
        "artigos": ["1", "2"],
        "na_escola": {},
    },
    "doenca": {
        "arquivo": "BR-regime-especial-doenca.md", "sigla": "Decreto-Lei 1.044/1969",
        "titulo": "Regime especial do aluno doente: exercícios domiciliares (Decreto-Lei 1.044/1969)",
        "url": "declei/1960-1969/decreto-lei-1044-21-outubro-1969-373565-normaatualizada-pe.html",
        "resumo": "Aluno com doença aguda ou acidente, por tempo limitado, recebe exercícios em casa com "
                  "acompanhamento da escola, em vez de ficar com falta, mediante laudo médico.",
        "artigos": ["1", "2", "3", "4"],
        "na_escola": {},
    },
    "psicologia": {
        "arquivo": "BR-psicologia-servico-social.md", "sigla": "Lei 13.935/2019",
        "titulo": "Psicologia e serviço social nas redes públicas (Lei 13.935/2019)",
        "url": "lei/2019/lei-13935-11-dezembro-2019-789559-normaatualizada-pl.html",
        "resumo": "As redes públicas de educação básica devem ter psicólogos e assistentes sociais em equipes "
                  "multiprofissionais.",
        "artigos": ["1", "2"],
        "na_escola": {},
    },
}

# ---------------------------------------------------------------------------------------------------------------
# Ajustes de lista (conferidos no texto de 26/12/2026) e linhas "Na escola".
NORMAS["ldb"]["artigos"] = ["2", "3", "4", "4-A", "5", "6", "7-A", "12", "13", "14", "23", "24", "26", "26-A", "32",
                            "34", "35", "35-B", "58", "59", "67"]  # 35-A revogado pela Lei 14.945/2024
NORMAS["eca"]["artigos"] = ["3", "4", "5", "13", "15", "16", "17", "18", "18-A", "18-B", "53", "53-A", "54", "55",
                            "56", "57", "58", "59-A", "70", "70-A", "70-B", "98", "101:I,II,III,IV,V,VI,VII", "103",
                            "104", "105", "136:I,II,III,IV", "232", "245"]
NORMAS["violencia_escolas"]["artigos"] = ["1", "2", "3", "5"]  # art. 4º é a política nacional, não a escola

NORMAS["cf"]["na_escola"] = {
    "5:LV": "Antes de aplicar suspensão ou transferência, a escola ouve o aluno e a família e registra a defesa. Sanção sem ouvir é questionável.",
    "205": "A família também tem dever com a educação: a escola pode e deve chamar os responsáveis a participar.",
    "206": "Acesso e permanência em igualdade (inciso I) e gestão democrática (inciso VI) são princípios: a escola não pode criar regra que afaste aluno da escola.",
    "208": "Educação básica obrigatória dos 4 aos 17 anos é direito público subjetivo (§ 1º); cabe ao poder público zelar pela frequência junto aos pais (§ 3º).",
    "210": "Ensino religioso no fundamental é de matrícula facultativa: o aluno pode não cursar.",
    "211": "Município atua prioritariamente no fundamental e na educação infantil; Estado, no fundamental e no médio. Por isso o parceiro de Maceió (municipal) e o de Alagoas (estadual) são diferentes.",
    "214": "O PNE e os planos estadual e municipal seguem este artigo.",
    "227": "Prioridade absoluta: em conflito entre a rotina da escola e a proteção do aluno, a proteção vem primeiro.",
    "229": "Os pais têm o dever de criar e educar os filhos menores: base para cobrar dos responsáveis frequência e acompanhamento.",
}
NORMAS["ldb"]["na_escola"] = {
    "4-A": "Aluno internado ou em tratamento em casa por tempo prolongado tem direito a atendimento educacional, conforme regulamento do sistema.",
    "5": "A família e o poder público devem zelar pela frequência; a busca ativa é parte desse dever.",
    "7-A": "Falta por crença religiosa: com pedido prévio e motivado, o aluno faz prova ou aula de reposição ou trabalho, e a frequência é regularizada (§ 2º).",
    "12": "Deveres da escola: recuperação (V), informar pai e mãe, mesmo separados (VII), avisar o Conselho Tutelar de faltas acima de 30% do permitido e de violência, inclusive automutilação (VIII), prevenir bullying e violência (IX e X), instituir o Conselho Escolar (XII).",
    "13": "Deveres do professor: zelar pela aprendizagem, fazer recuperação e colaborar com a relação escola-família.",
    "14": "Gestão democrática: comunidade escolar participa por meio do conselho escolar; as normas de cada rede definem como.",
    "23": "A organização em séries, ciclos ou outra forma é escolha do sistema e da escola, dentro da lei.",
    "24": "Frequência mínima de 75% do total de horas letivas (VI), controlada pela escola conforme o regimento. Recuperação obrigatória, de preferência paralela (V, e). Progressão parcial só se o regimento admitir (III). Avaliação contínua, com o qualitativo acima do quantitativo (V, a).",
    "26": "Currículo: base comum (BNCC) mais parte diversificada da rede e da escola.",
    "26-A": "História e cultura afro-brasileira e indígena são obrigatórias no fundamental e no médio.",
    "32": "Ensino fundamental de 9 anos, a partir dos 6 anos de idade.",
    "34": "Jornada do fundamental: ao menos 4 horas de trabalho efetivo em sala, ampliando-se o tempo integral.",
    "35": "Finalidades do ensino médio.",
    "35-B": "Currículo do ensino médio: formação geral básica e itinerários formativos (Lei 14.945/2024).",
    "58": "Educação especial é oferecida preferencialmente na rede regular de ensino.",
    "59": "Para alunos com deficiência, TEA e altas habilidades: currículo, métodos e recursos adaptados, e professores preparados.",
    "67": "Valorização do professor: concurso, piso, progressão e período de planejamento incluído na carga de trabalho.",
}
NORMAS["eca"]["na_escola"] = {
    "4": "Prioridade absoluta: o atendimento ao aluno em risco vem antes da rotina.",
    "5": "Omissão também viola direito: ver e não agir diante de violência é falta.",
    "13": "Suspeita já basta: castigo físico, tratamento cruel ou maus-tratos são comunicados ao Conselho Tutelar, sem esperar prova.",
    "15": "O aluno é sujeito de direitos: tem liberdade, respeito e dignidade.",
    "16": "Opinião e expressão (II) e participação na vida da escola estão entre os direitos.",
    "17": "Preservar a imagem e a identidade do aluno: nada de expor em grupo, foto ou vídeo de ocorrência.",
    "18": "Ninguém na escola pode tratar o aluno de forma vexatória ou constrangedora, nem como \"medida disciplinar\".",
    "18-A": "Castigo físico e tratamento cruel ou degradante são proibidos também para quem educa, incluindo professores e funcionários.",
    "18-B": "Quem usar castigo físico ou tratamento cruel está sujeito às medidas do artigo, aplicadas pelo Conselho Tutelar.",
    "53": "Direitos do aluno na escola: permanência (I), ser respeitado (II), contestar critérios de avaliação e recorrer (III), organizar grêmio (IV), vaga perto de casa (V). Pais têm direito de conhecer o processo pedagógico (parágrafo único).",
    "53-A": "A escola deve ter ações de prevenção ao uso de drogas.",
    "54": "Dever do Estado: educação básica obrigatória e gratuita dos 4 aos 17 anos, AEE, ensino noturno e programas de apoio (transporte, alimentação, material).",
    "55": "Os pais são obrigados a matricular os filhos.",
    "56": "O dirigente da escola comunica ao Conselho Tutelar: maus-tratos (I), faltas injustificadas repetidas e evasão, depois de esgotados os recursos da escola (II), e repetência elevada (III).",
    "58": "Respeitar a cultura e os valores do contexto do aluno.",
    "59-A": "Escola pública ou privada deve ter certidão de antecedentes criminais atualizada de quem trabalha com crianças (parágrafo único).",
    "70": "Prevenir violação de direitos é dever de todos, inclusive da escola.",
    "70-B": "Escolas devem ter pessoas capacitadas a reconhecer e comunicar maus-tratos; quem cuida da criança também responde pela comunicação.",
    "98": "Quando o direito do aluno é ameaçado (pela família, pelo Estado ou pela própria conduta), cabem medidas de proteção.",
    "101": "Medidas de proteção que o Conselho Tutelar pode aplicar, entre elas matrícula e frequência obrigatórias (III) e acompanhamento (II).",
    "103": "Ato de adolescente que seria crime chama-se ato infracional.",
    "104": "Menor de 18 anos não responde criminalmente; responde pelas medidas do ECA.",
    "105": "Criança (até 12 anos incompletos) que pratica ato infracional recebe só medidas de proteção, pelo Conselho Tutelar.",
    "136": "O Conselho Tutelar atende a criança e a família e aplica as medidas de proteção; não é órgão de punição da escola.",
    "232": "Submeter aluno a vexame ou constrangimento é crime: cuidado com exposição pública, revista vexatória e humilhação.",
    "245": "Professor ou dirigente que deixa de comunicar suspeita de maus-tratos de que tenha conhecimento comete infração, com multa.",
}
NORMAS["bullying"]["na_escola"] = {
    "1": "Bullying é violência intencional e repetitiva, sem motivo evidente, com desequilíbrio de poder. Briga isolada não é bullying, mas também pede ação.",
    "2": "Cyberbullying (parágrafo único): também conta quando acontece pela internet.",
    "4": "A escola capacita a equipe, orienta pais, dá assistência à vítima e ao agressor e prefere medidas que responsabilizem e mudem o comportamento a só punir.",
    "5": "Prevenir e combater o bullying é dever da escola.",
}
NORMAS["violencia_escolas"]["na_escola"] = {
    "3": "O município (ou o estado, na sua rede) faz protocolos contra a violência na escola com segurança e saúde, e a escola participa e capacita a equipe.",
}
NORMAS["cp"]["na_escola"] = {
    "146-A": "Bullying presencial é crime com pena de multa; o cyberbullying (pela internet) tem pena de 2 a 4 anos. Praticado por adolescente, é ato infracional (ECA); a escola registra, chama a família e, se preciso, o Conselho Tutelar ou a polícia.",
    "147": "Ameaça é crime. Ameaça a professor ou aluno: registrar, proteger quem foi ameaçado e avaliar boletim de ocorrência.",
    "163": "Dano ao patrimônio público é crime qualificado. A família pode ter de ressarcir (Código Civil, art. 932).",
    "331": "Desacato a servidor público no exercício da função é crime; vale para professor da rede pública.",
}
NORMAS["cc"]["na_escola"] = {
    "932": "Os pais respondem pelos danos causados pelos filhos menores que estão sob sua autoridade.",
    "1583": "Na guarda compartilhada, os dois decidem juntos sobre a vida escolar.",
    "1584": "A guarda compartilhada é a regra quando os dois pais estão aptos.",
    "1589": "Pai ou mãe sem a guarda pode supervisionar os interesses do filho e pedir informações à escola.",
    "1634": "Dever dos pais: dirigir a criação e a educação dos filhos.",
}
NORMAS["celular"]["na_escola"] = {
    "1": "Sala de aula, para a lei, é todo espaço com atividade pedagógica orientada por profissional da educação.",
    "2": "Proibido em aula, recreio e intervalos, em todas as etapas. Em aula, só com uso pedagógico orientado pelo professor. Perigo, necessidade ou força maior são exceção.",
    "3": "Liberado para acessibilidade, inclusão, condição de saúde e direitos fundamentais.",
    "4": "A rede e a escola devem tratar de saúde mental, treinar a equipe e ter espaço de escuta.",
}
NORMAS["escuta"]["na_escola"] = {
    "4": "Formas de violência: física, psicológica (inclui bullying e alienação parental), sexual, institucional e patrimonial.",
    "7": "Quem faz a escuta especializada é a rede de proteção. A escola acolhe a fala espontânea, registra o que ouviu com as palavras do aluno e comunica; não faz entrevista de investigação.",
    "8": "O depoimento é na polícia ou na justiça, não na escola.",
    "13": "Quem sabe de violência contra criança tem o dever de comunicar imediatamente (Conselho Tutelar, Disque 100 ou polícia).",
    "14": "Educação faz parte da rede de atendimento articulado à vítima.",
}
NORMAS["lbi"]["na_escola"] = {
    "27": "Educação inclusiva em todos os níveis é direito da pessoa com deficiência.",
    "28": "O poder público assegura, entre outros: AEE, profissional de apoio escolar quando necessário (XVII), adaptações razoáveis e acesso às atividades. Escola privada não pode cobrar valor adicional por isso (§ 1º).",
}
NORMAS["piso"]["na_escola"] = {
    "2": "Na jornada do professor, no máximo 2/3 com alunos; o resto (pelo menos 1/3) é planejamento e formação (§ 4º).",
}
NORMAS["lgpd"]["na_escola"] = {
    "14": "Dados e imagens de alunos: só no melhor interesse deles, e dado de criança precisa de consentimento de um dos pais, salvo para contatar a família ou proteger a criança (§ 3º). Não publicar foto de aluno sem autorização.",
}
NORMAS["suicidio"]["na_escola"] = {
    "6": "Caso suspeito ou confirmado de automutilação ou tentativa de suicídio de aluno: a escola notifica o Conselho Tutelar, em sigilo, e deve treinar a equipe para isso (§ 5º).",
}
NORMAS["racismo"]["na_escola"] = {
    "2-A": "Injúria racial é crime de racismo, com pena de 2 a 5 anos. A escola acolhe a vítima, registra e encaminha.",
    "6": "Recusar ou impedir matrícula de aluno por preconceito de raça ou cor é crime.",
    "20": "Praticar, induzir ou incitar discriminação é crime; a pena aumenta em alguns contextos previstos no artigo.",
}
NORMAS["gestante"]["na_escola"] = {
    "1": "A partir do 8º mês, por 3 meses, a aluna faz exercícios em casa; datas pelo atestado médico entregue à direção. Nesse período, não leva falta.",
    "2": "Pode ser prorrogado por atestado; a aluna sempre tem direito aos exames finais.",
}
NORMAS["doenca"]["na_escola"] = {
    "1": "Vale para doença ou acidente agudo, isolado e de duração limitada, com o aluno em condições de estudar em casa. Doença crônica de longa duração segue o atendimento domiciliar ou hospitalar (LDB, art. 4º-A).",
    "2": "Os exercícios em casa compensam a ausência: o aluno não perde a frequência por esses dias.",
    "3": "A lei fala em laudo médico; como pedir e o prazo para entregar ficam na norma da rede ou no regimento da escola.",
    "4": "Quem autoriza o regime é o diretor da escola.",
}
NORMAS["psicologia"]["na_escola"] = {
    "1": "A rede pública deve ter psicólogo e assistente social em equipe multiprofissional; a escola pode pedir apoio dessa equipe.",
}

# Citados nos roteiros de caso (casos/CASO-gravidez-trabalho-infantil-drogas.md)
NORMAS["cf"]["artigos"].insert(1, "7:XXXIII")
NORMAS["cf"]["na_escola"]["7:XXXIII"] = "Trabalho só a partir dos 16 anos, e como aprendiz a partir dos 14; noturno, perigoso ou insalubre só a partir dos 18."
NORMAS["cp"]["artigos"].insert(3, "217-A")
NORMAS["cp"]["na_escola"]["217-A"] = "Relação sexual ou ato libidinoso com menor de 14 anos é estupro de vulnerável, com ou sem consentimento: a escola comunica o Conselho Tutelar na hora."

# Só o escopo de escola (Thiago, 26/12/2026): guarda em detalhe (arts. 1.583 e 1.584) é assunto de família/tribunal.
NORMAS["cc"]["artigos"] = ["932", "1589", "1634"]
NORMAS["cc"]["resumo"] = ("Quem responde pelo dano causado pelo filho menor (art. 932), direito do pai ou da mãe sem a guarda "
                          "de supervisionar os interesses do filho e pedir informação (art. 1.589) e deveres dos pais "
                          "(art. 1.634). Regras de guarda em detalhe não entram: para a escola, os dois pais recebem informação "
                          "(LDB, art. 12, VII) e só decisão judicial restringe isso.")
NORMAS["cc"]["titulo"] = "Código Civil (Lei 10.406/2002): pais e responsabilidade, no que toca à escola"
