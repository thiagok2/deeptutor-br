# Especialista em oportunidade: Bahia (BA)

> **Base interna da equipe do EduTrilha.** Não é para o gestor da rede. Responde: quem compra o quê, quem vende para várias redes (concorrentes), o que se vende e por quanto, quem perdeu dinheiro com o VAAR e o ICMS educacional, e onde o EduTrilha cabe e a que preço. Gerado em 28/12/2026 por `specs/20261225-1800-mercado-pe-se-pb-rn/scripts/especialista_mercado.py --uf BA`. Regenerar quando chegar compra nova. Como ler e regras: [README.md](README.md).

**Fato** é número com fonte e ano. **Leitura** (marcada com 💡) é interpretação ou hipótese para conversar, não dado.

## 0. Cobertura e filtro

- **Compras**: PNCP, arquivo `compras_educacao_BA.jsonl`, 8972 linhas (compra × fornecedor), 380 redes municipais e a secretaria estadual. Por ano: 2022: 27, 2023: 276, 2024: 1935, 2025: 3777, 2026: 2948, 2027: 4, 2028: 2, 20024: 1, 20244: 1, 20254: 1. 2023 quase não aparece: o PNCP só virou obrigatório para os municípios em 2024. 2026 vai até a data da coleta (dezembro).
- **Valor** é o homologado ou contratado, não o pago.
- **Fora da coleta**: merenda, transporte escolar, obra, uniforme e limpeza (o coletor não guarda). Compra feita fora do PNCP (portal próprio, empenho sem processo) também não aparece.
- **VAAR**: FNDE, valor de 2023 a 2025, previsto de 2026, habilitação de 2027 com motivo. **ICMS**: portaria do estado (ver seção 5). **Ideb**: rede municipal, última edição. **Matrículas**: rede municipal, Censo Escolar.

Filtro do que é educação (o que ficou fora da soma, por camada):

| Camada | Linhas | Valor |
|---|---|---|
| valor fora do comum (mais de R$ 3.000 por aluno da rede): a conferir | 2 | R$ 6.055,6 mi |
| software de outra área (saúde, tributos, folha…) | 3050 | R$ 1.772,4 mi |
| ok | 1768 | R$ 909,8 mi |
| comprado por unidade de outra área (saúde, assistência, cultura…) | 616 | R$ 305,8 mi |
| objeto não é solução educacional (show, hotel, buffet, aluguel, serviço jurídico) | 812 | R$ 64,6 mi |
| compra repetida no PNCP (mesma empresa, rede, ano e valor): contada uma vez | 11 | R$ 46,6 mi |
| mobiliário (mesa, cadeira, armário): não é solução educacional | 42 | R$ 39,3 mi |
| serviço administrativo ou de outra área (contábil, licitação, RH, convênios, engenharia, energia) | 114 | R$ 29,8 mi |
| fornecedor é banco (boleto, cartão, pagamento ou registro errado no PNCP) | 1 | R$ 5,6 mi |
| unidade genérica e objeto sem menção à educação | 7 | R$ 55 mil |
| ensino superior, conservatório ou autarquia fora da rede | 8 | R$ 2 mil |
| sem valor homologado (aberta, sem resultado ou cancelada) | 2541 | — |

**Entram nas contas: 1766 linhas de 2023 a 2026, R$ 906,0 mi** (R$ 823,9 mi das prefeituras e R$ 82,2 mi da secretaria estadual).

Valores fora do comum (fora da soma; quase sempre erro de digitação, conferir no link):

| Rede | Ano | Valor publicado | Matrículas | Objeto | Link |
|---|---|---|---|---|---|
| Camaçari | 2026 | R$ 5.531,7 mi | 33.376 | Registro de Preços para futura e eventual aquisição de conjunto pedagógico educacional para Educação Infantil,… | https://pncp.gov.br/app/editais/14109763000180/2026/206 |
| Salvador | 2026 | R$ 523,9 mi | 133.485 | Credenciamento de instituição de ensino para gerenciamento e realização de curso preparatório intensivo para o… | https://pncp.gov.br/app/editais/13927801003164/2026/2 |

## 1. Resumo

**Fatos**

- Prefeituras de BA, compras de educação no PNCP: 2023: R$ 24,8 mi (12 redes); 2024: R$ 163,9 mi (110 redes); 2025: R$ 374,5 mi (168 redes); 2026: R$ 260,7 mi (155 redes).
- No que o EduTrilha oferece (formação, material didático, avaliação e questões, plataforma, programa pedagógico): 2023: R$ 14,6 mi; 2024: R$ 124,9 mi; 2025: R$ 283,3 mi; 2026: R$ 204,3 mi.
- Sem disputa (dispensa ou inexigibilidade): 24% do valor nessas categorias.

- VAAR: em 2025, 184 de 417 redes ficaram sem; 165 perderam o VAAR que já recebiam em algum ano de 2024 a 2027; 40 não estão habilitadas para 2027.
- ICMS: regra não carregada.
- Preço que o mercado paga no que o EduTrilha oferece: mediana R$ 125,71 por aluno por ano; teto da dispensa R$ 65 mil.

**Leitura 💡**: Salvador, Feira de Santana, Vitória da Conquista, Juazeiro, Camaçari, Paulo Afonso, Araci, Candeias são as redes com mais dinheiro em jogo (seção 6). Os fornecedores presentes em mais redes estão na seção 3.


## 2. Quem compra

### Por esfera e ano

| Esfera | 2023 | 2024 | 2025 | 2026 | Total |
|---|---|---|---|---|---|
| Prefeituras | R$ 24,8 mi | R$ 163,9 mi | R$ 374,5 mi | R$ 260,7 mi | R$ 823,9 mi |
| Secretaria estadual | R$ 60 mil | R$ 28,5 mi | R$ 22,9 mi | R$ 30,7 mi | R$ 82,2 mi |

### As 30 redes que mais compraram (2023–2026)

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 | Total | R$ por aluno/ano (média 2024–26) |
|---|---|---|---|---|---|---|---|
| Salvador | 133.485 | — | R$ 2,8 mi | R$ 33,9 mi | R$ 37,4 mi | R$ 74,1 mi | R$ 185,03 |
| Feira de Santana | 56.528 | — | R$ 11,9 mi | R$ 23,9 mi | R$ 18,6 mi | R$ 54,5 mi | R$ 321,19 |
| Simões Filho | 15.491 | — | R$ 2,4 mi | R$ 36,3 mi | R$ 7,1 mi | R$ 45,8 mi | R$ 985,87 |
| Vitória da Conquista | 44.741 | — | R$ 7,0 mi | R$ 31,3 mi | R$ 475 mil | R$ 38,8 mi | R$ 289,28 |
| Senhor do Bonfim | 12.519 | — | R$ 1,4 mi | R$ 11,9 mi | R$ 18,3 mi | R$ 31,6 mi | R$ 841,69 |
| Luís Eduardo Magalhães | 21.456 | R$ 10,2 mi | R$ 15,4 mi | R$ 1,6 mi | — | R$ 27,3 mi | R$ 264,73 |
| Araci | 15.252 | R$ 9,6 mi | R$ 5,4 mi | R$ 7,6 mi | R$ 3,2 mi | R$ 25,8 mi | R$ 353,68 |
| Camaçari | 33.376 | — | — | R$ 14,4 mi | R$ 10,5 mi | R$ 24,9 mi | R$ 249,13 |
| Conceição do Coité | 9.759 | — | R$ 2,7 mi | R$ 14,8 mi | R$ 6,5 mi | R$ 24,0 mi | R$ 820,01 |
| Barreiras | 24.753 | — | R$ 4,2 mi | R$ 3,4 mi | R$ 14,0 mi | R$ 21,6 mi | R$ 291,16 |
| Itamaraju | 10.040 | — | R$ 90 mil | R$ 14,9 mi | R$ 270 mil | R$ 15,2 mi | R$ 505,48 |
| Quijingue | 6.934 | — | — | R$ 10,9 mi | R$ 952 mil | R$ 11,9 mi | R$ 570,27 |
| Gandu | 7.591 | — | R$ 7,6 mi | R$ 223 mil | R$ 3,8 mi | R$ 11,6 mi | R$ 510,16 |
| Mata de São João | 10.011 | — | R$ 6,9 mi | R$ 2,4 mi | R$ 1,9 mi | R$ 11,2 mi | R$ 372,97 |
| Juazeiro | 37.625 | — | — | — | R$ 11,0 mi | R$ 11,0 mi | R$ 97,38 |
| Sento Sé | 7.923 | — | R$ 6,2 mi | R$ 3,6 mi | R$ 620 mil | R$ 10,5 mi | R$ 441,59 |
| Porto Seguro | 30.758 | — | R$ 1,9 mi | R$ 6,9 mi | R$ 1,3 mi | R$ 10,0 mi | R$ 108,65 |
| Dias d'Ávila | 9.915 | — | R$ 7,1 mi | R$ 71 mil | R$ 2,4 mi | R$ 9,6 mi | R$ 323,34 |
| Uauá | 6.025 | — | R$ 4,7 mi | R$ 2,3 mi | R$ 2,5 mi | R$ 9,5 mi | R$ 526,63 |
| Paulo Afonso | 15.298 | — | — | R$ 7,8 mi | R$ 1,7 mi | R$ 9,5 mi | R$ 206,76 |
| Acajutiba | 3.423 | — | R$ 3,0 mi | R$ 2,6 mi | R$ 3,7 mi | R$ 9,3 mi | R$ 907,06 |
| Rio Real | 7.386 | — | — | — | R$ 8,7 mi | R$ 8,7 mi | R$ 393,27 |
| Ipiaú | 5.912 | — | R$ 4,2 mi | R$ 4,4 mi | R$ 73 mil | R$ 8,6 mi | R$ 486,40 |
| Morro do Chapéu | 5.532 | — | R$ 756 mil | R$ 6,4 mi | R$ 1,5 mi | R$ 8,6 mi | R$ 518,62 |
| Campo Formoso | 12.880 | — | R$ 3,9 mi | R$ 1,2 mi | R$ 3,1 mi | R$ 8,2 mi | R$ 211,27 |
| Canarana | 4.453 | — | — | R$ 5,7 mi | R$ 1,4 mi | R$ 7,1 mi | R$ 533,02 |
| Sítio do Mato | 3.495 | — | — | R$ 6,6 mi | — | R$ 6,6 mi | R$ 625,00 |
| Barra do Choça | 7.509 | — | R$ 123 mil | R$ 3,0 mi | R$ 3,4 mi | R$ 6,5 mi | R$ 288,47 |
| Caculé | 4.091 | R$ 24 mil | R$ 283 mil | R$ 2,5 mi | R$ 3,5 mi | R$ 6,3 mi | R$ 512,62 |
| Cansanção | 10.747 | — | R$ 5,3 mi | R$ 225 mil | R$ 328 mil | R$ 5,9 mi | R$ 182,12 |

193 de 417 redes não têm compra de educação no PNCP de 2023 a 2026 (anexo).

### Secretaria estadual: maiores compras

| Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto |
|---|---|---|---|---|---|
| 2026 | R$ 30,7 mi | avaliação, simulado e questões | CENTRO BRASILEIRO PESQ AVAL SELEC PROM DE EVENTOS | Pregão - Eletrônico | Serviço de Avaliação Externa de estudantes da Educação Básica das escolas da Rede Pública de Ensino da Bahia e análise d… |
| 2024 | R$ 23,3 mi | avaliação, simulado e questões | FUNDACAO GETULIO VARGAS | Pregão - Eletrônico | Contratação de Serviço de Avaliação Externa de Estudantes da Educação Básica das Escolas da Rede Pública de Ensino da Ba… |
| 2025 | R$ 22,9 mi | avaliação, simulado e questões | UNIVERSIDADE FEDERAL DE JUIZ DE FORA | Pregão - Eletrônico | CONTRATAÇÃO DE EMPRESA PARA A EXECUÇÃO DOS SERVIÇOS DE APLICAÇÃO DA AVALIAÇÃO DIAGNÓSTICA DAS APRENDIZAGENS DO SISTEMA D… |
| 2024 | R$ 3,9 mi | plataforma e conteúdo digital | EMPRESA BAIANA DE JORNALISMO S A | Inexigibilidade | Aquisição de assinaturas digitais de jornais locais, como o JORNAL CORREIO, sendo utilizado como ferramenta pedagógica m… |
| 2024 | R$ 1,1 mi | material didático e sistema de ensino | GL EVENTS EXHIBITIONS LTDA | Inexigibilidade | Aquisição de 18.750 (dezoito mil, setecentos e cinquenta) acessos/vale livro (vouchers) para a Bienal do Livro Bahia - 2… |
| 2024 | R$ 207 mil | software de gestão escolar | BRASOFTWARE INFORMATICA LTDA | Pregão - Eletrônico | Prestação de Serviços Contratação de Licenças de Uso de Software (software como serviço - SaaS) da Adobe Creative Cloud … |
| 2024 | R$ 51 mil | formação e acompanhamento | DOCK TECNOLOGIA DA INFORMACAO LTDA | Dispensa | Aquisição de equipamentos de som para serem utilizados no Centro de Formação de Professores desta Secretaria Municipal d… |
| 2024 | R$ 38 mil | plataforma e conteúdo digital | SEG SEGURANCA E TECNOLOGIA LTDA | Dispensa | Contratação de empresa especializada na prestação de serviços de segurança eletrônica, através de sistema de controle de… |
| 2023 | R$ 34 mil | plataforma e conteúdo digital | EMPRESA CERTIFICADORA NORDESTE LTDA | Dispensa | O presente Termo de Referência tem como objetivo estabelecer os requisitos e as especificações técnicas para a contrataç… |
| 2023 | R$ 26 mil | software de gestão escolar | FRAZILLIO SOLUCOES DE TECNOLOGIA LTDA | Dispensa | Contratação de empresa especializada visando à aquisição de 05 (cinco) licenças do Software AutoCad - Versão LIGHT, para… |
| 2024 | R$ 3 mil | programa pedagógico (projetos, kits) | IDEIA BRAZIL SERV DE IMPRESSOES E COM VAREJISTA DE A DE PAPELARIA LTDA | Dispensa | Aquisição de Agendas diária tipo Planner para a Pré Jornada Pedagógica 2025 |

## 3. Quem vende para várias redes (concorrentes)

**Fato**: 1016 fornecedores com CNPJ venderam; 215 venderam para 2 redes ou mais. Ordem: número de redes, depois valor. Empresa com nome de pessoa aparece como "empresa individual", sem CNPJ.

| Fornecedor | CNPJ | Redes | Valor | Compras | Anos | O que vende (valor) | Sem disputa | Ata ou adesão | Maiores clientes |
|---|---|---|---|---|---|---|---|---|---|
| SERVICO NACIONAL DE APRENDIZAGEM INDUSTRIAL | 03795071001350 | 17 | R$ 22,7 mi | 26 | 2024–2026 | cursos para alunos (profissionalizante, preparatório) R$ 14,1 mi; programa pedagógico (projetos, kits) R$ 4,2 mi; formação e acompanhamento R$ 3,9 mi | 100% | 0 | Salvador, Simões Filho, Ipiaú, Barreiras |
| MASKATE DISTRIBUIDORA DE PRODUTOS DE PAP. E ARMARI | 73693665000100 | 17 | R$ 17,7 mi | 19 | 2024–2026 | material escolar (consumo) R$ 9,6 mi; programa pedagógico (projetos, kits) R$ 6,0 mi; material didático e sistema de ensino R$ 2,2 mi | 0% | 13 | Salvador, Irará, Conde, Riachão do Jacuípe |
| empresa individual | — | 15 | R$ 2,3 mi | 18 | 2024–2026 | material didático e sistema de ensino R$ 1,8 mi; material escolar (consumo) R$ 261 mil; programa pedagógico (projetos, kits) R$ 188 mil | 1% | 11 | Nazaré, Jeremoabo, Antas, Caculé |
| ALEA COMERCIAL LTDA | 12011917000332 | 13 | R$ 19,8 mi | 17 | 2024–2026 | material escolar (consumo) R$ 10,2 mi; material didático e sistema de ensino R$ 7,5 mi; programa pedagógico (projetos, kits) R$ 2,1 mi | 0% | 13 | Feira de Santana, Simões Filho, Mata de São João, Vitória da Conquista |
| ELLOELLA DISTRIBUIDORA LTDA | 53571459000101 | 13 | R$ 1,6 mi | 16 | 2025–2026 | material didático e sistema de ensino R$ 899 mil; material escolar (consumo) R$ 407 mil; programa pedagógico (projetos, kits) R$ 315 mil | 0% | 12 | Rio do Pires, Maragogipe, Nazaré, Jaguaripe |
| PEDAGOGICA DISTRIBUIDORA DE LIVROS SERVICOS EDUCACIONAIS LTDA | 13344238000186 | 12 | R$ 30,6 mi | 15 | 2024–2026 | avaliação, simulado e questões R$ 13,4 mi; material didático e sistema de ensino R$ 11,6 mi; programa pedagógico (projetos, kits) R$ 4,5 mi | 26% | 6 | Conceição do Coité, Araci, Caculé, Macaúbas |
| EDUCARE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | 20299643000195 | 12 | R$ 13,0 mi | 12 | 2023–2026 | material didático e sistema de ensino R$ 9,2 mi; programa pedagógico (projetos, kits) R$ 3,6 mi; avaliação, simulado e questões R$ 139 mil | 0% | 6 | Araci, Jacobina, Urandi, Monte Santo |
| empresa individual | — | 10 | R$ 29,8 mi | 13 | 2024–2026 | material didático e sistema de ensino R$ 29,8 mi | 0% | 6 | Senhor do Bonfim, Novo Triunfo, Uauá, Gandu |
| MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | 35067012000118 | 10 | R$ 24,5 mi | 11 | 2024–2026 | material didático e sistema de ensino R$ 21,6 mi; formação e acompanhamento R$ 1,9 mi; programa pedagógico (projetos, kits) R$ 530 mil | 0% | 10 | Camaçari, Conceição do Coité, Quixabeira, Barra do Choça |
| DISTRIBUIDORA DE PRODUTOS AGRESTE MERIDIONAL LTDA | 40876269000150 | 10 | R$ 2,7 mi | 11 | 2026–2026 | material didático e sistema de ensino R$ 1,7 mi; programa pedagógico (projetos, kits) R$ 794 mil; material escolar (consumo) R$ 203 mil | 0% | 9 | Senhor do Bonfim, Paulo Afonso, Vera Cruz, Aratuípe |
| empresa individual | — | 8 | R$ 982 mil | 13 | 2024–2026 | material escolar (consumo) R$ 611 mil; programa pedagógico (projetos, kits) R$ 351 mil; material didático e sistema de ensino R$ 20 mil | 31% | 0 | João Dourado, Barreiras, Canarana, Cardeal da Silva |
| UTEP SOLUCOES LTDA | 54102509000174 | 7 | R$ 859 mil | 7 | 2024–2025 | programa pedagógico (projetos, kits) R$ 712 mil; material didático e sistema de ensino R$ 147 mil | 0% | 7 | Inhambupe, Mata de São João, Jiquiriçá, Caraíbas |
| APRENDER MAIS DISTRIBUIDORA DE LIVROS LTDA | 28664584000119 | 6 | R$ 8,1 mi | 8 | 2024–2025 | material didático e sistema de ensino R$ 8,1 mi | 28% | 2 | Cairu, Canarana, Irará, Santo Estêvão |
| ARTES GRAFICAS E EDITORA DO NORDESTE LTDA EPP | 63251094000191 | 6 | R$ 4,4 mi | 9 | 2024–2026 | material didático e sistema de ensino R$ 3,3 mi; avaliação, simulado e questões R$ 845 mil; programa pedagógico (projetos, kits) R$ 271 mil | 1% | 7 | Camaçari, Camamu, Santaluz, Lagoa Real |
| ELEVER CONSULTORIA E ASSESSORIA LTDA | 52817727000160 | 6 | R$ 1,2 mi | 7 | 2025–2026 | formação e acompanhamento R$ 1,2 mi | 100% | 0 | Quijingue, Itabuna, Alagoinhas, Esplanada |
| ROBOMIND EDITORA LTDA | 22941159000143 | 5 | R$ 17,1 mi | 5 | 2024–2025 | software de gestão escolar R$ 13,0 mi; robótica e equipamento R$ 4,1 mi | 0% | 5 | Dias d'Ávila, Gandu, Uauá, Teolândia |
| GLOBAL SOLUCOES E SERVICOS LTDA | 60482203000193 | 5 | R$ 11,8 mi | 5 | 2025–2026 | material didático e sistema de ensino R$ 11,5 mi; programa pedagógico (projetos, kits) R$ 320 mil; material escolar (consumo) R$ 40 mil | 1% | 1 | Senhor do Bonfim, Cipó, Campo Alegre de Lourdes, Várzea da Roça |
| empresa individual | — | 5 | R$ 6,9 mi | 6 | 2024–2026 | plataforma e conteúdo digital R$ 6,9 mi | 100% | 0 | Salvador, Itabuna, Teixeira de Freitas, Amargosa |
| SEG LIVROS EDITORA COMERCIO REPRESENTAÇOES LTDA | 03604319000114 | 5 | R$ 5,7 mi | 9 | 2023–2026 | material didático e sistema de ensino R$ 5,7 mi | 67% | 1 | Barreiras, Vera Cruz, Santaluz, Capim Grosso |
| MULTY PRODUTOS E SERVICOS LTDA ME | 07623277000110 | 5 | R$ 5,2 mi | 6 | 2024–2026 | material didático e sistema de ensino R$ 4,8 mi; programa pedagógico (projetos, kits) R$ 393 mil; material escolar (consumo) R$ 30 mil | 1% | 5 | Camaçari, Mata de São João, Inhambupe, Catu |
| INSTITUTO + EDUCA LTDA | 41345942000199 | 5 | R$ 4,7 mi | 9 | 2024–2026 | material didático e sistema de ensino R$ 3,2 mi; formação e acompanhamento R$ 874 mil; programa pedagógico (projetos, kits) R$ 627 mil | 57% | 0 | Ituberá, Campo Alegre de Lourdes, Quijingue, Barreiras |
| empresa individual | — | 5 | R$ 3,5 mi | 5 | 2024–2026 | material didático e sistema de ensino R$ 3,1 mi; material escolar (consumo) R$ 361 mil; programa pedagógico (projetos, kits) R$ 90 mil | 0% | 2 | Vitória da Conquista, Angical, Adustina, Mata de São João |
| LOGICO ROBOTICA E BRINQUEDOS LTDA | 66331667000185 | 5 | R$ 1,8 mi | 5 | 2026–2026 | programa pedagógico (projetos, kits) R$ 955 mil; robótica e equipamento R$ 678 mil; material didático e sistema de ensino R$ 154 mil | 1% | 2 | Valente, Cachoeira, Caatiba, Aratuípe |
| FUNDACEM - FUNDACAO CESAR MONTES | 06150141000177 | 5 | R$ 1,8 mi | 8 | 2025–2026 | formação e acompanhamento R$ 1,4 mi; plataforma e conteúdo digital R$ 340 mil | 100% | 0 | Campo Formoso, Senhor do Bonfim, Brejões, Aurelino Leal |
| SERVIÇO SOCIAL DA INDUSTRIA-SESI/DR/BA | 03795086002047 | 5 | R$ 1,5 mi | 5 | 2024–2026 | formação e acompanhamento R$ 735 mil; robótica e equipamento R$ 585 mil; plataforma e conteúdo digital R$ 189 mil | 100% | 0 | Capim Grosso, Itaeté, Guanambi, Senhor do Bonfim |
| empresa individual | — | 5 | R$ 838 mil | 5 | 2025–2026 | formação e acompanhamento R$ 838 mil | 100% | 0 | Campo Formoso, Senhor do Bonfim, Paulo Afonso, Conceição do Coité |
| SERVENTEC CONSULTORIA, ASSESSORIA E TREINAMENTO LTDA | 21992999000172 | 5 | R$ 538 mil | 6 | 2024–2026 | formação e acompanhamento R$ 298 mil; programa pedagógico (projetos, kits) R$ 120 mil; software de gestão escolar R$ 120 mil | 100% | 0 | Conceição do Jacuípe, Taperoá, Jacobina, Angical |
| empresa individual | — | 5 | R$ 261 mil | 6 | 2024–2026 | programa pedagógico (projetos, kits) R$ 190 mil; material didático e sistema de ensino R$ 56 mil; material escolar (consumo) R$ 16 mil | 31% | 0 | Pojuca, Remanso, Amélia Rodrigues, Macaúbas |
| INSTITUTO MUNICIPAL DE ADMINISTRACAO PUBLICA | 05277208000176 | 5 | R$ 246 mil | 5 | 2024–2026 | software de gestão escolar R$ 246 mil | 65% | 1 | Barrocas, Esplanada, Santa Brígida, Heliópolis |
| MG TREINAMENTOS E PRODUÇAO LTDA | 48090490000190 | 5 | R$ 57 mil | 6 | 2024–2025 | programa pedagógico (projetos, kits) R$ 51 mil; material didático e sistema de ensino R$ 6 mil | 100% | 0 | Heliópolis, Amélia Rodrigues, Remanso, Aurelino Leal |
| SOLUCOES MODERNA EDITORA E SERVICOS EDUCACIONAIS LTDA. | 08623848000189 | 4 | R$ 13,9 mi | 5 | 2024–2026 | avaliação, simulado e questões R$ 9,7 mi; material didático e sistema de ensino R$ 4,2 mi | 89% | 1 | Salvador, Vitória da Conquista, Santa Cruz Cabrália, Rio Real |
| LIVRARIA E DISTRIBUIDORA RIO NILO LTDA | 19291176000178 | 4 | R$ 6,4 mi | 7 | 2024–2026 | software de gestão escolar R$ 4,5 mi; plataforma e conteúdo digital R$ 1,6 mi; material didático e sistema de ensino R$ 303 mil | 70% | 0 | Barreiras, Abaré, Barra da Estiva, Ibicoara |
| EDITORA FTD S/A | 61186490000157 | 4 | R$ 6,2 mi | 4 | 2023–2025 | material didático e sistema de ensino R$ 6,2 mi | 25% | 1 | Ipiaú, Itagibá, Macaúbas, Conceição da Feira |
| VFM - DISTRIBUIDORA LTDA. | 19913591000116 | 4 | R$ 5,7 mi | 4 | 2025–2026 | material escolar (consumo) R$ 4,5 mi; programa pedagógico (projetos, kits) R$ 1,2 mi | 0% | 3 | Paulo Afonso, Cruz das Almas, Salvador, Brotas de Macaúbas |
| PLENA PROJETOS EDUCACIONAIS LTDA | 28167794000100 | 4 | R$ 4,7 mi | 6 | 2024–2026 | material didático e sistema de ensino R$ 3,9 mi; programa pedagógico (projetos, kits) R$ 805 mil | 0% | 5 | Simões Filho, São Félix do Coribe, Conde, Ipiaú |
| PLURAL SOLUCOES INTEGRADAS LTDA | 27790102000104 | 4 | R$ 4,3 mi | 5 | 2024–2026 | material didático e sistema de ensino R$ 1,9 mi; avaliação, simulado e questões R$ 1,3 mi; software de gestão escolar R$ 1,1 mi | 0% | 2 | Barra do Choça, Nordestina, Abaré, Miguel Calmon |
| MF COMERCIO EMPREENDIMENTOS E SERVICOS LTDA | 35628379000163 | 4 | R$ 3,1 mi | 4 | 2024–2025 | software de gestão escolar R$ 2,9 mi; material escolar (consumo) R$ 114 mil; material didático e sistema de ensino R$ 12 mil | 0% | 1 | Riachão do Jacuípe, Paulo Afonso, Adustina, Candiba |
| empresa individual | — | 4 | R$ 2,6 mi | 5 | 2024–2025 | material didático e sistema de ensino R$ 1,7 mi; avaliação, simulado e questões R$ 905 mil | 0% | 4 | Quixabeira, São José do Jacuípe, Jacobina, Pintadas |
| ESCOLA E CIA DISTRIBUIDORA DE PRODUTOS ESCOLARES LTDA | 46682874000177 | 4 | R$ 1,6 mi | 4 | 2024–2026 | robótica e equipamento R$ 999 mil; programa pedagógico (projetos, kits) R$ 575 mil; material escolar (consumo) R$ 56 mil | 3% | 1 | Aporá, Rio do Antônio, Canápolis, Morro do Chapéu |
| CADS GRAFICA E PAPELARIA LTDA | 06645243000163 | 4 | R$ 1,4 mi | 4 | 2024–2026 | material escolar (consumo) R$ 1,3 mi; programa pedagógico (projetos, kits) R$ 106 mil; material didático e sistema de ensino R$ 24 mil | 0% | 3 | Uauá, Remanso, Sento Sé, Senhor do Bonfim |
| GFS PAPELARIA INFORMATICA E ARTIGOS DE ARMARINHO | 45926760000162 | 4 | R$ 1,3 mi | 4 | 2026–2026 | programa pedagógico (projetos, kits) R$ 771 mil; material didático e sistema de ensino R$ 508 mil | 0% | 3 | Santaluz, Novo Horizonte, Aratuípe, Nazaré |
| GRAFICA E EDITORA POSIGRAF LTDA | 75104422000882 | 4 | R$ 1,3 mi | 4 | 2024–2026 | material didático e sistema de ensino R$ 1,3 mi | 89% | 0 | Madre de Deus, Caetité, Adustina, Amélia Rodrigues |
| CORREIA ARTE PAPELARIA LTDA | 10541479000127 | 4 | R$ 1,1 mi | 4 | 2025–2026 | programa pedagógico (projetos, kits) R$ 592 mil; material didático e sistema de ensino R$ 400 mil; material escolar (consumo) R$ 75 mil | 0% | 3 | Senhor do Bonfim, Andorinha, Campo Formoso, Jaguarari |
| empresa individual | — | 4 | R$ 993 mil | 4 | 2024–2026 | material didático e sistema de ensino R$ 514 mil; material escolar (consumo) R$ 448 mil; programa pedagógico (projetos, kits) R$ 31 mil | 3% | 2 | Mata de São João, Serrinha, Rio do Antônio, Campo Alegre de Lourdes |
| MOSYLA COMERCIO E IMPORTACAO LTDA | 47662279000213 | 4 | R$ 734 mil | 4 | 2025–2025 | material escolar (consumo) R$ 585 mil; programa pedagógico (projetos, kits) R$ 148 mil | 0% | 2 | Paulo Afonso, Acajutiba, Cruz das Almas, Jaguaripe |

### Os maiores por tipo de solução (concorrência direta do EduTrilha)

**formação e acompanhamento** (R$ 42,3 mi; os 3 maiores têm 23%): SERVICO NACIONAL DE APRENDIZAGEM INDUSTRIAL R$ 3,9 mi (3 redes: Cotegipe, Itabuna, Salvador); INSTITUTO DE GESTAO, EDUCACAO, POLITICA E ESTRATEGIA LTDA R$ 3,8 mi (2 redes: Madre de Deus, Simões Filho); MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA R$ 1,9 mi (2 redes: Barra do Choça, Remanso); BRINK MOBIL EQUIPAMENTOS EDUCACIONAIS LTDA R$ 1,6 mi (1 rede: Barra do Choça); UNIVERSAL COMERCIO E SERVICOS LTDA R$ 1,6 mi (1 rede: Ribeira do Amparo); PRM COMERCIAL LTDA R$ 1,5 mi (1 rede: Araci); FUNDACEM - FUNDACAO CESAR MONTES R$ 1,4 mi (4 redes: Aurelino Leal, Brejões, Campo Formoso…); ELEVER CONSULTORIA E ASSESSORIA LTDA R$ 1,2 mi (6 redes: Abaíra, Alagoinhas, Esplanada…).

**material didático e sistema de ensino** (R$ 303,6 mi; os 3 maiores têm 27%): EDITORA TERRA DO SABER LTDA R$ 31,2 mi (1 rede: Vitória da Conquista); empresa individual R$ 29,8 mi (10 redes: Antas, Firmino Alves, Gandu…); MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA R$ 21,6 mi (5 redes: Boa Vista do Tupim, Camaçari, Conceição do Coité…); PEDAGOGICA DISTRIBUIDORA DE LIVROS SERVICOS EDUCACIONAIS LTDA R$ 11,6 mi (6 redes: Caculé, Conceição do Coité, Iraquara…); GLOBAL SOLUCOES E SERVICOS LTDA R$ 11,5 mi (1 rede: Senhor do Bonfim); IMEPH INST META DE EDUC PESQUISA E FORMACAO DE RECURSOS HUMANOS LTDA R$ 11,2 mi (3 redes: Amélia Rodrigues, Capim Grosso, Juazeiro); EDUCARE EDITORA E DISTRIBUIDORA DE LIVROS LTDA R$ 9,2 mi (8 redes: Baianópolis, Brotas de Macaúbas, Ibiassucê…); APRENDER MAIS DISTRIBUIDORA DE LIVROS LTDA R$ 8,1 mi (6 redes: Cairu, Canarana, Irará…).

**avaliação, simulado e questões** (R$ 132,6 mi; os 3 maiores têm 66%): UNIVERSIDADE FEDERAL DE JUIZ DE FORA UFJF R$ 33,1 mi (2 redes: Salvador, Secretaria estadual); CENTRO BRASILEIRO PESQ AVAL SELEC PROM DE EVENTOS R$ 30,7 mi (1 rede: Secretaria estadual); FUNDACAO GETULIO VARGAS R$ 23,3 mi (1 rede: Secretaria estadual); PEDAGOGICA DISTRIBUIDORA DE LIVROS SERVICOS EDUCACIONAIS LTDA R$ 13,4 mi (7 redes: Araci, Cachoeira, Caculé…); SOLUCOES MODERNA EDITORA E SERVICOS EDUCACIONAIS LTDA. R$ 9,7 mi (2 redes: Salvador, Santa Cruz Cabrália); EDITORA DO LIVRO TECNICO LTDA R$ 6,4 mi (1 rede: Luís Eduardo Magalhães); MUNDUS COMERCIAL LTDA R$ 5,1 mi (1 rede: Porto Seguro); GRAFICA E PAPELARIA SJ LTDA R$ 2,7 mi (1 rede: Cícero Dantas).

**plataforma e conteúdo digital** (R$ 42,3 mi; os 3 maiores têm 48%): EDITORA DIGITAL BRASIL SUDESTE LTDA R$ 7,8 mi (1 rede: Feira de Santana); empresa individual R$ 6,9 mi (5 redes: Amargosa, Cachoeira, Itabuna…); PROTECNUS REPRESENTAÇÕES E DISTRIBUIDORA DE PROD. E SERV. EDUCACIONAIS ,CONSULTORIA E TECNOLOGIA LTD R$ 5,5 mi (1 rede: Barreiras); EMPRESA BAIANA DE JORNALISMO S A R$ 3,9 mi (1 rede: Secretaria estadual); LI INFORMATICA LTDA R$ 3,8 mi (2 redes: Campo Formoso, Esplanada); FUTURA SOLUCOES EDUCACIONAIS LTDA R$ 2,3 mi (1 rede: Simões Filho); OPETUS EDITORA E COMERCIO DE LIVROS LTDA. R$ 2,2 mi (1 rede: Cairu); LIVRARIA E DISTRIBUIDORA RIO NILO LTDA R$ 1,6 mi (1 rede: Abaré).

**programa pedagógico (projetos, kits)** (R$ 188,1 mi; os 3 maiores têm 27%): SINAPSES SOLUCOES E DESENVOLVIMENTO HUMANO LTDA R$ 31,5 mi (1 rede: Simões Filho); B2B BRASIL MKT LTDA R$ 11,0 mi (1 rede: Feira de Santana); EDITORA DIGITAL BRASIL SUDESTE LTDA R$ 7,7 mi (1 rede: Feira de Santana); MASKATE DISTRIBUIDORA DE PRODUTOS DE PAP. E ARMARI R$ 6,0 mi (7 redes: Acajutiba, Barreiras, Conde…); SEASHORE BRASIL – CONSULTORIA E INSTALAÇÕES SUSTENTÁVEIS LTDA R$ 5,9 mi (1 rede: Conceição do Coité); PEDAGOGICA DISTRIBUIDORA DE LIVROS SERVICOS EDUCACIONAIS LTDA R$ 4,5 mi (1 rede: Araci); SERVICO NACIONAL DE APRENDIZAGEM INDUSTRIAL R$ 4,2 mi (1 rede: Salvador); EDUCARE EDITORA E DISTRIBUIDORA DE LIVROS LTDA R$ 3,6 mi (3 redes: Araci, Miguel Calmon, Nova Fátima).

## 4. O que se vende

### Por tipo de solução e ano (prefeituras)

| Tipo (em negrito: o EduTrilha oferece) | 2023 | 2024 | 2025 | 2026 | 2026 contra 2024 | Redes que compraram em 2025–26 | R$ por aluno em 2025 (mediana de quem comprou) | Sem disputa |
|---|---|---|---|---|---|---|---|---|
| **material didático e sistema de ensino** | R$ 9,4 mi | R$ 54,9 mi | R$ 144,0 mi | R$ 94,3 mi | +72% | 111 | R$ 152,94 | 12% |
| **programa pedagógico (projetos, kits)** | R$ 4,6 mi | R$ 47,0 mi | R$ 83,4 mi | R$ 53,1 mi | +13% | 128 | R$ 26,43 | 17% |
| software de gestão escolar | R$ 353 mil | R$ 15,9 mi | R$ 50,8 mi | R$ 23,5 mi | +47% | 76 | R$ 20,99 | 20% |
| material escolar (consumo) | R$ 9,1 mi | R$ 12,9 mi | R$ 29,1 mi | R$ 18,6 mi | +45% | 41 | R$ 53,31 | 1% |
| **avaliação, simulado e questões** | R$ 0,00 | R$ 10,9 mi | R$ 26,5 mi | R$ 18,4 mi | +69% | 24 | R$ 57,11 | 68% |
| **formação e acompanhamento** | R$ 184 mil | R$ 6,3 mi | R$ 13,4 mi | R$ 22,4 mi | +257% | 90 | R$ 19,64 | 50% |
| **plataforma e conteúdo digital** | R$ 384 mil | R$ 6,0 mi | R$ 15,8 mi | R$ 16,2 mi | +172% | 29 | R$ 29,99 | 59% |
| cursos para alunos (profissionalizante, preparatório) | R$ 698 mil | R$ 4,7 mi | R$ 7,8 mi | R$ 9,9 mi | +111% | 15 | R$ 34,05 | 93% |
| robótica e equipamento | R$ 0,00 | R$ 5,4 mi | R$ 3,5 mi | R$ 4,3 mi | -20% | 16 | R$ 114,16 | 6% |

### Os 20 maiores contratos (prefeituras e estado)

| Rede | Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|---|
| Simões Filho | 2025 | R$ 31,5 mi | programa pedagógico (projetos, kits) | SINAPSES SOLUCOES E DESENVOLVIMENTO HUMANO LTDA | Pregão - Eletrônico | Registro de preço para contratação de empresa especializada para Fornecimento, instalação e soluções pedagógicas para o “Programa de Educaçã… | https://pncp.gov.br/app/editais/13927827000197/2025/102 |
| Vitória da Conquista | 2025 | R$ 31,2 mi | material didático e sistema de ensino | EDITORA TERRA DO SABER LTDA | Pregão - Eletrônico | Elaboração de Registro de Preços para contratação de empresa especializada no FORNECIMENTO DE LIVROS DE LITERATURA para os alunos da Rede Mu… | https://pncp.gov.br/app/editais/14239578000100/2025/369 |
| Secretaria estadual | 2026 | R$ 30,7 mi | avaliação, simulado e questões | CENTRO BRASILEIRO PESQ AVAL SELEC PROM DE EVENTOS | Pregão - Eletrônico | Serviço de Avaliação Externa de estudantes da Educação Básica das escolas da Rede Pública de Ensino da Bahia e análise de resultados. | https://pncp.gov.br/app/editais/13937032000160/2026/2411 |
| Secretaria estadual | 2024 | R$ 23,3 mi | avaliação, simulado e questões | FUNDACAO GETULIO VARGAS | Pregão - Eletrônico | Contratação de Serviço de Avaliação Externa de Estudantes da Educação Básica das Escolas da Rede Pública de Ensino da Bahia e Análise de Res… | https://pncp.gov.br/app/editais/13937032000160/2024/1725 |
| Secretaria estadual | 2025 | R$ 22,9 mi | avaliação, simulado e questões | UNIVERSIDADE FEDERAL DE JUIZ DE FORA | Pregão - Eletrônico | CONTRATAÇÃO DE EMPRESA PARA A EXECUÇÃO DOS SERVIÇOS DE APLICAÇÃO DA AVALIAÇÃO DIAGNÓSTICA DAS APRENDIZAGENS DO SISTEMA DE AVALIAÇÃO BAIANO D… | https://pncp.gov.br/app/editais/13937032000160/2025/884 |
| Itamaraju | 2025 | R$ 14,5 mi | software de gestão escolar | SINAPSES SOLUCOES E DESENVOLVIMENTO HUMANO LTDA | Pregão - Eletrônico | [LICITANET] - Registro de Preços para Contratação de empresa especializada para a locação de kits tecnológicos educacionais de robótica, com… | https://pncp.gov.br/app/editais/13761697000165/2025/243 |
| Senhor do Bonfim | 2025 | R$ 11,5 mi | material didático e sistema de ensino | GLOBAL SOLUCOES E SERVICOS LTDA | Pregão - Eletrônico | Aquisição de materiais de apoio ao processo de ensino e aprendizagem da Educação Básica, materiais didáticos destinados a alunos e professor… | https://pncp.gov.br/app/editais/13988308000139/2025/192 |
| Juazeiro | 2026 | R$ 11,0 mi | material didático e sistema de ensino | IMEPH INST META DE EDUC PESQUISA E FORMACAO DE RECURSOS HUMANOS LTDA | Pregão - Eletrônico | Contratação de empresa especializada no fornecimento de acervo de livros paradidáticos destinado aos 37.894 estudantes da Rede Municipal de … | https://pncp.gov.br/app/editais/13915632000127/2026/97 |
| Feira de Santana | 2024 | R$ 11,0 mi | programa pedagógico (projetos, kits) | B2B BRASIL MKT LTDA | Pregão - Eletrônico | AQUISIÇÃO POR REGISTRO DE PREÇOS DE MATERIAL LÚDICO PEDAGÓGICO INFANTOJUVENIL, CONFORME CONDIÇÕES, QUANTIDADES E EXIGÊNCIAS ESTABELECIDAS NE… | https://pncp.gov.br/app/editais/14043574000151/2024/320 |
| Senhor do Bonfim | 2026 | R$ 10,5 mi | material didático e sistema de ensino | empresa individual | Pregão - Eletrônico | Aquisição de materiais pedagógicos, compreendendo livros didáticos, materiais de recomposição das aprendizagens, materiais socioemocionais, … | https://pncp.gov.br/app/editais/13988308000139/2026/163 |
| Salvador | 2026 | R$ 8,5 mi | material escolar (consumo) | MASKATE DISTRIBUIDORA DE PRODUTOS DE PAP. E ARMARI | Pregão - Eletrônico | Aquisição de KIT DE MATERIAL ESCOLAR, confeccionadas com a logomarca oficial do Município de Salvador, destinadas à distribuição gratuita ao… | https://pncp.gov.br/app/editais/13927801000149/2026/37 |
| Salvador | 2025 | R$ 7,9 mi | avaliação, simulado e questões | SOLUCOES MODERNA EDITORA E SERVICOS EDUCACIONAIS LTDA. | Inexigibilidade | Aquisição de materiais didáticos de apoio pedagógico do Projeto Aprova Brasil para o Sistema de Avaliação da Educação Básica - SAEB e Sistem… | https://pncp.gov.br/app/editais/13927801000653/2025/3 |
| Feira de Santana | 2026 | R$ 7,8 mi | plataforma e conteúdo digital | EDITORA DIGITAL BRASIL SUDESTE LTDA | Inexigibilidade | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA PARA O FORNECIMENTO DE SOLUÇÃO EDUCACIONAL INTEGRADA DESTINADA AO DESENVOLVIMENTO DAS COMPETÊNCIAS E HA… | https://pncp.gov.br/app/editais/14043574000151/2026/379 |
| Feira de Santana | 2025 | R$ 7,7 mi | programa pedagógico (projetos, kits) | EDITORA DIGITAL BRASIL SUDESTE LTDA | Inexigibilidade | CONTRATAÇÃO DE SOLUÇÃO EDUCACIONAL INTEGRADORA, COM MATERIAIS PEDAGÓGICOS IMPRESSOS E DIGITAIS, ALINHADA À BASE NACIONAL COMUM CURRICULAR (B… | https://pncp.gov.br/app/editais/14043574000151/2025/378 |
| Feira de Santana | 2026 | R$ 7,5 mi | material didático e sistema de ensino | OPETUS EDITORA E COMERCIO DE LIVROS LTDA. | Inexigibilidade | AQUISIÇÃO DE KITS DE MATERIAL DIDÁTICO ESPECÍFICO PARA SUBSIDIAR O ENSINO DA HISTÓRIA E CULTURA AFRO-BRASILEIRA, AFRICANA E INDÍGENA AOS ALU… | https://pncp.gov.br/app/editais/14043574000151/2026/114 |
| Dias d'Ávila | 2024 | R$ 7,1 mi | software de gestão escolar | ROBOMIND EDITORA LTDA | Pregão - Eletrônico | Contratação de empresa para a implantação do Projeto denominado “ROBÓTICA EDUCACIONAL”, contemplando o atendimento aos alunos de 4 e 5 anos … | https://pncp.gov.br/app/editais/30988804000101/2024/1 |
| Feira de Santana | 2025 | R$ 6,9 mi | material escolar (consumo) | ALEA COMERCIAL LTDA | Pregão - Eletrônico | AQUISIÇÃO DE KIT DE MATERIAL ESCOLAR DESTINADO AOS ALUNOS DA REDE PUBLICA MUNICIPAL DE ENSINO DE FEIRA DE SANTANA. PARA O ANO LETIVO DE 2025… | https://pncp.gov.br/app/editais/14043574000151/2025/5 |
| Luís Eduardo Magalhães | 2023 | R$ 6,8 mi | material escolar (consumo) | INDÚSTRIA GRÁFICA E EDITORA IRMÃOS RIBEIRO LTDA | Pregão - Eletrônico | Registro de Preços para futura e eventual aquisição, montagem e entrega de material escolar (conforme descrito no item 5.0 do Termo de Refer… | https://pncp.gov.br/app/editais/04214419000105/2023/47 |
| Sítio do Mato | 2025 | R$ 6,6 mi | material didático e sistema de ensino | empresa individual | Pregão - Eletrônico | Contratação de Empresa para Fornecimento de Materiais de Expediente, Didáticos e Brinquedos Educativos para o município de Sitio do Mato/Ba … | https://pncp.gov.br/app/editais/16417792000134/2025/12 |
| Luís Eduardo Magalhães | 2024 | R$ 6,4 mi | avaliação, simulado e questões | EDITORA DO LIVRO TECNICO LTDA | Inexigibilidade | aquisição de livros didáticos destinados ao Ensino Fundamental dos Anos Iniciais e Anos Finais (1º ao 9º ano de língua portuguesa, Matemátic… | https://pncp.gov.br/app/editais/04214419000105/2024/157 |

### Preço unitário por produto (itens das compras que entraram)

Produto lido na descrição de cada item (papelaria, buffet, equipamento e aluguel ficam fora). Quartis do preço unitário homologado: 25% pagaram até o primeiro número, metade até o do meio, 75% até o último. Só combinações com 5 itens ou mais.

| Produto | Unidade | Itens | Redes | Preço unitário (25% / mediana / 75%) | Exemplo perto da mediana |
|---|---|---|---|---|---|
| banco de questões, simulado e avaliação | unidade | 147 | 22 | R$ 115,16 / R$ 176,00 / R$ 442,50 | (5 ANO - LINGUA PORTUGUESA) APROVA MAIS BRASIL PROFESSOR   Língua Port |
| banco de questões, simulado e avaliação | kit | 26 | 2 | R$ 247,85 / R$ 307,76 / R$ 519,11 | KIT MATERIAL DIDÁTICO PARA OS ALUNOS DO 6.º ANO, COM FOCO NAS HABILIDA |
| formação de professores | unidade | 27 | 23 | R$ 8 mil / R$ 15 mil / R$ 75 mil | CONTRATAÇÃO DIRETA DE INSTITUIÇÃO ESPECIALIZADA, PARA APRESENTAÇÃO DE  |
| formação de professores | mês | 10 | 9 | R$ 5 mil / R$ 14 mil / R$ 26 mil | Contratação de empresa especializada para prestação de serviços de Ass |
| kit pedagógico do aluno | unidade | 84 | 6 | R$ 9,10 / R$ 29,36 / R$ 54,30 | Material Pedagógico caracteristicas adicionais: para modelagem, imagin |
| livro didático, apostila e sistema de ensino | unidade | 165 | 35 | R$ 175,00 / R$ 220,00 / R$ 465,45 | Livro didático |
| livro didático, apostila e sistema de ensino | kit | 101 | 10 | R$ 380,00 / R$ 464,53 / R$ 498,22 | Descobertas no Brincaprender – Educação Infantil III: livro do profess |
| livro paradidático e literatura | unidade | 696 | 86 | R$ 35,00 / R$ 80,00 / R$ 313,25 | LIVRO: TOMOROMU A ÁRVORE DO MUNDO, Maurício. negro e Cristino Wapichan |
| livro paradidático e literatura | kit | 88 | 13 | R$ 381,04 / R$ 422,00 / R$ 434,00 | Livro com programa de desenvolvimento de habilidades socioemocionais d |
| plataforma e licença digital | unidade | 53 | 31 | R$ 118,20 / R$ 260,00 / R$ 3 mil | Prosinha Educação Infantil volume 1 - Faixa etária 3 Anos. Material se |
| plataforma e licença digital | mês | 9 | 6 | R$ 650,00 / R$ 8 mil / R$ 18 mil | MÓDULOS INTEGRADOS DE FOLHA DE PAGAMENTO, E-SOCIAL, PORTAL DO SERVIDOR |
| plataforma e licença digital | kit | 7 | 3 | R$ 219,20 / R$ 224,00 / R$ 224,00 | Prosinha Educação Infantil volume 1 - Faixa etária 3 Anos. Material se |
| robótica | unidade | 27 | 11 | R$ 327,86 / R$ 4 mil / R$ 8 mil | Kit de robótica Lego Education Spike Prime Set - 45678 |

### Compras de 2026 sem resultado publicado (possível janela)

**Fato**: 555 compras de 2026 nas categorias do EduTrilha estão no PNCP sem fornecedor nem valor homologado, R$ 368,6 mi estimados. Podem estar em andamento, desertas ou só sem atualização: conferir no link.

| Rede | Publicada | Estimado | Tipo | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|
| Juazeiro | 2026-03-31 | R$ 40,6 mi | material didático e sistema de ensino | Pregão - Eletrônico | Formação de Registro de Preço para futura e eventual contratação de empresa para fornecimento de material paradidático | https://pncp.gov.br/app/editais/13915632000127/2026/83 |
| Tucano | 2026-07-01 | R$ 15,7 mi | material didático e sistema de ensino | Pregão - Eletrônico | Contratação de empresa para fornecimento de material didático, pedagógico, Armarinho e brinquedos pedagógicos a serem ut… | https://pncp.gov.br/app/editais/13810312000102/2026/68 |
| Livramento de Nossa Senhora | 2026-11-12 | R$ 11,3 mi | avaliação, simulado e questões | Pregão - Eletrônico | Contratação de empresa especializada para o fornecimento de materiais didáticos e soluções educacionais já padronizadas … | https://pncp.gov.br/app/editais/13674817000197/2026/164 |
| Conceição do Coité | 2026-07-17 | R$ 9,3 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | Registro de preços para a aquisição de equipamentos de playground e recreação infantil, compreendendo parques coloridos,… | https://pncp.gov.br/app/editais/13843842000157/2026/154 |
| Camaçari | 2026-09-08 | R$ 9,2 mi | material didático e sistema de ensino | Pregão - Eletrônico | Registro de Preço para futura e eventual contratação de empresa especializada para a elaboração, e fornecimento dos livr… | https://pncp.gov.br/app/editais/14109763000180/2026/243 |
| Morro do Chapéu | 2026-08-12 | R$ 9,0 mi | material didático e sistema de ensino | Pregão - Eletrônico | SELEÇÃO DAS MELHORAS PROPOSTAS PARA REGISTRO DE PREÇO PARA EVENTUAL E FUTURA CONTRATAÇÃO DE EMPRESA PARA AQUISIÇÃO DE MA… | https://pncp.gov.br/app/editais/13717517000148/2026/90 |
| Juazeiro | 2026-02-25 | R$ 8,1 mi | avaliação, simulado e questões | Inexigibilidade | Contratação de empresa para aquisição de materiais de apoio didático, voltados para o desenvolvimento e recomposição de … | https://pncp.gov.br/app/editais/06068796000109/2026/7 |
| Luís Eduardo Magalhães | 2026-01-26 | R$ 7,6 mi | avaliação, simulado e questões | Inexigibilidade | aquisição de livros didáticos, destinados aos alunos do Ensino Fundamental – Anos Iniciais e Anos Finais (1º ao 9º ano),… | https://pncp.gov.br/app/editais/04214419000105/2026/3 |
| Barreiras | 2026-07-17 | R$ 7,4 mi | plataforma e conteúdo digital | Pregão - Eletrônico | [LICITANET] - REGISTRO DE PREÇOS visando FUTURA AQUISIÇÃO DE EQUIPAMENTOS DE INFORMÁTICA, IMPRESSÃO E DIGITALIZAÇÃO, PAR… | https://pncp.gov.br/app/editais/30667266000153/2026/10 |
| Araci | 2026-11-27 | R$ 7,2 mi | material didático e sistema de ensino | Pregão - Eletrônico | Eventual contratação de empresa especializada para fornecimento de solução educacional integrada destinada à Educação In… | https://pncp.gov.br/app/editais/14232086000192/2026/302 |
| Itaberaba | 2026-11-27 | R$ 7,2 mi | material didático e sistema de ensino | Pregão - Eletrônico | Registro de Preços para futura e eventual Aquisição de kits lúdico-pedagógicos integrados, compostos por mobiliário orga… | https://pncp.gov.br/app/editais/14806058000131/2026/21 |
| Livramento de Nossa Senhora | 2026-03-19 | R$ 7,0 mi | material didático e sistema de ensino | Pregão - Eletrônico | Registro de preços para futura e eventual aquisição de material de consumo (papel, pastas, canetas, etc), didático (cade… | https://pncp.gov.br/app/editais/13674817000197/2026/37 |
| Itaberaba | 2026-03-09 | R$ 6,7 mi | avaliação, simulado e questões | Pregão - Eletrônico | Contratação de pessoa jurídica especializada na aquisição de materiais didáticos estruturados, soluções pedagógicas inte… | https://pncp.gov.br/app/editais/14806058000131/2026/17 |
| Itaberaba | 2026-05-28 | R$ 6,4 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | Registro de Preços para futura e eventual aquisição de Materiais Permanentes e de Informática, destinados a atender às n… | https://pncp.gov.br/app/editais/13719646000175/2026/101 |
| Ruy Barbosa | 2026-11-20 | R$ 6,4 mi | material didático e sistema de ensino | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA FUTURA E EVENTUAL AQUISIÇÃO PARCELADA DE MATERIAIS DE EXPEDIENTE E ESCRITÓRIO, PAPÉIS, MATERIAIS… | https://pncp.gov.br/app/editais/13810833000160/2026/130 |
| Candeias | 2026-08-13 | R$ 5,7 mi | plataforma e conteúdo digital | Inexigibilidade | Contratação de empresa especializada para a implantação do MÉTODO EXPLORUM, composto por box contendo componentes essenc… | https://pncp.gov.br/app/editais/13830336000123/2026/183 |
| Lauro de Freitas | 2026-03-13 | R$ 5,2 mi | material didático e sistema de ensino | Inexigibilidade | Contratação da empresa, para fornecimento da Solução exclusiva “Kit Material Didático Prepara”, conforme as condições, e… | https://pncp.gov.br/app/editais/13927819000140/2026/30 |
| Santo Amaro | 2026-12-14 | R$ 4,8 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA AQUISIÇÃO, DE FORMA PARCELADA E CONFORME A DEMANDA, DE MATERIAL DE EXPEDIENTE, PEDAGÓGICO, DE AR… | https://pncp.gov.br/app/editais/14222566000172/2026/170 |
| Araci | 2026-08-20 | R$ 4,8 mi | formação e acompanhamento | Pregão - Eletrônico | 0 objeto da presente licitação 6 a escolha da proposta mais vantajosa para a eventual contratação de empresa(s) do ramo … | https://pncp.gov.br/app/editais/14232086000192/2026/227 |
| Formosa do Rio Preto | 2026-10-29 | R$ 4,6 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | Aquisição de materiais de expediente, papelaria, materiais escolares, de apoio pedagógico e de artesana-to, destinados a… | https://pncp.gov.br/app/editais/13654454000128/2026/127 |

## 5. Quem perdeu dinheiro

### 5a. VAAR do Fundeb

O VAAR é a parte do Fundeb paga pela União a quem cumpre condições (I: diretor escolhido por mérito ou consulta; II: 80% dos alunos no Saeb; III: reduzir a desigualdade de aprendizagem; IV: regime de colaboração com o estado; V: currículo pela BNCC) e melhora aprendizagem e atendimento. Quem não se habilita fica sem nada no ano.

**Fatos** (FNDE):

| Ano | Redes que receberam | Valor | Redes sem VAAR | Condição que mais falhou | VAAR por matrícula de quem recebeu (mediana) |
|---|---|---|---|---|---|
| 2023 | 232 | R$ 139,1 mi | 185 | — | R$ 68,02 |
| 2024 | 269 | R$ 260,8 mi | 148 | — | R$ 107,69 |
| 2025 | 233 | R$ 331,1 mi | 184 | III (128) | R$ 406,64 |
| 2026 (previsto) | 236 | R$ 537,0 mi | 181 | III (128) | R$ 647,99 |
| 2027 (habilitação) | 378 | — | 39 | I (16), III (12), II (9) | R$ 647,99 |

**Quem perdeu o VAAR que já recebia** (recebeu num ano e ficou sem em ano seguinte). Perda estimada, conservadora: o último VAAR que a própria rede recebeu, repetido em cada ano sem (o VAAR do estado quase dobrou de 2024 para 2026, então a perda real tende a ser maior). Quem nunca recebeu: mediana do VAAR por matrícula de quem recebeu no ano × matrículas da rede. 💡 Estimativa, não dado.

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 (previsto) | 2027 | Por quê (último ano sem) | Perda estimada 2023–27 |
|---|---|---|---|---|---|---|---|---|
| Salvador | 133.485 | R$ 20,6 mi | R$ 37,5 mi | **sem** | **sem** | habilitado | falhou III | R$ 75,0 mi |
| Feira de Santana | 56.528 | R$ 6,4 mi | R$ 11,9 mi | **sem** | **sem** | habilitado | falhou III | R$ 23,8 mi |
| Vitória da Conquista | 44.741 | R$ 5,5 mi | R$ 10,1 mi | **sem** | **sem** | habilitado | falhou III | R$ 20,2 mi |
| Juazeiro | 37.625 | R$ 4,8 mi | R$ 9,0 mi | **sem** | **sem** | habilitado | falhou III | R$ 18,0 mi |
| Camaçari | 33.376 | R$ 4,4 mi | R$ 8,1 mi | **sem** | **sem** | habilitado | falhou III | R$ 16,2 mi |
| Lauro de Freitas | 24.762 | R$ 3,1 mi | **sem** | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 12,3 mi |
| Barreiras | 24.753 | R$ 3,2 mi | R$ 5,9 mi | **sem** | **sem** | habilitado | falhou III | R$ 11,8 mi |
| Luís Eduardo Magalhães | 21.456 | R$ 1,7 mi | R$ 3,2 mi | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade III | R$ 9,5 mi |
| Ilhéus | 19.042 | R$ 1,4 mi | R$ 2,6 mi | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 7,8 mi |
| Simões Filho | 15.491 | **sem** | R$ 3,8 mi | **sem** | **sem** | habilitado | falhou III | R$ 7,6 mi |
| Teixeira de Freitas | 19.940 | R$ 2,4 mi | **sem** | **sem** | **sem** | habilitado | falhou III | R$ 7,2 mi |
| Brumado | 9.323 | R$ 1,3 mi | R$ 2,3 mi | **sem** | **sem** | não habilitado | Não cumpriu as condicionalidades I e III | R$ 7,0 mi |
| Alagoinhas | 12.062 | R$ 1,6 mi | R$ 2,7 mi | **sem** | **sem** | habilitado | falhou III | R$ 5,5 mi |
| Itaberaba | 11.467 | R$ 1,4 mi | R$ 2,7 mi | **sem** | **sem** | habilitado | falhou III | R$ 5,4 mi |
| Jequié | 19.393 | R$ 1,5 mi | R$ 2,7 mi | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 5,3 mi |
| Santo Antônio de Jesus | 11.205 | R$ 1,4 mi | R$ 2,6 mi | **sem** | **sem** | habilitado | falhou III | R$ 5,2 mi |
| Cruz das Almas | 7.280 | R$ 920 mil | R$ 1,6 mi | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade I | R$ 4,8 mi |
| Dias d'Ávila | 9.915 | R$ 1,6 mi | **sem** | **sem** | **sem** | habilitado | falhou III | R$ 4,8 mi |
| Ribeira do Pombal | 9.873 | R$ 1,3 mi | R$ 2,4 mi | **sem** | **sem** | habilitado | falhou III | R$ 4,8 mi |
| Nazaré | 3.835 | R$ 1,4 mi | R$ 2,3 mi | **sem** | **sem** | habilitado | falhou III | R$ 4,7 mi |
| Cipó | 6.464 | R$ 554 mil | R$ 1,3 mi | R$ 2,9 mi | R$ 4,0 mi | não habilitado | Não cumpriu a condicionalidade V | R$ 4,0 mi |
| Mucuri | 6.585 | R$ 978 mil | **sem** | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade I | R$ 3,9 mi |
| Santo Amaro | 7.843 | R$ 1,1 mi | R$ 1,9 mi | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 3,9 mi |
| Castro Alves | 5.207 | **sem** | R$ 1,2 mi | R$ 1,3 mi | R$ 3,7 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 3,7 mi |
| Itacaré | 5.743 | R$ 684 mil | R$ 1,2 mi | **sem** | **sem** | não habilitado | Não cumpriu as condicionalidades I e V | R$ 3,6 mi |
| Seabra | 7.435 | R$ 353 mil | R$ 701 mil | R$ 3,6 mi | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 3,6 mi |
| Iraquara | 4.365 | **sem** | R$ 1,2 mi | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade III | R$ 3,5 mi |
| Santa Cruz Cabrália | 6.921 | R$ 904 mil | R$ 1,8 mi | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 3,5 mi |
| Eunápolis | 16.187 | R$ 847 mil | **sem** | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 3,4 mi |
| Itabuna | 19.090 | R$ 935 mil | R$ 1,7 mi | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 3,4 mi |
| Poções | 8.151 | R$ 982 mil | **sem** | **sem** | **sem** | habilitado | falhou III | R$ 2,9 mi |
| Curaçá | 7.235 | R$ 829 mil | R$ 1,5 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,9 mi |
| Macaúbas | 6.451 | R$ 773 mil | R$ 1,4 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,8 mi |
| Vera Cruz | 6.595 | R$ 908 mil | **sem** | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 2,7 mi |
| Ponto Novo | 6.804 | R$ 660 mil | R$ 1,3 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,6 mi |
| Monte Santo | 14.456 | R$ 565 mil | R$ 1,2 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,5 mi |
| Lapão | 4.704 | R$ 659 mil | R$ 1,2 mi | R$ 2,4 mi | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 2,4 mi |
| Conceição do Jacuípe | 5.858 | **sem** | R$ 788 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade V | R$ 2,4 mi |
| Inhambupe | 6.662 | R$ 783 mil | **sem** | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 2,3 mi |
| Jaguaripe | 3.562 | R$ 180 mil | R$ 325 mil | R$ 1,6 mi | R$ 2,3 mi | não habilitado | Não cumpriu a condicionalidade II | R$ 2,3 mi |
| Nilo Peçanha | 3.479 | R$ 196 mil | R$ 282 mil | R$ 767 mil | R$ 2,3 mi | não habilitado | Não cumpriu a condicionalidade I | R$ 2,3 mi |
| Guanambi | 12.391 | R$ 611 mil | R$ 1,1 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,3 mi |
| Ipirá | 10.322 | R$ 626 mil | R$ 1,1 mi | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 2,3 mi |
| Correntina | 5.832 | R$ 644 mil | R$ 1,1 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,3 mi |
| Rafael Jambeiro | 4.212 | R$ 433 mil | R$ 742 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade I | R$ 2,2 mi |
| São Desidério | 6.267 | R$ 742 mil | **sem** | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 2,2 mi |
| Bonito | 3.416 | R$ 380 mil | R$ 717 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade I | R$ 2,2 mi |
| Formosa do Rio Preto | 4.553 | R$ 562 mil | R$ 1,1 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,1 mi |
| Jiquiriçá | 3.441 | **sem** | R$ 1,1 mi | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 2,1 mi |
| Caculé | 4.091 | R$ 503 mil | R$ 1,0 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,0 mi |
| Xique-Xique | 10.797 | R$ 741 mil | R$ 1,3 mi | R$ 2,0 mi | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 2,0 mi |
| Conde | 5.162 | R$ 638 mil | **sem** | **sem** | **sem** | habilitado | falhou III | R$ 1,9 mi |
| Itamaraju | 10.040 | **sem** | R$ 956 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,9 mi |
| Piatã | 3.774 | R$ 474 mil | R$ 917 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,8 mi |
| São Francisco do Conde | 6.097 | R$ 356 mil | R$ 596 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade V | R$ 1,8 mi |
| Barra | 11.366 | R$ 498 mil | R$ 891 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 1,8 mi |
| Mortugaba | 2.337 | R$ 234 mil | R$ 424 mil | R$ 857 mil | R$ 1,7 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 1,7 mi |
| Jitaúna | 5.329 | R$ 251 mil | R$ 461 mil | R$ 2,4 mi | R$ 1,7 mi | não habilitado | Cumpriu as cinco condicionalidades, mas não apresentou evolução em nenhum dos indicadores de atendimento e de aprendizagem com redução das desigualdades | R$ 1,7 mi |
| Planalto | 3.634 | R$ 459 mil | R$ 813 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,6 mi |
| Santaluz | 8.020 | R$ 317 mil | R$ 795 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 1,6 mi |
| Ituaçu | 3.094 | R$ 438 mil | R$ 789 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,6 mi |
| Itagibá | 3.326 | **sem** | R$ 774 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,5 mi |
| Mansidão | 2.350 | **sem** | **sem** | R$ 461 mil | R$ 1,5 mi | não habilitado | Não cumpriu a condicionalidade II | R$ 1,5 mi |
| Ibicuí | 2.880 | R$ 265 mil | R$ 501 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 1,5 mi |
| Ouriçangas | 1.547 | **sem** | R$ 123 mil | R$ 715 mil | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 1,4 mi |
| Dário Meira | 3.015 | R$ 418 mil | R$ 708 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,4 mi |
| Baixa Grande | 3.401 | **sem** | R$ 689 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,4 mi |
| Nova Viçosa | 7.664 | R$ 375 mil | R$ 675 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,3 mi |
| Dom Basílio | 1.795 | **sem** | R$ 501 mil | R$ 1,0 mi | R$ 1,3 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 1,3 mi |
| Remanso | 7.299 | R$ 342 mil | R$ 658 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,3 mi |
| Boninal | 2.289 | R$ 329 mil | R$ 639 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 1,3 mi |
| Terra Nova | 1.918 | R$ 87 mil | R$ 151 mil | R$ 873 mil | R$ 1,3 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 1,3 mi |
| Aramari | 3.292 | R$ 198 mil | R$ 630 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,3 mi |
| Andaraí | 2.271 | R$ 340 mil | R$ 628 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,3 mi |
| Condeúba | 2.710 | R$ 337 mil | R$ 619 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,2 mi |
| Caetité | 6.869 | **sem** | R$ 607 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,2 mi |
| Ipupiara | 1.771 | **sem** | **sem** | R$ 441 mil | R$ 1,2 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 1,2 mi |
| Sobradinho | 4.494 | R$ 303 mil | R$ 579 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,2 mi |
| Serrolândia | 2.668 | **sem** | R$ 578 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,2 mi |
| Madre de Deus | 2.343 | R$ 382 mil | **sem** | **sem** | **sem** | habilitado | falhou III | R$ 1,1 mi |
| Baianópolis | 2.531 | R$ 335 mil | R$ 597 mil | R$ 567 mil | **sem** | não habilitado | Não cumpriu a condicionalidade I | R$ 1,1 mi |
| Camamu | 6.093 | **sem** | R$ 560 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,1 mi |
| Ipiaú | 5.912 | R$ 306 mil | R$ 552 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,1 mi |
| Catu | 5.635 | R$ 305 mil | R$ 552 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,1 mi |
| Jucuruçu | 1.716 | **sem** | R$ 150 mil | R$ 682 mil | R$ 1,1 mi | não habilitado | Não cumpriu a condicionalidade I | R$ 1,1 mi |
| Boa Vista do Tupim | 3.391 | R$ 160 mil | R$ 328 mil | R$ 646 mil | R$ 1,1 mi | não habilitado | Não cumpriu a condicionalidade I | R$ 1,1 mi |
| Chorrochó | 2.655 | R$ 305 mil | R$ 530 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,1 mi |
| Morro do Chapéu | 5.532 | R$ 283 mil | R$ 522 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,0 mi |
| Prado | 6.565 | R$ 300 mil | R$ 521 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,0 mi |
| Presidente Tancredo Neves | 5.697 | R$ 261 mil | R$ 486 mil | **sem** | **sem** | habilitado | falhou III | R$ 973 mil |
| Gavião | 1.364 | **sem** | R$ 102 mil | R$ 624 mil | R$ 954 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 954 mil |
| Candiba | 1.839 | R$ 263 mil | R$ 471 mil | **sem** | **sem** | habilitado | falhou III | R$ 943 mil |
| Itabela | 5.278 | R$ 261 mil | R$ 468 mil | **sem** | **sem** | habilitado | falhou III | R$ 936 mil |
| Gentio do Ouro | 1.963 | R$ 245 mil | **sem** | R$ 989 mil | R$ 671 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 916 mil |
| Conceição do Almeida | 1.686 | R$ 239 mil | R$ 430 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 861 mil |
| Caturama | 2.255 | R$ 238 mil | R$ 418 mil | **sem** | **sem** | habilitado | falhou III | R$ 836 mil |
| Ibirapuã | 1.767 | R$ 217 mil | R$ 403 mil | **sem** | **sem** | habilitado | falhou III | R$ 807 mil |
| Nova Canaã | 2.988 | R$ 215 mil | R$ 399 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 798 mil |
| Maetinga | 1.211 | R$ 55 mil | R$ 101 mil | R$ 527 mil | R$ 782 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 782 mil |
| Teofilândia | 4.304 | **sem** | R$ 389 mil | **sem** | **sem** | habilitado | falhou III | R$ 779 mil |
| Maragogipe | 6.117 | R$ 775 mil | **sem** | R$ 2,7 mi | R$ 4,1 mi | habilitado | sem dado do motivo | R$ 775 mil |
| Iramaia | 1.723 | R$ 326 mil | R$ 525 mil | R$ 768 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 768 mil |
| Itapetinga | 10.138 | R$ 757 mil | **sem** | R$ 4,6 mi | R$ 7,0 mi | habilitado | sem dado do motivo | R$ 757 mil |
| Macarani | 2.760 | R$ 142 mil | R$ 252 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade III | R$ 756 mil |
| Nordestina | 4.736 | R$ 144 mil | R$ 390 mil | R$ 748 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 748 mil |
| Barra da Estiva | 4.352 | **sem** | R$ 371 mil | **sem** | **sem** | habilitado | falhou III | R$ 742 mil |
| Ituberá | 4.138 | R$ 190 mil | R$ 369 mil | **sem** | **sem** | habilitado | falhou III | R$ 739 mil |
| Campo Alegre de Lourdes | 5.772 | R$ 245 mil | **sem** | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 734 mil |
| Itagimirim | 1.646 | R$ 197 mil | R$ 362 mil | **sem** | **sem** | habilitado | falhou III | R$ 724 mil |
| Medeiros Neto | 4.449 | R$ 190 mil | R$ 342 mil | **sem** | **sem** | habilitado | falhou III | R$ 684 mil |
| Iguaí | 3.541 | R$ 189 mil | R$ 365 mil | R$ 668 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 668 mil |
| Mirangaba | 3.573 | R$ 148 mil | R$ 327 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 654 mil |
| Encruzilhada | 3.751 | R$ 192 mil | R$ 325 mil | **sem** | **sem** | habilitado | falhou III | R$ 650 mil |
| Canápolis | 1.663 | R$ 88 mil | R$ 157 mil | R$ 322 mil | **sem** | não habilitado | Não cumpriu a condicionalidade I | R$ 643 mil |
| Lençóis | 1.725 | R$ 184 mil | R$ 319 mil | R$ 377 mil | R$ 593 mil | não habilitado | Não cumpriu a condicionalidade II | R$ 593 mil |
| Caém | 2.334 | **sem** | R$ 192 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 577 mil |
| Vereda | 1.181 | R$ 147 mil | R$ 268 mil | **sem** | **sem** | habilitado | falhou III | R$ 536 mil |
| Guaratinga | 3.145 | R$ 156 mil | R$ 260 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 520 mil |
| Jacaraci | 2.803 | R$ 98 mil | R$ 258 mil | **sem** | **sem** | habilitado | falhou III | R$ 516 mil |
| Piripá | 1.764 | **sem** | R$ 170 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade I | R$ 510 mil |
| Itanhém | 2.674 | **sem** | R$ 253 mil | **sem** | **sem** | habilitado | falhou III | R$ 506 mil |
| Itaparica | 3.489 | R$ 498 mil | **sem** | R$ 776 mil | R$ 1,3 mi | habilitado | sem dado do motivo | R$ 498 mil |
| São José da Vitória | 1.046 | R$ 145 mil | R$ 241 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 482 mil |
| Santa Brígida | 2.740 | R$ 136 mil | R$ 240 mil | **sem** | **sem** | habilitado | falhou III | R$ 480 mil |
| Una | 4.292 | R$ 473 mil | **sem** | R$ 1,0 mi | R$ 2,9 mi | habilitado | sem dado do motivo | R$ 473 mil |
| Barra do Mendes | 2.172 | R$ 115 mil | R$ 212 mil | **sem** | **sem** | habilitado | falhou III | R$ 424 mil |
| Marcionílio Souza | 2.389 | R$ 107 mil | R$ 207 mil | **sem** | **sem** | habilitado | falhou III | R$ 415 mil |
| Santa Terezinha | 1.917 | R$ 91 mil | R$ 176 mil | R$ 412 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 412 mil |
| Buerarema | 2.508 | R$ 114 mil | R$ 205 mil | **sem** | **sem** | habilitado | falhou III | R$ 411 mil |
| Brotas de Macaúbas | 2.038 | R$ 103 mil | R$ 198 mil | **sem** | **sem** | habilitado | falhou III | R$ 397 mil |
| Barra do Rocha | 1.408 | R$ 119 mil | R$ 197 mil | **sem** | **sem** | habilitado | falhou III | R$ 393 mil |
| Mucugê | 2.100 | R$ 99 mil | R$ 191 mil | **sem** | **sem** | habilitado | falhou III | R$ 382 mil |
| Barro Preto | 2.235 | **sem** | R$ 180 mil | **sem** | **sem** | habilitado | falhou III | R$ 360 mil |
| Pilão Arcado | 6.961 | R$ 355 mil | **sem** | R$ 1,1 mi | R$ 4,0 mi | habilitado | sem dado do motivo | R$ 355 mil |
| Nova Itarana | 1.948 | **sem** | R$ 176 mil | **sem** | **sem** | habilitado | falhou III | R$ 352 mil |
| Pedrão | 1.418 | R$ 107 mil | R$ 172 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 344 mil |
| Ubaíra | 3.688 | R$ 170 mil | **sem** | **sem** | R$ 1,3 mi | habilitado | não ganhou aprendizagem nem atendimento | R$ 340 mil |
| Uibaí | 1.919 | R$ 91 mil | R$ 167 mil | **sem** | **sem** | habilitado | falhou III | R$ 334 mil |
| Lajedinho | 640 | R$ 32 mil | **sem** | R$ 297 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 328 mil |
| Maiquinique | 1.935 | R$ 86 mil | R$ 162 mil | **sem** | **sem** | habilitado | falhou III | R$ 323 mil |
| Itapitanga | 1.555 | R$ 183 mil | R$ 389 mil | R$ 323 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 323 mil |
| Jaborandi | 1.704 | R$ 76 mil | R$ 155 mil | **sem** | **sem** | habilitado | falhou III | R$ 310 mil |
| Pintadas | 2.228 | R$ 78 mil | R$ 152 mil | **sem** | **sem** | habilitado | falhou III | R$ 304 mil |
| Arataca | 1.617 | R$ 78 mil | R$ 148 mil | **sem** | **sem** | habilitado | falhou III | R$ 296 mil |
| São Domingos | 1.436 | R$ 179 mil | R$ 354 mil | R$ 294 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 294 mil |
| Ibiassucê | 1.585 | **sem** | R$ 146 mil | **sem** | **sem** | habilitado | falhou III | R$ 292 mil |
| Mirante | 1.499 | R$ 74 mil | R$ 136 mil | **sem** | **sem** | habilitado | falhou III | R$ 271 mil |
| Wagner | 1.360 | R$ 70 mil | R$ 128 mil | **sem** | **sem** | habilitado | falhou III | R$ 257 mil |
| Brejolândia | 1.278 | R$ 67 mil | R$ 122 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 243 mil |
| Quijingue | 6.934 | R$ 241 mil | **sem** | R$ 2,1 mi | R$ 2,1 mi | habilitado | sem dado do motivo | R$ 241 mil |
| Itaju do Colônia | 1.665 | R$ 66 mil | R$ 116 mil | **sem** | **sem** | habilitado | falhou III | R$ 231 mil |
| Tanquinho | 1.504 | R$ 51 mil | R$ 115 mil | **sem** | **sem** | habilitado | falhou III | R$ 231 mil |
| Riachão das Neves | 4.140 | R$ 203 mil | **sem** | R$ 1,7 mi | R$ 2,6 mi | habilitado | sem dado do motivo | R$ 203 mil |
| Ribeirão do Largo | 2.101 | R$ 99 mil | **sem** | **sem** | R$ 1,3 mi | habilitado | não ganhou aprendizagem nem atendimento | R$ 198 mil |
| Feira da Mata | 1.062 | **sem** | R$ 92 mil | **sem** | **sem** | habilitado | falhou III | R$ 185 mil |
| Firmino Alves | 930 | R$ 48 mil | R$ 92 mil | **sem** | **sem** | habilitado | falhou III | R$ 184 mil |
| Filadélfia | 3.999 | R$ 184 mil | **sem** | R$ 1,6 mi | R$ 2,7 mi | habilitado | sem dado do motivo | R$ 184 mil |
| Almadina | 1.240 | R$ 46 mil | R$ 91 mil | **sem** | **sem** | habilitado | falhou III | R$ 182 mil |
| Salinas da Margarida | 3.452 | R$ 164 mil | **sem** | R$ 1,6 mi | R$ 2,3 mi | habilitado | sem dado do motivo | R$ 164 mil |
| Muniz Ferreira | 1.170 | R$ 156 mil | **sem** | R$ 508 mil | R$ 788 mil | habilitado | sem dado do motivo | R$ 156 mil |
| Contendas do Sincorá | 817 | **sem** | R$ 74 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 149 mil |
| Itapebi | 1.449 | R$ 83 mil | R$ 132 mil | **sem** | R$ 906 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 132 mil |
| Pau Brasil | 1.916 | R$ 116 mil | **sem** | R$ 688 mil | R$ 1,3 mi | habilitado | sem dado do motivo | R$ 116 mil |
| Jussari | 1.735 | R$ 85 mil | **sem** | R$ 814 mil | R$ 1,1 mi | habilitado | sem dado do motivo | R$ 85 mil |
| São Miguel das Matas | 1.462 | R$ 70 mil | **sem** | R$ 267 mil | R$ 519 mil | habilitado | sem dado do motivo | R$ 70 mil |

**Nunca recebeu de 2023 a 2026**: 48 redes. As 25 maiores pela perda estimada de 2025 a 2027:

| Rede | Matrículas | Por quê em 2025 | Por quê em 2026 | 2027 | Perda estimada 2025–27 |
|---|---|---|---|---|---|
| Paulo Afonso | 15.298 | falhou III | falhou III | habilitado | R$ 16,1 mi |
| Araci | 15.252 | falhou III | falhou III | habilitado | R$ 16,1 mi |
| Candeias | 9.396 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | não habilitado | R$ 16,0 mi |
| Euclides da Cunha | 13.757 | falhou III | falhou III | habilitado | R$ 14,5 mi |
| Jacobina | 10.899 | falhou III | falhou III | habilitado | R$ 11,5 mi |
| Tucano | 10.518 | falhou III | falhou III | habilitado | R$ 11,1 mi |
| Itapicuru | 9.309 | falhou III | falhou III | habilitado | R$ 9,8 mi |
| Gandu | 7.591 | falhou III | falhou III | habilitado | R$ 8,0 mi |
| Serra do Ramalho | 7.344 | falhou III | falhou III | habilitado | R$ 7,7 mi |
| Santa Maria da Vitória | 6.496 | falhou III | falhou III | habilitado | R$ 6,9 mi |
| Amargosa | 6.195 | falhou III | falhou III | habilitado | R$ 6,5 mi |
| Canavieiras | 5.565 | falhou III | falhou III | habilitado | R$ 5,9 mi |
| Palmas de Monte Alto | 3.236 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | não habilitado | R$ 5,5 mi |
| Alcobaça | 5.015 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 5,3 mi |
| Santa Rita de Cássia | 4.828 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 5,1 mi |
| Sátiro Dias | 4.587 | falhou III | falhou III | habilitado | R$ 4,8 mi |
| Pojuca | 4.261 | falhou III | falhou III | habilitado | R$ 4,5 mi |
| Riacho de Santana | 4.257 | falhou III | falhou III | habilitado | R$ 4,5 mi |
| Uruçuca | 3.999 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 4,2 mi |
| Utinga | 2.363 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | não habilitado | R$ 4,0 mi |
| Camacan | 3.646 | falhou III | falhou III | habilitado | R$ 3,8 mi |
| Caldeirão Grande | 3.581 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 3,8 mi |
| Amélia Rodrigues | 3.259 | falhou III | falhou III | habilitado | R$ 3,4 mi |
| Ubaitaba | 3.078 | falhou III | falhou III | habilitado | R$ 3,2 mi |
| Anagé | 3.038 | falhou III | falhou III | habilitado | R$ 3,2 mi |

**Não habilitadas para 2027** (40): Baianópolis (não cumpriu a condicionalidade i); Boa Vista do Tupim (não cumpriu a condicionalidade i); Bonito (não cumpriu a condicionalidade i); Brumado (não cumpriu as condicionalidades i e iii); Candeias (não cumpriu as condicionalidades i e v); Canápolis (não cumpriu a condicionalidade i); Castro Alves (não cumpriu a condicionalidade iii); Caém (não cumpriu a condicionalidade ii); Cipó (não cumpriu a condicionalidade v); Conceição do Jacuípe (não cumpriu a condicionalidade v); Cruz das Almas (não cumpriu a condicionalidade i); Dom Basílio (não cumpriu a condicionalidade iii); Eunápolis (não cumpriu a condicionalidade ii); Gavião (não cumpriu a condicionalidade iii); Gentio do Ouro (não cumpriu a condicionalidade iii); Ibicuí (não cumpriu a condicionalidade ii); Ilhéus (não cumpriu a condicionalidade ii); Ipupiara (não cumpriu a condicionalidade iii); Iraquara (não cumpriu a condicionalidade iii); Itacaré (não cumpriu as condicionalidades i e v); Jaguaripe (não cumpriu a condicionalidade ii); Jitaúna (cumpriu as cinco condicionalidades, mas não apresentou evolução em nenhum dos indicadores de atendimento e de aprendizagem com redução das desigualdades); Jucuruçu (não cumpriu a condicionalidade i); Lauro de Freitas (não cumpriu a condicionalidade ii); Lençóis (não cumpriu a condicionalidade ii); Luís Eduardo Magalhães (não cumpriu a condicionalidade iii); Macarani (não cumpriu a condicionalidade iii); Maetinga (não cumpriu a condicionalidade iii); Mansidão (não cumpriu a condicionalidade ii); Milagres (não cumpriu a condicionalidade i); Mortugaba (não cumpriu a condicionalidade iii); Mucuri (não cumpriu a condicionalidade i); Nilo Peçanha (não cumpriu a condicionalidade i); Ouriçangas (não cumpriu a condicionalidade ii); Palmas de Monte Alto (não cumpriu a condicionalidade i); Piripá (não cumpriu a condicionalidade i); Rafael Jambeiro (não cumpriu a condicionalidade i); São Francisco do Conde (não cumpriu a condicionalidade v); Terra Nova (não cumpriu a condicionalidade iii); Utinga (não cumpriu a condicionalidade i).

### 5b. ICMS educacional

Regra do ICMS educacional ainda não carregada para este estado.

## 6. Cruzamento: quem perde, o que compra, e o preço do EduTrilha

**Parâmetros de preço (fatos do próprio mercado)**

- Quanto uma rede de BA que compra gasta por aluno por ano no que o EduTrilha oferece (2024–26, média dos anos com compra): 25% até R$ 33,94, metade até R$ 125,71, 75% até R$ 319,76 (209 redes).
- Teto da dispensa por valor (Lei 14.133, art. 75, II), maior valor visto em BA em 2026: R$ 65 mil. Abaixo dele a rede compra direto, com três orçamentos, sem licitação.
- Preço unitário de referência por produto: seção 4 (livro, kit, licença, hora de formação, avaliação).

**Como as redes compram o que o EduTrilha oferece (fato)**:

| Caminho | Valor | Parte |
|---|---|---|
| pregão por ata de registro de preço ou adesão | R$ 338,0 mi | 54% |
| pregão ou concorrência | R$ 139,0 mi | 22% |
| inexigibilidade: fornecedor exclusivo (art. 74, I) | R$ 54,4 mi | 9% |
| inexigibilidade: outra | R$ 36,8 mi | 6% |
| dispensa: instituição sem fins lucrativos, pesquisa ou ensino (art. 75, XV) | R$ 26,3 mi | 4% |
| inexigibilidade: notória especialização ou treinamento (art. 74, III) | R$ 24,6 mi | 4% |
| dispensa por valor (art. 75, II) | R$ 7,4 mi | 1% |
| dispensa: outra | R$ 668 mil | 0% |

### Lista de oportunidade

Ordem: dinheiro em jogo por ano = VAAR estimado que a rede deixa de receber (média dos anos sem, 2025–27) + o que deixa de ganhar no ICMS até a média. Não é nota: cada coluna fica visível. Faixa de preço = matrículas × R$ por aluno do mercado (25% a mediana), só como parâmetro. R$ por aluno que cabe na dispensa = teto da dispensa ÷ matrículas (abaixo disso, compra direta). 💡 Retorno = dinheiro em jogo ÷ preço do meio da faixa.

| Rede | Matrículas | VAAR perdido/ano (est.) | ICMS até a média/ano | Sem VAAR em 2027 | Ideb anos iniciais | O que comprou 2024–26 (maiores) | Principal fornecedor no que o EduTrilha oferece | Faixa de preço/ano | R$ por aluno/ano que cabe na dispensa | 💡 Retorno |
|---|---|---|---|---|---|---|---|---|---|---|
| Salvador | 133.485 | R$ 25,0 mi | R$ 0,00 | — | 5,6 (2025, abaixo do Brasil) | avaliação, simulado e questões R$ 18,1 mi; cursos para alunos (profissionalizante, preparatório) R$ 13,2 mi; software de gestão escolar R$ 11,0 mi | UNIVERSIDADE FEDERAL DE JUIZ DE FORA UFJF | R$ 4,5 mi a R$ 16,8 mi | R$ 0,49 | 1,5× |
| Feira de Santana | 56.528 | R$ 7,9 mi | R$ 0,00 | — | 4,9 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 21,8 mi; material didático e sistema de ensino R$ 10,1 mi; material escolar (consumo) R$ 8,9 mi | EDITORA DIGITAL BRASIL SUDESTE LTDA | R$ 1,9 mi a R$ 7,1 mi | R$ 1,16 | 1,1× |
| Vitória da Conquista | 44.741 | R$ 6,7 mi | R$ 0,00 | — | 6,1 (2025, na média do Brasil) | material didático e sistema de ensino R$ 38,2 mi; software de gestão escolar R$ 368 mil; formação e acompanhamento R$ 237 mil | EDITORA TERRA DO SABER LTDA | R$ 1,5 mi a R$ 5,6 mi | R$ 1,46 | 1,2× |
| Juazeiro | 37.625 | R$ 6,0 mi | R$ 0,00 | — | 5,5 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 11,0 mi | IMEPH INST META DE EDUC PESQUISA E FORMACAO DE RECURSOS HUMANOS LTDA | R$ 1,3 mi a R$ 4,7 mi | R$ 1,74 | 1,3× |
| Camaçari | 33.376 | R$ 5,4 mi | R$ 0,00 | — | 5,3 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 22,6 mi; programa pedagógico (projetos, kits) R$ 1,9 mi; software de gestão escolar R$ 396 mil | MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | R$ 1,1 mi a R$ 4,2 mi | R$ 1,96 | 1,3× |
| Paulo Afonso | 15.298 | R$ 5,4 mi | R$ 0,00 | — | 5,6 (2025, abaixo do Brasil) | material escolar (consumo) R$ 7,5 mi; programa pedagógico (projetos, kits) R$ 1,5 mi; avaliação, simulado e questões R$ 269 mil | empresa individual | R$ 519 mil a R$ 1,9 mi | R$ 4,28 | 2,8× |
| Araci | 15.252 | R$ 5,4 mi | R$ 0,00 | — | 5,1 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 7,5 mi; formação e acompanhamento R$ 4,2 mi; material didático e sistema de ensino R$ 2,9 mi | PEDAGÓGICA DISTRIBUIDORA DE LIVROS & SERVIÇOS EDUCACIONAIS LTDA | R$ 518 mil a R$ 1,9 mi | R$ 4,29 | 2,8× |
| Candeias | 9.396 | R$ 5,3 mi | R$ 0,00 | sim | 4,8 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 319 mil a R$ 1,2 mi | R$ 6,97 | 4,5× |
| Euclides da Cunha | 13.757 | R$ 4,8 mi | R$ 0,00 | — | 5,2 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 467 mil a R$ 1,7 mi | R$ 4,76 | 2,8× |
| Barreiras | 24.753 | R$ 3,9 mi | R$ 0,00 | — | 5,7 (2025, abaixo do Brasil) | software de gestão escolar R$ 7,6 mi; plataforma e conteúdo digital R$ 5,5 mi; material didático e sistema de ensino R$ 4,1 mi | PROTECNUS REPRESENTAÇÕES E DISTRIBUIDORA DE PROD. E SERV. EDUCACIONAIS ,CONSULTORIA E TECNOLOGIA LTD | R$ 840 mil a R$ 3,1 mi | R$ 2,64 | 1,3× |
| Jacobina | 10.899 | R$ 3,8 mi | R$ 0,00 | — | 5,2 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 2,3 mi; formação e acompanhamento R$ 70 mil | EDUCARE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | R$ 370 mil a R$ 1,4 mi | R$ 6,01 | 2,8× |
| Tucano | 10.518 | R$ 3,7 mi | R$ 0,00 | — | 5,9 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 786 mil | MASKATE DISTRIBUIDORA DE PRODUTOS DE PAPELARIA E ARMARINHO LTDA | R$ 357 mil a R$ 1,3 mi | R$ 6,22 | 2,8× |
| Itapicuru | 9.309 | R$ 3,3 mi | R$ 0,00 | — | 5,8 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 2,3 mi; formação e acompanhamento R$ 240 mil; programa pedagógico (projetos, kits) R$ 187 mil | RENOVE LTDA | R$ 316 mil a R$ 1,2 mi | R$ 7,03 | 2,8× |
| Luís Eduardo Magalhães | 21.456 | R$ 3,2 mi | R$ 0,00 | sim | 5,4 (2025, abaixo do Brasil) | material escolar (consumo) R$ 9,0 mi; avaliação, simulado e questões R$ 6,4 mi; material didático e sistema de ensino R$ 1,5 mi | EDITORA DO LIVRO TECNICO LTDA | R$ 728 mil a R$ 2,7 mi | R$ 3,05 | 1,2× |
| Lauro de Freitas | 24.762 | R$ 3,1 mi | R$ 0,00 | sim | 4,8 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 840 mil a R$ 3,1 mi | R$ 2,64 | 1,0× |
| Gandu | 7.591 | R$ 2,7 mi | R$ 0,00 | — | 5,9 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 7,3 mi; robótica e equipamento R$ 4,1 mi; formação e acompanhamento R$ 223 mil | FUNDAMENTAL REPRESENTACAO E DISTRIBUICAO LTDA | R$ 258 mil a R$ 954 mil | R$ 8,62 | 2,8× |
| Ilhéus | 19.042 | R$ 2,6 mi | R$ 0,00 | sim | 4,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 646 mil a R$ 2,4 mi | R$ 3,44 | 1,1× |
| Serra do Ramalho | 7.344 | R$ 2,6 mi | R$ 0,00 | — | 5,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 249 mil a R$ 923 mil | R$ 8,91 | 2,8× |
| Simões Filho | 15.491 | R$ 2,5 mi | R$ 0,00 | — | 5,4 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 31,8 mi; material didático e sistema de ensino R$ 6,4 mi; cursos para alunos (profissionalizante, preparatório) R$ 3,0 mi | SINAPSES SOLUCOES E DESENVOLVIMENTO HUMANO LTDA | R$ 526 mil a R$ 1,9 mi | R$ 4,23 | 1,3× |
| Brumado | 9.323 | R$ 2,3 mi | R$ 0,00 | sim | 5,8 (2025, abaixo do Brasil) | software de gestão escolar R$ 47 mil; plataforma e conteúdo digital R$ 12 mil | empresa individual | R$ 316 mil a R$ 1,2 mi | R$ 7,02 | 2,0× |
| Santa Maria da Vitória | 6.496 | R$ 2,3 mi | R$ 0,00 | — | 5,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 220 mil a R$ 817 mil | R$ 10,08 | 2,8× |
| Amargosa | 6.195 | R$ 2,2 mi | R$ 0,00 | — | 6,0 (2025, abaixo do Brasil) | software de gestão escolar R$ 452 mil; programa pedagógico (projetos, kits) R$ 258 mil; plataforma e conteúdo digital R$ 192 mil | empresa individual | R$ 210 mil a R$ 779 mil | R$ 10,57 | 2,8× |
| Canavieiras | 5.565 | R$ 2,0 mi | R$ 0,00 | — | 4,4 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 357 mil; software de gestão escolar R$ 237 mil | empresa individual | R$ 189 mil a R$ 700 mil | R$ 11,76 | 2,8× |
| Palmas de Monte Alto | 3.236 | R$ 1,8 mi | R$ 0,00 | sim | 5,2 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 143 mil; programa pedagógico (projetos, kits) R$ 72 mil; software de gestão escolar R$ 37 mil | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | R$ 110 mil a R$ 407 mil | R$ 20,23 | 4,5× |
| Alagoinhas | 12.062 | R$ 1,8 mi | R$ 0,00 | — | 5,7 (2025, abaixo do Brasil) | formação e acompanhamento R$ 419 mil; programa pedagógico (projetos, kits) R$ 63 mil; software de gestão escolar R$ 34 mil | ELEVER CONSULTORIA E ASSESSORIA LTDA | R$ 409 mil a R$ 1,5 mi | R$ 5,43 | 1,2× |
| Itaberaba | 11.467 | R$ 1,8 mi | R$ 0,00 | — | 5,2 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 192 mil; software de gestão escolar R$ 89 mil; plataforma e conteúdo digital R$ 2 mil | MOTA & SAMPAIO LTDA | R$ 389 mil a R$ 1,4 mi | R$ 5,71 | 1,2× |
| Jequié | 19.393 | R$ 1,8 mi | R$ 0,00 | — | 5,0 (2025, abaixo do Brasil) | cursos para alunos (profissionalizante, preparatório) R$ 268 mil; formação e acompanhamento R$ 77 mil; material didático e sistema de ensino R$ 26 mil | MAELI CONSULTORIA LTDA | R$ 658 mil a R$ 2,4 mi | R$ 3,38 | 0,7× |
| Alcobaça | 5.015 | R$ 1,8 mi | R$ 0,00 | — | 5,0 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 60 mil; plataforma e conteúdo digital R$ 19 mil | CASA PSICOPEDAGOGO LTDA | R$ 170 mil a R$ 630 mil | R$ 13,05 | 2,8× |
| Santo Antônio de Jesus | 11.205 | R$ 1,7 mi | R$ 0,00 | — | 4,9 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 716 mil; material didático e sistema de ensino R$ 384 mil; material escolar (consumo) R$ 41 mil | empresa individual | R$ 380 mil a R$ 1,4 mi | R$ 5,84 | 1,2× |
| Santa Rita de Cássia | 4.828 | R$ 1,7 mi | R$ 0,00 | — | 5,2 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 164 mil a R$ 607 mil | R$ 13,56 | 2,8× |
| Sátiro Dias | 4.587 | R$ 1,6 mi | R$ 0,00 | — | 5,2 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 156 mil a R$ 577 mil | R$ 14,27 | 2,8× |
| Cruz das Almas | 7.280 | R$ 1,6 mi | R$ 0,00 | sim | 5,5 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 2,8 mi; material escolar (consumo) R$ 181 mil; software de gestão escolar R$ 138 mil | VFM-DISTRIBUIDORA LTDA | R$ 247 mil a R$ 915 mil | R$ 8,99 | 1,8× |
| Teixeira de Freitas | 19.940 | R$ 1,6 mi | R$ 0,00 | — | 5,3 (2025, abaixo do Brasil) | plataforma e conteúdo digital R$ 729 mil; cursos para alunos (profissionalizante, preparatório) R$ 313 mil; programa pedagógico (projetos, kits) R$ 135 mil | empresa individual | R$ 677 mil a R$ 2,5 mi | R$ 3,28 | 0,6× |
| Ribeira do Pombal | 9.873 | R$ 1,6 mi | R$ 0,00 | — | 6,8 (2025, acima do Brasil) | software de gestão escolar R$ 4,6 mi; programa pedagógico (projetos, kits) R$ 484 mil; plataforma e conteúdo digital R$ 130 mil | GEF ASSESSORIA E FORMACAO TECNICA LTDA | R$ 335 mil a R$ 1,2 mi | R$ 6,63 | 1,3× |
| Nazaré | 3.835 | R$ 1,6 mi | R$ 0,00 | — | 4,8 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 2,5 mi; material didático e sistema de ensino R$ 763 mil; formação e acompanhamento R$ 50 mil | RECONCAVO DISTRIBUIDORA DE EQUIPAMENTOS DE INFORMA | R$ 130 mil a R$ 482 mil | R$ 17,07 | 3,2× |
| Pojuca | 4.261 | R$ 1,5 mi | R$ 0,00 | — | 6,0 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 1,5 mi; material didático e sistema de ensino R$ 673 mil; plataforma e conteúdo digital R$ 430 mil | empresa individual | R$ 145 mil a R$ 536 mil | R$ 15,36 | 2,8× |
| Riacho de Santana | 4.257 | R$ 1,5 mi | R$ 0,00 | — | 6,2 (2025, acima do Brasil) | nada no PNCP | — | R$ 144 mil a R$ 535 mil | R$ 15,38 | 2,8× |
| Uruçuca | 3.999 | R$ 1,4 mi | R$ 0,00 | — | 4,4 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 136 mil a R$ 503 mil | R$ 16,37 | 2,8× |
| Utinga | 2.363 | R$ 1,3 mi | R$ 0,00 | sim | 5,5 (2025, abaixo do Brasil) | software de gestão escolar R$ 18 mil | — | R$ 80 mil a R$ 297 mil | R$ 27,70 | 4,5× |
| Cipó | 6.464 | R$ 1,3 mi | R$ 0,00 | sim | 5,5 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 381 mil | GLOBAL SOLUCOES E SERVICOS LTDA | R$ 219 mil a R$ 813 mil | R$ 10,13 | 1,6× |
| Santo Amaro | 7.843 | R$ 1,3 mi | R$ 0,00 | — | 4,9 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 266 mil a R$ 986 mil | R$ 8,35 | 1,3× |
| Camacan | 3.646 | R$ 1,3 mi | R$ 0,00 | — | 4,5 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 124 mil a R$ 458 mil | R$ 17,95 | 2,8× |
| Caldeirão Grande | 3.581 | R$ 1,3 mi | R$ 0,00 | — | 5,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 122 mil a R$ 450 mil | R$ 18,28 | 2,8× |
| Castro Alves | 5.207 | R$ 1,2 mi | R$ 0,00 | sim | 4,9 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 177 mil a R$ 655 mil | R$ 12,57 | 1,9× |
| Itacaré | 5.743 | R$ 1,2 mi | R$ 0,00 | sim | 5,2 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 1,0 mi; software de gestão escolar R$ 192 mil; formação e acompanhamento R$ 120 mil | EDUCARE EDITORA E ATACADISTA DE LIVROS LTDA | R$ 195 mil a R$ 722 mil | R$ 11,40 | 1,7× |
| Seabra | 7.435 | R$ 1,2 mi | R$ 0,00 | — | 6,3 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 27 mil; plataforma e conteúdo digital R$ 24 mil; formação e acompanhamento R$ 19 mil | empresa individual | R$ 252 mil a R$ 935 mil | R$ 8,80 | 1,3× |
| Iraquara | 4.365 | R$ 1,2 mi | R$ 0,00 | sim | 6,2 (2025, acima do Brasil) | material didático e sistema de ensino R$ 1,8 mi; material escolar (consumo) R$ 25 mil; plataforma e conteúdo digital R$ 8 mil | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVIÇOS EDUCACIONAIS EIRELI | R$ 148 mil a R$ 549 mil | R$ 15,00 | 2,2× |
| Santa Cruz Cabrália | 6.921 | R$ 1,2 mi | R$ 0,00 | — | 5,6 (2025, abaixo do Brasil) | avaliação, simulado e questões R$ 1,8 mi; software de gestão escolar R$ 56 mil; programa pedagógico (projetos, kits) R$ 23 mil | SOLUÇÕES MODERNA EDITORA E SERVIÇOS EDUCACIONAIS LTDA. | R$ 235 mil a R$ 870 mil | R$ 9,46 | 1,4× |
| Amélia Rodrigues | 3.259 | R$ 1,1 mi | R$ 0,00 | — | 4,8 (2025, abaixo do Brasil) | formação e acompanhamento R$ 496 mil; programa pedagógico (projetos, kits) R$ 488 mil; material didático e sistema de ensino R$ 121 mil | PROJET – ASSESSORIA CONSULTORIA E PLANEJAMENTO LTDA | R$ 111 mil a R$ 410 mil | R$ 20,09 | 2,8× |
| Esplanada | 5.535 | R$ 1,1 mi | R$ 0,00 | — | 4,5 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 2,4 mi; programa pedagógico (projetos, kits) R$ 559 mil; plataforma e conteúdo digital R$ 327 mil | BRINKPLAY BRINQUEDOS LTDA | R$ 188 mil a R$ 696 mil | R$ 11,83 | 1,6× |
| Itabuna | 19.090 | R$ 1,1 mi | R$ 0,00 | — | 4,8 (2025, abaixo do Brasil) | formação e acompanhamento R$ 1,9 mi; plataforma e conteúdo digital R$ 1,0 mi | ECONTAP EMPRESA DE CONTABILIDADE PUBLICA LTDA | R$ 648 mil a R$ 2,4 mi | R$ 3,43 | 0,5× |
| Ubaitaba | 3.078 | R$ 1,1 mi | R$ 0,00 | — | 5,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 104 mil a R$ 387 mil | R$ 21,27 | 2,8× |
| Dias d'Ávila | 9.915 | R$ 1,1 mi | R$ 0,00 | — | 4,9 (2025, abaixo do Brasil) | software de gestão escolar R$ 7,2 mi; programa pedagógico (projetos, kits) R$ 1,6 mi; material didático e sistema de ensino R$ 790 mil | INTEGRA COMERCIO E SERVICOS LTDA ME | R$ 337 mil a R$ 1,2 mi | R$ 6,60 | 0,9× |
| Anagé | 3.038 | R$ 1,1 mi | R$ 0,00 | — | 4,7 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 53 mil; software de gestão escolar R$ 26 mil | empresa individual | R$ 103 mil a R$ 382 mil | R$ 21,55 | 2,8× |
| Milagres | 1.825 | R$ 1,0 mi | R$ 0,00 | sim | 5,4 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 62 mil a R$ 229 mil | R$ 35,87 | 4,5× |
| Tapiramutá | 2.916 | R$ 1,0 mi | R$ 0,00 | — | 6,3 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 48 mil; material escolar (consumo) R$ 30 mil | FPO – CONSULTORIA E ASSESSORIA EM EDUCAÇÃO EIRELI - ME | R$ 99 mil a R$ 367 mil | R$ 22,45 | 2,8× |
| Água Fria | 2.831 | R$ 995 mil | R$ 0,00 | — | 4,7 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 96 mil a R$ 356 mil | R$ 23,12 | 2,8× |
| Curaçá | 7.235 | R$ 979 mil | R$ 0,00 | — | 4,8 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 2,1 mi; software de gestão escolar R$ 440 mil; formação e acompanhamento R$ 55 mil | CALUX COMERCIAL LTDA | R$ 246 mil a R$ 909 mil | R$ 9,05 | 1,1× |
| Mucuri | 6.585 | R$ 978 mil | R$ 0,00 | sim | 5,2 (2025, abaixo do Brasil) | software de gestão escolar R$ 1,0 mi; formação e acompanhamento R$ 153 mil | empresa individual | R$ 224 mil a R$ 828 mil | R$ 9,94 | 1,2× |
| Jandaíra | 2.766 | R$ 972 mil | R$ 0,00 | — | 5,3 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 48 mil; material didático e sistema de ensino R$ 9 mil | MF EMPREENDIMENTOS LTDA | R$ 94 mil a R$ 348 mil | R$ 23,67 | 2,8× |

## 7. Leituras para a conversa 💡

Hipóteses a partir dos fatos acima, para discutir; não são dado.

- **Argumento por tipo de rede**:
  - *Perdeu VAAR pela condição III (desigualdade)*: o problema é aprendizagem medida no Saeb, com recorte por raça e nível socioeconômico. Oferta: diagnóstico com o banco de questões na plataforma + trilha para os alunos que ficaram para trás + formação do professor em cima do resultado.
  - *Perdeu pela condição II (participação no Saeb)*: problema de mobilização e de rotina de prova; simulado periódico na plataforma ajuda a criar a rotina. Condição I (diretor) e V (BNCC) são de gestão e lei: o EduTrilha não resolve sozinho.
  - *Abaixo da média no ICMS*: o índice educacional do estado puxa o resultado de aprendizagem; cada passo tem valor em reais por ano (seção 5b). O argumento é "a solução se paga com um passo".
  - *Já compra material ou sistema de ensino de um concorrente*: não disputar o livro; oferecer o acompanhamento que mede se o material chega à sala (diagnóstico, questões, formação), que o pacote fechado não mostra.
- **Como entrar** (caminhos da seção 6): 76% do dinheiro passa por pregão (dos quais 54% do total por ata de registro de preço ou adesão a ata de outro ente, como consórcio ou associação de municípios, inclusive de fora do estado) e 24% sem disputa. Sem disputa por tipo: formação 50%, material didático 12%, avaliação 68%, plataforma 59%. Caminhos: (1) rede pequena, proposta abaixo do teto da dispensa; (2) formação e acompanhamento por inexigibilidade, com atestados de resultado; (3) ata de registro de preço numa rede âncora ou num consórcio, que as outras aderem: é como os concorrentes se espalham.
- **Posicionamento**: com formação, material didático e banco de questões, o EduTrilha fica parecido com os pacotes no formato; a diferença está nos recursos que eles não têm: tutor para o professor, dados da própria rede (VAAR, ICMS, Ideb, finanças) no Observatório, e acompanhamento com resultado medido. Vender a parte medida separada do material evita o "pacote fechado" que a rede não consegue avaliar.
- **Preço**: os números da seção 6 são o que o mercado paga hoje, não o preço do EduTrilha. Decisão da equipe.

## Anexo: ficha curta de cada rede

VAAR: ✓ recebeu (ou, em 2027, habilitada), · sem, na ordem 2023 2024 2025 2026 2027.

| Rede | Matrículas | Compras 2023 | Compras 2024 | Compras 2025 | Compras 2026 | Principal fornecedor | VAAR 23–27 | VAAR perdido/ano (est.) | ICMS até a média/ano | Ideb anos iniciais | Faixa de preço/ano (mercado) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Abaré | 4.091 | — | R$ 694 mil | R$ 1,6 mi | R$ 240 mil | LIVRARIA E DISTRIBUIDORA RIO NILO LTDA | ···✓✓ | R$ 461 mil | — | 6,5 (2025) | R$ 139 mil a R$ 514 mil |
| Abaíra | 949 | — | — | R$ 120 mil | — | ELEVER CONSULTORIA E ASSESSORIA LTDA | ···✓✓ | R$ 112 mil | — | 5,8 (2025) | R$ 32 mil a R$ 119 mil |
| Acajutiba | 3.423 | — | R$ 3,0 mi | R$ 2,6 mi | R$ 3,7 mi | IBL EDUCACIONAL GROUP LTDA | ·✓✓✓✓ | R$ 0,00 | — | 4,7 (2025) | R$ 116 mil a R$ 430 mil |
| Adustina | 2.881 | — | R$ 702 mil | — | R$ 464 mil | MASKATE DISTRIBUIDORA DE PRODUTOS DE PAPELARIA E ARMARINHO LTDA | ··✓✓✓ | R$ 0,00 | — | 6,7 (2025) | R$ 98 mil a R$ 362 mil |
| Aiquara | 909 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 31 mil a R$ 114 mil |
| Alagoinhas | 12.062 | — | R$ 36 mil | R$ 401 mil | R$ 101 mil | ELEVER CONSULTORIA E ASSESSORIA LTDA | ✓✓··✓ | R$ 1,8 mi | — | 5,7 (2025) | R$ 409 mil a R$ 1,5 mi |
| Alcobaça | 5.015 | — | — | R$ 78 mil | — | CASA PSICOPEDAGOGO LTDA | ····✓ | R$ 1,8 mi | — | 5,0 (2025) | R$ 170 mil a R$ 630 mil |
| Almadina | 1.240 | — | — | — | — | — | ✓✓··✓ | R$ 61 mil | — | 5,5 (2025) | R$ 42 mil a R$ 156 mil |
| Amargosa | 6.195 | R$ 1,6 mi | R$ 78 mil | R$ 545 mil | R$ 397 mil | empresa individual | ····✓ | R$ 2,2 mi | — | 6,0 (2025) | R$ 210 mil a R$ 779 mil |
| Amélia Rodrigues | 3.259 | — | R$ 80 mil | R$ 463 mil | R$ 561 mil | PROJET – ASSESSORIA CONSULTORIA E PLANEJAMENTO LTDA | ····✓ | R$ 1,1 mi | — | 4,8 (2025) | R$ 111 mil a R$ 410 mil |
| América Dourada | 3.132 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 5,7 (2025) | R$ 106 mil a R$ 394 mil |
| Anagé | 3.038 | — | — | R$ 26 mil | R$ 53 mil | empresa individual | ····✓ | R$ 1,1 mi | — | 4,7 (2025) | R$ 103 mil a R$ 382 mil |
| Andaraí | 2.271 | — | — | — | R$ 863 mil | HD INFORMATICA E SOLUCOES INTEGRADAS LTDA | ✓✓··✓ | R$ 419 mil | — | 6,4 (2025) | R$ 77 mil a R$ 285 mil |
| Andorinha | 3.755 | — | R$ 174 mil | R$ 823 mil | — | CORREIA ARTE PAPELARIA LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 4,9 (2025) | R$ 127 mil a R$ 472 mil |
| Angical | 2.625 | — | — | R$ 60 mil | R$ 376 mil | PSICONEURO CLINICA INTEGRADA LTDA | ····✓ | R$ 923 mil | — | 5,4 (2025) | R$ 89 mil a R$ 330 mil |
| Anguera | 2.984 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 6,7 (2025) | R$ 101 mil a R$ 375 mil |
| Antas | 4.151 | — | R$ 656 mil | R$ 1,6 mi | R$ 526 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 141 mil a R$ 522 mil |
| Antônio Cardoso | 2.347 | — | — | — | — | — | ····✓ | R$ 825 mil | — | 5,6 (2025) | R$ 80 mil a R$ 295 mil |
| Antônio Gonçalves | 2.006 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,7 (2025) | R$ 68 mil a R$ 252 mil |
| Aporá | 3.462 | — | R$ 67 mil | R$ 54 mil | R$ 2,2 mi | RUANE FILGUEIRAS BARBOSA LTDA | ··✓✓✓ | R$ 0,00 | — | 4,7 (2025) | R$ 118 mil a R$ 435 mil |
| Apuarema | 1.548 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,4 (2025) | R$ 53 mil a R$ 195 mil |
| Aracatu | 4.155 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 6,0 (2025) | R$ 141 mil a R$ 522 mil |
| Araci | 15.252 | R$ 9,6 mi | R$ 5,4 mi | R$ 7,6 mi | R$ 3,2 mi | PEDAGÓGICA DISTRIBUIDORA DE LIVROS & SERVIÇOS EDUCACIONAIS LTDA | ····✓ | R$ 5,4 mi | — | 5,1 (2025) | R$ 518 mil a R$ 1,9 mi |
| Aramari | 3.292 | — | R$ 997 mil | R$ 230 mil | — | TEKHNE INOVACAO E DESENVOLVIMENTO DE SISTEMAS LTDA | ✓✓··✓ | R$ 420 mil | — | 5,7 (2025) | R$ 112 mil a R$ 414 mil |
| Arataca | 1.617 | — | — | R$ 624 mil | R$ 594 mil | JND COMERCIAL LTDA | ✓✓··✓ | R$ 99 mil | — | 4,6 (2025) | R$ 55 mil a R$ 203 mil |
| Aratuípe | 1.608 | — | R$ 310 mil | R$ 62 mil | R$ 1,3 mi | BRINKPLAY BRINQUEDOS LTDA. | ··✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 55 mil a R$ 202 mil |
| Araçás | 2.284 | — | R$ 91 mil | — | — | — | ···✓✓ | R$ 490 mil | — | 5,4 (2025) | R$ 78 mil a R$ 287 mil |
| Aurelino Leal | 2.560 | — | — | R$ 27 mil | R$ 61 mil | VM COMERCIO DE PAPEL LTDA | ··✓✓✓ | R$ 0,00 | — | 4,3 (2025) | R$ 87 mil a R$ 322 mil |
| Baianópolis | 2.531 | — | — | R$ 495 mil | R$ 4,8 mi | LQ COMERCIO E CONFECCAO LTDA | ✓✓✓·· | R$ 378 mil | — | 5,0 (2025) | R$ 86 mil a R$ 318 mil |
| Baixa Grande | 3.401 | — | — | — | — | — | ·✓··✓ | R$ 459 mil | — | 5,0 (2025) | R$ 115 mil a R$ 428 mil |
| Banzaê | 2.745 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 6,5 (2025) | R$ 93 mil a R$ 345 mil |
| Barra | 11.366 | — | — | — | — | — | ✓✓··✓ | R$ 594 mil | — | 4,9 (2025) | R$ 386 mil a R$ 1,4 mi |
| Barra da Estiva | 4.352 | — | R$ 155 mil | R$ 27 mil | — | LIVRARIA E DISTRIBUIDORA RIO NILO LTDA | ·✓··✓ | R$ 247 mil | — | 5,9 (2025) | R$ 148 mil a R$ 547 mil |
| Barra do Choça | 7.509 | — | R$ 123 mil | R$ 3,0 mi | R$ 3,4 mi | MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 255 mil a R$ 944 mil |
| Barra do Mendes | 2.172 | — | — | — | R$ 85 mil | empresa individual | ✓✓··✓ | R$ 141 mil | — | 6,3 (2025) | R$ 74 mil a R$ 273 mil |
| Barra do Rocha | 1.408 | — | — | — | R$ 213 mil | NSA COMERCIO E SISTEMA DE INFORMATICA LTDA | ✓✓··✓ | R$ 131 mil | — | 5,1 (2025) | R$ 48 mil a R$ 177 mil |
| Barreiras | 24.753 | — | R$ 4,2 mi | R$ 3,4 mi | R$ 14,0 mi | PROTECNUS REPRESENTAÇÕES E DISTRIBUIDORA DE PROD. E SERV. EDUCACIONAIS ,CONSULTORIA E TECNOLOGIA LTD | ✓✓··✓ | R$ 3,9 mi | — | 5,7 (2025) | R$ 840 mil a R$ 3,1 mi |
| Barro Alto | 2.408 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 6,1 (2025) | R$ 82 mil a R$ 303 mil |
| Barro Preto | 2.235 | — | — | — | R$ 12 mil | empresa individual | ·✓··✓ | R$ 120 mil | — | 5,0 (2025) | R$ 76 mil a R$ 281 mil |
| Barrocas | 3.599 | — | — | R$ 86 mil | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,7 (2025) | R$ 122 mil a R$ 452 mil |
| Belmonte | 3.969 | — | — | R$ 45 mil | R$ 277 mil | KEAR ASSESSORIA E CONSULTORIA EDUCACIONAL LTDA | ·✓✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 135 mil a R$ 499 mil |
| Belo Campo | 3.478 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 118 mil a R$ 437 mil |
| Biritinga | 4.011 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 4,6 (2025) | R$ 136 mil a R$ 504 mil |
| Boa Nova | 3.043 | — | — | R$ 440 mil | — | COMERCIAL MF XAVIER LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 103 mil a R$ 383 mil |
| Boa Vista do Tupim | 3.391 | — | — | R$ 1,2 mi | — | MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | ✓✓✓✓· | R$ 364 mil | — | 5,5 (2025) | R$ 115 mil a R$ 426 mil |
| Bom Jesus da Lapa | 13.914 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,3 (2025) | R$ 472 mil a R$ 1,7 mi |
| Bom Jesus da Serra | 1.566 | — | — | — | — | — | ···✓✓ | R$ 166 mil | — | 5,5 (2025) | R$ 53 mil a R$ 197 mil |
| Boninal | 2.289 | — | — | — | — | — | ✓✓··✓ | R$ 426 mil | — | 5,3 (2025) | R$ 78 mil a R$ 288 mil |
| Bonito | 3.416 | — | — | — | — | — | ✓✓··· | R$ 717 mil | — | 5,5 (2025) | R$ 116 mil a R$ 429 mil |
| Boquira | 3.521 | — | — | R$ 672 mil | R$ 1,2 mi | NASCER EDITORA E DISTRIBUIDORA LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,7 (2025) | R$ 120 mil a R$ 443 mil |
| Botuporã | 2.203 | — | — | — | — | — | ····✓ | R$ 774 mil | — | 6,0 (2025) | R$ 75 mil a R$ 277 mil |
| Brejolândia | 1.278 | — | — | — | — | — | ✓✓··✓ | R$ 81 mil | — | 5,3 (2025) | R$ 43 mil a R$ 161 mil |
| Brejões | 2.566 | — | — | — | R$ 67 mil | empresa individual | ····✓ | R$ 902 mil | — | 5,7 (2025) | R$ 87 mil a R$ 323 mil |
| Brotas de Macaúbas | 2.038 | — | — | R$ 1,1 mi | R$ 217 mil | EDUCARE EDITORA E ATACADISTA DE LIVROS LTDA | ✓✓··✓ | R$ 132 mil | — | 5,2 (2025) | R$ 69 mil a R$ 256 mil |
| Brumado | 9.323 | — | R$ 59 mil | — | — | empresa individual | ✓✓··· | R$ 2,3 mi | — | 5,8 (2025) | R$ 316 mil a R$ 1,2 mi |
| Buerarema | 2.508 | — | — | — | — | — | ✓✓··✓ | R$ 137 mil | — | 4,5 (2025) | R$ 85 mil a R$ 315 mil |
| Buritirama | 4.224 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 143 mil a R$ 531 mil |
| Caatiba | 1.226 | — | — | — | R$ 154 mil | LOGICO ROBOTICA E BRINQUEDOS LTDA | ····✓ | R$ 431 mil | — | 5,5 (2025) | R$ 42 mil a R$ 154 mil |
| Cabaceiras do Paraguaçu | 4.241 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,0 (2025) | R$ 144 mil a R$ 533 mil |
| Cachoeira | 4.420 | — | — | R$ 2,2 mi | R$ 776 mil | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | ·✓✓✓✓ | R$ 0,00 | — | 4,6 (2025) | R$ 150 mil a R$ 556 mil |
| Caculé | 4.091 | R$ 24 mil | R$ 283 mil | R$ 2,5 mi | R$ 3,5 mi | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVIÇOS EDUCACIONAIS EIRELI | ✓✓··✓ | R$ 678 mil | — | 6,3 (2025) | R$ 139 mil a R$ 514 mil |
| Caetanos | 2.140 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 5,6 (2025) | R$ 73 mil a R$ 269 mil |
| Caetité | 6.869 | — | R$ 24 mil | R$ 1,0 mi | R$ 1,1 mi | GRAFICA E EDITORA POSIGRAF LTDA | ·✓··✓ | R$ 405 mil | — | 5,8 (2025) | R$ 233 mil a R$ 863 mil |
| Cafarnaum | 3.180 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 108 mil a R$ 400 mil |
| Cairu | 4.734 | — | R$ 1,2 mi | R$ 4,3 mi | — | OPETUS EDITORA E COMERCIO DE LIVROS LTDA. | ✓✓✓✓✓ | R$ 0,00 | — | 4,9 (2025) | R$ 161 mil a R$ 595 mil |
| Caldeirão Grande | 3.581 | — | — | — | — | — | ····✓ | R$ 1,3 mi | — | 5,6 (2025) | R$ 122 mil a R$ 450 mil |
| Camacan | 3.646 | — | — | — | — | — | ····✓ | R$ 1,3 mi | — | 4,5 (2025) | R$ 124 mil a R$ 458 mil |
| Camamu | 6.093 | — | R$ 2,2 mi | — | — | ARTES GRAFICAS E EDITORA DO NORDESTE LTDA | ·✓··✓ | R$ 373 mil | — | 4,8 (2025) | R$ 207 mil a R$ 766 mil |
| Camaçari | 33.376 | — | — | R$ 14,4 mi | R$ 10,5 mi | MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | ✓✓··✓ | R$ 5,4 mi | — | 5,3 (2025) | R$ 1,1 mi a R$ 4,2 mi |
| Campo Alegre de Lourdes | 5.772 | — | R$ 2,2 mi | R$ 32 mil | R$ 54 mil | INSTITUTO + EDUCA LTDA | ✓···✓ | R$ 163 mil | — | 5,2 (2025) | R$ 196 mil a R$ 726 mil |
| Campo Formoso | 12.880 | — | R$ 3,9 mi | R$ 1,2 mi | R$ 3,1 mi | LI INFORMATICA LTDA | ·✓✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 437 mil a R$ 1,6 mi |
| Canarana | 4.453 | — | — | R$ 5,7 mi | R$ 1,4 mi | UNIAO EDUCAR DISTRIBUIDORA LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,6 (2025) | R$ 151 mil a R$ 560 mil |
| Canavieiras | 5.565 | — | R$ 357 mil | R$ 237 mil | — | empresa individual | ····✓ | R$ 2,0 mi | — | 4,4 (2025) | R$ 189 mil a R$ 700 mil |
| Candeal | 1.248 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 42 mil a R$ 157 mil |
| Candeias | 9.396 | — | — | — | — | — | ····· | R$ 5,3 mi | — | 4,8 (2025) | R$ 319 mil a R$ 1,2 mi |
| Candiba | 1.839 | — | R$ 227 mil | R$ 660 mil | R$ 667 mil | empresa individual | ✓✓··✓ | R$ 314 mil | — | 5,5 (2025) | R$ 62 mil a R$ 231 mil |
| Cansanção | 10.747 | — | R$ 5,3 mi | R$ 225 mil | R$ 328 mil | BRASIL SUSTENTÁVEL EDITORA LTDA | ··✓✓✓ | R$ 0,00 | — | 4,7 (2025) | R$ 365 mil a R$ 1,4 mi |
| Canudos | 3.299 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 112 mil a R$ 415 mil |
| Canápolis | 1.663 | — | — | R$ 166 mil | R$ 38 mil | Escola e Cia Distribuidora de Produtos Escolares Ltda | ✓✓✓·· | R$ 214 mil | — | 5,6 (2025) | R$ 56 mil a R$ 209 mil |
| Capela do Alto Alegre | 1.855 | — | — | — | — | — | ····✓ | R$ 652 mil | — | 5,3 (2025) | R$ 63 mil a R$ 233 mil |
| Capim Grosso | 6.432 | R$ 436 mil | R$ 480 mil | R$ 3,3 mi | R$ 1,5 mi | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,9 (2025) | R$ 218 mil a R$ 809 mil |
| Caravelas | 4.008 | — | R$ 58 mil | R$ 560 mil | R$ 203 mil | INSTITUTO BRASILEIRO DE GESTÃO PO RESULTADO LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,6 (2025) | R$ 136 mil a R$ 504 mil |
| Caraíbas | 1.607 | — | — | R$ 541 mil | R$ 608 mil | ELETROTUDO COMERCIO DE ELETRONICOS LTDA | ··✓✓✓ | R$ 0,00 | — | 5,7 (2025) | R$ 55 mil a R$ 202 mil |
| Cardeal da Silva | 2.125 | — | R$ 59 mil | R$ 411 mil | R$ 4,6 mi | MATEC PROJETOS PEDAGOGICOS LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,4 (2025) | R$ 72 mil a R$ 267 mil |
| Carinhanha | 5.414 | — | — | R$ 211 mil | — | TEXGRAF EDITORA LTDA | ··✓✓✓ | R$ 0,00 | — | 5,3 (2025) | R$ 184 mil a R$ 681 mil |
| Casa Nova | 11.621 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 4,3 (2025) | R$ 394 mil a R$ 1,5 mi |
| Castro Alves | 5.207 | — | — | — | — | — | ·✓✓✓· | R$ 1,2 mi | — | 4,9 (2025) | R$ 177 mil a R$ 655 mil |
| Catolândia | 646 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,4 (2025) | R$ 22 mil a R$ 81 mil |
| Catu | 5.635 | — | R$ 480 mil | — | — | SPORTS LTDA | ✓✓··✓ | R$ 368 mil | — | 5,5 (2025) | R$ 191 mil a R$ 708 mil |
| Caturama | 2.255 | — | — | R$ 22 mil | — | ISIS BOLSAS LTDA | ✓✓··✓ | R$ 279 mil | — | 5,9 (2025) | R$ 77 mil a R$ 283 mil |
| Caém | 2.334 | — | — | — | — | — | ·✓··· | R$ 192 mil | — | 5,5 (2025) | R$ 79 mil a R$ 293 mil |
| Central | 2.490 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 85 mil a R$ 313 mil |
| Chorrochó | 2.655 | — | — | — | — | — | ✓✓··✓ | R$ 354 mil | — | 6,4 (2025) | R$ 90 mil a R$ 334 mil |
| Cipó | 6.464 | R$ 30 mil | — | R$ 381 mil | — | GLOBAL SOLUCOES E SERVICOS LTDA | ✓✓✓✓· | R$ 1,3 mi | — | 5,5 (2025) | R$ 219 mil a R$ 813 mil |
| Coaraci | 2.501 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 4,8 (2025) | R$ 85 mil a R$ 314 mil |
| Cocos | 3.621 | — | — | — | R$ 440 mil | VANINHA UTILIDADES LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,9 (2025) | R$ 123 mil a R$ 455 mil |
| Conceição da Feira | 3.802 | — | — | R$ 251 mil | — | EDITORA FTD S A | ·✓✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 129 mil a R$ 478 mil |
| Conceição do Almeida | 1.686 | — | — | — | — | — | ✓✓··✓ | R$ 287 mil | — | 5,3 (2025) | R$ 57 mil a R$ 212 mil |
| Conceição do Coité | 9.759 | — | R$ 2,7 mi | R$ 14,8 mi | R$ 6,5 mi | PEDAGOGICA DISTRIBUIDORA DE LIVROS SERVICOS EDUCACIONAIS LTDA | ·✓✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 331 mil a R$ 1,2 mi |
| Conceição do Jacuípe | 5.858 | — | R$ 175 mil | R$ 516 mil | R$ 340 mil | KEAR ASSESSORIA ADMINISTRATIVA E EDUCACIONAL LTDA | ·✓··· | R$ 788 mil | — | 5,4 (2025) | R$ 199 mil a R$ 736 mil |
| Conde | 5.162 | — | R$ 3,0 mi | R$ 189 mil | — | MASKATE DISTRIBUIDORA DE PRODUTOS DE PAPELARIA E ARMARINHO LTDA | ✓···✓ | R$ 426 mil | — | 4,5 (2025) | R$ 175 mil a R$ 649 mil |
| Condeúba | 2.710 | — | — | R$ 76 mil | R$ 242 mil | empresa individual | ✓✓··✓ | R$ 413 mil | — | 5,7 (2025) | R$ 92 mil a R$ 341 mil |
| Contendas do Sincorá | 817 | — | — | — | — | — | ·✓··✓ | R$ 50 mil | — | 5,5 (2025) | R$ 28 mil a R$ 103 mil |
| Coração de Maria | 5.942 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,3 (2025) | R$ 202 mil a R$ 747 mil |
| Cordeiros | 1.400 | — | R$ 88 mil | — | R$ 376 mil | WL COMPONENTES ELETRÔNICOS LTDA | ·✓✓✓✓ | R$ 0,00 | — | 6,4 (2025) | R$ 48 mil a R$ 176 mil |
| Coribe | 2.523 | — | — | R$ 186 mil | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,6 (2025) | R$ 86 mil a R$ 317 mil |
| Coronel João Sá | 7.033 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 5,3 (2025) | R$ 239 mil a R$ 884 mil |
| Correntina | 5.832 | — | — | — | R$ 1,9 mi | MAIS ESPORTE COMERCIO DE ARTIGOS ESPORTIVOS LTDA | ✓✓··✓ | R$ 756 mil | — | 5,4 (2025) | R$ 198 mil a R$ 733 mil |
| Cotegipe | 2.421 | — | — | R$ 103 mil | R$ 506 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 82 mil a R$ 304 mil |
| Cravolândia | 1.024 | — | — | — | — | — | ····✓ | R$ 360 mil | — | 5,8 (2025) | R$ 35 mil a R$ 129 mil |
| Cristópolis | 2.340 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 6,1 (2025) | R$ 79 mil a R$ 294 mil |
| Crisópolis | 6.047 | — | — | R$ 1,8 mi | — | GLOBAL COMERCIO DE VARIEDADES LTDA | ··✓✓✓ | R$ 0,00 | — | 6,2 (2025) | R$ 205 mil a R$ 760 mil |
| Cruz das Almas | 7.280 | — | — | R$ 1,4 mi | R$ 1,8 mi | VFM-DISTRIBUIDORA LTDA | ✓✓··· | R$ 1,6 mi | — | 5,5 (2025) | R$ 247 mil a R$ 915 mil |
| Curaçá | 7.235 | — | — | R$ 1,1 mi | R$ 1,5 mi | CALUX COMERCIAL LTDA | ✓✓··✓ | R$ 979 mil | — | 4,8 (2025) | R$ 246 mil a R$ 909 mil |
| Cândido Sales | 4.894 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 166 mil a R$ 615 mil |
| Cícero Dantas | 5.375 | — | R$ 4,6 mi | R$ 235 mil | R$ 342 mil | GRAFICA E PAPELARIA SJ LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,7 (2025) | R$ 182 mil a R$ 676 mil |
| Dias d'Ávila | 9.915 | — | R$ 7,1 mi | R$ 71 mil | R$ 2,4 mi | INTEGRA COMERCIO E SERVICOS LTDA ME | ✓···✓ | R$ 1,1 mi | — | 4,9 (2025) | R$ 337 mil a R$ 1,2 mi |
| Dom Basílio | 1.795 | — | — | — | R$ 507 mil | PAPELARIA COSTA E GONCALVES LTDA | ·✓✓✓· | R$ 449 mil | — | 6,8 (2025) | R$ 61 mil a R$ 226 mil |
| Dom Macedo Costa | 770 | — | — | — | R$ 394 mil | ENVISA COMERCIAL E DISTRIBUIDORA LTDA | ····✓ | R$ 271 mil | — | 6,3 (2025) | R$ 26 mil a R$ 97 mil |
| Dário Meira | 3.015 | — | — | — | — | — | ✓✓··✓ | R$ 472 mil | — | 5,4 (2025) | R$ 102 mil a R$ 379 mil |
| Elísio Medrado | 1.607 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 55 mil a R$ 202 mil |
| Encruzilhada | 3.751 | — | — | — | — | — | ✓✓··✓ | R$ 217 mil | — | 5,3 (2025) | R$ 127 mil a R$ 472 mil |
| Entre Rios | 5.748 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,0 (2025) | R$ 195 mil a R$ 723 mil |
| Esplanada | 5.535 | — | — | R$ 3,5 mi | R$ 86 mil | BRINKPLAY BRINQUEDOS LTDA | ···✓✓ | R$ 1,1 mi | — | 4,5 (2025) | R$ 188 mil a R$ 696 mil |
| Euclides da Cunha | 13.757 | — | — | — | — | — | ····✓ | R$ 4,8 mi | — | 5,2 (2025) | R$ 467 mil a R$ 1,7 mi |
| Eunápolis | 16.187 | — | — | — | — | — | ✓···· | R$ 847 mil | — | 4,6 (2025) | R$ 549 mil a R$ 2,0 mi |
| Feira da Mata | 1.062 | — | — | — | — | — | ·✓··✓ | R$ 62 mil | — | 5,8 (2025) | R$ 36 mil a R$ 134 mil |
| Feira de Santana | 56.528 | — | R$ 11,9 mi | R$ 23,9 mi | R$ 18,6 mi | EDITORA DIGITAL BRASIL SUDESTE LTDA | ✓✓··✓ | R$ 7,9 mi | — | 4,9 (2025) | R$ 1,9 mi a R$ 7,1 mi |
| Filadélfia | 3.999 | — | — | — | — | — | ✓·✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 136 mil a R$ 503 mil |
| Firmino Alves | 930 | — | R$ 1,1 mi | R$ 1,2 mi | — | empresa individual | ✓✓··✓ | R$ 61 mil | — | 5,5 (2025) | R$ 32 mil a R$ 117 mil |
| Floresta Azul | 1.346 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 46 mil a R$ 169 mil |
| Formosa do Rio Preto | 4.553 | — | — | — | — | — | ✓✓··✓ | R$ 714 mil | — | 4,8 (2025) | R$ 155 mil a R$ 572 mil |
| Fátima | 5.408 | — | — | R$ 177 mil | R$ 338 mil | empresa individual | ···✓✓ | R$ 632 mil | — | 5,8 (2025) | R$ 184 mil a R$ 680 mil |
| Gandu | 7.591 | — | R$ 7,6 mi | R$ 223 mil | R$ 3,8 mi | FUNDAMENTAL REPRESENTACAO E DISTRIBUICAO LTDA | ····✓ | R$ 2,7 mi | — | 5,9 (2025) | R$ 258 mil a R$ 954 mil |
| Gavião | 1.364 | — | — | R$ 45 mil | R$ 899 mil | RD SOLUÇÕES EDUCACIONAIS COMÉRCIO E SERVIÇOS LIMITADA | ·✓✓✓· | R$ 318 mil | — | 5,3 (2025) | R$ 46 mil a R$ 171 mil |
| Gentio do Ouro | 1.963 | — | R$ 24 mil | — | R$ 319 mil | MULTIDRY DISTRIBUIDORA LTDA | ✓·✓✓· | R$ 224 mil | — | 5,9 (2025) | R$ 67 mil a R$ 247 mil |
| Glória | 2.642 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,7 (2025) | R$ 90 mil a R$ 332 mil |
| Gongogi | 1.182 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,8 (2025) | R$ 40 mil a R$ 149 mil |
| Governador Mangabeira | 3.903 | — | R$ 905 mil | — | — | HR BOLSAS E BRINDES LTDA | ···✓✓ | R$ 818 mil | — | 5,9 (2025) | R$ 132 mil a R$ 491 mil |
| Guajeru | 1.314 | — | — | — | — | — | ···✓✓ | R$ 150 mil | — | 5,5 (2025) | R$ 45 mil a R$ 165 mil |
| Guanambi | 12.391 | — | R$ 578 mil | R$ 145 mil | — | CRIVVO COMERCIO DE PAPELARIA E SOFTWARES | ✓✓··✓ | R$ 759 mil | — | 5,9 (2025) | R$ 421 mil a R$ 1,6 mi |
| Guaratinga | 3.145 | — | — | — | — | — | ✓✓··✓ | R$ 173 mil | — | 4,5 (2025) | R$ 107 mil a R$ 395 mil |
| Heliópolis | 2.449 | — | — | R$ 971 mil | R$ 174 mil | empresa individual | ··✓✓✓ | R$ 0,00 | — | 6,0 (2025) | R$ 83 mil a R$ 308 mil |
| Iaçu | 6.213 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 211 mil a R$ 781 mil |
| Ibiassucê | 1.585 | — | — | R$ 797 mil | R$ 94 mil | EDUCARE EDITORA E ATACADISTA DE LIVROS LTDA | ·✓··✓ | R$ 97 mil | — | 6,1 (2025) | R$ 54 mil a R$ 199 mil |
| Ibicaraí | 2.642 | — | — | — | — | — | ····✓ | R$ 929 mil | — | 5,2 (2025) | R$ 90 mil a R$ 332 mil |
| Ibicoara | 4.358 | — | R$ 148 mil | — | — | LIVRARIA E DISTRIBUIDORA RIO NILO LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,9 (2025) | R$ 148 mil a R$ 548 mil |
| Ibicuí | 2.880 | — | — | — | — | — | ✓✓··· | R$ 501 mil | — | 5,1 (2025) | R$ 98 mil a R$ 362 mil |
| Ibipeba | 2.521 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 6,2 (2025) | R$ 86 mil a R$ 317 mil |
| Ibipitanga | 2.975 | — | — | R$ 343 mil | — | INSTITUTO CHAPADA DE EDUCACAO E PESQUISA | ·✓✓✓✓ | R$ 0,00 | — | 7,0 (2025) | R$ 101 mil a R$ 374 mil |
| Ibiquera | 672 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 4,7 (2025) | R$ 23 mil a R$ 84 mil |
| Ibirapitanga | 5.154 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 175 mil a R$ 648 mil |
| Ibirapuã | 1.767 | — | — | R$ 131 mil | — | — | ✓✓··✓ | R$ 269 mil | — | 5,8 (2025) | R$ 60 mil a R$ 222 mil |
| Ibirataia | 3.716 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,9 (2025) | R$ 126 mil a R$ 467 mil |
| Ibitiara | 2.657 | — | — | R$ 177 mil | R$ 480 mil | empresa individual | ··✓✓✓ | R$ 0,00 | — | 7,0 (2025) | R$ 90 mil a R$ 334 mil |
| Ibititá | 2.914 | — | — | — | — | — | ···✓✓ | R$ 622 mil | — | 5,5 (2025) | R$ 99 mil a R$ 366 mil |
| Ibotirama | 5.609 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,3 (2025) | R$ 190 mil a R$ 705 mil |
| Ichu | 1.152 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 39 mil a R$ 145 mil |
| Igaporã | 2.021 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 5,6 (2025) | R$ 69 mil a R$ 254 mil |
| Igrapiúna | 2.639 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,7 (2025) | R$ 90 mil a R$ 332 mil |
| Iguaí | 3.541 | — | — | R$ 39 mil | — | EMERSON RODRIGUES LTDA | ✓✓✓·✓ | R$ 223 mil | — | 5,4 (2025) | R$ 120 mil a R$ 445 mil |
| Ilhéus | 19.042 | — | — | — | — | — | ✓✓··· | R$ 2,6 mi | — | 4,6 (2025) | R$ 646 mil a R$ 2,4 mi |
| Inhambupe | 6.662 | R$ 13 mil | R$ 2,6 mi | — | — | MASKATE DISTRIBUIDORA DE PRODUTOS DE PAPELARIA E ARMARINHO LTDA | ✓···✓ | R$ 522 mil | — | 4,3 (2025) | R$ 226 mil a R$ 837 mil |
| Ipecaetá | 4.007 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 136 mil a R$ 504 mil |
| Ipiaú | 5.912 | — | R$ 4,2 mi | R$ 4,4 mi | R$ 73 mil | EDITORA FTD S A | ✓✓··✓ | R$ 368 mil | — | 5,5 (2025) | R$ 201 mil a R$ 743 mil |
| Ipirá | 10.322 | — | — | — | — | — | ✓✓··✓ | R$ 757 mil | — | 5,1 (2025) | R$ 350 mil a R$ 1,3 mi |
| Ipupiara | 1.771 | — | — | — | R$ 112 mil | — | ··✓✓· | R$ 393 mil | — | 6,0 (2025) | R$ 60 mil a R$ 223 mil |
| Irajuba | 1.373 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,7 (2025) | R$ 47 mil a R$ 173 mil |
| Iramaia | 1.723 | — | — | R$ 17 mil | R$ 375 mil | CONASP – CONTABILIDADE LTDA | ✓✓✓·✓ | R$ 256 mil | — | 5,2 (2025) | R$ 58 mil a R$ 217 mil |
| Iraquara | 4.365 | — | — | R$ 25 mil | R$ 1,8 mi | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVIÇOS EDUCACIONAIS EIRELI | ·✓··· | R$ 1,2 mi | — | 6,2 (2025) | R$ 148 mil a R$ 549 mil |
| Irará | 5.363 | — | — | R$ 1,4 mi | R$ 3,8 mi | MASKATE DISTRIBUIDORA DE PRODUTOS DE PAP. E ARMARI | ✓✓✓✓✓ | R$ 0,00 | — | 5,0 (2025) | R$ 182 mil a R$ 674 mil |
| Irecê | 9.649 | — | R$ 862 mil | R$ 3,9 mi | — | EDUCD+ SOLUÇÕES EDUCACIONAIS LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 6,6 (2025) | R$ 328 mil a R$ 1,2 mi |
| Itabela | 5.278 | — | R$ 68 mil | R$ 121 mil | R$ 154 mil | KARPEL - COMERCIO DE ARMARINHO E PAPELARIA LTDA | ✓✓··✓ | R$ 312 mil | — | 4,5 (2025) | R$ 179 mil a R$ 663 mil |
| Itaberaba | 11.467 | — | R$ 2 mil | R$ 89 mil | R$ 192 mil | MOTA & SAMPAIO LTDA | ✓✓··✓ | R$ 1,8 mi | — | 5,2 (2025) | R$ 389 mil a R$ 1,4 mi |
| Itabuna | 19.090 | — | R$ 523 mil | R$ 1,9 mi | R$ 496 mil | ECONTAP EMPRESA DE CONTABILIDADE PUBLICA LTDA | ✓✓··✓ | R$ 1,1 mi | — | 4,8 (2025) | R$ 648 mil a R$ 2,4 mi |
| Itacaré | 5.743 | R$ 42 mil | R$ 172 mil | R$ 1,2 mi | R$ 48 mil | EDUCARE EDITORA E ATACADISTA DE LIVROS LTDA | ✓✓··· | R$ 1,2 mi | — | 5,2 (2025) | R$ 195 mil a R$ 722 mil |
| Itaeté | 2.980 | — | — | — | R$ 302 mil | INSTITUTO CHAPADA DE EDUCACAO E PESQUISA | ··✓✓✓ | R$ 0,00 | — | 6,7 (2025) | R$ 101 mil a R$ 375 mil |
| Itagi | 3.138 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 107 mil a R$ 394 mil |
| Itagibá | 3.326 | R$ 1,6 mi | — | — | — | — | ·✓··✓ | R$ 516 mil | — | 5,4 (2025) | R$ 113 mil a R$ 418 mil |
| Itagimirim | 1.646 | — | — | — | — | — | ✓✓··✓ | R$ 241 mil | — | 5,0 (2025) | R$ 56 mil a R$ 207 mil |
| Itaguaçu da Bahia | 2.822 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,4 (2025) | R$ 96 mil a R$ 355 mil |
| Itaju do Colônia | 1.665 | — | — | — | — | — | ✓✓··✓ | R$ 77 mil | — | 4,3 (2025) | R$ 57 mil a R$ 209 mil |
| Itajuípe | 3.413 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,6 (2025) | R$ 116 mil a R$ 429 mil |
| Itamaraju | 10.040 | — | R$ 90 mil | R$ 14,9 mi | R$ 270 mil | empresa individual | ·✓··✓ | R$ 637 mil | — | 5,8 (2025) | R$ 341 mil a R$ 1,3 mi |
| Itamari | 1.523 | — | R$ 48 mil | — | R$ 290 mil | SERVENTEC CONSULTORIA, ASSESSORIA E TREINAMENTO LTDA | ··✓✓✓ | R$ 0,00 | — | 4,9 (2025) | R$ 52 mil a R$ 191 mil |
| Itambé | 3.857 | — | R$ 336 mil | R$ 13 mil | R$ 240 mil | empresa individual | ··✓✓✓ | R$ 0,00 | — | 4,4 (2025) | R$ 131 mil a R$ 485 mil |
| Itanagra | 1.502 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 4,8 (2025) | R$ 51 mil a R$ 189 mil |
| Itanhém | 2.674 | — | — | — | — | — | ·✓··✓ | R$ 169 mil | — | 5,3 (2025) | R$ 91 mil a R$ 336 mil |
| Itaparica | 3.489 | — | — | — | — | — | ✓·✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 118 mil a R$ 439 mil |
| Itapebi | 1.449 | — | — | — | — | — | ✓✓·✓✓ | R$ 44 mil | — | 4,0 (2025) | R$ 49 mil a R$ 182 mil |
| Itapetinga | 10.138 | — | R$ 6 mil | R$ 145 mil | R$ 44 mil | empresa individual | ✓·✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 344 mil a R$ 1,3 mi |
| Itapicuru | 9.309 | — | R$ 2,7 mi | R$ 187 mil | — | RENOVE LTDA | ····✓ | R$ 3,3 mi | — | 5,8 (2025) | R$ 316 mil a R$ 1,2 mi |
| Itapitanga | 1.555 | — | — | — | — | — | ✓✓✓·✓ | R$ 108 mil | — | 4,7 (2025) | R$ 53 mil a R$ 195 mil |
| Itapé | 1.809 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 61 mil a R$ 227 mil |
| Itaquara | 1.775 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 6,4 (2025) | R$ 60 mil a R$ 223 mil |
| Itarantim | 2.987 | — | — | R$ 686 mil | R$ 704 mil | LIVRARIA E PAPELARIA OLGA LTDA | ··✓✓✓ | R$ 0,00 | — | 4,7 (2025) | R$ 101 mil a R$ 375 mil |
| Itatim | 4.658 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 8,6 (2025) | R$ 158 mil a R$ 586 mil |
| Itiruçu | 1.821 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 6,2 (2025) | R$ 62 mil a R$ 229 mil |
| Itiúba | 7.228 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,8 (2025) | R$ 245 mil a R$ 909 mil |
| Itororó | 2.700 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 4,7 (2025) | R$ 92 mil a R$ 339 mil |
| Ituaçu | 3.094 | — | — | — | — | — | ✓✓··✓ | R$ 526 mil | — | 6,1 (2025) | R$ 105 mil a R$ 389 mil |
| Ituberá | 4.138 | — | R$ 764 mil | R$ 2,5 mi | R$ 1,2 mi | INSTITUTO +EDUCA LTDA | ✓✓··✓ | R$ 246 mil | — | 5,3 (2025) | R$ 140 mil a R$ 520 mil |
| Iuiu | 1.791 | — | — | — | — | — | ···✓✓ | R$ 401 mil | — | 5,0 (2025) | R$ 61 mil a R$ 225 mil |
| Jaborandi | 1.704 | — | — | R$ 7 mil | R$ 131 mil | BRINQUEDOLANDIA COMERCIO DE ARTIGOS INFANTIS LTDA | ✓✓··✓ | R$ 103 mil | — | 6,0 (2025) | R$ 58 mil a R$ 214 mil |
| Jacaraci | 2.803 | — | — | — | — | — | ✓✓··✓ | R$ 172 mil | — | 7,5 (2025) | R$ 95 mil a R$ 352 mil |
| Jacobina | 10.899 | — | R$ 2,3 mi | R$ 70 mil | — | EDUCARE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ····✓ | R$ 3,8 mi | — | 5,2 (2025) | R$ 370 mil a R$ 1,4 mi |
| Jaguaquara | 8.417 | — | — | — | R$ 34 mil | NM PAPELARIA LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,7 (2025) | R$ 286 mil a R$ 1,1 mi |
| Jaguarari | 4.842 | — | R$ 259 mil | R$ 51 mil | — | MAGAZINE E COMERCIAL UNIAO LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 4,9 (2025) | R$ 164 mil a R$ 609 mil |
| Jaguaripe | 3.562 | — | — | R$ 590 mil | — | empresa individual | ✓✓✓✓· | R$ 764 mil | — | 5,1 (2025) | R$ 121 mil a R$ 448 mil |
| Jandaíra | 2.766 | — | — | R$ 57 mil | — | MF EMPREENDIMENTOS LTDA | ····✓ | R$ 972 mil | — | 5,3 (2025) | R$ 94 mil a R$ 348 mil |
| Jequié | 19.393 | — | R$ 26 mil | R$ 77 mil | R$ 268 mil | MAELI CONSULTORIA LTDA | ✓✓··✓ | R$ 1,8 mi | — | 5,0 (2025) | R$ 658 mil a R$ 2,4 mi |
| Jeremoabo | 6.981 | — | — | R$ 395 mil | R$ 707 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | — | 4,9 (2025) | R$ 237 mil a R$ 878 mil |
| Jiquiriçá | 3.441 | — | R$ 147 mil | R$ 57 mil | R$ 475 mil | MASTER PRINT COMERCIO E SERVICOS LTDA | ·✓··✓ | R$ 707 mil | — | 6,1 (2025) | R$ 117 mil a R$ 433 mil |
| Jitaúna | 5.329 | — | — | — | — | — | ✓✓✓✓· | R$ 560 mil | — | 4,7 (2025) | R$ 181 mil a R$ 670 mil |
| João Dourado | 4.620 | — | — | — | R$ 762 mil | SGOV SOLUCOES GOVERNAMENTAIS LTDA | ·✓✓✓✓ | R$ 0,00 | — | 5,9 (2025) | R$ 157 mil a R$ 581 mil |
| Juazeiro | 37.625 | — | — | — | R$ 11,0 mi | IMEPH INST META DE EDUC PESQUISA E FORMACAO DE RECURSOS HUMANOS LTDA | ✓✓··✓ | R$ 6,0 mi | — | 5,5 (2025) | R$ 1,3 mi a R$ 4,7 mi |
| Jucuruçu | 1.716 | — | — | — | — | — | ·✓✓✓· | R$ 366 mil | — | 5,4 (2025) | R$ 58 mil a R$ 216 mil |
| Jussara | 3.547 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 120 mil a R$ 446 mil |
| Jussari | 1.735 | — | — | — | — | — | ✓·✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 59 mil a R$ 218 mil |
| Jussiape | 1.061 | — | — | — | — | — | ····✓ | R$ 373 mil | — | 5,7 (2025) | R$ 36 mil a R$ 133 mil |
| Lafaiete Coutinho | 910 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 6,2 (2025) | R$ 31 mil a R$ 114 mil |
| Lagoa Real | 2.627 | — | R$ 10 mil | R$ 521 mil | R$ 3,1 mi | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVIÇOS EDUCACIONAIS EIRELI | ✓✓✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 89 mil a R$ 330 mil |
| Laje | 3.781 | — | R$ 142 mil | R$ 118 mil | R$ 60 mil | VALIDA PRODUCOES E EVENTOS LTDA | ·✓✓✓✓ | R$ 0,00 | — | 5,4 (2025) | R$ 128 mil a R$ 475 mil |
| Lajedinho | 640 | — | — | — | — | — | ✓·✓·✓ | R$ 99 mil | — | 4,7 (2025) | R$ 22 mil a R$ 80 mil |
| Lajedo do Tabocal | 1.634 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 6,9 (2025) | R$ 55 mil a R$ 205 mil |
| Lajedão | 712 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 24 mil a R$ 90 mil |
| Lamarão | 1.621 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,8 (2025) | R$ 55 mil a R$ 204 mil |
| Lapão | 4.704 | — | — | R$ 986 mil | — | — | ✓✓✓·✓ | R$ 810 mil | — | 5,5 (2025) | R$ 160 mil a R$ 591 mil |
| Lauro de Freitas | 24.762 | — | — | — | — | — | ✓···· | R$ 3,1 mi | — | 4,8 (2025) | R$ 840 mil a R$ 3,1 mi |
| Lençóis | 1.725 | — | — | — | — | — | ✓✓✓✓· | R$ 198 mil | — | 5,8 (2025) | R$ 59 mil a R$ 217 mil |
| Licínio de Almeida | 3.242 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 7,9 (2025) | R$ 110 mil a R$ 408 mil |
| Livramento de Nossa Senhora | 8.713 | — | — | R$ 1,2 mi | R$ 94 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 296 mil a R$ 1,1 mi |
| Luís Eduardo Magalhães | 21.456 | R$ 10,2 mi | R$ 15,4 mi | R$ 1,6 mi | — | EDITORA DO LIVRO TECNICO LTDA | ✓✓··· | R$ 3,2 mi | — | 5,4 (2025) | R$ 728 mil a R$ 2,7 mi |
| Macajuba | 2.182 | — | R$ 215 mil | R$ 43 mil | R$ 53 mil | FPO - CONSULTORIA E ASSESSORIA EM EDUCAÇÇAO EIRELI-ME | ✓✓✓✓✓ | R$ 0,00 | — | 4,8 (2025) | R$ 74 mil a R$ 274 mil |
| Macarani | 2.760 | — | — | R$ 713 mil | — | — | ✓✓··· | R$ 252 mil | — | 5,3 (2025) | R$ 94 mil a R$ 347 mil |
| Macaúbas | 6.451 | — | R$ 599 mil | R$ 4,4 mi | R$ 250 mil | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | ✓✓··✓ | R$ 940 mil | — | 6,6 (2025) | R$ 219 mil a R$ 811 mil |
| Macururé | 1.548 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 53 mil a R$ 195 mil |
| Madre de Deus | 2.343 | R$ 698 mil | R$ 3,1 mi | R$ 1,8 mi | R$ 257 mil | INSTITUTO DE GESTÃO, EDUCAÇÃO, POLÍTICA E ESTRATÉGIA LTDA | ✓···✓ | R$ 255 mil | — | 5,2 (2025) | R$ 80 mil a R$ 295 mil |
| Maetinga | 1.211 | — | — | — | — | — | ✓✓✓✓· | R$ 261 mil | — | 5,5 (2025) | R$ 41 mil a R$ 152 mil |
| Maiquinique | 1.935 | — | — | R$ 60 mil | — | empresa individual | ✓✓··✓ | R$ 108 mil | — | 5,7 (2025) | R$ 66 mil a R$ 243 mil |
| Mairi | 2.720 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 92 mil a R$ 342 mil |
| Malhada | 3.044 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 103 mil a R$ 383 mil |
| Malhada de Pedras | 2.511 | — | — | — | R$ 65 mil | CIENTIFICA SERVICOS LTDA | ··✓✓✓ | R$ 0,00 | — | 7,9 (2025) | R$ 85 mil a R$ 316 mil |
| Manoel Vitorino | 3.100 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,3 (2025) | R$ 105 mil a R$ 390 mil |
| Mansidão | 2.350 | — | — | — | — | — | ··✓✓· | R$ 508 mil | — | 5,6 (2025) | R$ 80 mil a R$ 295 mil |
| Maracás | 4.569 | — | R$ 515 mil | R$ 118 mil | R$ 175 mil | LIMAFOR CONSULTORIA EDUCACIONAL LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,6 (2025) | R$ 155 mil a R$ 574 mil |
| Maragogipe | 6.117 | — | — | R$ 2,7 mi | — | — | ✓·✓✓✓ | R$ 0,00 | — | 6,2 (2025) | R$ 208 mil a R$ 769 mil |
| Maraú | 4.904 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 4,6 (2025) | R$ 166 mil a R$ 616 mil |
| Marcionílio Souza | 2.389 | — | — | R$ 998 mil | — | MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | ✓✓··✓ | R$ 138 mil | — | 6,1 (2025) | R$ 81 mil a R$ 300 mil |
| Mascote | 2.426 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,8 (2025) | R$ 82 mil a R$ 305 mil |
| Mata de São João | 10.011 | — | R$ 6,9 mi | R$ 2,4 mi | R$ 1,9 mi | ALEA COMERCIAL LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 7,0 (2025) | R$ 340 mil a R$ 1,3 mi |
| Matina | 2.020 | — | R$ 10 mil | R$ 450 mil | R$ 41 mil | ELLEVE CONSULTORIAS E SERVICOS LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 6,0 (2025) | R$ 69 mil a R$ 254 mil |
| Medeiros Neto | 4.449 | — | — | — | — | — | ✓✓··✓ | R$ 228 mil | — | 5,9 (2025) | R$ 151 mil a R$ 559 mil |
| Miguel Calmon | 3.993 | — | — | R$ 1,3 mi | R$ 1,5 mi | INSTITUTO ALFA E BETO | ·✓✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 136 mil a R$ 502 mil |
| Milagres | 1.825 | — | — | — | — | — | ····· | R$ 1,0 mi | — | 5,4 (2025) | R$ 62 mil a R$ 229 mil |
| Mirangaba | 3.573 | — | — | — | — | — | ✓✓··✓ | R$ 218 mil | — | 5,1 (2025) | R$ 121 mil a R$ 449 mil |
| Mirante | 1.499 | — | — | R$ 25,01 | — | — | ✓✓··✓ | R$ 90 mil | — | 5,6 (2025) | R$ 51 mil a R$ 188 mil |
| Monte Santo | 14.456 | — | — | R$ 2,7 mi | R$ 2,5 mi | EDUCARE EDITORA E ATACADISTA DE LIVROS LTDA | ✓✓··✓ | R$ 819 mil | — | 4,5 (2025) | R$ 491 mil a R$ 1,8 mi |
| Morpará | 1.499 | — | R$ 90 mil | — | R$ 311 mil | OTIMA EDITORA LTDA | ··✓✓✓ | R$ 0,00 | — | 5,3 (2025) | R$ 51 mil a R$ 188 mil |
| Morro do Chapéu | 5.532 | — | R$ 756 mil | R$ 6,4 mi | R$ 1,5 mi | CAHAM INOVACAO E TECNOLOGIA PARA EDUCACAO E SERVICOS LTDA | ✓✓··✓ | R$ 348 mil | — | 5,6 (2025) | R$ 188 mil a R$ 695 mil |
| Mortugaba | 2.337 | — | — | — | — | — | ✓✓✓✓· | R$ 582 mil | — | 7,5 (2025) | R$ 79 mil a R$ 294 mil |
| Mucugê | 2.100 | — | — | — | — | — | ✓✓··✓ | R$ 127 mil | — | 5,6 (2025) | R$ 71 mil a R$ 264 mil |
| Mucuri | 6.585 | — | — | R$ 1,0 mi | R$ 169 mil | empresa individual | ✓···· | R$ 978 mil | — | 5,2 (2025) | R$ 224 mil a R$ 828 mil |
| Mulungu do Morro | 2.642 | — | — | — | R$ 8 mil | FUNDACEM - FUNDACAO CESAR MONTES | ····✓ | R$ 929 mil | — | 5,8 (2025) | R$ 90 mil a R$ 332 mil |
| Mundo Novo | 3.006 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 6,0 (2025) | R$ 102 mil a R$ 378 mil |
| Muniz Ferreira | 1.170 | R$ 94 mil | — | — | — | — | ✓·✓✓✓ | R$ 0,00 | — | 5,4 (2025) | R$ 40 mil a R$ 147 mil |
| Muquém do São Francisco | 2.996 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 102 mil a R$ 377 mil |
| Muritiba | 4.890 | — | — | — | — | — | ···✓✓ | R$ 517 mil | — | 4,9 (2025) | R$ 166 mil a R$ 615 mil |
| Mutuípe | 3.368 | — | — | — | R$ 440 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 114 mil a R$ 423 mil |
| Nazaré | 3.835 | — | R$ 125 mil | R$ 3,1 mi | R$ 97 mil | RECONCAVO DISTRIBUIDORA DE EQUIPAMENTOS DE INFORMA | ✓✓··✓ | R$ 1,6 mi | — | 4,8 (2025) | R$ 130 mil a R$ 482 mil |
| Nilo Peçanha | 3.479 | — | — | R$ 516 mil | — | empresa individual | ✓✓✓✓· | R$ 763 mil | — | 5,9 (2025) | R$ 118 mil a R$ 437 mil |
| Nordestina | 4.736 | — | — | — | R$ 2,3 mi | PLURAL SOLUÇÕES INTEGRADAS ME | ✓✓✓·✓ | R$ 249 mil | — | 5,2 (2025) | R$ 161 mil a R$ 595 mil |
| Nova Canaã | 2.988 | — | — | — | — | — | ✓✓··✓ | R$ 266 mil | — | 4,8 (2025) | R$ 101 mil a R$ 376 mil |
| Nova Fátima | 1.625 | — | R$ 312 mil | — | — | EDUCARE DISTRIBUIDORA DE MATERIAIS DIDÁTICOS EIRELI | ✓✓✓✓✓ | R$ 0,00 | — | 4,7 (2025) | R$ 55 mil a R$ 204 mil |
| Nova Ibiá | 1.455 | — | R$ 750 mil | — | — | LIVRARIA E PAPELARIA DO POVO UNIPESSOAL LTDA | ··✓✓✓ | R$ 0,00 | — | 4,4 (2025) | R$ 49 mil a R$ 183 mil |
| Nova Itarana | 1.948 | — | — | — | — | — | ·✓··✓ | R$ 117 mil | — | 5,9 (2025) | R$ 66 mil a R$ 245 mil |
| Nova Redenção | 1.372 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,8 (2025) | R$ 47 mil a R$ 172 mil |
| Nova Soure | 5.037 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 171 mil a R$ 633 mil |
| Nova Viçosa | 7.664 | — | — | R$ 259 mil | R$ 164 mil | LETRA VIVA COMERCIO DE LIVROS EDUCATIVOS LTDA | ✓✓··✓ | R$ 450 mil | — | 5,4 (2025) | R$ 260 mil a R$ 963 mil |
| Novo Horizonte | 2.549 | — | — | — | R$ 1,3 mi | AME COMERCIAL DE MATERIAIS DE ESCRITORIO LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 7,6 (2025) | R$ 87 mil a R$ 320 mil |
| Novo Triunfo | 3.020 | — | R$ 3,1 mi | R$ 1,4 mi | — | empresa individual | ··✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 103 mil a R$ 380 mil |
| Olindina | 4.616 | — | R$ 500 mil | R$ 342 mil | R$ 766 mil | SEG LIVROS EDITORA COMERCIO E REPESENTAÇÃO LTDA-EPP | ··✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 157 mil a R$ 580 mil |
| Oliveira dos Brejinhos | 4.431 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,4 (2025) | R$ 150 mil a R$ 557 mil |
| Ouriçangas | 1.547 | — | — | R$ 12 mil | — | empresa individual | ·✓✓·· | R$ 477 mil | — | 5,0 (2025) | R$ 53 mil a R$ 194 mil |
| Ourolândia | 4.109 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,5 (2025) | R$ 139 mil a R$ 517 mil |
| Palmas de Monte Alto | 3.236 | — | — | R$ 48 mil | R$ 204 mil | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | ····· | R$ 1,8 mi | — | 5,2 (2025) | R$ 110 mil a R$ 407 mil |
| Palmeiras | 1.704 | — | — | R$ 117 mil | — | PERIKITUS COMERCIO GERAL E LICITACOES LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 58 mil a R$ 214 mil |
| Paramirim | 3.100 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,2 (2023) | R$ 105 mil a R$ 390 mil |
| Paratinga | 5.941 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,9 (2025) | R$ 202 mil a R$ 747 mil |
| Paripiranga | 4.319 | — | R$ 251 mil | R$ 1,1 mi | R$ 48 mil | PAPELARIA DA GALEGA LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,6 (2025) | R$ 147 mil a R$ 543 mil |
| Pau Brasil | 1.916 | — | — | R$ 698 mil | — | COMERCIAL HERMES LTDA | ✓·✓✓✓ | R$ 0,00 | — | 6,4 (2025) | R$ 65 mil a R$ 241 mil |
| Paulo Afonso | 15.298 | — | — | R$ 7,8 mi | R$ 1,7 mi | empresa individual | ····✓ | R$ 5,4 mi | — | 5,6 (2025) | R$ 519 mil a R$ 1,9 mi |
| Pedro Alexandre | 3.597 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,6 (2025) | R$ 122 mil a R$ 452 mil |
| Pedrão | 1.418 | — | — | — | — | — | ✓✓··✓ | R$ 115 mil | — | 4,1 (2025) | R$ 48 mil a R$ 178 mil |
| Piatã | 3.774 | — | — | — | — | — | ✓✓··✓ | R$ 611 mil | — | 6,3 (2025) | R$ 128 mil a R$ 474 mil |
| Pilão Arcado | 6.961 | — | — | R$ 208 mil | R$ 3,1 mi | GRAFICO EDICAO E COMERCIO DE PRODUTOS EDUCACIONAIS LTDA | ✓·✓✓✓ | R$ 0,00 | — | 4,1 (2025) | R$ 236 mil a R$ 875 mil |
| Pindaí | 3.719 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 126 mil a R$ 468 mil |
| Pindobaçu | 5.597 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 6,0 (2025) | R$ 190 mil a R$ 704 mil |
| Pintadas | 2.228 | — | R$ 58 mil | R$ 256 mil | R$ 955 mil | empresa individual | ✓✓··✓ | R$ 101 mil | — | 7,0 (2025) | R$ 76 mil a R$ 280 mil |
| Piraí do Norte | 1.775 | — | — | R$ 270 mil | — | — | ····✓ | R$ 624 mil | — | 4,2 (2025) | R$ 60 mil a R$ 223 mil |
| Piripá | 1.764 | — | — | — | R$ 65 mil | — | ·✓··· | R$ 170 mil | — | 6,7 (2025) | R$ 60 mil a R$ 222 mil |
| Piritiba | 2.892 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 98 mil a R$ 364 mil |
| Planaltino | 1.614 | — | R$ 27 mil | — | — | empresa individual | ✓✓✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 55 mil a R$ 203 mil |
| Planalto | 3.634 | — | — | — | — | — | ✓✓··✓ | R$ 542 mil | — | 5,6 (2025) | R$ 123 mil a R$ 457 mil |
| Pojuca | 4.261 | — | — | R$ 1,8 mi | R$ 1,3 mi | empresa individual | ····✓ | R$ 1,5 mi | — | 6,0 (2025) | R$ 145 mil a R$ 536 mil |
| Ponto Novo | 6.804 | — | — | — | — | — | ✓✓··✓ | R$ 868 mil | — | 5,5 (2025) | R$ 231 mil a R$ 855 mil |
| Porto Seguro | 30.758 | — | R$ 1,9 mi | R$ 6,9 mi | R$ 1,3 mi | MUNDUS COMERCIAL LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,3 (2025) | R$ 1,0 mi a R$ 3,9 mi |
| Potiraguá | 1.841 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,6 (2025) | R$ 62 mil a R$ 231 mil |
| Poções | 8.151 | — | — | — | — | — | ✓···✓ | R$ 655 mil | — | 5,7 (2025) | R$ 277 mil a R$ 1,0 mi |
| Prado | 6.565 | — | R$ 127 mil | R$ 370 mil | R$ 7 mil | EDITORA GENIAL SOLUÇÕES E INOVAÇÕES LTDA | ✓✓··✓ | R$ 347 mil | — | 4,6 (2025) | R$ 223 mil a R$ 825 mil |
| Presidente Dutra | 2.185 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 6,0 (2025) | R$ 74 mil a R$ 275 mil |
| Presidente Jânio Quadros | 2.211 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 4,9 (2025) | R$ 75 mil a R$ 278 mil |
| Presidente Tancredo Neves | 5.697 | — | — | — | — | — | ✓✓··✓ | R$ 324 mil | — | 4,6 (2025) | R$ 193 mil a R$ 716 mil |
| Pé de Serra | 3.574 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 121 mil a R$ 449 mil |
| Queimadas | 5.723 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,7 (2025) | R$ 194 mil a R$ 719 mil |
| Quijingue | 6.934 | — | — | R$ 10,9 mi | R$ 952 mil | empresa individual | ✓·✓✓✓ | R$ 0,00 | — | 4,5 (2025) | R$ 235 mil a R$ 872 mil |
| Quixabeira | 4.590 | — | R$ 528 mil | R$ 1,6 mi | R$ 3,0 mi | MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | ··✓✓✓ | R$ 0,00 | — | 7,3 (2025) | R$ 156 mil a R$ 577 mil |
| Rafael Jambeiro | 4.212 | — | — | — | — | — | ✓✓··· | R$ 742 mil | — | 4,0 (2025) | R$ 143 mil a R$ 529 mil |
| Remanso | 7.299 | — | R$ 1,1 mi | R$ 1,4 mi | R$ 1,1 mi | MM COMERCIO E SERVICOS EIRELI | ✓✓··✓ | R$ 439 mil | — | 5,0 (2025) | R$ 248 mil a R$ 918 mil |
| Retirolândia | 2.242 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 76 mil a R$ 282 mil |
| Riacho de Santana | 4.257 | — | — | — | — | — | ····✓ | R$ 1,5 mi | — | 6,2 (2025) | R$ 144 mil a R$ 535 mil |
| Riachão das Neves | 4.140 | — | — | — | — | — | ✓·✓✓✓ | R$ 0,00 | — | 4,4 (2025) | R$ 141 mil a R$ 520 mil |
| Riachão do Jacuípe | 3.984 | — | R$ 26 mil | R$ 4,1 mi | — | empresa individual | ✓✓✓✓✓ | R$ 0,00 | — | 4,8 (2025) | R$ 135 mil a R$ 501 mil |
| Ribeira do Amparo | 4.208 | — | — | R$ 2,6 mi | R$ 2,8 mi | UNIVERSAL COMERCIO E SERVICOS LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 143 mil a R$ 529 mil |
| Ribeira do Pombal | 9.873 | — | R$ 484 mil | R$ 130 mil | R$ 4,6 mi | GEF ASSESSORIA E FORMACAO TECNICA LTDA | ✓✓··✓ | R$ 1,6 mi | — | 6,8 (2025) | R$ 335 mil a R$ 1,2 mi |
| Ribeirão do Largo | 2.101 | — | — | — | — | — | ✓··✓✓ | R$ 33 mil | — | 4,8 (2025) | R$ 71 mil a R$ 264 mil |
| Rio Real | 7.386 | — | — | — | R$ 8,7 mi | INOVE DIDATICA DISTRIBUIDORA LTDA | ·✓✓✓✓ | R$ 0,00 | — | 5,4 (2025) | R$ 251 mil a R$ 928 mil |
| Rio de Contas | 1.952 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,9 (2025) | R$ 66 mil a R$ 245 mil |
| Rio do Antônio | 3.460 | — | R$ 2,2 mi | R$ 1,1 mi | R$ 351 mil | CEREALISTA COELHO LTDA | ··✓✓✓ | R$ 0,00 | — | 5,7 (2025) | R$ 117 mil a R$ 435 mil |
| Rio do Pires | 2.337 | — | — | R$ 2,6 mi | — | EUJACIO ALMEIDA NETO & CIA LTDA | ··✓✓✓ | R$ 0,00 | — | 5,3 (2025) | R$ 79 mil a R$ 294 mil |
| Rodelas | 2.034 | — | — | — | R$ 544 mil | MAIS MAKER ROBOTICA EDUCACIONAL LTDA | ·✓✓✓✓ | R$ 0,00 | — | 5,7 (2025) | R$ 69 mil a R$ 256 mil |
| Ruy Barbosa | 4.397 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,8 (2025) | R$ 149 mil a R$ 553 mil |
| Salinas da Margarida | 3.452 | — | R$ 960 mil | R$ 3,7 mi | — | empresa individual | ✓·✓✓✓ | R$ 0,00 | — | 6,0 (2025) | R$ 117 mil a R$ 434 mil |
| Salvador | 133.485 | — | R$ 2,8 mi | R$ 33,9 mi | R$ 37,4 mi | UNIVERSIDADE FEDERAL DE JUIZ DE FORA UFJF | ✓✓··✓ | R$ 25,0 mi | — | 5,6 (2025) | R$ 4,5 mi a R$ 16,8 mi |
| Santa Brígida | 2.740 | — | R$ 51 mil | R$ 60 mil | R$ 43 mil | MB ASSESSORIA CONTABIL LTDA | ✓✓··✓ | R$ 160 mil | — | 4,8 (2025) | R$ 93 mil a R$ 344 mil |
| Santa Bárbara | 3.943 | — | — | R$ 191 mil | R$ 183 mil | ARTES GRAFICAS DO E EDITORA DO NORDESTE LTDA | ··✓✓✓ | R$ 0,00 | — | 4,9 (2025) | R$ 134 mil a R$ 496 mil |
| Santa Cruz Cabrália | 6.921 | — | R$ 1,9 mi | — | — | SOLUÇÕES MODERNA EDITORA E SERVIÇOS EDUCACIONAIS LTDA. | ✓✓··✓ | R$ 1,2 mi | — | 5,6 (2025) | R$ 235 mil a R$ 870 mil |
| Santa Cruz da Vitória | 1.115 | — | — | — | R$ 81 mil | RBK - SERVICOS E COMERCIO LTDA | ····✓ | R$ 392 mil | — | 4,9 (2025) | R$ 38 mil a R$ 140 mil |
| Santa Inês | 2.158 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 6,5 (2025) | R$ 73 mil a R$ 271 mil |
| Santa Luzia | 2.636 | — | — | — | — | — | ····✓ | R$ 927 mil | — | 4,3 (2025) | R$ 89 mil a R$ 331 mil |
| Santa Maria da Vitória | 6.496 | — | — | — | — | — | ····✓ | R$ 2,3 mi | — | 5,0 (2025) | R$ 220 mil a R$ 817 mil |
| Santa Rita de Cássia | 4.828 | — | — | — | — | — | ····✓ | R$ 1,7 mi | — | 5,2 (2025) | R$ 164 mil a R$ 607 mil |
| Santa Terezinha | 1.917 | — | R$ 57 mil | — | — | empresa individual | ✓✓✓·✓ | R$ 137 mil | — | 5,2 (2025) | R$ 65 mil a R$ 241 mil |
| Santaluz | 8.020 | — | — | R$ 2,4 mi | R$ 2,0 mi | empresa individual | ✓✓··✓ | R$ 530 mil | — | 4,9 (2025) | R$ 272 mil a R$ 1,0 mi |
| Santana | 3.684 | — | — | R$ 51 mil | R$ 66 mil | DR WATSON SISTEMAS LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,6 (2025) | R$ 125 mil a R$ 463 mil |
| Santanópolis | 1.649 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 4,4 (2025) | R$ 56 mil a R$ 207 mil |
| Santo Amaro | 7.843 | — | — | — | — | — | ✓✓··✓ | R$ 1,3 mi | — | 4,9 (2025) | R$ 266 mil a R$ 986 mil |
| Santo Antônio de Jesus | 11.205 | — | R$ 387 mil | R$ 456 mil | R$ 316 mil | empresa individual | ✓✓··✓ | R$ 1,7 mi | — | 4,9 (2025) | R$ 380 mil a R$ 1,4 mi |
| Santo Estêvão | 9.060 | — | R$ 624 mil | R$ 705 mil | — | APRENDER MAIS DISTRIBUIDORA DE LIVROS LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 4,8 (2025) | R$ 308 mil a R$ 1,1 mi |
| Sapeaçu | 4.805 | — | R$ 84 mil | — | — | COMERCIAL FERREIRA & PRESTACAO DE SERVICOS LTDA | ·✓✓✓✓ | R$ 0,00 | — | 6,0 (2025) | R$ 163 mil a R$ 604 mil |
| Saubara | 1.638 | — | — | — | — | — | ····✓ | R$ 576 mil | — | 5,4 (2025) | R$ 56 mil a R$ 206 mil |
| Saúde | 1.871 | — | — | — | — | — | ····✓ | R$ 658 mil | — | 4,8 (2025) | R$ 64 mil a R$ 235 mil |
| Seabra | 7.435 | — | — | R$ 19 mil | R$ 51 mil | empresa individual | ✓✓✓·✓ | R$ 1,2 mi | — | 6,3 (2025) | R$ 252 mil a R$ 935 mil |
| Sebastião Laranjeiras | 1.920 | — | — | — | R$ 199 mil | ELEVER CONSULTORIA E ASSESSORIA LTDA | ···✓✓ | R$ 233 mil | — | 5,9 (2025) | R$ 65 mil a R$ 241 mil |
| Senhor do Bonfim | 12.519 | — | R$ 1,4 mi | R$ 11,9 mi | R$ 18,3 mi | empresa individual | ✓✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 425 mil a R$ 1,6 mi |
| Sento Sé | 7.923 | — | R$ 6,2 mi | R$ 3,6 mi | R$ 620 mil | INOVE EDUCACIONAL LTDA | ··✓✓✓ | R$ 0,00 | — | 5,3 (2025) | R$ 269 mil a R$ 996 mil |
| Serra Dourada | 2.483 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 84 mil a R$ 312 mil |
| Serra Preta | 2.953 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 100 mil a R$ 371 mil |
| Serra do Ramalho | 7.344 | — | — | — | — | — | ····✓ | R$ 2,6 mi | — | 5,6 (2025) | R$ 249 mil a R$ 923 mil |
| Serrinha | 15.835 | — | — | — | R$ 1,9 mi | FC FREITAS COMERCIO LTDA | ··✓✓✓ | R$ 0,00 | — | 4,6 (2025) | R$ 537 mil a R$ 2,0 mi |
| Serrolândia | 2.668 | — | — | — | — | — | ·✓··✓ | R$ 385 mil | — | 5,6 (2025) | R$ 91 mil a R$ 335 mil |
| Simões Filho | 15.491 | — | R$ 2,4 mi | R$ 36,3 mi | R$ 7,1 mi | SINAPSES SOLUCOES E DESENVOLVIMENTO HUMANO LTDA | ·✓··✓ | R$ 2,5 mi | — | 5,4 (2025) | R$ 526 mil a R$ 1,9 mi |
| Sobradinho | 4.494 | — | — | — | — | — | ✓✓··✓ | R$ 386 mil | — | 5,3 (2025) | R$ 153 mil a R$ 565 mil |
| Souto Soares | 3.324 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 6,3 (2025) | R$ 113 mil a R$ 418 mil |
| Sátiro Dias | 4.587 | — | — | — | — | — | ····✓ | R$ 1,6 mi | — | 5,2 (2025) | R$ 156 mil a R$ 577 mil |
| São Desidério | 6.267 | — | — | — | — | — | ✓···✓ | R$ 494 mil | — | 5,8 (2025) | R$ 213 mil a R$ 788 mil |
| São Domingos | 1.436 | — | — | — | — | — | ✓✓✓·✓ | R$ 98 mil | — | 5,3 (2025) | R$ 49 mil a R$ 181 mil |
| São Felipe | 5.500 | — | — | — | R$ 106 mil | — | ··✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 187 mil a R$ 691 mil |
| São Francisco do Conde | 6.097 | — | — | R$ 191 mil | R$ 124 mil | PLANEJAR CONSULTORIA E PLANEJAMENTO LTDA | ✓✓··· | R$ 596 mil | — | 4,6 (2025) | R$ 207 mil a R$ 766 mil |
| São Félix | 1.950 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 4,2 (2025) | R$ 66 mil a R$ 245 mil |
| São Félix do Coribe | 3.367 | — | — | — | R$ 1,0 mi | PLENA PROJETOS EDUCACIONAIS LTDA | ·✓✓✓✓ | R$ 0,00 | — | 6,2 (2025) | R$ 114 mil a R$ 423 mil |
| São Gabriel | 3.089 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,1 (2025) | R$ 105 mil a R$ 388 mil |
| São Gonçalo dos Campos | 4.353 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 4,9 (2025) | R$ 148 mil a R$ 547 mil |
| São José da Vitória | 1.046 | — | — | — | — | — | ✓✓··✓ | R$ 161 mil | — | 5,3 (2025) | R$ 36 mil a R$ 131 mil |
| São José do Jacuípe | 3.150 | — | R$ 106 mil | R$ 1,0 mi | R$ 776 mil | ALPHABETIZAR REPRESENTACOES COMERCIAIS LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,3 (2025) | R$ 107 mil a R$ 396 mil |
| São Miguel das Matas | 1.462 | — | — | — | — | — | ✓·✓✓✓ | R$ 0,00 | — | 4,6 (2025) | R$ 50 mil a R$ 184 mil |
| São Sebastião do Passé | 5.525 | — | — | R$ 330 mil | — | PENSA PROMOCOES E EVENTOS LTDA | ·✓✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 188 mil a R$ 695 mil |
| Sítio do Mato | 3.495 | — | — | R$ 6,6 mi | — | empresa individual | ✓✓✓✓✓ | R$ 0,00 | — | 4,5 (2025) | R$ 119 mil a R$ 439 mil |
| Sítio do Quinto | 2.794 | — | R$ 201 mil | R$ 25 mil | R$ 680 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | — | 5,4 (2025) | R$ 95 mil a R$ 351 mil |
| Tabocas do Brejo Velho | 1.938 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 5,4 (2025) | R$ 66 mil a R$ 244 mil |
| Tanhaçu | 4.028 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 6,2 (2025) | R$ 137 mil a R$ 506 mil |
| Tanque Novo | 3.521 | — | — | — | — | — | ···✓✓ | R$ 427 mil | — | 6,6 (2025) | R$ 120 mil a R$ 443 mil |
| Tanquinho | 1.504 | — | — | — | — | — | ✓✓··✓ | R$ 77 mil | — | 5,4 (2025) | R$ 51 mil a R$ 189 mil |
| Taperoá | 3.559 | — | — | R$ 953 mil | — | empresa individual | ✓✓✓✓✓ | R$ 0,00 | — | 5,0 (2025) | R$ 121 mil a R$ 447 mil |
| Tapiramutá | 2.916 | — | R$ 78 mil | — | — | FPO – CONSULTORIA E ASSESSORIA EM EDUCAÇÃO EIRELI - ME | ····✓ | R$ 1,0 mi | — | 6,3 (2025) | R$ 99 mil a R$ 367 mil |
| Teixeira de Freitas | 19.940 | — | R$ 757 mil | R$ 560 mil | R$ 48 mil | empresa individual | ✓···✓ | R$ 1,6 mi | — | 5,3 (2025) | R$ 677 mil a R$ 2,5 mi |
| Teodoro Sampaio | 985 | — | — | — | — | — | ····✓ | R$ 346 mil | — | 4,5 (2025) | R$ 33 mil a R$ 124 mil |
| Teofilândia | 4.304 | — | — | — | — | — | ·✓··✓ | R$ 260 mil | — | 4,6 (2025) | R$ 146 mil a R$ 541 mil |
| Teolândia | 2.734 | — | R$ 2,1 mi | R$ 1,9 mi | — | GUI CELULARES E SERVICOS LTDA | ··✓✓✓ | R$ 0,00 | — | 5,0 (2025) | R$ 93 mil a R$ 344 mil |
| Terra Nova | 1.918 | — | — | R$ 1,9 mi | R$ 1,2 mi | empresa individual | ✓✓✓✓· | R$ 425 mil | — | 4,5 (2025) | R$ 65 mil a R$ 241 mil |
| Tremedal | 3.029 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 6,1 (2025) | R$ 103 mil a R$ 381 mil |
| Tucano | 10.518 | — | — | R$ 786 mil | — | MASKATE DISTRIBUIDORA DE PRODUTOS DE PAPELARIA E ARMARINHO LTDA | ····✓ | R$ 3,7 mi | — | 5,9 (2025) | R$ 357 mil a R$ 1,3 mi |
| Uauá | 6.025 | — | R$ 4,7 mi | R$ 2,3 mi | R$ 2,5 mi | empresa individual | ✓✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 205 mil a R$ 757 mil |
| Ubaitaba | 3.078 | — | — | — | — | — | ····✓ | R$ 1,1 mi | — | 5,0 (2025) | R$ 104 mil a R$ 387 mil |
| Ubatã | 3.068 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,7 (2025) | R$ 104 mil a R$ 386 mil |
| Ubaíra | 3.688 | — | — | — | R$ 256 mil | CONCILIO GESTAO PUBLICA, ASSESSORIA E CONSULTORIA LTDA | ✓··✓✓ | R$ 57 mil | — | 5,3 (2025) | R$ 125 mil a R$ 464 mil |
| Uibaí | 1.919 | — | — | — | — | — | ✓✓··✓ | R$ 111 mil | — | 5,7 (2025) | R$ 65 mil a R$ 241 mil |
| Umburanas | 2.757 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | — | 4,9 (2025) | R$ 94 mil a R$ 347 mil |
| Una | 4.292 | — | R$ 13 mil | R$ 355 mil | — | VM COMERCIO DE PAPEL LTDA | ✓·✓✓✓ | R$ 0,00 | — | 5,9 (2025) | R$ 146 mil a R$ 540 mil |
| Urandi | 3.482 | R$ 384 mil | R$ 1,9 mi | R$ 23 mil | R$ 987 mil | EDUCARE DISTRIBUIDORA DE MATERIAIS DIDÁTICOS EIRELI | ·✓✓✓✓ | R$ 0,00 | — | 6,1 (2025) | R$ 118 mil a R$ 438 mil |
| Uruçuca | 3.999 | — | — | — | — | — | ····✓ | R$ 1,4 mi | — | 4,4 (2025) | R$ 136 mil a R$ 503 mil |
| Utinga | 2.363 | — | — | — | R$ 18 mil | — | ····· | R$ 1,3 mi | — | 5,5 (2025) | R$ 80 mil a R$ 297 mil |
| Valente | 4.899 | — | — | — | R$ 1,1 mi | LOGICO ROBOTICA E BRINQUEDOS LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 5,5 (2025) | R$ 166 mil a R$ 616 mil |
| Valença | 13.000 | — | — | — | R$ 2 mil | COMERCIAL REZENDE LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 4,7 (2025) | R$ 441 mil a R$ 1,6 mi |
| Varzedo | 1.519 | — | — | — | R$ 384 mil | UNIMAM - UNIDADE DE ENSINO MARIA MILZA LTDA | ·✓✓✓✓ | R$ 0,00 | — | 5,2 (2025) | R$ 52 mil a R$ 191 mil |
| Vera Cruz | 6.595 | — | — | R$ 1,5 mi | R$ 1,0 mi | SEG LIVROS EDITORA E COMERCIO LTDA | ✓···✓ | R$ 605 mil | — | 5,2 (2025) | R$ 224 mil a R$ 829 mil |
| Vereda | 1.181 | — | R$ 45 mil | R$ 59 mil | — | ELDOURADO SERVIÇOS ADMINISTRATIVOS LTDA | ✓✓··✓ | R$ 179 mil | — | 6,0 (2025) | R$ 40 mil a R$ 148 mil |
| Vitória da Conquista | 44.741 | — | R$ 7,0 mi | R$ 31,3 mi | R$ 475 mil | EDITORA TERRA DO SABER LTDA | ✓✓··✓ | R$ 6,7 mi | — | 6,1 (2025) | R$ 1,5 mi a R$ 5,6 mi |
| Várzea Nova | 2.494 | — | — | — | — | — | ····✓ | R$ 877 mil | — | 5,6 (2025) | R$ 85 mil a R$ 314 mil |
| Várzea da Roça | 3.837 | — | R$ 22 mil | R$ 2,0 mi | R$ 1,1 mi | VENUS COMERCIO DE UTILIDADES DOMESTICAS LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 6,0 (2025) | R$ 130 mil a R$ 482 mil |
| Várzea do Poço | 1.703 | — | — | — | — | — | ····✓ | R$ 599 mil | — | 4,8 (2025) | R$ 58 mil a R$ 214 mil |
| Wagner | 1.360 | — | — | — | — | — | ✓✓··✓ | R$ 86 mil | — | 6,2 (2025) | R$ 46 mil a R$ 171 mil |
| Wanderley | 2.684 | — | R$ 48 mil | — | — | empresa individual | ✓✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 91 mil a R$ 337 mil |
| Wenceslau Guimarães | 4.719 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 4,5 (2025) | R$ 160 mil a R$ 593 mil |
| Xique-Xique | 10.797 | — | R$ 2,4 mi | — | — | MAR COMÉRCIO ATACADISTA E VAREJISTA DE LIVROS LTDA | ✓✓✓·✓ | R$ 661 mil | — | 5,3 (2025) | R$ 366 mil a R$ 1,4 mi |
| Água Fria | 2.831 | — | — | — | — | — | ····✓ | R$ 995 mil | — | 4,7 (2025) | R$ 96 mil a R$ 356 mil |
| Érico Cardoso | 1.941 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | — | 5,8 (2025) | R$ 66 mil a R$ 244 mil |
