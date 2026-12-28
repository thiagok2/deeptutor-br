# Especialista em oportunidade: Pernambuco (PE)

> **Base interna da equipe do EduTrilha.** Não é para o gestor da rede. Responde: quem compra o quê, quem vende para várias redes (concorrentes), o que se vende e por quanto, quem perdeu dinheiro com o VAAR e o ICMS educacional, e onde o EduTrilha cabe e a que preço. Gerado em 28/12/2026 por `specs/20261225-1800-mercado-pe-se-pb-rn/scripts/especialista_mercado.py --uf PE`. Regenerar quando chegar compra nova. Como ler e regras: [README.md](README.md).

**Fato** é número com fonte e ano. **Leitura** (marcada com 💡) é interpretação ou hipótese para conversar, não dado.

## 0. Cobertura e filtro

- **Compras**: PNCP, arquivo `compras_educacao_PE.jsonl`, 4087 linhas (compra × fornecedor), 177 redes municipais e a secretaria estadual. Por ano: 2022: 1, 2023: 100, 2024: 790, 2025: 1721, 2026: 1473, 2027: 2. 2023 quase não aparece: o PNCP só virou obrigatório para os municípios em 2024. 2026 vai até a data da coleta (dezembro).
- **Valor** é o homologado ou contratado, não o pago.
- **Fora da coleta**: merenda, transporte escolar, obra, uniforme e limpeza (o coletor não guarda). Compra feita fora do PNCP (portal próprio, empenho sem processo) também não aparece.
- **VAAR**: FNDE, valor de 2023 a 2025, previsto de 2026, habilitação de 2027 com motivo. **ICMS**: portaria do estado (ver seção 5). **Ideb**: rede municipal, última edição. **Matrículas**: rede municipal, Censo Escolar.

Filtro do que é educação (o que ficou fora da soma, por camada):

| Camada | Linhas | Valor |
|---|---|---|
| comprado por unidade de outra área (saúde, assistência, cultura…) | 223 | R$ 1.795,9 mi |
| ok | 1475 | R$ 798,1 mi |
| objeto não é solução educacional (show, hotel, buffet, aluguel, serviço jurídico) | 211 | R$ 222,8 mi |
| software de outra área (saúde, tributos, folha…) | 1108 | R$ 172,6 mi |
| valor fora do comum (mais de R$ 3.000 por aluno da rede): a conferir | 3 | R$ 89,2 mi |
| mobiliário (mesa, cadeira, armário): não é solução educacional | 25 | R$ 7,5 mi |
| ensino superior, conservatório ou autarquia fora da rede | 204 | R$ 4,6 mi |
| serviço administrativo ou de outra área (contábil, licitação, RH, convênios, engenharia, energia) | 50 | R$ 3,7 mi |
| compra repetida no PNCP (mesma empresa, rede, ano e valor): contada uma vez | 2 | R$ 1,2 mi |
| unidade genérica e objeto sem menção à educação | 12 | R$ 130 mil |
| fornecedor é banco (boleto, cartão, pagamento ou registro errado no PNCP) | 1 | R$ 0,00 |
| sem valor homologado (aberta, sem resultado ou cancelada) | 773 | — |

**Entram nas contas: 1474 linhas de 2023 a 2026, R$ 798,1 mi** (R$ 698,0 mi das prefeituras e R$ 100,1 mi da secretaria estadual).

Valores fora do comum (fora da soma; quase sempre erro de digitação, conferir no link):

| Rede | Ano | Valor publicado | Matrículas | Objeto | Link |
|---|---|---|---|---|---|
| Sirinhaém | 2024 | R$ 44,2 mi | 5.902 | Realização de inscrição no evento Congresso Intermunicipal Pernambucano de Gestão e Inovação Educacional, dest… | https://pncp.gov.br/app/editais/30734711000150/2024/4 |
| Sirinhaém | 2026 | R$ 40,0 mi | 5.902 | CONTRATAÇÃO DA EMPRESA TECH PLAY EDU LTDA PARA PRESTAÇÃO DE SERVIÇOS DE GERENCIAMENTO E GESTÃO DAS MATRICULAS … | https://pncp.gov.br/app/editais/30734711000150/2026/7 |
| Calumbi | 2026 | R$ 5,0 mi | 1.227 | a Contratação de empresa especializada para realização de formação pedagógica continuada e execução de projeto… | https://pncp.gov.br/app/editais/10279107000174/2026/7 |

## 1. Resumo

**Fatos**

- Prefeituras de PE, compras de educação no PNCP: 2023: R$ 23,5 mi (10 redes); 2024: R$ 185,5 mi (70 redes); 2025: R$ 318,0 mi (103 redes); 2026: R$ 170,9 mi (101 redes).
- No que o EduTrilha oferece (formação, material didático, avaliação e questões, plataforma, programa pedagógico): 2023: R$ 14,8 mi; 2024: R$ 171,8 mi; 2025: R$ 247,5 mi; 2026: R$ 134,5 mi.
- Sem disputa (dispensa ou inexigibilidade): 30% do valor nessas categorias.

- VAAR: em 2025, 81 de 185 redes ficaram sem; 71 perderam o VAAR que já recebiam em algum ano de 2024 a 2027; 19 não estão habilitadas para 2027.
- ICMS: 101 redes abaixo da média do estado no índice educacional, R$ 149,9 mi por ano em jogo.
- Preço que o mercado paga no que o EduTrilha oferece: mediana R$ 184,68 por aluno por ano; teto da dispensa R$ 65 mil.

**Leitura 💡**: Recife, Jaboatão dos Guararapes, Petrolina, Caruaru, Ouricuri, Santa Filomena, Itaquitinga, Ipojuca são as redes com mais dinheiro em jogo (seção 6). Os fornecedores presentes em mais redes estão na seção 3.


## 2. Quem compra

### Por esfera e ano

| Esfera | 2023 | 2024 | 2025 | 2026 | Total |
|---|---|---|---|---|---|
| Prefeituras | R$ 23,5 mi | R$ 185,5 mi | R$ 318,0 mi | R$ 170,9 mi | R$ 698,0 mi |
| Secretaria estadual | R$ 24 mil | R$ 33,1 mi | R$ 7,6 mi | R$ 59,4 mi | R$ 100,1 mi |

### As 30 redes que mais compraram (2023–2026)

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 | Total | R$ por aluno/ano (média 2024–26) |
|---|---|---|---|---|---|---|---|
| Cabo de Santo Agostinho | 27.943 | — | — | R$ 59,1 mi | R$ 26,6 mi | R$ 85,7 mi | R$ 1 mil |
| Petrolina | 57.940 | — | R$ 71,0 mi | R$ 5,0 mi | R$ 320 mil | R$ 76,4 mi | R$ 439,27 |
| Recife | 94.975 | — | R$ 33,6 mi | R$ 31,8 mi | R$ 9,6 mi | R$ 75,1 mi | R$ 263,43 |
| Caruaru | 49.146 | — | R$ 18,8 mi | R$ 8,2 mi | R$ 5,7 mi | R$ 32,7 mi | R$ 221,80 |
| Vitória de Santo Antão | 14.503 | — | R$ 5,6 mi | R$ 11,6 mi | R$ 15,0 mi | R$ 32,1 mi | R$ 737,71 |
| Ipojuca | 20.894 | — | R$ 2,4 mi | R$ 14,2 mi | R$ 8,2 mi | R$ 24,7 mi | R$ 394,60 |
| Carpina | 7.903 | — | R$ 2,2 mi | R$ 9,1 mi | R$ 8,4 mi | R$ 19,7 mi | R$ 832,29 |
| São Lourenço da Mata | 12.922 | — | R$ 3,9 mi | R$ 7,6 mi | R$ 7,5 mi | R$ 18,9 mi | R$ 488,53 |
| Palmares | 7.055 | — | R$ 4,1 mi | R$ 11,4 mi | R$ 3,2 mi | R$ 18,7 mi | R$ 883,12 |
| Belo Jardim | 10.536 | R$ 18 mil | R$ 1,3 mi | R$ 10,0 mi | R$ 4,9 mi | R$ 16,2 mi | R$ 512,07 |
| Lagoa Grande | 4.737 | — | — | R$ 13,4 mi | R$ 211 mil | R$ 13,6 mi | R$ 958,52 |
| Araripina | 12.634 | — | R$ 3,7 mi | R$ 9,5 mi | R$ 321 mil | R$ 13,5 mi | R$ 355,13 |
| Buíque | 7.828 | — | R$ 1,8 mi | R$ 9,5 mi | — | R$ 11,3 mi | R$ 482,81 |
| Jaboatão dos Guararapes | 59.481 | R$ 10,2 mi | R$ 771 mil | — | — | R$ 10,9 mi | R$ 4,32 |
| Casinhas | 2.610 | — | R$ 5,5 mi | R$ 3,0 mi | R$ 1,3 mi | R$ 9,9 mi | R$ 1 mil |
| João Alfredo | 4.104 | — | R$ 1,1 mi | R$ 4,9 mi | R$ 3,0 mi | R$ 9,0 mi | R$ 727,44 |
| Paudalho | 8.292 | — | R$ 57 mil | R$ 8,4 mi | R$ 488 mil | R$ 8,9 mi | R$ 359,13 |
| Barreiros | 5.982 | R$ 8,5 mi | — | — | — | R$ 8,5 mi | R$ 0,00 |
| Paulista | 21.106 | — | R$ 25 mil | R$ 823 mil | R$ 7,5 mi | R$ 8,4 mi | R$ 132,49 |
| Lajedo | 7.357 | — | R$ 4,1 mi | R$ 3,4 mi | — | R$ 7,6 mi | R$ 342,53 |
| Orobó | 3.764 | — | R$ 1,7 mi | R$ 4,7 mi | R$ 122 mil | R$ 6,6 mi | R$ 584,38 |
| Limoeiro | 5.737 | — | R$ 1,9 mi | R$ 2,3 mi | R$ 2,3 mi | R$ 6,5 mi | R$ 378,51 |
| Surubim | 6.379 | — | — | R$ 1,5 mi | R$ 4,9 mi | R$ 6,4 mi | R$ 334,55 |
| Pesqueira | 8.104 | — | R$ 43 mil | R$ 5,4 mi | R$ 843 mil | R$ 6,3 mi | R$ 258,40 |
| Caetés | 4.747 | — | R$ 383 mil | R$ 3,6 mi | R$ 2,0 mi | R$ 6,0 mi | R$ 418,90 |
| Escada | 6.704 | — | R$ 57 mil | R$ 5,4 mi | R$ 62 mil | R$ 5,6 mi | R$ 275,99 |
| Arcoverde | 7.172 | — | — | R$ 4,9 mi | R$ 188 mil | R$ 5,0 mi | R$ 234,28 |
| Gravatá | 8.018 | — | R$ 18 mil | R$ 4,6 mi | R$ 287 mil | R$ 4,9 mi | R$ 203,22 |
| Vertente do Lério | 1.639 | R$ 54 mil | R$ 521 mil | R$ 617 mil | R$ 3,5 mi | R$ 4,7 mi | R$ 938,58 |
| Exu | 4.799 | — | — | R$ 2,1 mi | R$ 2,5 mi | R$ 4,6 mi | R$ 320,78 |

55 de 185 redes não têm compra de educação no PNCP de 2023 a 2026 (anexo).

### Secretaria estadual: maiores compras

| Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto |
|---|---|---|---|---|---|
| 2026 | R$ 29,1 mi | programa pedagógico (projetos, kits) | COMPANHIA EDITORA DE PERNAMBUCO | Dispensa | Contratação da empresa Companhia Editora de Pernambuco - CEPE, para a execução do serviço de elaboração de conteúdo inte… |
| 2024 | R$ 25,8 mi | plataforma e conteúdo digital | SAFETEC INFORMATICA LTDA | Pregão - Eletrônico | Registro de Preços para o fornecimento eventual de Licenças da Plataforma Google Workspace for Education Plus, incluindo… |
| 2026 | R$ 16,8 mi | cursos para alunos (profissionalizante, preparatório) | INSTITUTO DE APOIO A FUNDACAO UNIVERSIDADE DE PERNAMBUCO - IAUPE | Dispensa | Contratação de instituição brasileira sem fins lucrativos, visando à execução de serviços de Curso Preparatório do tipo … |
| 2025 | R$ 7,4 mi | cursos para alunos (profissionalizante, preparatório) | INSTITUTO DE APOIO A FUNDACAO UNIVERSIDADE DE PERNAMBUCO - IAUPE | Dispensa | Dispensa de licitação com fundamento no Artigo 75, inciso XV da Lei nº 14.133/21, objetivando a contratação direta de in… |
| 2024 | R$ 7,3 mi | cursos para alunos (profissionalizante, preparatório) | INSTITUTO DE APOIO A FUNDACAO UNIVERSIDADE DE PERNAMBUCO - IAUPE | Dispensa | Contratação direta de instituição de ensino para realização de Curso Preparatório do tipo pré-vestibular, visando o ingr… |
| 2026 | R$ 1,3 mi | material escolar (consumo) | GLOBAL INDUSTRIA E COMERCIO LTDA | Inexigibilidade | Contratação direta da empresa GLOBAL INDUSTRIA E COMERCIO LTDA CNPJ: 13.611.287/00001-38 para o eventual fornecimento de… |
| 2026 | R$ 1,3 mi | material escolar (consumo) | PINHEIROPOLIS TEXTIL LTDA | Inexigibilidade | Eventual fornecimento de MOCHILAS, comprovadamente produzidos no Polo de Confecções do Agreste, com fulcro na Lei n° 18.… |
| 2026 | R$ 1,3 mi | material escolar (consumo) | empresa individual | Inexigibilidade | Credenciamento da empresa JOSÉ DE OLIVEIRA MATOS JÚNIOR, CNPJ nº 03.298.810/0001-96, para o fornecimento de MOCHILAS, co… |
| 2026 | R$ 1,3 mi | material escolar (consumo) | LUCENA EMPREENDIMENTOS LTDA | Inexigibilidade | Contratação direta da empresa LUCENA EMPREENDIMENTOS LTDA CNPJ: 55.119.131/0001-84 para o eventual fornecimento de mochi… |
| 2026 | R$ 1,3 mi | material escolar (consumo) | EIL CONFECCOES LTDA | Inexigibilidade | Contratação direta da empresa EIL CONFECCOES LTDA CNPJ: 61.818.023/0001-00 para o eventual fornecimento de mochilas, vis… |
| 2026 | R$ 1,3 mi | material escolar (consumo) | empresa individual | Inexigibilidade | Contratação da Empresa WALTER TOSCANO DE CARVALHO com fulcro art.79, inc.I da 14.133/2021, para fornecimento MOCHILAS ES… |
| 2026 | R$ 1,3 mi | material escolar (consumo) | EUROMALHAS IMPORTADAS LTDA | Inexigibilidade | Contratação da Empresa EUROMALHAS IMPORTADAS LTDA CNPJ 45.389.900/0001-00 com fund. art.79, inc.I da 14.133/2021, fornec… |

## 3. Quem vende para várias redes (concorrentes)

**Fato**: 809 fornecedores com CNPJ venderam; 165 venderam para 2 redes ou mais. Ordem: número de redes, depois valor. Empresa com nome de pessoa aparece como "empresa individual", sem CNPJ.

| Fornecedor | CNPJ | Redes | Valor | Compras | Anos | O que vende (valor) | Sem disputa | Ata ou adesão | Maiores clientes |
|---|---|---|---|---|---|---|---|---|---|
| ELLOELLA DISTRIBUIDORA LTDA | 53571459000101 | 21 | R$ 4,7 mi | 28 | 2025–2026 | material didático e sistema de ensino R$ 2,7 mi; material escolar (consumo) R$ 1,4 mi; programa pedagógico (projetos, kits) R$ 596 mil | 0% | 12 | Itambé, Pesqueira, Caetés, Jataúba |
| EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA | 46941495000154 | 16 | R$ 23,3 mi | 21 | 2023–2026 | material didático e sistema de ensino R$ 17,3 mi; avaliação, simulado e questões R$ 3,2 mi; programa pedagógico (projetos, kits) R$ 2,9 mi | 3% | 5 | São Lourenço da Mata, Palmares, Barreiros, Aliança |
| GRAFICA FONSECA LTDA | 08513512000163 | 13 | R$ 25,7 mi | 21 | 2024–2026 | material escolar (consumo) R$ 21,4 mi; programa pedagógico (projetos, kits) R$ 2,4 mi; material didático e sistema de ensino R$ 1,8 mi | 10% | 15 | Belo Jardim, Buíque, João Alfredo, Orobó |
| UNICA SANEANTES LTDA | 43392983000161 | 13 | R$ 916 mil | 18 | 2023–2026 | material didático e sistema de ensino R$ 832 mil; material escolar (consumo) R$ 61 mil; programa pedagógico (projetos, kits) R$ 22 mil | 0% | 12 | Tupanatinga, Lagoa dos Gatos, Caetés, Salgueiro |
| empresa individual | — | 12 | R$ 3,6 mi | 24 | 2024–2026 | formação e acompanhamento R$ 2,4 mi; software de gestão escolar R$ 848 mil; avaliação, simulado e questões R$ 264 mil | 60% | 3 | Vertente do Lério, João Alfredo, Bom Jardim, Lagoa de Itaenga |
| RPS DISTRIBUIDORA DE PRODUTOS LIMITADA | 02889655000198 | 12 | R$ 126 mil | 12 | 2025–2026 | programa pedagógico (projetos, kits) R$ 77 mil; material didático e sistema de ensino R$ 49 mil | 0% | 8 | Lagoa dos Gatos, Pedra, Aliança, Glória do Goitá |
| PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | 01146871000180 | 11 | R$ 45,7 mi | 15 | 2024–2026 | programa pedagógico (projetos, kits) R$ 22,9 mi; material didático e sistema de ensino R$ 22,8 mi | 46% | 2 | Cabo de Santo Agostinho, Vitória de Santo Antão, Carpina, Escada |
| M3. BUSINESS GROUP LTDA | 54494740000150 | 11 | R$ 139 mil | 11 | 2025–2026 | material didático e sistema de ensino R$ 104 mil; programa pedagógico (projetos, kits) R$ 35 mil | 0% | 8 | Inajá, São Caitano, Venturosa, Altinho |
| EDITORA LUME LTDA | 37569205000100 | 10 | R$ 20,6 mi | 12 | 2024–2026 | material didático e sistema de ensino R$ 18,7 mi; programa pedagógico (projetos, kits) R$ 1,9 mi | 49% | 5 | Vitória de Santo Antão, Lajedo, Palmares, Cumaru |
| COONSULT COOPERATIVA DE TRABALHO EM CONSULTORIA E SERVIÇOS TECNICOS | 07878284000162 | 10 | R$ 5,2 mi | 12 | 2024–2026 | formação e acompanhamento R$ 4,5 mi; programa pedagógico (projetos, kits) R$ 607 mil; cursos para alunos (profissionalizante, preparatório) R$ 52 mil | 82% | 0 | Machados, Vitória de Santo Antão, Vertente do Lério, Lagoa do Carro |
| PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | 13344238000186 | 9 | R$ 13,2 mi | 14 | 2024–2026 | material didático e sistema de ensino R$ 10,2 mi; programa pedagógico (projetos, kits) R$ 1,6 mi; avaliação, simulado e questões R$ 1,4 mi | 40% | 0 | Paulista, Arcoverde, Palmares, Carpina |
| EDITORA TRATO LTDA | 39954004000144 | 9 | R$ 8,0 mi | 14 | 2024–2026 | material didático e sistema de ensino R$ 5,2 mi; programa pedagógico (projetos, kits) R$ 2,9 mi | 22% | 9 | Palmares, Cachoeirinha, Mirandiba, Panelas |
| MARKET - COMERCIO DE MERCADORIAS EM GERAL LTDA | 24486986000209 | 9 | R$ 1,0 mi | 10 | 2024–2026 | programa pedagógico (projetos, kits) R$ 541 mil; material escolar (consumo) R$ 472 mil; material didático e sistema de ensino R$ 17 mil | 0% | 8 | Araripina, Cabo de Santo Agostinho, Exu, Lagoa dos Gatos |
| DAGEAL - COMÉRCIO DE MATERIAL DE ESCRITÓRIO LTDA | 07245458000150 | 9 | R$ 358 mil | 9 | 2024–2026 | material didático e sistema de ensino R$ 355 mil; programa pedagógico (projetos, kits) R$ 2 mil | 0% | 6 | Inajá, Tupanatinga, Canhotinho, Itambé |
| DISTRIBUIDORA DE PRODUTOS AGRESTE MERIDIONAL LTDA | 40876269000150 | 8 | R$ 1,7 mi | 10 | 2026–2026 | programa pedagógico (projetos, kits) R$ 1,0 mi; material didático e sistema de ensino R$ 375 mil; formação e acompanhamento R$ 243 mil | 0% | 7 | Caetés, Salgueiro, Caruaru, Itambé |
| DIONAL DISTRIBUIDORA DE PRODUTOS LTDA | 40061199000182 | 8 | R$ 815 mil | 10 | 2024–2024 | material didático e sistema de ensino R$ 538 mil; programa pedagógico (projetos, kits) R$ 277 mil | 0% | 8 | Catende, Brejo da Madre de Deus, Caetés, São Lourenço da Mata |
| empresa individual | — | 8 | R$ 693 mil | 9 | 2024–2025 | material didático e sistema de ensino R$ 676 mil; material escolar (consumo) R$ 17 mil | 0% | 6 | Canhotinho, Aliança, São Caitano, Gameleira |
| ZL COMERCIO LTDA - ME | 05946524000193 | 7 | R$ 1,9 mi | 8 | 2024–2025 | material escolar (consumo) R$ 1,8 mi; material didático e sistema de ensino R$ 104 mil | 0% | 5 | Santa Cruz do Capibaribe, Pesqueira, Jataúba, Bonito |
| CONSULTARE ATACADISTA DE LIVROS E SERVICOS LTDA | 32247622000105 | 6 | R$ 5,7 mi | 6 | 2024–2026 | material didático e sistema de ensino R$ 3,3 mi; programa pedagógico (projetos, kits) R$ 2,5 mi | 0% | 2 | Buíque, Paudalho, Gameleira, Catende |
| PLENO CONSULTORIA E PROJETOS LTDA | 08760771000199 | 6 | R$ 2,7 mi | 7 | 2024–2026 | formação e acompanhamento R$ 2,7 mi | 100% | 0 | Ipojuca, Vertentes, Sirinhaém, Rio Formoso |
| COGTECH TECNOLOGIAS E SERVICOS EDUCACIONAIS LTDA | 28895254000134 | 6 | R$ 1,9 mi | 10 | 2024–2026 | software de gestão escolar R$ 978 mil; formação e acompanhamento R$ 880 mil | 53% | 1 | Belo Jardim, Inajá, Sanharó, Machados |
| empresa individual | — | 6 | R$ 1,8 mi | 9 | 2025–2026 | formação e acompanhamento R$ 1,1 mi; material didático e sistema de ensino R$ 553 mil; programa pedagógico (projetos, kits) R$ 69 mil | 69% | 0 | Gameleira, Ipojuca, Buenos Aires, Glória do Goitá |
| SAPIENS DISTRIBUIDORA E DISSEMINADORA DE CULTURA EIRELI | 10709003000152 | 5 | R$ 10,6 mi | 6 | 2025–2026 | programa pedagógico (projetos, kits) R$ 4,6 mi; avaliação, simulado e questões R$ 4,3 mi; material didático e sistema de ensino R$ 1,7 mi | 14% | 0 | Vitória de Santo Antão, Paudalho, Glória do Goitá, Lajedo |
| empresa individual | — | 5 | R$ 4,9 mi | 7 | 2024–2026 | formação e acompanhamento R$ 4,9 mi; programa pedagógico (projetos, kits) R$ 49 mil | 100% | 0 | Gravatá, Palmares, João Alfredo, Glória do Goitá |
| SERVIÇO NACIONAL DE APRENDIZAGEM COMERCIAL DEPARTAMENTO REGIONAL DE PERNAMBUCO | 03485324000155 | 5 | R$ 2,4 mi | 8 | 2025–2026 | cursos para alunos (profissionalizante, preparatório) R$ 2,2 mi; formação e acompanhamento R$ 190 mil | 100% | 0 | Recife, Altinho, Secretaria estadual, Caruaru |
| SOUZA DISTRIBUIDORA LTDA | 57217661000190 | 5 | R$ 2,2 mi | 6 | 2025–2026 | material escolar (consumo) R$ 1,6 mi; material didático e sistema de ensino R$ 580 mil; robótica e equipamento R$ 28 mil | 0% | 5 | Lajedo, Tupanatinga, Canhotinho, Quipapá |
| MASTER DISTRIBUIDORA DE PRODUTOS LTDA | 17238558000102 | 5 | R$ 1,5 mi | 6 | 2024–2026 | material didático e sistema de ensino R$ 845 mil; programa pedagógico (projetos, kits) R$ 651 mil; material escolar (consumo) R$ 162,96 | 0% | 4 | Saloá, Itaíba, São Caitano, Altinho |
| SISTEMAS INTELIGENTES EM CONTROLE & AUTOMACAO LTDA | 57798416000114 | 5 | R$ 1,4 mi | 7 | 2025–2026 | software de gestão escolar R$ 806 mil; formação e acompanhamento R$ 520 mil; avaliação, simulado e questões R$ 60 mil | 47% | 0 | Bom Jardim, São José do Belmonte, Exu, Lagoa de Itaenga |
| empresa individual | — | 5 | R$ 435 mil | 5 | 2025–2026 | software de gestão escolar R$ 225 mil; programa pedagógico (projetos, kits) R$ 210 mil | 52% | 0 | Buíque, Altinho, São Caitano, Frei Miguelinho |
| BJ SERVICOS E PARTICIPACOES LTDA | 15316424000137 | 5 | R$ 294 mil | 5 | 2025–2026 | robótica e equipamento R$ 127 mil; material didático e sistema de ensino R$ 90 mil; programa pedagógico (projetos, kits) R$ 76 mil | 0% | 4 | Canhotinho, Cachoeirinha, Timbaúba, Itambé |
| empresa individual | — | 5 | R$ 209 mil | 5 | 2025–2026 | programa pedagógico (projetos, kits) R$ 101 mil; formação e acompanhamento R$ 62 mil; material didático e sistema de ensino R$ 46 mil | 100% | 0 | Gameleira, São Bento do Una, Limoeiro, Casinhas |
| MAXCON CONSTRUÇÕES COMERCIO E SERVIÇOS LTDA | 36401890000190 | 5 | R$ 119 mil | 5 | 2025–2026 | material didático e sistema de ensino R$ 95 mil; material escolar (consumo) R$ 24 mil | 0% | 4 | Aliança, Altinho, Lagoa dos Gatos, Bonito |
| empresa individual | — | 5 | R$ 50 mil | 5 | 2023–2026 | material didático e sistema de ensino R$ 34 mil; material escolar (consumo) R$ 12 mil; programa pedagógico (projetos, kits) R$ 5 mil | 0% | 1 | Jupi, Lagoa dos Gatos, Gameleira, Ingazeira |
| ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA | 43866048000190 | 4 | R$ 47,2 mi | 7 | 2024–2026 | material didático e sistema de ensino R$ 30,9 mi; avaliação, simulado e questões R$ 14,0 mi; plataforma e conteúdo digital R$ 2,3 mi | 5% | 2 | Cabo de Santo Agostinho, Caruaru, Recife, Camaragibe |
| IPESPE INST DE PESQUISAS SOCIAIS POLITICAS E ECONOMICAS | 11849437000110 | 4 | R$ 5,8 mi | 5 | 2025–2025 | plataforma e conteúdo digital R$ 5,1 mi; formação e acompanhamento R$ 729 mil | 100% | 0 | Cabo de Santo Agostinho, Toritama, Tabira, Afogados da Ingazeira |
| FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MÓVEIS LTDA | 30531122000175 | 4 | R$ 4,8 mi | 5 | 2024–2026 | programa pedagógico (projetos, kits) R$ 4,1 mi; material didático e sistema de ensino R$ 723 mil | 59% | 1 | Jurema, Casinhas, Vitória de Santo Antão, Lagoa de Itaenga |
| BRINKBI EQUIPAMENTOS E SERVIÇOS LTDA | 58078200000147 | 4 | R$ 3,6 mi | 4 | 2025–2026 | material escolar (consumo) R$ 2,2 mi; programa pedagógico (projetos, kits) R$ 1,3 mi; material didático e sistema de ensino R$ 77 mil | 0% | 3 | Abreu e Lima, Araripina, Lagoa do Carro, Floresta |
| PRONAI COMÉRCIO DE LIVROS LTDA | 10748147000118 | 4 | R$ 1,5 mi | 5 | 2023–2026 | programa pedagógico (projetos, kits) R$ 1,5 mi | 11% | 1 | Cabo de Santo Agostinho, Toritama, Feira Nova, Gravatá |
| FIXAR EDITORA LTDA | 59744645000181 | 4 | R$ 1,2 mi | 4 | 2025–2026 | material didático e sistema de ensino R$ 799 mil; software de gestão escolar R$ 231 mil; plataforma e conteúdo digital R$ 161 mil | 100% | 0 | Tabira, Itapetim, Tuparetama, São José do Egito |
| CDC TECNOLOGIA LTDA | 17032974000150 | 4 | R$ 1,1 mi | 4 | 2025–2026 | software de gestão escolar R$ 1,1 mi | 57% | 0 | Cabo de Santo Agostinho, Ribeirão, Lagoa Grande, Solidão |
| VGM DISTRIBUIDORA LTDA | 58211477000104 | 4 | R$ 1,1 mi | 4 | 2026–2026 | material didático e sistema de ensino R$ 713 mil; programa pedagógico (projetos, kits) R$ 381 mil | 0% | 2 | Capoeiras, Mirandiba, Inajá, Caetés |
| MAXIMUS COMERCIO LTDA | 41434548000127 | 4 | R$ 817 mil | 4 | 2024–2026 | material escolar (consumo) R$ 773 mil; material didático e sistema de ensino R$ 44 mil | 0% | 3 | Sanharó, Casinhas, Timbaúba, Chã Grande |
| SOUZA GRAFICA E TEXTIL LTDA | 12223623000102 | 4 | R$ 394 mil | 4 | 2025–2026 | material didático e sistema de ensino R$ 394 mil | 0% | 3 | Aliança, Gameleira, São Caitano, Bonito |
| IRINEU E BARROS LTDA | 14666791000106 | 4 | R$ 280 mil | 4 | 2025–2026 | formação e acompanhamento R$ 210 mil; programa pedagógico (projetos, kits) R$ 70 mil | 100% | 0 | Surubim, Pesqueira, Caetés, Casinhas |
| FERREIRA SOTER - TREINAMENTO E DESENVOLVIMENTO PROFISSIONAL | 47630228000129 | 4 | R$ 184 mil | 4 | 2025–2026 | formação e acompanhamento R$ 175 mil; software de gestão escolar R$ 9 mil | 100% | 0 | Chã Grande, Frei Miguelinho, Tacaimbó, Jataúba |

### Os maiores por tipo de solução (concorrência direta do EduTrilha)

**formação e acompanhamento** (R$ 57,8 mi; os 3 maiores têm 29%): FUNDAÇÃO GETULIO VARGAS R$ 7,2 mi (1 rede: Recife); empresa individual R$ 4,9 mi (4 redes: Glória do Goitá, Gravatá, João Alfredo…); COONSULT COOPERATIVA DE TRABALHO EM CONSULTORIA E SERVIÇOS TECNICOS R$ 4,5 mi (8 redes: Buenos Aires, Lagoa do Carro, Machados…); INSTITUTO BRASILEIRO PRO-CIDADANIA R$ 3,8 mi (3 redes: Belo Jardim, Cabo de Santo Agostinho, Recife); INSTITUTO DE APOIO A FUNDACAO UNIVERSIDADE DE PERNAMBUCO - IAUPE R$ 2,8 mi (2 redes: Carpina, Limoeiro); PLENO CONSULTORIA E PROJETOS LTDA R$ 2,7 mi (6 redes: Gameleira, Ipojuca, Rio Formoso…); INSTITUTO BRASILEIRO DE GESTÃO POR RESULTADOS LTDA - EPP R$ 2,5 mi (1 rede: Caetés); empresa individual R$ 2,4 mi (7 redes: Bom Jardim, Frei Miguelinho, João Alfredo…).

**material didático e sistema de ensino** (R$ 280,4 mi; os 3 maiores têm 34%): APRENDER MAIS DISTRIBUIDORA DE LIVROS LTDA R$ 41,3 mi (1 rede: Petrolina); ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA R$ 30,9 mi (2 redes: Cabo de Santo Agostinho, Recife); PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA R$ 22,8 mi (5 redes: Buíque, Cabo de Santo Agostinho, Casinhas…); EDITORA LUME LTDA R$ 18,7 mi (7 redes: Afogados da Ingazeira, Cumaru, Lajedo…); EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA R$ 17,3 mi (10 redes: Aliança, Feira Nova, Ferreiros…); MULTIPLUS EMPREENDIMENTOS EDUCATIVOS EIRELI R$ 14,4 mi (1 rede: Petrolina); PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA R$ 10,2 mi (8 redes: Arcoverde, Carpina, Casinhas…); FUTURA SOLUCOES EDUCACIONAIS LTDA R$ 7,1 mi (2 redes: Feira Nova, Petrolina).

**avaliação, simulado e questões** (R$ 52,2 mi; os 3 maiores têm 70%): FUNDACAO CENTRO DE POLITICAS PUBLICAS E AVALIACAO DA EDUCACAO - FUNDACAO CAED R$ 15,8 mi (1 rede: Recife); ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA R$ 14,0 mi (1 rede: Caruaru); PROTECNUS REPRESENTACOES E DISTRIBUICAO DE PRODUTOS E SERVICOS EDUCACIONAIS, CONSULTORIA E TECNOLOGIA LTDA R$ 6,6 mi (1 rede: Ipojuca); SAPIENS DISTRIBUIDORA E DISSEMINADORA DE CULTURA EIRELI R$ 4,3 mi (2 redes: Glória do Goitá, Paudalho); EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA R$ 3,2 mi (3 redes: Carpina, Paudalho, Santa Cruz do Capibaribe); EDITORA E DISTRIBUIDORA DIVERTOTECA LTDA R$ 2,8 mi (2 redes: Gravatá, Itapetim); PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA R$ 1,4 mi (1 rede: Vertente do Lério); INSTITUTO QUALIDADE NO ENSINO R$ 1,3 mi (1 rede: Belo Jardim).

**plataforma e conteúdo digital** (R$ 58,2 mi; os 3 maiores têm 66%): SAFETEC INFORMATICA LTDA R$ 25,8 mi (1 rede: Secretaria estadual); SEJA + EDUCACAO E CULTURA LTDA R$ 7,3 mi (1 rede: Vitória de Santo Antão); IPESPE INST DE PESQUISAS SOCIAIS POLITICAS E ECONOMICAS R$ 5,1 mi (2 redes: Cabo de Santo Agostinho, Toritama); CAHAM INOVACAO E TECNOLOGIA PARA EDUCACAO E SERVICOS LTDA R$ 3,0 mi (1 rede: Araripina); GRUPO MULTI S.A R$ 2,7 mi (1 rede: Cabo de Santo Agostinho); ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA R$ 2,3 mi (1 rede: Camaragibe); ADONAI SOLUCOES EDUCACIONAIS LTDA R$ 1,8 mi (1 rede: Araripina); VAGGON ACELERADORA PROFISSIONAL LTDA R$ 1,5 mi (1 rede: Ipojuca).

**programa pedagógico (projetos, kits)** (R$ 175,2 mi; os 3 maiores têm 44%): COMPANHIA EDITORA DE PERNAMBUCO R$ 29,1 mi (1 rede: Secretaria estadual); MASTER INDUSTRIA E COMERCIO LTDA R$ 24,6 mi (1 rede: Recife); PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA R$ 22,9 mi (6 redes: Carpina, Frei Miguelinho, Orobó…); CURTY CARVALHAL COMERCIO E SERVICOS LTDA R$ 12,3 mi (1 rede: Cabo de Santo Agostinho); BRINK MOBIL EQUIP. EDUCACIONAIS LTDA - FILIAL MS R$ 7,0 mi (1 rede: Jaboatão dos Guararapes); LIMA & MEDEIROS PROMOCOES DE VENDAS LTDA - ME R$ 5,3 mi (2 redes: Ipojuca, Itambé); SAPIENS DISTRIBUIDORA E DISSEMINADORA DE CULTURA EIRELI R$ 4,6 mi (1 rede: Vitória de Santo Antão); FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MÓVEIS LTDA R$ 4,1 mi (4 redes: Casinhas, Jurema, Lagoa de Itaenga…).

## 4. O que se vende

### Por tipo de solução e ano (prefeituras)

| Tipo (em negrito: o EduTrilha oferece) | 2023 | 2024 | 2025 | 2026 | 2026 contra 2024 | Redes que compraram em 2025–26 | R$ por aluno em 2025 (mediana de quem comprou) | Sem disputa |
|---|---|---|---|---|---|---|---|---|
| **material didático e sistema de ensino** | R$ 2,9 mi | R$ 108,8 mi | R$ 110,6 mi | R$ 58,0 mi | -47% | 72 | R$ 214,34 | 14% |
| **programa pedagógico (projetos, kits)** | R$ 11,8 mi | R$ 31,7 mi | R$ 63,7 mi | R$ 39,0 mi | +23% | 73 | R$ 92,84 | 29% |
| material escolar (consumo) | R$ 3,6 mi | R$ 11,8 mi | R$ 34,7 mi | R$ 8,1 mi | -31% | 41 | R$ 155,39 | 5% |
| **formação e acompanhamento** | R$ 86 mil | R$ 7,0 mi | R$ 29,4 mi | R$ 21,1 mi | +203% | 65 | R$ 64,00 | 85% |
| **avaliação, simulado e questões** | R$ 0,00 | R$ 22,8 mi | R$ 25,5 mi | R$ 3,8 mi | -83% | 17 | R$ 109,58 | 37% |
| software de gestão escolar | R$ 5,1 mi | R$ 638 mil | R$ 22,8 mi | R$ 22,2 mi | +3376% | 54 | R$ 25,08 | 21% |
| **plataforma e conteúdo digital** | R$ 0,00 | R$ 1,5 mi | R$ 18,3 mi | R$ 12,5 mi | +757% | 25 | R$ 88,82 | 70% |
| robótica e equipamento | R$ 0,00 | R$ 1,3 mi | R$ 10,8 mi | R$ 805 mil | -36% | 13 | R$ 125,91 | 3% |
| cursos para alunos (profissionalizante, preparatório) | R$ 0,00 | R$ 83 mil | R$ 2,3 mi | R$ 5,3 mi | +6283% | 3 | R$ 19,14 | 31% |

### Os 20 maiores contratos (prefeituras e estado)

| Rede | Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|---|
| Secretaria estadual | 2026 | R$ 29,1 mi | programa pedagógico (projetos, kits) | COMPANHIA EDITORA DE PERNAMBUCO | Dispensa | Contratação da empresa Companhia Editora de Pernambuco - CEPE, para a execução do serviço de elaboração de conteúdo intelectual, edição e im… | https://pncp.gov.br/app/editais/10572022000180/2026/171 |
| Secretaria estadual | 2024 | R$ 25,8 mi | plataforma e conteúdo digital | SAFETEC INFORMATICA LTDA | Pregão - Eletrônico | Registro de Preços para o fornecimento eventual de Licenças da Plataforma Google Workspace for Education Plus, incluindo serviços de suporte… | https://pncp.gov.br/app/editais/10572022000180/2024/766 |
| Recife | 2024 | R$ 24,6 mi | programa pedagógico (projetos, kits) | MASTER INDUSTRIA E COMERCIO LTDA | Pregão - Eletrônico | KIT ESCOLAR DO ALUNO | https://pncp.gov.br/app/editais/10565000000192/2024/745 |
| Petrolina | 2024 | R$ 24,0 mi | material didático e sistema de ensino | APRENDER MAIS DISTRIBUIDORA DE LIVROS LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - AQUISIÇÃO DE LIVROS DIDÁTICOS, para os estudantes e professores da Educação Infantil e do Ensino Fundamental … | https://pncp.gov.br/app/editais/10358190000177/2024/290 |
| Petrolina | 2024 | R$ 17,3 mi | material didático e sistema de ensino | APRENDER MAIS DISTRIBUIDORA DE LIVROS LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - Constitui objeto da presente licitação a contratação de empresa para a aquisição de MATERIAL DIDÁTICO COMPLEM… | https://pncp.gov.br/app/editais/10358190000177/2024/12 |
| Secretaria estadual | 2026 | R$ 16,8 mi | cursos para alunos (profissionalizante, preparatório) | INSTITUTO DE APOIO A FUNDACAO UNIVERSIDADE DE PERNAMBUCO - IAUPE | Dispensa | Contratação de instituição brasileira sem fins lucrativos, visando à execução de serviços de Curso Preparatório do tipo Pré-vestibular, dest… | https://pncp.gov.br/app/editais/10572022000180/2026/306 |
| Caruaru | 2024 | R$ 14,0 mi | avaliação, simulado e questões | ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA | Pregão - Eletrônico | Registro de Preços visando eventual Contratação de empresa visando a aquisição de material bibliográfico acompanhado de assessoria, formação… | https://pncp.gov.br/app/editais/10091536000113/2024/33 |
| Cabo de Santo Agostinho | 2025 | R$ 12,3 mi | programa pedagógico (projetos, kits) | CURTY CARVALHAL COMERCIO E SERVICOS LTDA | Inexigibilidade | Adesão de Ata de Registro de Preços Nº06/2024 do CONSÓRCIO INTERMUNICIPAL DO SERTÃO DE ALAGOAS-CONISA, para Aquisição de Kit Escolar de uso … | https://pncp.gov.br/app/editais/11294402000162/2025/172 |
| Cabo de Santo Agostinho | 2025 | R$ 11,2 mi | material didático e sistema de ensino | ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA | Pregão - Eletrônico | Registro de Preços para futura e eventual contratação de empresa especializada no fornecimento de materiais didáticos destinados ao Ensino F… | https://pncp.gov.br/app/editais/11294402000162/2025/243 |
| Cabo de Santo Agostinho | 2026 | R$ 10,3 mi | software de gestão escolar | CONSUMA COMERCIAL LTDA | Pregão - Eletrônico | Registro de preço para prestação de serviços de Hospedagem em Servidor dedicado (Pure On-Premises) com Sistema de Gestão contemplando uma so… | https://pncp.gov.br/app/editais/11294402000162/2026/54 |
| Cabo de Santo Agostinho | 2026 | R$ 9,7 mi | material didático e sistema de ensino | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | Pregão - Eletrônico | Contratação de empresa especializada para o fornecimento de materiais lúdico-pedagógicos , com a finalidade de suprir a necessidade de recur… | https://pncp.gov.br/app/editais/11294402000162/2026/78 |
| Cabo de Santo Agostinho | 2025 | R$ 9,7 mi | material didático e sistema de ensino | ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA | Pregão - Eletrônico | Contratação de empresa especializada em fornecimento de materiais didáticos para o Ensino Fundamental (anos iniciais e finais – 1º ao 9º ano… | https://pncp.gov.br/app/editais/11294402000162/2025/60 |
| Recife | 2024 | R$ 8,4 mi | avaliação, simulado e questões | FUNDACAO CENTRO DE POLITICAS PUBLICAS E AVALIACAO DA EDUCACAO - FUNDACAO CAED | Dispensa | CONTRATAÇÃO DE INSTITUIÇÃO ESPECIALIZADA PARA A REALIZAÇÃO DO PLANEJAMENTO, DESENVOLVIMENTO, APLICAÇÃO, ANÁLISE ESTATÍSTICA E DISSEMINAÇÃO D… | https://pncp.gov.br/app/editais/10565000000192/2024/881 |
| Petrolina | 2024 | R$ 7,6 mi | material didático e sistema de ensino | MULTIPLUS EMPREENDIMENTOS EDUCATIVOS EIRELI | Pregão - Eletrônico | [Portal de Compras Públicas] - Constitui objeto da presente licitação a contratação de empresa para a aquisição de MATERIAL DIDÁTICO COMPLEM… | https://pncp.gov.br/app/editais/10358190000177/2024/12 |
| Recife | 2025 | R$ 7,5 mi | avaliação, simulado e questões | FUNDACAO CENTRO DE POLITICAS PUBLICAS E AVALIACAO DA EDUCACAO - FUNDACAO CAED | Dispensa | DISPENSADE LICITAÇÃO Nº 04/2025, VISANDO À CONTRATAÇÃO DE INSTITUIÇÃO ESPECIALIZADA PARA A REALIZAÇÃO DOPLANEJAMENTO, DESENVOLVIMENTO, APLIC… | https://pncp.gov.br/app/editais/10565000000192/2025/1187 |
| Secretaria estadual | 2025 | R$ 7,4 mi | cursos para alunos (profissionalizante, preparatório) | INSTITUTO DE APOIO A FUNDACAO UNIVERSIDADE DE PERNAMBUCO - IAUPE | Dispensa | Dispensa de licitação com fundamento no Artigo 75, inciso XV da Lei nº 14.133/21, objetivando a contratação direta de instituição de ensino … | https://pncp.gov.br/app/editais/10572022000180/2025/753 |
| Secretaria estadual | 2024 | R$ 7,3 mi | cursos para alunos (profissionalizante, preparatório) | INSTITUTO DE APOIO A FUNDACAO UNIVERSIDADE DE PERNAMBUCO - IAUPE | Dispensa | Contratação direta de instituição de ensino para realização de Curso Preparatório do tipo pré-vestibular, visando o ingresso em Cursos de Gr… | https://pncp.gov.br/app/editais/10572022000180/2024/200 |
| Vitória de Santo Antão | 2026 | R$ 7,3 mi | plataforma e conteúdo digital | SEJA + EDUCAÇÃO E CULTURA LTDA | Dispensa | O presente estudo tem como objeto detalhar os requisitos e condições necessárias para garantir a execução adequada do serviço executados pel… | https://pncp.gov.br/app/editais/11049855000123/2026/51 |
| Recife | 2025 | R$ 7,2 mi | formação e acompanhamento | FUNDAÇÃO GETULIO VARGAS | Dispensa | PRESTAÇÃO DOS SERVIÇOS DE CONSULTORIA TÉCNICA PARA ELABORAÇÃO DE ESTUDOS, DIAGNÓSTICOS E PRESTAÇÃO DE ASSESSORIA ESPECIALIZADA NO DESENVOLVI… | https://pncp.gov.br/app/editais/10565000000192/2025/771 |
| Jaboatão dos Guararapes | 2023 | R$ 7,0 mi | programa pedagógico (projetos, kits) | BRINK MOBIL EQUIP. EDUCACIONAIS LTDA - FILIAL MS | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA FUTURA E EVENTUAL AQUISIÇÃO DE KIT ESCOLAR PARA OS ALUNOS DA EDUCAÇÃO INFANTIL, ENSINO FUNDAMENTAL ANOS INICIAIS, AN… | https://pncp.gov.br/app/editais/10377679000196/2023/66 |

### Preço unitário por produto (itens das compras que entraram)

Produto lido na descrição de cada item (papelaria, buffet, equipamento e aluguel ficam fora). Quartis do preço unitário homologado: 25% pagaram até o primeiro número, metade até o do meio, 75% até o último. Só combinações com 5 itens ou mais.

| Produto | Unidade | Itens | Redes | Preço unitário (25% / mediana / 75%) | Exemplo perto da mediana |
|---|---|---|---|---|---|
| banco de questões, simulado e avaliação | kit | 79 | 6 | R$ 224,35 / R$ 315,07 / R$ 413,90 | SAEB EM FOCO - KIT DO ALUNO – 1º ANO - Conjunto formado pelos livros d |
| banco de questões, simulado e avaliação | unidade | 78 | 10 | R$ 2,50 / R$ 17,00 / R$ 210,00 | Coleção para trabalhar o Reforço Brasil 1 Ano, Língua Portuguesa, com  |
| formação de professores | unidade | 30 | 20 | R$ 11 mil / R$ 33 mil / R$ 338 mil | Contratação de empresa especializada para organização, planejamento, c |
| formação de professores | hora | 21 | 6 | R$ 300,00 / R$ 339,20 / R$ 2 mil | Profissionais graduados com experiência na área educacional, tendo des |
| formação de professores | mês | 9 | 5 | R$ 7 mil / R$ 14 mil / R$ 28 mil | Assessoria e consultoria em gestão educacional, em planejamento estrat |
| kit pedagógico do aluno | kit | 7 | 5 | R$ 545,00 / R$ 7 mil / R$ 7 mil | Kit Educação Inclusiva, composto por: 11 (onze) manuais didáticos, con |
| kit pedagógico do aluno | unidade | 6 | 3 | R$ 2,31 / R$ 64 mil / R$ 155 mil | Material Pedagógico caracteristicas adicionais: para modelagem, imagin |
| livro didático, apostila e sistema de ensino | unidade | 392 | 26 | R$ 125,00 / R$ 184,99 / R$ 409,30 | Livro didático |
| livro didático, apostila e sistema de ensino | kit | 74 | 11 | R$ 207,98 / R$ 250,00 / R$ 445,81 | METODOLOGIA OPEE – KIT DO ALUNO – 6º ANO: Material didático estruturad |
| livro paradidático e literatura | unidade | 411 | 51 | R$ 27,92 / R$ 70,00 / R$ 180,00 | Testes Psicológicos aplicação: 4 a 21 anos, componente 1: livro, escol |
| livro paradidático e literatura | kit | 85 | 12 | R$ 229,39 / R$ 379,00 / R$ 475,35 | Leio, Escrevo e Calculo - Língua Portuguesa 1º Ano - Aprova  . Organiz |
| plataforma e licença digital | unidade | 44 | 22 | R$ 30,00 / R$ 421,65 / R$ 9 mil | Material Para aluno Educação Infantil  Faixa  etária 3 Anos   nível    |
| plataforma e licença digital | mês | 12 | 11 | R$ 2 mil / R$ 8 mil / R$ 19 mil | PLATAFORMA DIGITAL. CONFORME TODAS AS ESPECIFCAÇÕES CONSTANTES NO TERM |
| plataforma e licença digital | kit | 5 | 2 | R$ 256,00 / R$ 256,00 / R$ 426,50 | COLEÇÃO PROSINHA - Material Para aluno Educação Infantil Faixa etária  |

### Compras de 2026 sem resultado publicado (possível janela)

**Fato**: 149 compras de 2026 nas categorias do EduTrilha estão no PNCP sem fornecedor nem valor homologado, R$ 192,9 mi estimados. Podem estar em andamento, desertas ou só sem atualização: conferir no link.

| Rede | Publicada | Estimado | Tipo | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|
| Secretaria estadual | 2026-12-11 | R$ 33,2 mi | avaliação, simulado e questões | Dispensa | Contratação de Instituição Especializada através de Dispensa de licitação para a execução de serviços de avaliação exter… | https://pncp.gov.br/app/editais/10572022000180/2026/818 |
| Secretaria estadual | 2026-03-31 | R$ 29,1 mi | programa pedagógico (projetos, kits) | Dispensa | Contração da empresa Companhia Editora de Pernambuco - CEPE para a execução do serviço de elaboração de conteúdo intelec… | https://pncp.gov.br/app/editais/10572022000180/2026/151 |
| Santa Maria da Boa Vista | 2026-04-07 | R$ 10,8 mi | material didático e sistema de ensino | Pregão - Eletrônico | Registro de Preço para futura e eventual aquisição de livros e materiais didático-pedagógicos destinados ao atendimento … | https://pncp.gov.br/app/editais/30382029000146/2026/14 |
| Águas Belas | 2026-09-25 | R$ 6,9 mi | plataforma e conteúdo digital | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA FUTURA E EVENTUAL CONTRATAÇÃO DE EMPRESA ESPECIALIZADA NO FORNECIMENTO E NA IMPLANTAÇÃO DE SOLUÇ… | https://pncp.gov.br/app/editais/11286341000191/2026/43 |
| Jataúba | 2026-11-24 | R$ 6,8 mi | formação e acompanhamento | Pregão - Eletrônico | [Portal de Compras Públicas] - REGISTRO DE PREÇOS PARA CONTRATAÇÃO DE EMPRESA ESPECIALIZADA NA PRESTAÇÃO DE SERVIÇOS DE … | https://pncp.gov.br/app/editais/10091544000160/2026/67 |
| Ipojuca | 2026-12-22 | R$ 6,7 mi | avaliação, simulado e questões | Pregão - Eletrônico | Contratação de solução educacional integrada composta por material de apoio pedagógico complementar (impresso e digital)… | https://pncp.gov.br/app/editais/11294386000108/2026/243 |
| São Lourenço da Mata | 2026-11-18 | R$ 6,4 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | O REGISTRO DE PREÇOS PARA A CONTRATAÇÃO DESTINADA AO FORNECIMENTO DOS COMPONENTES DOS KITS PEDAGÓGICOS, MONTAGEM, PERSON… | https://pncp.gov.br/app/editais/11251832000105/2026/139 |
| Petrolina | 2026-12-03 | R$ 5,9 mi | programa pedagógico (projetos, kits) | Inexigibilidade | [Portal de Compras Públicas] - objeto do presente CONTRATO, o fornecimento de materiais de apoio e uso contínuo, destina… | https://pncp.gov.br/app/editais/10358190000177/2026/402 |
| Santa Cruz do Capibaribe | 2026-10-16 | R$ 4,0 mi | material didático e sistema de ensino | Pregão - Eletrônico | Registro de Preços para aquisição parcelada de KITS ESCOLARES 2027, compostos por materiais didático-pedagógicos, materi… | https://pncp.gov.br/app/editais/10091569000163/2026/110 |
| Bom Jardim | 2026-12-03 | R$ 3,4 mi | material didático e sistema de ensino | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA EVENTUAL E FUTURA AQUISIÇÃO DE MATERIAIS/LIVROS FÍSICOS DIDÁTICOS, PARADIDÁTICOS E LITERÁRIOS E … | https://pncp.gov.br/app/editais/30391653000100/2026/26 |
| Cabo de Santo Agostinho | 2026-10-06 | R$ 3,2 mi | material didático e sistema de ensino | Pregão - Eletrônico | Contratação de empresa especializada na criação, desenvolvimento editorial, produção gráfica e impressão de exemplares d… | https://pncp.gov.br/app/editais/11294402000162/2026/174 |
| Ipojuca | 2026-09-08 | R$ 2,6 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | Contratação de empresa especializada para prestação de serviços educacionais, pedagógicos, administrativos e logísticos … | https://pncp.gov.br/app/editais/11294386000108/2026/140 |
| Garanhuns | 2026-08-07 | R$ 2,5 mi | material didático e sistema de ensino | Inexigibilidade | AQUISICAO DE CONJUNTOS PEDAGOGICOS DO PROJETO “LER E JOGAR, BASTA COMECAR!”, NA MODALIDADE DE INEXIGIBILIDADE DE LICITAC… | https://pncp.gov.br/app/editais/11303906000100/2026/166 |
| Serra Talhada | 2026-09-10 | R$ 2,3 mi | material didático e sistema de ensino | Pregão - Eletrônico | AQUISIÇÃO DE MATERIAL DIDÁTICO PARA A EDUCAÇÃO INFANTIL E MATERIAL DIDÁTICO COMPLEMENTAR PARA O ENSINO FUNDAMENTAL – 6º … | https://pncp.gov.br/app/editais/10282945000105/2026/97 |
| Garanhuns | 2026-01-05 | R$ 1,9 mi | plataforma e conteúdo digital | Inexigibilidade | CONTRATAGDO DE EMPRESA -ESPECIALIZADA NA IMPLEMENTAGDO DE UM PROGRAMA DE EDUCACDO DIGITAL DESTINADO A PROFESSORES E ESTU… | https://pncp.gov.br/app/editais/11303906000100/2026/1 |
| Arcoverde | 2026-07-30 | R$ 1,8 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA FUTURA E EVENTUAL AQUISIÇÃO DE EQUIPAMENTOS E SUPRIMENTOS DE INFORMÁTICA DESTINADOS AO ATENDIMEN… | https://pncp.gov.br/app/editais/19470663000106/2026/8 |
| Orocó | 2026-05-06 | R$ 1,7 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | Registro de Preços, para futura e eventual contratação de empresa para futura e eventual aquisição de materiais de exped… | https://pncp.gov.br/app/editais/10114767000103/2026/25 |
| Serra Talhada | 2026-06-02 | R$ 1,6 mi | formação e acompanhamento | Pregão - Eletrônico | AQUISIÇÃO DE PROJETOS PEDAGÓGICOS VOLTADOS A INCLUSÃO E AO LETRAMENTO, DESTINADOS A EDUCAÇÃO INFANTIL E AO ENSINO FUNDAM… | https://pncp.gov.br/app/editais/10282945000105/2026/57 |
| Cabrobó | 2026-03-30 | R$ 1,6 mi | material didático e sistema de ensino | Pregão - Eletrônico | AQUISIÇÃO DE LIVROS DESTINADOS AO ATENDIMENTO DAS DEMANDAS DA REDE MUNICIPAL DE ENSINO, COMPREENDENDO: LIVROS PARADIDÁTI… | https://pncp.gov.br/app/editais/48508578000180/2026/11 |
| Escada | 2026-10-23 | R$ 1,6 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | REGISTRO DE PREÇOS POR LOTE, CONSIGNADO EM ATA, PELO PRAZO DE 12 (DOZE) MESES, PARA EVENTUAL AQUISIÇÃO DE KIT ESCOLAR DE… | https://pncp.gov.br/app/editais/26896517000102/2026/19 |

## 5. Quem perdeu dinheiro

### 5a. VAAR do Fundeb

O VAAR é a parte do Fundeb paga pela União a quem cumpre condições (I: diretor escolhido por mérito ou consulta; II: 80% dos alunos no Saeb; III: reduzir a desigualdade de aprendizagem; IV: regime de colaboração com o estado; V: currículo pela BNCC) e melhora aprendizagem e atendimento. Quem não se habilita fica sem nada no ano.

**Fatos** (FNDE):

| Ano | Redes que receberam | Valor | Redes sem VAAR | Condição que mais falhou | VAAR por matrícula de quem recebeu (mediana) |
|---|---|---|---|---|---|
| 2023 | 84 | R$ 78,3 mi | 101 | — | R$ 75,31 |
| 2024 | 117 | R$ 159,8 mi | 68 | — | R$ 127,22 |
| 2025 | 104 | R$ 191,7 mi | 81 | III (65) | R$ 474,11 |
| 2026 (previsto) | 112 | R$ 305,7 mi | 73 | III (65) | R$ 680,68 |
| 2027 (habilitação) | 166 | — | 19 | III (15), I (4), II (1) | R$ 680,68 |

**Quem perdeu o VAAR que já recebia** (recebeu num ano e ficou sem em ano seguinte). Perda estimada, conservadora: o último VAAR que a própria rede recebeu, repetido em cada ano sem (o VAAR do estado quase dobrou de 2024 para 2026, então a perda real tende a ser maior). Quem nunca recebeu: mediana do VAAR por matrícula de quem recebeu no ano × matrículas da rede. 💡 Estimativa, não dado.

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 (previsto) | 2027 | Por quê (último ano sem) | Perda estimada 2023–27 |
|---|---|---|---|---|---|---|---|---|
| Recife | 94.975 | R$ 12,4 mi | R$ 22,8 mi | **sem** | **sem** | habilitado | falhou III | R$ 45,6 mi |
| Jaboatão dos Guararapes | 59.481 | R$ 7,7 mi | R$ 13,9 mi | **sem** | **sem** | habilitado | falhou III | R$ 27,9 mi |
| Petrolina | 57.940 | R$ 7,1 mi | R$ 13,6 mi | **sem** | **sem** | habilitado | falhou III | R$ 27,2 mi |
| Caruaru | 49.146 | R$ 6,5 mi | R$ 12,3 mi | **sem** | **sem** | habilitado | falhou III | R$ 24,6 mi |
| Ipojuca | 20.894 | R$ 2,8 mi | R$ 5,2 mi | R$ 10,3 mi | R$ 14,1 mi | não habilitado | Não cumpriu as condicionalidades I e III | R$ 14,1 mi |
| Olinda | 25.026 | R$ 3,5 mi | R$ 6,4 mi | **sem** | **sem** | habilitado | falhou III | R$ 12,8 mi |
| Paulista | 21.106 | R$ 2,8 mi | R$ 5,0 mi | **sem** | **sem** | habilitado | falhou III | R$ 10,0 mi |
| Garanhuns | 16.433 | R$ 2,6 mi | R$ 4,8 mi | **sem** | **sem** | habilitado | falhou III | R$ 9,7 mi |
| Carpina | 7.903 | R$ 1,1 mi | R$ 2,0 mi | R$ 3,8 mi | R$ 5,6 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 5,6 mi |
| Águas Belas | 6.495 | **sem** | **sem** | R$ 3,1 mi | R$ 4,5 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 4,5 mi |
| Pesqueira | 8.104 | **sem** | R$ 2,1 mi | **sem** | **sem** | habilitado | falhou III | R$ 4,3 mi |
| Camaragibe | 9.757 | R$ 1,4 mi | **sem** | **sem** | **sem** | habilitado | falhou III | R$ 4,1 mi |
| Bezerros | 6.368 | R$ 708 mil | R$ 1,3 mi | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade I | R$ 4,0 mi |
| Panelas | 4.951 | R$ 319 mil | R$ 577 mil | R$ 1,6 mi | R$ 3,8 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 3,8 mi |
| Santa Cruz do Capibaribe | 14.388 | **sem** | R$ 1,9 mi | **sem** | **sem** | habilitado | falhou III | R$ 3,8 mi |
| Cupira | 4.738 | R$ 630 mil | R$ 1,2 mi | R$ 2,7 mi | R$ 3,7 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 3,7 mi |
| São Bento do Una | 7.891 | **sem** | R$ 1,8 mi | **sem** | **sem** | habilitado | falhou III | R$ 3,7 mi |
| Gravatá | 8.018 | **sem** | R$ 1,8 mi | **sem** | **sem** | habilitado | falhou III | R$ 3,6 mi |
| Araripina | 12.634 | R$ 570 mil | R$ 1,1 mi | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade III | R$ 3,3 mi |
| Abreu e Lima | 6.496 | R$ 840 mil | R$ 1,6 mi | **sem** | **sem** | habilitado | falhou III | R$ 3,2 mi |
| Palmares | 7.055 | R$ 823 mil | R$ 1,5 mi | **sem** | **sem** | habilitado | falhou III | R$ 3,0 mi |
| Ipubi | 6.415 | R$ 783 mil | R$ 1,5 mi | **sem** | **sem** | habilitado | falhou III | R$ 3,0 mi |
| Tabira | 3.867 | R$ 487 mil | R$ 939 mil | R$ 1,1 mi | R$ 2,8 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 2,8 mi |
| Passira | 3.783 | R$ 186 mil | R$ 352 mil | R$ 2,0 mi | R$ 2,6 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 2,6 mi |
| Água Preta | 3.636 | R$ 462 mil | R$ 804 mil | R$ 1,7 mi | R$ 2,4 mi | não habilitado | Não cumpriu a condicionalidade I | R$ 2,4 mi |
| Cabo de Santo Agostinho | 27.943 | R$ 2,4 mi | **sem** | R$ 15,0 mi | R$ 18,6 mi | habilitado | sem dado do motivo | R$ 2,4 mi |
| Caetés | 4.747 | R$ 629 mil | R$ 1,2 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,3 mi |
| Itambé | 3.995 | R$ 610 mil | R$ 1,1 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,1 mi |
| Arcoverde | 7.172 | R$ 530 mil | R$ 1,0 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,1 mi |
| Itapissuma | 3.922 | R$ 543 mil | R$ 1,0 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,0 mi |
| Xexéu | 2.740 | **sem** | **sem** | R$ 1,4 mi | R$ 1,9 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 1,9 mi |
| Jurema | 2.832 | **sem** | **sem** | R$ 803 mil | R$ 1,9 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 1,9 mi |
| Araçoiaba | 3.327 | R$ 511 mil | R$ 921 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,8 mi |
| Belo Jardim | 10.536 | R$ 465 mil | R$ 892 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,8 mi |
| João Alfredo | 4.104 | **sem** | R$ 880 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,8 mi |
| Betânia | 2.178 | R$ 105 mil | R$ 207 mil | R$ 1,3 mi | R$ 1,7 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 1,7 mi |
| Macaparana | 3.504 | R$ 438 mil | R$ 848 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,7 mi |
| São José da Coroa Grande | 3.766 | R$ 431 mil | R$ 793 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,6 mi |
| Santa Cruz da Baixa Verde | 1.868 | R$ 90 mil | R$ 179 mil | R$ 936 mil | R$ 1,3 mi | não habilitado | Não cumpriu a condicionalidade II | R$ 1,3 mi |
| Angelim | 1.798 | R$ 88 mil | R$ 161 mil | R$ 503 mil | R$ 1,2 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 1,2 mi |
| Condado | 3.517 | **sem** | R$ 609 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,2 mi |
| Terra Nova | 1.700 | R$ 118 mil | R$ 216 mil | R$ 412 mil | R$ 1,2 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 1,2 mi |
| Paudalho | 8.292 | R$ 1,1 mi | **sem** | R$ 4,1 mi | R$ 5,7 mi | habilitado | sem dado do motivo | R$ 1,1 mi |
| Tacaratu | 2.809 | **sem** | R$ 291 mil | R$ 1,6 mi | R$ 1,0 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 1,0 mi |
| Trindade | 5.462 | R$ 243 mil | R$ 492 mil | **sem** | **sem** | habilitado | falhou III | R$ 985 mil |
| Machados | 2.028 | R$ 242 mil | R$ 471 mil | **sem** | **sem** | habilitado | falhou III | R$ 942 mil |
| Escada | 6.704 | R$ 935 mil | **sem** | R$ 3,1 mi | R$ 4,3 mi | habilitado | sem dado do motivo | R$ 935 mil |
| Barra de Guabiraba | 1.821 | R$ 246 mil | R$ 450 mil | **sem** | **sem** | habilitado | falhou III | R$ 901 mil |
| Iguaracy | 1.730 | **sem** | R$ 436 mil | **sem** | **sem** | habilitado | falhou III | R$ 872 mil |
| Itaquitinga | 1.912 | R$ 243 mil | R$ 414 mil | **sem** | **sem** | habilitado | falhou III | R$ 829 mil |
| Santa Cruz | 2.727 | R$ 232 mil | R$ 414 mil | **sem** | **sem** | habilitado | falhou III | R$ 829 mil |
| Calçado | 1.567 | **sem** | R$ 403 mil | **sem** | **sem** | habilitado | falhou III | R$ 807 mil |
| Floresta | 4.311 | R$ 233 mil | R$ 403 mil | **sem** | **sem** | habilitado | falhou III | R$ 805 mil |
| Itaíba | 4.720 | R$ 212 mil | R$ 400 mil | **sem** | **sem** | habilitado | falhou III | R$ 800 mil |
| Tamandaré | 3.946 | R$ 202 mil | R$ 378 mil | **sem** | **sem** | habilitado | falhou III | R$ 755 mil |
| São Benedito do Sul | 1.748 | **sem** | R$ 370 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 740 mil |
| Inajá | 3.817 | R$ 172 mil | R$ 335 mil | **sem** | **sem** | habilitado | falhou III | R$ 670 mil |
| Serrita | 3.435 | **sem** | R$ 322 mil | **sem** | **sem** | habilitado | falhou III | R$ 644 mil |
| Itapetim | 2.060 | **sem** | R$ 586 mil | **sem** | R$ 740 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 586 mil |
| Dormentes | 2.609 | R$ 142 mil | R$ 279 mil | **sem** | **sem** | habilitado | falhou III | R$ 559 mil |
| Feira Nova | 3.003 | **sem** | R$ 272 mil | **sem** | **sem** | habilitado | falhou III | R$ 545 mil |
| Santa Filomena | 2.083 | R$ 270 mil | R$ 490 mil | R$ 503 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 503 mil |
| Altinho | 2.174 | R$ 266 mil | R$ 502 mil | **sem** | R$ 806 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 502 mil |
| Belém do São Francisco | 2.481 | R$ 118 mil | R$ 229 mil | **sem** | **sem** | habilitado | falhou III | R$ 459 mil |
| Camocim de São Félix | 2.394 | **sem** | R$ 218 mil | **sem** | **sem** | habilitado | falhou III | R$ 436 mil |
| Cortês | 1.900 | R$ 107 mil | R$ 187 mil | **sem** | **sem** | habilitado | falhou III | R$ 373 mil |
| Brejão | 2.072 | **sem** | R$ 182 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 364 mil |
| Poção | 1.759 | R$ 90 mil | R$ 178 mil | **sem** | **sem** | habilitado | falhou III | R$ 357 mil |
| Alagoinha | 2.265 | R$ 111 mil | R$ 206 mil | **sem** | R$ 1,5 mi | habilitado | não ganhou aprendizagem nem atendimento | R$ 206 mil |
| Moreilândia | 1.595 | **sem** | R$ 145 mil | **sem** | R$ 1,1 mi | habilitado | não ganhou aprendizagem nem atendimento | R$ 145 mil |
| Parnamirim | 3.169 | R$ 143 mil | **sem** | R$ 1,5 mi | R$ 980 mil | habilitado | sem dado do motivo | R$ 143 mil |

**Nunca recebeu de 2023 a 2026**: 24 redes. As 25 maiores pela perda estimada de 2025 a 2027:

| Rede | Matrículas | Por quê em 2025 | Por quê em 2026 | 2027 | Perda estimada 2025–27 |
|---|---|---|---|---|---|
| Petrolândia | 5.944 | falhou III | falhou III | não habilitado | R$ 10,9 mi |
| Bonito | 5.441 | falhou III | falhou III | não habilitado | R$ 10,0 mi |
| Toritama | 7.979 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 9,2 mi |
| Brejo da Madre de Deus | 7.523 | falhou III | falhou III | habilitado | R$ 8,7 mi |
| Bodocó | 5.095 | falhou III | falhou III | habilitado | R$ 5,9 mi |
| Aliança | 4.987 | falhou III | falhou III | habilitado | R$ 5,8 mi |
| Vicência | 4.171 | falhou III | falhou III | habilitado | R$ 4,8 mi |
| Glória do Goitá | 4.079 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 4,7 mi |
| Orobó | 3.764 | falhou III | falhou III | habilitado | R$ 4,3 mi |
| Taquaritinga do Norte | 3.591 | falhou III | falhou III | habilitado | R$ 4,1 mi |
| Jupi | 3.412 | falhou III | falhou III | habilitado | R$ 3,9 mi |
| Ibimirim | 3.373 | falhou III | falhou III | habilitado | R$ 3,9 mi |
| Pombos | 3.338 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 3,9 mi |
| Sanharó | 3.115 | falhou III | falhou III | habilitado | R$ 3,6 mi |
| Iati | 3.028 | falhou III | falhou III | habilitado | R$ 3,5 mi |
| Pedra | 2.791 | falhou III | falhou III | habilitado | R$ 3,2 mi |
| Jucati | 2.291 | falhou III | falhou III | habilitado | R$ 2,6 mi |
| Frei Miguelinho | 1.891 | falhou III | falhou III | habilitado | R$ 2,2 mi |
| Tracunhaém | 1.743 | falhou III | falhou III | habilitado | R$ 2,0 mi |
| Jatobá | 1.461 | falhou III | falhou III | habilitado | R$ 1,7 mi |
| Granito | 1.440 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,7 mi |
| Terezinha | 1.348 | falhou III | falhou III | habilitado | R$ 1,6 mi |
| Brejinho | 1.342 | falhou III | falhou III | habilitado | R$ 1,5 mi |
| Itacuruba | 701 | falhou III | falhou III | habilitado | R$ 810 mil |

**Não habilitadas para 2027** (19): Angelim (não cumpriu a condicionalidade iii); Araripina (não cumpriu a condicionalidade iii); Betânia (não cumpriu a condicionalidade iii); Bezerros (não cumpriu a condicionalidade i); Bonito (não cumpriu a condicionalidade iii); Carpina (não cumpriu a condicionalidade iii); Cupira (não cumpriu a condicionalidade iii); Ipojuca (não cumpriu as condicionalidades i e iii); Jurema (não cumpriu a condicionalidade iii); Panelas (não cumpriu a condicionalidade iii); Passira (não cumpriu a condicionalidade iii); Petrolândia (não cumpriu a condicionalidade i); Santa Cruz da Baixa Verde (não cumpriu a condicionalidade ii); Tabira (não cumpriu a condicionalidade iii); Tacaratu (não cumpriu a condicionalidade iii); Terra Nova (não cumpriu a condicionalidade iii); Xexéu (não cumpriu a condicionalidade iii); Água Preta (não cumpriu a condicionalidade i); Águas Belas (não cumpriu a condicionalidade iii).

### 5b. ICMS educacional

**Regra (fato)**: Lei 10.489/1990, art. 2º, II, h, 7 (redação da Lei 18.425/2023). Índice Índice de Desempenho da Educação (IDE), 18% da cota municipal do ICMS, ano 2026. Fonte: Sefaz-PE, Portaria SF 101/2025 (indicadores) e Portaria SF 167/2025 (índices para 2026). O bolo é fixo: o que uma rede ganha, outra perde. Um passo = participação no IDE subir 0,1 ponto.

**Fatos**: 101 de 184 redes estão abaixo da média do estado no índice educacional. Se todas chegassem à média, entrariam R$ 149,9 mi por ano nessas redes (dinheiro que hoje vai para as acima da média).

Só há o ano 2026 no banco: não dá para medir queda da nota ainda.

As 30 redes que mais deixam de ganhar (distância até a média do estado, em R$ por ano):

| Rede | Matrículas | Posição no estado | Índice educacional | ICMS educacional estimado | Parte do ICMS da rede que vem da educação | Valor de um passo/ano | Deixa de ganhar até a média/ano |
|---|---|---|---|---|---|---|---|
| Santa Filomena | 2.083 | 184º de 184 | 0,0017 | R$ 2,0 mi | 23,0% | R$ 1,2 mi | R$ 4,6 mi |
| Itaquitinga | 1.912 | 183º de 184 | 0,0018 | R$ 2,1 mi | 21,6% | R$ 1,2 mi | R$ 4,5 mi |
| Ferreiros | 1.516 | 182º de 184 | 0,0023 | R$ 2,8 mi | 25,9% | R$ 1,2 mi | R$ 3,8 mi |
| Catende | 4.173 | 181º de 184 | 0,0026 | R$ 3,1 mi | 26,7% | R$ 1,2 mi | R$ 3,5 mi |
| Moreilândia | 1.595 | 180º de 184 | 0,0026 | R$ 3,1 mi | 34,7% | R$ 1,2 mi | R$ 3,5 mi |
| Ouricuri | 7.968 | 179º de 184 | 0,0026 | R$ 3,1 mi | 14,8% | R$ 1,2 mi | R$ 3,5 mi |
| Manari | 4.507 | 178º de 184 | 0,0026 | R$ 3,2 mi | 34,8% | R$ 1,2 mi | R$ 3,4 mi |
| Angelim | 1.798 | 177º de 184 | 0,0029 | R$ 3,5 mi | 44,7% | R$ 1,2 mi | R$ 3,1 mi |
| Escada | 6.704 | 176º de 184 | 0,0029 | R$ 3,5 mi | 13,7% | R$ 1,2 mi | R$ 3,1 mi |
| Pedra | 2.791 | 175º de 184 | 0,0030 | R$ 3,6 mi | 35,4% | R$ 1,2 mi | R$ 3,0 mi |
| Tacaimbó | 1.653 | 174º de 184 | 0,0030 | R$ 3,7 mi | 44,5% | R$ 1,2 mi | R$ 2,9 mi |
| Palmeirina | 1.112 | 173º de 184 | 0,0030 | R$ 3,7 mi | 43,9% | R$ 1,2 mi | R$ 2,9 mi |
| Águas Belas | 6.495 | 172º de 184 | 0,0033 | R$ 4,0 mi | 24,0% | R$ 1,2 mi | R$ 2,6 mi |
| Santa Maria do Cambucá | 2.010 | 171º de 184 | 0,0033 | R$ 4,0 mi | 41,9% | R$ 1,2 mi | R$ 2,6 mi |
| Venturosa | 2.380 | 170º de 184 | 0,0033 | R$ 4,0 mi | 38,2% | R$ 1,2 mi | R$ 2,6 mi |
| São Vicente Férrer | 2.424 | 169º de 184 | 0,0033 | R$ 4,0 mi | 39,9% | R$ 1,2 mi | R$ 2,6 mi |
| Pombos | 3.338 | 168º de 184 | 0,0034 | R$ 4,2 mi | 26,5% | R$ 1,2 mi | R$ 2,4 mi |
| Aliança | 4.987 | 167º de 184 | 0,0035 | R$ 4,3 mi | 30,1% | R$ 1,2 mi | R$ 2,3 mi |
| São João | 3.994 | 166º de 184 | 0,0035 | R$ 4,3 mi | 42,1% | R$ 1,2 mi | R$ 2,3 mi |
| Itambé | 3.995 | 165º de 184 | 0,0036 | R$ 4,3 mi | 27,4% | R$ 1,2 mi | R$ 2,3 mi |
| Moreno | 5.882 | 164º de 184 | 0,0036 | R$ 4,3 mi | 15,4% | R$ 1,2 mi | R$ 2,3 mi |
| Jatobá | 1.461 | 163º de 184 | 0,0036 | R$ 4,3 mi | 39,5% | R$ 1,2 mi | R$ 2,3 mi |
| Belém do São Francisco | 2.481 | 162º de 184 | 0,0037 | R$ 4,5 mi | 42,1% | R$ 1,2 mi | R$ 2,1 mi |
| Lagoa do Ouro | 2.114 | 161º de 184 | 0,0037 | R$ 4,5 mi | 37,0% | R$ 1,2 mi | R$ 2,1 mi |
| Abreu e Lima | 6.496 | 160º de 184 | 0,0037 | R$ 4,5 mi | 8,1% | R$ 1,2 mi | R$ 2,1 mi |
| Jurema | 2.832 | 159º de 184 | 0,0037 | R$ 4,5 mi | 58,1% | R$ 1,2 mi | R$ 2,1 mi |
| Bodocó | 5.095 | 158º de 184 | 0,0037 | R$ 4,5 mi | 35,4% | R$ 1,2 mi | R$ 2,1 mi |
| Orocó | 2.771 | 157º de 184 | 0,0038 | R$ 4,6 mi | 53,0% | R$ 1,2 mi | R$ 2,0 mi |
| Tupanatinga | 4.301 | 156º de 184 | 0,0038 | R$ 4,7 mi | 24,7% | R$ 1,2 mi | R$ 1,9 mi |
| Itaíba | 4.720 | 155º de 184 | 0,0039 | R$ 4,7 mi | 38,3% | R$ 1,2 mi | R$ 1,9 mi |

## 6. Cruzamento: quem perde, o que compra, e o preço do EduTrilha

**Parâmetros de preço (fatos do próprio mercado)**

- Quanto uma rede de PE que compra gasta por aluno por ano no que o EduTrilha oferece (2024–26, média dos anos com compra): 25% até R$ 59,33, metade até R$ 184,68, 75% até R$ 329,46 (124 redes).
- Teto da dispensa por valor (Lei 14.133, art. 75, II), maior valor visto em PE em 2026: R$ 65 mil. Abaixo dele a rede compra direto, com três orçamentos, sem licitação.
- Preço unitário de referência por produto: seção 4 (livro, kit, licença, hora de formação, avaliação).

**Como as redes compram o que o EduTrilha oferece (fato)**:

| Caminho | Valor | Parte |
|---|---|---|
| pregão ou concorrência | R$ 211,1 mi | 37% |
| pregão por ata de registro de preço ou adesão | R$ 186,3 mi | 33% |
| inexigibilidade: fornecedor exclusivo (art. 74, I) | R$ 54,6 mi | 10% |
| inexigibilidade: notória especialização ou treinamento (art. 74, III) | R$ 38,0 mi | 7% |
| inexigibilidade: outra | R$ 30,6 mi | 5% |
| dispensa: instituição sem fins lucrativos, pesquisa ou ensino (art. 75, XV) | R$ 24,1 mi | 4% |
| dispensa: outra | R$ 16,6 mi | 3% |
| dispensa por valor (art. 75, II) | R$ 7,3 mi | 1% |

### Lista de oportunidade

Ordem: dinheiro em jogo por ano = VAAR estimado que a rede deixa de receber (média dos anos sem, 2025–27) + o que deixa de ganhar no ICMS até a média. Não é nota: cada coluna fica visível. Faixa de preço = matrículas × R$ por aluno do mercado (25% a mediana), só como parâmetro. R$ por aluno que cabe na dispensa = teto da dispensa ÷ matrículas (abaixo disso, compra direta). 💡 Retorno = dinheiro em jogo ÷ preço do meio da faixa.

| Rede | Matrículas | VAAR perdido/ano (est.) | ICMS até a média/ano | Sem VAAR em 2027 | Ideb anos iniciais | O que comprou 2024–26 (maiores) | Principal fornecedor no que o EduTrilha oferece | Faixa de preço/ano | R$ por aluno/ano que cabe na dispensa | 💡 Retorno |
|---|---|---|---|---|---|---|---|---|---|---|
| Recife | 94.975 | R$ 15,2 mi | R$ 0,00 | — | 5,8 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 26,0 mi; avaliação, simulado e questões R$ 15,8 mi; formação e acompanhamento R$ 11,8 mi | MASTER INDUSTRIA E COMERCIO LTDA | R$ 5,6 mi a R$ 17,5 mi | R$ 0,69 | 0,9× |
| Jaboatão dos Guararapes | 59.481 | R$ 9,3 mi | R$ 0,00 | — | 5,5 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 747 mil; formação e acompanhamento R$ 15 mil; plataforma e conteúdo digital R$ 9 mil | Texgraf Editora LTDA | R$ 3,5 mi a R$ 11,0 mi | R$ 1,10 | 0,8× |
| Petrolina | 57.940 | R$ 9,1 mi | R$ 0,00 | — | 6,2 (2025, acima do Brasil) | material didático e sistema de ensino R$ 74,5 mi; programa pedagógico (projetos, kits) R$ 1,5 mi; robótica e equipamento R$ 181 mil | APRENDER MAIS DISTRIBUIDORA DE LIVROS LTDA | R$ 3,4 mi a R$ 10,7 mi | R$ 1,13 | 0,8× |
| Caruaru | 49.146 | R$ 8,2 mi | R$ 0,00 | — | 6,1 (2025, na média do Brasil) | avaliação, simulado e questões R$ 14,0 mi; programa pedagógico (projetos, kits) R$ 7,6 mi; material escolar (consumo) R$ 5,8 mi | ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA | R$ 2,9 mi a R$ 9,1 mi | R$ 1,33 | 0,9× |
| Ouricuri | 7.968 | R$ 1,8 mi | R$ 3,5 mi | — | 4,7 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 473 mil a R$ 1,5 mi | R$ 8,22 | 3,6× |
| Santa Filomena | 2.083 | R$ 168 mil | R$ 4,6 mi | — | 5,3 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 39 mil | empresa individual | R$ 124 mil a R$ 385 mil | R$ 31,43 | 12,4× |
| Itaquitinga | 1.912 | R$ 276 mil | R$ 4,5 mi | — | 5,3 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 113 mil a R$ 353 mil | R$ 34,24 | 13,4× |
| Ipojuca | 20.894 | R$ 4,7 mi | R$ 0,00 | sim | 5,3 (2025, abaixo do Brasil) | avaliação, simulado e questões R$ 6,6 mi; programa pedagógico (projetos, kits) R$ 5,5 mi; formação e acompanhamento R$ 4,3 mi | PROTECNUS REPRESENTACOES E DISTRIBUICAO DE PRODUTOS E SERVICOS EDUCACIONAIS, CONSULTORIA E TECNOLOGIA LTDA | R$ 1,2 mi a R$ 3,9 mi | R$ 3,13 | 1,2× |
| Olinda | 25.026 | R$ 4,3 mi | R$ 0,00 | — | 5,6 (2025, abaixo do Brasil) | formação e acompanhamento R$ 427 mil; programa pedagógico (projetos, kits) R$ 103 mil; software de gestão escolar R$ 84 mil | ACOSTA ASSESSORIA EDUCACIONAL LTDA. | R$ 1,5 mi a R$ 4,6 mi | R$ 2,62 | 0,9× |
| Aliança | 4.987 | R$ 1,9 mi | R$ 2,3 mi | — | 4,8 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 2,8 mi; material escolar (consumo) R$ 126 mil; software de gestão escolar R$ 74 mil | EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA | R$ 296 mil a R$ 921 mil | R$ 13,13 | 4,6× |
| Águas Belas | 6.495 | R$ 1,5 mi | R$ 2,6 mi | sim | 5,2 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 385 mil a R$ 1,2 mi | R$ 10,08 | 3,4× |
| Bodocó | 5.095 | R$ 2,0 mi | R$ 2,1 mi | — | 4,8 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 302 mil a R$ 941 mil | R$ 12,85 | 4,3× |
| Pedra | 2.791 | R$ 1,1 mi | R$ 3,0 mi | — | 5,7 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 242 mil; material didático e sistema de ensino R$ 69 mil | empresa individual | R$ 166 mil a R$ 515 mil | R$ 23,46 | 7,9× |
| Brejo da Madre de Deus | 7.523 | R$ 2,9 mi | R$ 970 mil | — | 5,0 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 131 mil; programa pedagógico (projetos, kits) R$ 61 mil | DIONAL DISTRIBUIDORA DE PRODUTOS LTDA | R$ 446 mil a R$ 1,4 mi | R$ 8,70 | 2,8× |
| Ferreiros | 1.516 | R$ 0,00 | R$ 3,8 mi | — | 5,4 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 671 mil; material escolar (consumo) R$ 180 mil; programa pedagógico (projetos, kits) R$ 26 mil | EDUCATIO SOLUÇÕES E SERVIÇOS EM EDUCAÇÃO LTDA | R$ 90 mil a R$ 280 mil | R$ 43,18 | 13,6× |
| Pombos | 3.338 | R$ 1,3 mi | R$ 2,4 mi | — | 5,4 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 60 mil | empresa individual | R$ 198 mil a R$ 616 mil | R$ 19,61 | 6,0× |
| Petrolândia | 5.944 | R$ 3,6 mi | R$ 0,00 | sim | 6,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 353 mil a R$ 1,1 mi | R$ 11,01 | 3,3× |
| Moreilândia | 1.595 | R$ 48 mil | R$ 3,5 mi | — | 5,3 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 95 mil a R$ 295 mil | R$ 41,04 | 12,0× |
| Catende | 4.173 | R$ 0,00 | R$ 3,5 mi | — | 5,2 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 1,9 mi; material didático e sistema de ensino R$ 1,4 mi; software de gestão escolar R$ 171 mil | EDITORA DIGITAL BRASIL SUDESTE LTDA | R$ 248 mil a R$ 771 mil | R$ 15,69 | 4,5× |
| Angelim | 1.798 | R$ 411 mil | R$ 3,1 mi | sim | 5,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 107 mil a R$ 332 mil | R$ 36,41 | 10,5× |
| Toritama | 7.979 | R$ 3,1 mi | R$ 394 mil | — | 5,3 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 692 mil; plataforma e conteúdo digital R$ 601 mil; formação e acompanhamento R$ 482 mil | IPESPE INST DE PESQUISAS SOCIAIS POLÍTICAS E ECONOMICAS | R$ 473 mil a R$ 1,5 mi | R$ 8,20 | 2,4× |
| Manari | 4.507 | R$ 0,00 | R$ 3,4 mi | — | 5,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 267 mil a R$ 832 mil | R$ 14,52 | 4,1× |
| Bonito | 5.441 | R$ 3,3 mi | R$ 0,00 | sim | 7,0 (2025, acima do Brasil) | material escolar (consumo) R$ 499 mil; material didático e sistema de ensino R$ 221 mil | empresa individual | R$ 323 mil a R$ 1,0 mi | R$ 12,03 | 3,3× |
| Paulista | 21.106 | R$ 3,3 mi | R$ 0,00 | — | 5,7 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 5,4 mi; material escolar (consumo) R$ 2,3 mi; formação e acompanhamento R$ 586 mil | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | R$ 1,3 mi a R$ 3,9 mi | R$ 3,10 | 0,9× |
| Garanhuns | 16.433 | R$ 3,2 mi | R$ 0,00 | — | 6,0 (2025, abaixo do Brasil) | software de gestão escolar R$ 30 mil | — | R$ 975 mil a R$ 3,0 mi | R$ 3,98 | 1,1× |
| Abreu e Lima | 6.496 | R$ 1,1 mi | R$ 2,1 mi | — | 5,2 (2025, abaixo do Brasil) | material escolar (consumo) R$ 1,9 mi; plataforma e conteúdo digital R$ 449 mil | SORRISO SAUDAVEL TECHNOLOGY LTDA | R$ 385 mil a R$ 1,2 mi | R$ 10,08 | 2,7× |
| Escada | 6.704 | R$ 0,00 | R$ 3,1 mi | — | 5,2 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 5,3 mi; robótica e equipamento R$ 90 mil; formação e acompanhamento R$ 62 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | R$ 398 mil a R$ 1,2 mi | R$ 9,76 | 2,5× |
| Gravatá | 8.018 | R$ 1,2 mi | R$ 1,8 mi | — | 5,3 (2025, abaixo do Brasil) | avaliação, simulado e questões R$ 2,6 mi; formação e acompanhamento R$ 2,0 mi; programa pedagógico (projetos, kits) R$ 283 mil | EDITORA E DISTRIBUIDORA DIVERTOTECA LTDA | R$ 476 mil a R$ 1,5 mi | R$ 8,16 | 2,0× |
| Ibimirim | 3.373 | R$ 1,3 mi | R$ 1,7 mi | — | 5,5 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 1,4 mi; material escolar (consumo) R$ 1,1 mi; programa pedagógico (projetos, kits) R$ 336 mil | ARCOPAPER LTDA | R$ 200 mil a R$ 623 mil | R$ 19,41 | 4,9× |
| Itambé | 3.995 | R$ 704 mil | R$ 2,3 mi | — | 5,0 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 2,2 mi; material didático e sistema de ensino R$ 1,4 mi; material escolar (consumo) R$ 712 mil | LIMA & MEDEIROS PROMOCOES DE VENDAS LTDA - ME | R$ 237 mil a R$ 738 mil | R$ 16,39 | 4,1× |
| Tacaimbó | 1.653 | R$ 0,00 | R$ 2,9 mi | — | 5,1 (2025, abaixo do Brasil) | material escolar (consumo) R$ 613 mil; programa pedagógico (projetos, kits) R$ 354 mil; formação e acompanhamento R$ 54 mil | AVANTE ASSESSORIA E CONSULTORIA EDUCACIONAL LTDA | R$ 98 mil a R$ 305 mil | R$ 39,60 | 9,6× |
| Palmeirina | 1.112 | R$ 0,00 | R$ 2,9 mi | — | 5,1 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 66 mil a R$ 205 mil | R$ 58,87 | 14,3× |
| Jatobá | 1.461 | R$ 562 mil | R$ 2,3 mi | — | 5,7 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 87 mil a R$ 270 mil | R$ 44,81 | 10,5× |
| Jurema | 2.832 | R$ 645 mil | R$ 2,1 mi | sim | 5,2 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 2,0 mi; plataforma e conteúdo digital R$ 523 mil; software de gestão escolar R$ 283 mil | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI | R$ 168 mil a R$ 523 mil | R$ 23,12 | 5,3× |
| Glória do Goitá | 4.079 | R$ 1,6 mi | R$ 1,1 mi | — | 5,7 (2025, abaixo do Brasil) | avaliação, simulado e questões R$ 1,5 mi; formação e acompanhamento R$ 181 mil; material didático e sistema de ensino R$ 153 mil | SAPIENS COMERCIO & DISSEMINADORA DE CULTURA LTDA | R$ 242 mil a R$ 753 mil | R$ 16,05 | 3,6× |
| Santa Maria do Cambucá | 2.010 | R$ 0,00 | R$ 2,6 mi | — | 5,4 (2025, abaixo do Brasil) | material escolar (consumo) R$ 660 mil; programa pedagógico (projetos, kits) R$ 255 mil; formação e acompanhamento R$ 242 mil | EDITORA LUME LTDA ME | R$ 119 mil a R$ 371 mil | R$ 32,57 | 7,0× |
| Venturosa | 2.380 | R$ 0,00 | R$ 2,6 mi | — | 6,4 (2025, acima do Brasil) | material didático e sistema de ensino R$ 869 mil; formação e acompanhamento R$ 250 mil | PAPELARIA COMPASSO EIRELI | R$ 141 mil a R$ 440 mil | R$ 27,51 | 5,9× |
| São Vicente Férrer | 2.424 | R$ 0,00 | R$ 2,6 mi | — | 5,5 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 144 mil a R$ 448 mil | R$ 27,01 | 5,7× |
| Caetés | 4.747 | R$ 769 mil | R$ 1,7 mi | — | 6,4 (2025, acima do Brasil) | formação e acompanhamento R$ 2,9 mi; material didático e sistema de ensino R$ 2,2 mi; programa pedagógico (projetos, kits) R$ 921 mil | INSTITUTO BRASILEIRO DE GESTÃO POR RESULTADOS LTDA - EPP | R$ 282 mil a R$ 877 mil | R$ 13,79 | 2,8× |
| Vicência | 4.171 | R$ 1,6 mi | R$ 767 mil | — | 5,1 (2025, abaixo do Brasil) | avaliação, simulado e questões R$ 264 mil; software de gestão escolar R$ 102 mil | empresa individual | R$ 247 mil a R$ 770 mil | R$ 15,70 | 3,1× |
| Belo Jardim | 10.536 | R$ 595 mil | R$ 1,8 mi | — | 5,0 (2025, abaixo do Brasil) | material escolar (consumo) R$ 5,0 mi; material didático e sistema de ensino R$ 3,5 mi; avaliação, simulado e questões R$ 2,4 mi | ESPIRAL EDITORA E DISTRIBUIDORA DE LIVROS UNIPESSOAL LTDA | R$ 625 mil a R$ 1,9 mi | R$ 6,21 | 1,2× |
| São João | 3.994 | R$ 0,00 | R$ 2,3 mi | — | 5,8 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 237 mil a R$ 738 mil | R$ 16,39 | 3,1× |
| Belém do São Francisco | 2.481 | R$ 153 mil | R$ 2,1 mi | — | 5,1 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 62 mil | MFM DISTRIBUIDORA E COMERCIO LTDA | R$ 147 mil a R$ 458 mil | R$ 26,39 | 5,0× |
| São José da Coroa Grande | 3.766 | R$ 529 mil | R$ 1,8 mi | — | 4,5 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 223 mil a R$ 695 mil | R$ 17,38 | 3,3× |
| Moreno | 5.882 | R$ 0,00 | R$ 2,3 mi | — | 5,1 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 349 mil a R$ 1,1 mi | R$ 11,13 | 2,1× |
| Tabira | 3.867 | R$ 935 mil | R$ 1,3 mi | sim | 6,1 (2025, na média do Brasil) | material didático e sistema de ensino R$ 576 mil; formação e acompanhamento R$ 287 mil; software de gestão escolar R$ 115 mil | FIXAR EDITORA LTDA | R$ 229 mil a R$ 714 mil | R$ 16,93 | 3,1× |
| Araçoiaba | 3.327 | R$ 614 mil | R$ 1,6 mi | — | 5,2 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 861 mil | CRIATIVAEDU LTDA | R$ 197 mil a R$ 614 mil | R$ 19,68 | 3,6× |
| Itaíba | 4.720 | R$ 267 mil | R$ 1,9 mi | — | 5,3 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 1,8 mi; formação e acompanhamento R$ 250 mil | INTERDISCIPLINAR EDUCACIONAL LTDA | R$ 280 mil a R$ 872 mil | R$ 13,87 | 2,5× |
| Calçado | 1.567 | R$ 269 mil | R$ 1,9 mi | — | 5,2 (2025, abaixo do Brasil) | formação e acompanhamento R$ 118 mil | COGTECH TECNOLOGIAS E SERVIÇOS EDUCACIONAIS LTDA | R$ 93 mil a R$ 289 mil | R$ 41,78 | 7,4× |
| Lagoa do Ouro | 2.114 | R$ 0,00 | R$ 2,1 mi | — | 6,8 (2025, acima do Brasil) | nada no PNCP | — | R$ 125 mil a R$ 390 mil | R$ 30,97 | 5,5× |
| Araripina | 12.634 | R$ 1,1 mi | R$ 997 mil | sim | 4,9 (2025, abaixo do Brasil) | plataforma e conteúdo digital R$ 4,8 mi; material didático e sistema de ensino R$ 3,7 mi; programa pedagógico (projetos, kits) R$ 3,5 mi | CAHAM INOVACAO E TECNOLOGIA PARA EDUCACAO E SERVICOS LTDA | R$ 750 mil a R$ 2,3 mi | R$ 5,18 | 0,9× |
| Taquaritinga do Norte | 3.591 | R$ 1,4 mi | R$ 701 mil | — | 5,6 (2025, abaixo do Brasil) | software de gestão escolar R$ 323 mil; formação e acompanhamento R$ 180 mil; plataforma e conteúdo digital R$ 62 mil | COONSULT COOPERATIVA DE TRABALHO EM CONSULTORIA E SERVICOS TECNICOS | R$ 213 mil a R$ 663 mil | R$ 18,23 | 3,1× |
| Orocó | 2.771 | R$ 0,00 | R$ 2,0 mi | — | 5,6 (2025, abaixo do Brasil) | plataforma e conteúdo digital R$ 200 mil | ESTRATEGIAS DE MARKETING E DESENVOLVIMENTO HUMANO LTDA | R$ 164 mil a R$ 512 mil | R$ 23,62 | 4,0× |
| São Bento do Una | 7.891 | R$ 1,2 mi | R$ 787 mil | — | 6,1 (2025, na média do Brasil) | formação e acompanhamento R$ 497 mil; avaliação, simulado e questões R$ 212 mil; programa pedagógico (projetos, kits) R$ 112 mil | COONSULT COOPERATIVA DE TRABALHO EM CONSULTORIA E SERVICOS TECNICOS | R$ 468 mil a R$ 1,5 mi | R$ 8,30 | 1,4× |
| Tupanatinga | 4.301 | R$ 0,00 | R$ 1,9 mi | — | 5,9 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 2,6 mi; software de gestão escolar R$ 20 mil | empresa individual | R$ 255 mil a R$ 794 mil | R$ 15,22 | 2,4× |
| Iati | 3.028 | R$ 1,2 mi | R$ 772 mil | — | 5,3 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 180 mil a R$ 559 mil | R$ 21,62 | 3,5× |
| Passira | 3.783 | R$ 862 mil | R$ 1,1 mi | sim | 6,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 224 mil a R$ 699 mil | R$ 17,30 | 2,8× |
| Goiana | 10.622 | R$ 0,00 | R$ 1,9 mi | — | 4,8 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 380 mil | ROBERTA M OLIVEIRA DE LIRA COMERCIO E SERVICOS | R$ 630 mil a R$ 2,0 mi | R$ 6,16 | 1,0× |
| Carpina | 7.903 | R$ 1,9 mi | R$ 0,00 | sim | 5,8 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 7,2 mi; material didático e sistema de ensino R$ 3,8 mi; software de gestão escolar R$ 2,7 mi | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | R$ 469 mil a R$ 1,5 mi | R$ 8,28 | 1,3× |
| Santa Cruz | 2.727 | R$ 276 mil | R$ 1,6 mi | — | 6,6 (2025, acima do Brasil) | nada no PNCP | — | R$ 162 mil a R$ 504 mil | R$ 24,01 | 3,7× |

## 7. Leituras para a conversa 💡

Hipóteses a partir dos fatos acima, para discutir; não são dado.

- **Argumento por tipo de rede**:
  - *Perdeu VAAR pela condição III (desigualdade)*: o problema é aprendizagem medida no Saeb, com recorte por raça e nível socioeconômico. Oferta: diagnóstico com o banco de questões na plataforma + trilha para os alunos que ficaram para trás + formação do professor em cima do resultado.
  - *Perdeu pela condição II (participação no Saeb)*: problema de mobilização e de rotina de prova; simulado periódico na plataforma ajuda a criar a rotina. Condição I (diretor) e V (BNCC) são de gestão e lei: o EduTrilha não resolve sozinho.
  - *Abaixo da média no ICMS*: o índice educacional do estado puxa o resultado de aprendizagem; cada passo tem valor em reais por ano (seção 5b). O argumento é "a solução se paga com um passo".
  - *Já compra material ou sistema de ensino de um concorrente*: não disputar o livro; oferecer o acompanhamento que mede se o material chega à sala (diagnóstico, questões, formação), que o pacote fechado não mostra.
- **Como entrar** (caminhos da seção 6): 70% do dinheiro passa por pregão (dos quais 33% do total por ata de registro de preço ou adesão a ata de outro ente, como consórcio ou associação de municípios, inclusive de fora do estado) e 30% sem disputa. Sem disputa por tipo: formação 85%, material didático 14%, avaliação 37%, plataforma 70%. Caminhos: (1) rede pequena, proposta abaixo do teto da dispensa; (2) formação e acompanhamento por inexigibilidade, com atestados de resultado; (3) ata de registro de preço numa rede âncora ou num consórcio, que as outras aderem: é como os concorrentes se espalham.
- **Posicionamento**: com formação, material didático e banco de questões, o EduTrilha fica parecido com os pacotes no formato; a diferença está nos recursos que eles não têm: tutor para o professor, dados da própria rede (VAAR, ICMS, Ideb, finanças) no Observatório, e acompanhamento com resultado medido. Vender a parte medida separada do material evita o "pacote fechado" que a rede não consegue avaliar.
- **Preço**: os números da seção 6 são o que o mercado paga hoje, não o preço do EduTrilha. Decisão da equipe.

## Anexo: ficha curta de cada rede

VAAR: ✓ recebeu (ou, em 2027, habilitada), · sem, na ordem 2023 2024 2025 2026 2027.

| Rede | Matrículas | Compras 2023 | Compras 2024 | Compras 2025 | Compras 2026 | Principal fornecedor | VAAR 23–27 | VAAR perdido/ano (est.) | ICMS até a média/ano | Ideb anos iniciais | Faixa de preço/ano (mercado) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Abreu e Lima | 6.496 | — | — | R$ 1,9 mi | R$ 449 mil | SORRISO SAUDAVEL TECHNOLOGY LTDA | ✓✓··✓ | R$ 1,1 mi | R$ 2,1 mi | 5,2 (2025) | R$ 385 mil a R$ 1,2 mi |
| Afogados da Ingazeira | 6.445 | — | R$ 256 mil | R$ 874 mil | R$ 1,4 mi | VANGUARDA INFORMATICA LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,4 (2025) | R$ 382 mil a R$ 1,2 mi |
| Afrânio | 2.568 | — | — | R$ 749 mil | — | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 209 mil | 7,2 (2025) | R$ 152 mil a R$ 474 mil |
| Agrestina | 3.571 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 1,8 mi | 5,5 (2025) | R$ 212 mil a R$ 659 mil |
| Alagoinha | 2.265 | — | — | — | — | — | ✓✓·✓✓ | R$ 69 mil | R$ 780 mil | 5,5 (2025) | R$ 134 mil a R$ 418 mil |
| Aliança | 4.987 | — | — | R$ 1,2 mi | R$ 1,8 mi | EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA | ····✓ | R$ 1,9 mi | R$ 2,3 mi | 4,8 (2025) | R$ 296 mil a R$ 921 mil |
| Altinho | 2.174 | — | R$ 308 mil | R$ 440 mil | R$ 382 mil | MASTER DISTRIBUIDORA DE PRODUTOS LTDA | ✓✓·✓✓ | R$ 167 mil | R$ 289 mil | 5,9 (2025) | R$ 129 mil a R$ 401 mil |
| Amaraji | 2.816 | — | — | — | R$ 600 mil | EDITORA TRATO LTDA | ··✓✓✓ | R$ 0,00 | R$ 1,4 mi | 6,1 (2025) | R$ 167 mil a R$ 520 mil |
| Angelim | 1.798 | — | — | — | — | — | ✓✓✓✓· | R$ 411 mil | R$ 3,1 mi | 5,6 (2025) | R$ 107 mil a R$ 332 mil |
| Araripina | 12.634 | — | R$ 3,7 mi | R$ 9,5 mi | R$ 321 mil | CAHAM INOVACAO E TECNOLOGIA PARA EDUCACAO E SERVICOS LTDA | ✓✓··· | R$ 1,1 mi | R$ 997 mil | 4,9 (2025) | R$ 750 mil a R$ 2,3 mi |
| Araçoiaba | 3.327 | — | — | — | R$ 861 mil | CRIATIVAEDU LTDA | ✓✓··✓ | R$ 614 mil | R$ 1,6 mi | 5,2 (2025) | R$ 197 mil a R$ 614 mil |
| Arcoverde | 7.172 | — | — | R$ 4,9 mi | R$ 188 mil | MOVEPLAST INDUSTRIA DE MOVEIS LTDA | ✓✓··✓ | R$ 687 mil | R$ 0,00 | 5,7 (2025) | R$ 425 mil a R$ 1,3 mi |
| Barra de Guabiraba | 1.821 | — | — | — | — | — | ✓✓··✓ | R$ 300 mil | R$ 0,00 | 7,9 (2025) | R$ 108 mil a R$ 336 mil |
| Barreiros | 5.982 | R$ 8,5 mi | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 1,1 mi | 5,1 (2025) | R$ 355 mil a R$ 1,1 mi |
| Belo Jardim | 10.536 | R$ 18 mil | R$ 1,3 mi | R$ 10,0 mi | R$ 4,9 mi | ESPIRAL EDITORA E DISTRIBUIDORA DE LIVROS UNIPESSOAL LTDA | ✓✓··✓ | R$ 595 mil | R$ 1,8 mi | 5,0 (2025) | R$ 625 mil a R$ 1,9 mi |
| Belém de Maria | 1.862 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,4 (2025) | R$ 110 mil a R$ 344 mil |
| Belém do São Francisco | 2.481 | — | — | — | R$ 62 mil | MFM DISTRIBUIDORA E COMERCIO LTDA | ✓✓··✓ | R$ 153 mil | R$ 2,1 mi | 5,1 (2025) | R$ 147 mil a R$ 458 mil |
| Betânia | 2.178 | — | — | R$ 914 mil | — | EDITORA E DISTRIBUIDORA DIVERTOTECA LTDA | ✓✓✓✓· | R$ 577 mil | R$ 0,00 | 6,0 (2025) | R$ 129 mil a R$ 402 mil |
| Bezerros | 6.368 | — | — | — | — | — | ✓✓··· | R$ 1,3 mi | R$ 71 mil | 5,7 (2025) | R$ 378 mil a R$ 1,2 mi |
| Bodocó | 5.095 | — | — | — | — | — | ····✓ | R$ 2,0 mi | R$ 2,1 mi | 4,8 (2025) | R$ 302 mil a R$ 941 mil |
| Bom Conselho | 6.222 | — | R$ 21 mil | — | — | EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA | ··✓✓✓ | R$ 0,00 | R$ 1,4 mi | 5,4 (2025) | R$ 369 mil a R$ 1,1 mi |
| Bom Jardim | 4.974 | — | R$ 136 mil | R$ 1,7 mi | R$ 964 mil | COMPASSO COMERCIO E TECNOLOGIA LIMITADA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,5 (2025) | R$ 295 mil a R$ 919 mil |
| Bonito | 5.441 | — | — | R$ 599 mil | R$ 120 mil | empresa individual | ····· | R$ 3,3 mi | R$ 0,00 | 7,0 (2025) | R$ 323 mil a R$ 1,0 mi |
| Brejinho | 1.342 | — | — | — | — | — | ····✓ | R$ 517 mil | R$ 0,00 | 6,7 (2025) | R$ 80 mil a R$ 248 mil |
| Brejo da Madre de Deus | 7.523 | — | R$ 192 mil | — | — | DIONAL DISTRIBUIDORA DE PRODUTOS LTDA | ····✓ | R$ 2,9 mi | R$ 970 mil | 5,0 (2025) | R$ 446 mil a R$ 1,4 mi |
| Brejão | 2.072 | — | — | — | R$ 70 mil | — | ·✓··✓ | R$ 121 mil | R$ 0,00 | 6,2 (2025) | R$ 123 mil a R$ 383 mil |
| Buenos Aires | 1.928 | — | — | — | R$ 973 mil | empresa individual | ···✓✓ | R$ 203 mil | R$ 0,00 | 5,3 (2025) | R$ 114 mil a R$ 356 mil |
| Buíque | 7.828 | — | R$ 1,8 mi | R$ 9,5 mi | — | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,8 (2025) | R$ 464 mil a R$ 1,4 mi |
| Cabo de Santo Agostinho | 27.943 | — | — | R$ 59,1 mi | R$ 26,6 mi | ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA | ✓·✓✓✓ | R$ 0,00 | R$ 0,00 | 5,2 (2025) | R$ 1,7 mi a R$ 5,2 mi |
| Cabrobó | 4.822 | — | — | — | R$ 146 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 208 mil | 6,1 (2025) | R$ 286 mil a R$ 891 mil |
| Cachoeirinha | 2.412 | — | R$ 49 mil | R$ 1,4 mi | R$ 2,4 mi | EDITORA TRATO EIRELI | ··✓✓✓ | R$ 0,00 | R$ 1,6 mi | 5,9 (2025) | R$ 143 mil a R$ 445 mil |
| Caetés | 4.747 | — | R$ 383 mil | R$ 3,6 mi | R$ 2,0 mi | INSTITUTO BRASILEIRO DE GESTÃO POR RESULTADOS LTDA - EPP | ✓✓··✓ | R$ 769 mil | R$ 1,7 mi | 6,4 (2025) | R$ 282 mil a R$ 877 mil |
| Calumbi | 1.227 | — | — | — | R$ 102 mil | ROCHA & MAMEDE LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,2 (2025) | R$ 73 mil a R$ 227 mil |
| Calçado | 1.567 | — | — | R$ 56 mil | R$ 62 mil | COGTECH TECNOLOGIAS E SERVIÇOS EDUCACIONAIS LTDA | ·✓··✓ | R$ 269 mil | R$ 1,9 mi | 5,2 (2025) | R$ 93 mil a R$ 289 mil |
| Camaragibe | 9.757 | — | — | — | R$ 2,3 mi | ELEVA CAPACITAÇÃO E REPRESENTAÇÃO EDUCACIONAL LTDA | ✓···✓ | R$ 902 mil | R$ 844 mil | 5,8 (2025) | R$ 579 mil a R$ 1,8 mi |
| Camocim de São Félix | 2.394 | — | — | R$ 53 mil | — | empresa individual | ·✓··✓ | R$ 145 mil | R$ 0,00 | 5,8 (2025) | R$ 142 mil a R$ 442 mil |
| Camutanga | 1.098 | — | — | — | — | — | ···✓✓ | R$ 238 mil | R$ 0,00 | 5,3 (2025) | R$ 65 mil a R$ 203 mil |
| Canhotinho | 3.838 | — | — | R$ 2,4 mi | R$ 864 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,9 (2025) | R$ 228 mil a R$ 709 mil |
| Capoeiras | 3.158 | — | R$ 73 mil | R$ 46 mil | R$ 961 mil | VGM DISTRIBUIDORA LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 494 mil | 6,1 (2025) | R$ 187 mil a R$ 583 mil |
| Carnaubeira da Penha | 1.174 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 7,8 (2025) | R$ 70 mil a R$ 217 mil |
| Carnaíba | 3.695 | — | — | R$ 160 mil | R$ 15 mil | CINE A LTDA (FILIAL) | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,1 (2025) | R$ 219 mil a R$ 682 mil |
| Carpina | 7.903 | — | R$ 2,2 mi | R$ 9,1 mi | R$ 8,4 mi | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ✓✓✓✓· | R$ 1,9 mi | R$ 0,00 | 5,8 (2025) | R$ 469 mil a R$ 1,5 mi |
| Caruaru | 49.146 | — | R$ 18,8 mi | R$ 8,2 mi | R$ 5,7 mi | ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA | ✓✓··✓ | R$ 8,2 mi | R$ 0,00 | 6,1 (2025) | R$ 2,9 mi a R$ 9,1 mi |
| Casinhas | 2.610 | — | R$ 5,5 mi | R$ 3,0 mi | R$ 1,3 mi | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 8,0 (2025) | R$ 155 mil a R$ 482 mil |
| Catende | 4.173 | — | R$ 566 mil | — | R$ 2,9 mi | EDITORA DIGITAL BRASIL SUDESTE LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 3,5 mi | 5,2 (2025) | R$ 248 mil a R$ 771 mil |
| Cedro | 1.683 | — | — | R$ 116 mil | R$ 28 mil | INOVATIVA EDITORA LTDA | ···✓✓ | R$ 360 mil | R$ 857 mil | 5,2 (2025) | R$ 100 mil a R$ 311 mil |
| Chã Grande | 4.409 | — | R$ 2,0 mi | R$ 496 mil | R$ 1,4 mi | GRAFICA FONSECA LTDA | ··✓✓✓ | R$ 0,00 | R$ 848 mil | 5,7 (2025) | R$ 262 mil a R$ 814 mil |
| Chã de Alegria | 2.217 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 1,7 mi | 5,2 (2025) | R$ 132 mil a R$ 409 mil |
| Condado | 3.517 | R$ 884 mil | — | R$ 2,5 mi | — | — | ·✓··✓ | R$ 406 mil | R$ 1,3 mi | 5,0 (2025) | R$ 209 mil a R$ 650 mil |
| Correntes | 2.515 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,6 (2025) | R$ 149 mil a R$ 464 mil |
| Cortês | 1.900 | — | R$ 63 mil | R$ 86 mil | — | empresa individual | ✓✓··✓ | R$ 124 mil | R$ 0,00 | 6,2 (2025) | R$ 113 mil a R$ 351 mil |
| Cumaru | 2.674 | — | R$ 1,6 mi | R$ 2,3 mi | R$ 427 mil | EDITORA LUME LTDA ME | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,5 (2025) | R$ 159 mil a R$ 494 mil |
| Cupira | 4.738 | — | — | R$ 76 mil | R$ 30 mil | empresa individual | ✓✓✓✓· | R$ 1,2 mi | R$ 0,00 | 6,8 (2025) | R$ 281 mil a R$ 875 mil |
| Custódia | 5.681 | — | — | — | R$ 671 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 8,4 (2025) | R$ 337 mil a R$ 1,0 mi |
| Dormentes | 2.609 | — | — | R$ 60 mil | — | empresa individual | ✓✓··✓ | R$ 186 mil | R$ 0,00 | 6,8 (2025) | R$ 155 mil a R$ 482 mil |
| Escada | 6.704 | — | R$ 57 mil | R$ 5,4 mi | R$ 62 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ✓·✓✓✓ | R$ 0,00 | R$ 3,1 mi | 5,2 (2025) | R$ 398 mil a R$ 1,2 mi |
| Exu | 4.799 | — | — | R$ 2,1 mi | R$ 2,5 mi | CAHAM INOVACAO E TECNOLOGIA PARA EDUCACAO E SERVICOS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,2 (2025) | R$ 285 mil a R$ 886 mil |
| Feira Nova | 3.003 | — | R$ 917 mil | R$ 2,1 mi | R$ 1,4 mi | FUTURA SOLUCOES EDUCACIONAIS LTDA | ·✓··✓ | R$ 182 mil | R$ 0,00 | 6,1 (2025) | R$ 178 mil a R$ 555 mil |
| Fernando de Noronha | 0 | — | — | — | — | — | ····✓ | R$ 0,00 | — | — | — |
| Ferreiros | 1.516 | — | R$ 26 mil | — | R$ 850 mil | EDUCATIO SOLUÇÕES E SERVIÇOS EM EDUCAÇÃO LTDA | ··✓✓✓ | R$ 0,00 | R$ 3,8 mi | 5,4 (2025) | R$ 90 mil a R$ 280 mil |
| Flores | 2.709 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,3 (2025) | R$ 161 mil a R$ 500 mil |
| Floresta | 4.311 | — | — | — | R$ 607 mil | JC RAMOS & CARVALHO EMPREENDIMENTOS LTDA | ✓✓··✓ | R$ 268 mil | R$ 0,00 | 6,8 (2025) | R$ 256 mil a R$ 796 mil |
| Frei Miguelinho | 1.891 | — | — | R$ 125 mil | R$ 525 mil | empresa individual | ····✓ | R$ 728 mil | R$ 1,0 mi | 5,7 (2025) | R$ 112 mil a R$ 349 mil |
| Gameleira | 3.160 | — | R$ 158 mil | R$ 1,4 mi | R$ 764 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,4 (2025) | R$ 187 mil a R$ 584 mil |
| Garanhuns | 16.433 | — | — | — | R$ 30 mil | — | ✓✓··✓ | R$ 3,2 mi | R$ 0,00 | 6,0 (2025) | R$ 975 mil a R$ 3,0 mi |
| Glória do Goitá | 4.079 | — | — | R$ 210 mil | R$ 1,6 mi | SAPIENS COMERCIO & DISSEMINADORA DE CULTURA LTDA | ····✓ | R$ 1,6 mi | R$ 1,1 mi | 5,7 (2025) | R$ 242 mil a R$ 753 mil |
| Goiana | 10.622 | — | — | — | R$ 380 mil | ROBERTA M OLIVEIRA DE LIRA COMERCIO E SERVICOS | ✓✓✓✓✓ | R$ 0,00 | R$ 1,9 mi | 4,8 (2025) | R$ 630 mil a R$ 2,0 mi |
| Granito | 1.440 | — | R$ 54 mil | R$ 189 mil | R$ 132 mil | EDECIO FRANCELINO DOS SANTOS - SCOPSI - INSTITUTO CONTEMPORANEO DE PSICANALISE | ····✓ | R$ 554 mil | R$ 0,00 | 5,5 (2025) | R$ 85 mil a R$ 266 mil |
| Gravatá | 8.018 | — | R$ 18 mil | R$ 4,6 mi | R$ 287 mil | EDITORA E DISTRIBUIDORA DIVERTOTECA LTDA | ·✓··✓ | R$ 1,2 mi | R$ 1,8 mi | 5,3 (2025) | R$ 476 mil a R$ 1,5 mi |
| Iati | 3.028 | — | — | — | — | — | ····✓ | R$ 1,2 mi | R$ 772 mil | 5,3 (2025) | R$ 180 mil a R$ 559 mil |
| Ibimirim | 3.373 | — | R$ 1,2 mi | R$ 1,6 mi | R$ 146 mil | ARCOPAPER LTDA | ····✓ | R$ 1,3 mi | R$ 1,7 mi | 5,5 (2025) | R$ 200 mil a R$ 623 mil |
| Ibirajuba | 1.156 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 809 mil | 5,8 (2025) | R$ 69 mil a R$ 213 mil |
| Igarassu | 14.242 | R$ 3,5 mi | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,0 (2025) | R$ 845 mil a R$ 2,6 mi |
| Iguaracy | 1.730 | — | — | — | — | — | ·✓··✓ | R$ 291 mil | R$ 0,00 | 6,3 (2025) | R$ 103 mil a R$ 319 mil |
| Ilha de Itamaracá | 2.018 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 906 mil | 5,0 (2025) | R$ 120 mil a R$ 373 mil |
| Inajá | 3.817 | — | R$ 474 mil | R$ 381 mil | R$ 2,7 mi | empresa individual | ✓✓··✓ | R$ 223 mil | R$ 0,00 | 6,6 (2025) | R$ 226 mil a R$ 705 mil |
| Ingazeira | 865 | R$ 51 mil | R$ 45 mil | R$ 76 mil | R$ 36 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,3 (2025) | R$ 51 mil a R$ 160 mil |
| Ipojuca | 20.894 | — | R$ 2,4 mi | R$ 14,2 mi | R$ 8,2 mi | PROTECNUS REPRESENTACOES E DISTRIBUICAO DE PRODUTOS E SERVICOS EDUCACIONAIS, CONSULTORIA E TECNOLOGIA LTDA | ✓✓✓✓· | R$ 4,7 mi | R$ 0,00 | 5,3 (2025) | R$ 1,2 mi a R$ 3,9 mi |
| Ipubi | 6.415 | — | — | — | — | — | ✓✓··✓ | R$ 990 mil | R$ 0,00 | 5,7 (2025) | R$ 381 mil a R$ 1,2 mi |
| Itacuruba | 701 | — | — | R$ 42 mil | — | — | ····✓ | R$ 270 mil | R$ 175 mil | 5,6 (2025) | R$ 42 mil a R$ 129 mil |
| Itambé | 3.995 | — | — | R$ 3,8 mi | R$ 657 mil | LIMA & MEDEIROS PROMOCOES DE VENDAS LTDA - ME | ✓✓··✓ | R$ 704 mil | R$ 2,3 mi | 5,0 (2025) | R$ 237 mil a R$ 738 mil |
| Itapetim | 2.060 | — | R$ 313 mil | R$ 882 mil | R$ 356 mil | empresa individual | ·✓·✓✓ | R$ 195 mil | R$ 0,00 | 6,6 (2025) | R$ 122 mil a R$ 380 mil |
| Itapissuma | 3.922 | — | — | R$ 455 mil | R$ 1,1 mi | empresa individual | ✓✓··✓ | R$ 669 mil | R$ 0,00 | 5,9 (2025) | R$ 233 mil a R$ 724 mil |
| Itaquitinga | 1.912 | — | — | — | — | — | ✓✓··✓ | R$ 276 mil | R$ 4,5 mi | 5,3 (2025) | R$ 113 mil a R$ 353 mil |
| Itaíba | 4.720 | — | — | R$ 1,9 mi | R$ 222 mil | INTERDISCIPLINAR EDUCACIONAL LTDA | ✓✓··✓ | R$ 267 mil | R$ 1,9 mi | 5,3 (2025) | R$ 280 mil a R$ 872 mil |
| Jaboatão dos Guararapes | 59.481 | R$ 10,2 mi | R$ 771 mil | — | — | Texgraf Editora LTDA | ✓✓··✓ | R$ 9,3 mi | R$ 0,00 | 5,5 (2025) | R$ 3,5 mi a R$ 11,0 mi |
| Jaqueira | 2.049 | — | — | — | R$ 32 mil | GRIEBLER E GRIEBLER LTDA. | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,0 (2025) | R$ 122 mil a R$ 378 mil |
| Jataúba | 3.031 | — | R$ 405 mil | R$ 576 mil | R$ 351 mil | ELLOELLA DISTRIBUIDORA LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 1,2 mi | 5,7 (2025) | R$ 180 mil a R$ 560 mil |
| Jatobá | 1.461 | — | — | — | — | — | ····✓ | R$ 562 mil | R$ 2,3 mi | 5,7 (2025) | R$ 87 mil a R$ 270 mil |
| Joaquim Nabuco | 2.159 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 670 mil | 5,3 (2025) | R$ 128 mil a R$ 399 mil |
| João Alfredo | 4.104 | — | R$ 1,1 mi | R$ 4,9 mi | R$ 3,0 mi | empresa individual | ·✓··✓ | R$ 587 mil | R$ 0,00 | 5,4 (2025) | R$ 243 mil a R$ 758 mil |
| Jucati | 2.291 | — | — | — | — | — | ····✓ | R$ 882 mil | R$ 457 mil | 6,3 (2025) | R$ 136 mil a R$ 423 mil |
| Jupi | 3.412 | — | R$ 74 mil | — | — | empresa individual | ····✓ | R$ 1,3 mi | R$ 0,00 | 6,0 (2025) | R$ 202 mil a R$ 630 mil |
| Jurema | 2.832 | — | — | R$ 2,0 mi | R$ 806 mil | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI | ··✓✓· | R$ 645 mil | R$ 2,1 mi | 5,2 (2025) | R$ 168 mil a R$ 523 mil |
| Lagoa Grande | 4.737 | — | — | R$ 13,4 mi | R$ 211 mil | FUNDAMENTAL REPRESENTACAO E DISTRIBUICAO LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,7 (2025) | R$ 281 mil a R$ 875 mil |
| Lagoa de Itaenga | 2.497 | R$ 32 mil | R$ 257 mil | R$ 593 mil | R$ 626 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 264 mil | 5,3 (2025) | R$ 148 mil a R$ 461 mil |
| Lagoa do Carro | 2.641 | — | — | R$ 837 mil | R$ 575 mil | COONSULT COOPERATIVA DE TRABALHO EM CONSULTORIA E SERVICOS TECNICOS | ··✓✓✓ | R$ 0,00 | R$ 27 mil | 6,0 (2025) | R$ 157 mil a R$ 488 mil |
| Lagoa do Ouro | 2.114 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 2,1 mi | 6,8 (2025) | R$ 125 mil a R$ 390 mil |
| Lagoa dos Gatos | 2.338 | R$ 232 mil | R$ 81 mil | R$ 1,2 mi | — | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,2 (2025) | R$ 139 mil a R$ 432 mil |
| Lajedo | 7.357 | — | R$ 4,1 mi | R$ 3,4 mi | — | EDITORA LUME LTDA ME | ✓✓✓✓✓ | R$ 0,00 | R$ 1,4 mi | 5,5 (2025) | R$ 436 mil a R$ 1,4 mi |
| Limoeiro | 5.737 | — | R$ 1,9 mi | R$ 2,3 mi | R$ 2,3 mi | ARRECIFES INDUSTRIA E COMERCIO LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 567 mil | 5,9 (2025) | R$ 340 mil a R$ 1,1 mi |
| Macaparana | 3.504 | — | R$ 175 mil | — | — | empresa individual | ✓✓··✓ | R$ 565 mil | R$ 92 mil | 5,6 (2025) | R$ 208 mil a R$ 647 mil |
| Machados | 2.028 | — | R$ 673 mil | R$ 1,2 mi | R$ 860 mil | COONSULT COOPERATIVA DE TRABALHO EM CONSULTORIA E SERVICOS TECNICOS | ✓✓··✓ | R$ 314 mil | R$ 0,00 | 6,0 (2025) | R$ 120 mil a R$ 375 mil |
| Manari | 4.507 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 3,4 mi | 5,0 (2025) | R$ 267 mil a R$ 832 mil |
| Maraial | 1.808 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,6 (2025) | R$ 107 mil a R$ 334 mil |
| Mirandiba | 2.578 | — | R$ 58 mil | R$ 1,0 mi | R$ 1,5 mi | EDITORA TRATO LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,8 (2025) | R$ 153 mil a R$ 476 mil |
| Moreilândia | 1.595 | — | — | — | — | — | ·✓·✓✓ | R$ 48 mil | R$ 3,5 mi | 5,3 (2025) | R$ 95 mil a R$ 295 mil |
| Moreno | 5.882 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 2,3 mi | 5,1 (2025) | R$ 349 mil a R$ 1,1 mi |
| Nazaré da Mata | 2.605 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 1,5 mi | 5,2 (2025) | R$ 155 mil a R$ 481 mil |
| Olinda | 25.026 | — | — | R$ 165 mil | R$ 449 mil | ACOSTA ASSESSORIA EDUCACIONAL LTDA. | ✓✓··✓ | R$ 4,3 mi | R$ 0,00 | 5,6 (2025) | R$ 1,5 mi a R$ 4,6 mi |
| Orobó | 3.764 | — | R$ 1,7 mi | R$ 4,7 mi | R$ 122 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ····✓ | R$ 1,4 mi | R$ 0,00 | 6,4 (2025) | R$ 223 mil a R$ 695 mil |
| Orocó | 2.771 | — | — | R$ 200 mil | — | ESTRATEGIAS DE MARKETING E DESENVOLVIMENTO HUMANO LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 2,0 mi | 5,6 (2025) | R$ 164 mil a R$ 512 mil |
| Ouricuri | 7.968 | — | — | — | — | — | ···✓✓ | R$ 1,8 mi | R$ 3,5 mi | 4,7 (2025) | R$ 473 mil a R$ 1,5 mi |
| Palmares | 7.055 | — | R$ 4,1 mi | R$ 11,4 mi | R$ 3,2 mi | EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA | ✓✓··✓ | R$ 1,0 mi | R$ 0,00 | 5,9 (2025) | R$ 419 mil a R$ 1,3 mi |
| Palmeirina | 1.112 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 2,9 mi | 5,1 (2025) | R$ 66 mil a R$ 205 mil |
| Panelas | 4.951 | — | — | R$ 3,6 mi | R$ 109 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ✓✓✓✓· | R$ 1,3 mi | R$ 0,00 | 7,0 (2025) | R$ 294 mil a R$ 914 mil |
| Paranatama | 2.284 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 113 mil | 5,9 (2025) | R$ 136 mil a R$ 422 mil |
| Parnamirim | 3.169 | — | — | — | — | — | ✓·✓✓✓ | R$ 0,00 | R$ 1,4 mi | 5,5 (2025) | R$ 188 mil a R$ 585 mil |
| Passira | 3.783 | — | — | — | — | — | ✓✓✓✓· | R$ 862 mil | R$ 1,1 mi | 6,0 (2025) | R$ 224 mil a R$ 699 mil |
| Paudalho | 8.292 | — | R$ 57 mil | R$ 8,4 mi | R$ 488 mil | SAPIENS COMERCIO & DISSEMINADORA DE CULTURA LTDA | ✓·✓✓✓ | R$ 0,00 | R$ 709 mil | 6,0 (2025) | R$ 492 mil a R$ 1,5 mi |
| Paulista | 21.106 | — | R$ 25 mil | R$ 823 mil | R$ 7,5 mi | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | ✓✓··✓ | R$ 3,3 mi | R$ 0,00 | 5,7 (2025) | R$ 1,3 mi a R$ 3,9 mi |
| Pedra | 2.791 | — | — | R$ 69 mil | R$ 242 mil | empresa individual | ····✓ | R$ 1,1 mi | R$ 3,0 mi | 5,7 (2025) | R$ 166 mil a R$ 515 mil |
| Pesqueira | 8.104 | — | R$ 43 mil | R$ 5,4 mi | R$ 843 mil | GRAFICA COLORIR LTDA | ·✓··✓ | R$ 1,4 mi | R$ 263 mil | 6,6 (2025) | R$ 481 mil a R$ 1,5 mi |
| Petrolina | 57.940 | — | R$ 71,0 mi | R$ 5,0 mi | R$ 320 mil | APRENDER MAIS DISTRIBUIDORA DE LIVROS LTDA | ✓✓··✓ | R$ 9,1 mi | R$ 0,00 | 6,2 (2025) | R$ 3,4 mi a R$ 10,7 mi |
| Petrolândia | 5.944 | — | — | — | — | — | ····· | R$ 3,6 mi | R$ 0,00 | 6,0 (2025) | R$ 353 mil a R$ 1,1 mi |
| Pombos | 3.338 | — | — | R$ 60 mil | — | empresa individual | ····✓ | R$ 1,3 mi | R$ 2,4 mi | 5,4 (2025) | R$ 198 mil a R$ 616 mil |
| Poção | 1.759 | — | — | — | — | — | ✓✓··✓ | R$ 119 mil | R$ 1,6 mi | 5,2 (2025) | R$ 104 mil a R$ 325 mil |
| Primavera | 1.598 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,1 (2025) | R$ 95 mil a R$ 295 mil |
| Quipapá | 3.053 | — | — | R$ 518 mil | R$ 1,7 mi | EDITORA LUME LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,5 (2025) | R$ 181 mil a R$ 564 mil |
| Quixaba | 1.954 | — | — | R$ 238 mil | — | GLOBAL COMERCIO DE VARIEDADES LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 7,0 (2025) | R$ 116 mil a R$ 361 mil |
| Recife | 94.975 | — | R$ 33,6 mi | R$ 31,8 mi | R$ 9,6 mi | MASTER INDUSTRIA E COMERCIO LTDA | ✓✓··✓ | R$ 15,2 mi | R$ 0,00 | 5,8 (2025) | R$ 5,6 mi a R$ 17,5 mi |
| Riacho das Almas | 3.764 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 657 mil | 5,5 (2025) | R$ 223 mil a R$ 695 mil |
| Ribeirão | 4.024 | — | R$ 26 mil | R$ 885 mil | R$ 381 mil | DIDÁTICOS EDITORA LTDA | ··✓✓✓ | R$ 0,00 | R$ 1,2 mi | 7,2 (2025) | R$ 239 mil a R$ 743 mil |
| Rio Formoso | 4.150 | — | R$ 210 mil | R$ 263 mil | R$ 78 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 8,1 (2025) | R$ 246 mil a R$ 766 mil |
| Sairé | 1.431 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,0 (2025) | R$ 85 mil a R$ 264 mil |
| Salgadinho | 865 | — | — | — | — | — | ···✓✓ | R$ 199 mil | R$ 0,00 | 6,1 (2025) | R$ 51 mil a R$ 160 mil |
| Salgueiro | 8.036 | — | — | R$ 470 mil | R$ 623 mil | DISTRIBUIDORA DE PRODUTOS AGRESTE MERIDIONAL LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,2 (2025) | R$ 477 mil a R$ 1,5 mi |
| Saloá | 2.810 | — | R$ 655 mil | — | R$ 674 mil | MASTER DISTRIBUIDORA DE PRODUTOS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,8 (2025) | R$ 167 mil a R$ 519 mil |
| Sanharó | 3.115 | — | R$ 2,0 mi | R$ 1,4 mi | R$ 797 mil | empresa individual | ····✓ | R$ 1,2 mi | R$ 0,00 | 5,6 (2025) | R$ 185 mil a R$ 575 mil |
| Santa Cruz | 2.727 | — | — | — | — | — | ✓✓··✓ | R$ 276 mil | R$ 1,6 mi | 6,6 (2025) | R$ 162 mil a R$ 504 mil |
| Santa Cruz da Baixa Verde | 1.868 | — | R$ 425 mil | R$ 1,5 mi | R$ 308 mil | LITEREDUC COMERCIO E SERVICOS LTDA | ✓✓✓✓· | R$ 441 mil | R$ 0,00 | 6,0 (2025) | R$ 111 mil a R$ 345 mil |
| Santa Cruz do Capibaribe | 14.388 | — | R$ 848 mil | R$ 2,4 mi | R$ 80 mil | EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA | ·✓··✓ | R$ 1,3 mi | R$ 0,00 | 5,6 (2025) | R$ 854 mil a R$ 2,7 mi |
| Santa Filomena | 2.083 | — | R$ 39 mil | — | — | empresa individual | ✓✓✓·✓ | R$ 168 mil | R$ 4,6 mi | 5,3 (2025) | R$ 124 mil a R$ 385 mil |
| Santa Maria da Boa Vista | 7.618 | — | — | R$ 1,0 mi | R$ 1,3 mi | SFV EDITORA E EMPREENDIMENTOS EIRELI | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,9 (2025) | R$ 452 mil a R$ 1,4 mi |
| Santa Maria do Cambucá | 2.010 | — | — | R$ 497 mil | R$ 660 mil | EDITORA LUME LTDA ME | ··✓✓✓ | R$ 0,00 | R$ 2,6 mi | 5,4 (2025) | R$ 119 mil a R$ 371 mil |
| Santa Terezinha | 1.582 | — | R$ 22 mil | — | — | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 698 mil | 6,4 (2025) | R$ 94 mil a R$ 292 mil |
| Serra Talhada | 11.876 | — | R$ 1,1 mi | R$ 678 mil | — | EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,1 (2025) | R$ 705 mil a R$ 2,2 mi |
| Serrita | 3.435 | — | — | — | — | — | ·✓··✓ | R$ 215 mil | R$ 832 mil | 6,0 (2025) | R$ 204 mil a R$ 634 mil |
| Sertânia | 4.262 | — | R$ 43 mil | R$ 1,1 mi | — | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 1,5 mi | 5,7 (2025) | R$ 253 mil a R$ 787 mil |
| Sirinhaém | 5.902 | — | R$ 253 mil | — | — | PLENO CONSULTORIA E PROJETOS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,3 (2025) | R$ 350 mil a R$ 1,1 mi |
| Solidão | 1.193 | — | R$ 68 mil | R$ 263 mil | R$ 48 mil | GRAFICA E EDITORA POSIGRAF LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 7,6 (2025) | R$ 71 mil a R$ 220 mil |
| Surubim | 6.379 | — | — | R$ 1,5 mi | R$ 4,9 mi | GRAFICA FONSECA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 1,3 mi | 6,2 (2025) | R$ 378 mil a R$ 1,2 mi |
| São Benedito do Sul | 1.748 | — | — | — | — | — | ·✓··✓ | R$ 247 mil | R$ 0,00 | 5,7 (2025) | R$ 104 mil a R$ 323 mil |
| São Bento do Una | 7.891 | — | R$ 212 mil | R$ 55 mil | R$ 555 mil | COONSULT COOPERATIVA DE TRABALHO EM CONSULTORIA E SERVICOS TECNICOS | ·✓··✓ | R$ 1,2 mi | R$ 787 mil | 6,1 (2025) | R$ 468 mil a R$ 1,5 mi |
| São Caitano | 5.069 | — | R$ 1,7 mi | R$ 914 mil | R$ 805 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 1,3 mi | 5,1 (2025) | R$ 301 mil a R$ 936 mil |
| São Joaquim do Monte | 3.250 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 162 mil | 5,7 (2025) | R$ 193 mil a R$ 600 mil |
| São José da Coroa Grande | 3.766 | — | — | — | — | — | ✓✓··✓ | R$ 529 mil | R$ 1,8 mi | 4,5 (2025) | R$ 223 mil a R$ 695 mil |
| São José do Belmonte | 5.145 | — | R$ 492 mil | R$ 603 mil | R$ 117 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 1,1 mi | 6,2 (2025) | R$ 305 mil a R$ 950 mil |
| São José do Egito | 4.375 | — | — | R$ 975 mil | R$ 2,0 mi | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,0 (2025) | R$ 260 mil a R$ 808 mil |
| São João | 3.994 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 2,3 mi | 5,8 (2025) | R$ 237 mil a R$ 738 mil |
| São Lourenço da Mata | 12.922 | — | R$ 3,9 mi | R$ 7,6 mi | R$ 7,5 mi | EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 1,3 mi | 5,2 (2025) | R$ 767 mil a R$ 2,4 mi |
| São Vicente Férrer | 2.424 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 2,6 mi | 5,5 (2025) | R$ 144 mil a R$ 448 mil |
| Tabira | 3.867 | — | — | R$ 249 mil | R$ 807 mil | FIXAR EDITORA LTDA | ✓✓✓✓· | R$ 935 mil | R$ 1,3 mi | 6,1 (2025) | R$ 229 mil a R$ 714 mil |
| Tacaimbó | 1.653 | — | — | R$ 429 mil | R$ 645 mil | AVANTE ASSESSORIA E CONSULTORIA EDUCACIONAL LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 2,9 mi | 5,1 (2025) | R$ 98 mil a R$ 305 mil |
| Tacaratu | 2.809 | — | — | — | — | — | ·✓✓✓· | R$ 338 mil | R$ 0,00 | 5,7 (2025) | R$ 167 mil a R$ 519 mil |
| Tamandaré | 3.946 | — | — | — | — | — | ✓✓··✓ | R$ 252 mil | R$ 763 mil | 6,0 (2025) | R$ 234 mil a R$ 729 mil |
| Taquaritinga do Norte | 3.591 | — | — | R$ 323 mil | R$ 242 mil | COONSULT COOPERATIVA DE TRABALHO EM CONSULTORIA E SERVICOS TECNICOS | ····✓ | R$ 1,4 mi | R$ 701 mil | 5,6 (2025) | R$ 213 mil a R$ 663 mil |
| Terezinha | 1.348 | — | — | — | — | — | ····✓ | R$ 519 mil | R$ 540 mil | 6,6 (2025) | R$ 80 mil a R$ 249 mil |
| Terra Nova | 1.700 | — | — | R$ 465 mil | — | MV MOVEIS LTDA | ✓✓✓✓· | R$ 404 mil | R$ 0,00 | 6,4 (2025) | R$ 101 mil a R$ 314 mil |
| Timbaúba | 4.747 | — | — | R$ 782 mil | R$ 628 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,8 (2025) | R$ 282 mil a R$ 877 mil |
| Toritama | 7.979 | R$ 55 mil | R$ 153 mil | R$ 1,0 mi | R$ 695 mil | IPESPE INST DE PESQUISAS SOCIAIS POLÍTICAS E ECONOMICAS | ····✓ | R$ 3,1 mi | R$ 394 mil | 5,3 (2025) | R$ 473 mil a R$ 1,5 mi |
| Tracunhaém | 1.743 | — | — | — | — | — | ····✓ | R$ 671 mil | R$ 0,00 | 5,7 (2025) | R$ 103 mil a R$ 322 mil |
| Trindade | 5.462 | — | — | — | — | — | ✓✓··✓ | R$ 328 mil | R$ 345 mil | 5,8 (2025) | R$ 324 mil a R$ 1,0 mi |
| Triunfo | 2.347 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,4 (2025) | R$ 139 mil a R$ 433 mil |
| Tupanatinga | 4.301 | — | R$ 1,2 mi | R$ 1,5 mi | R$ 20 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 1,9 mi | 5,9 (2025) | R$ 255 mil a R$ 794 mil |
| Tuparetama | 1.482 | — | — | R$ 223 mil | — | FIXAR EDITORA LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,6 (2025) | R$ 88 mil a R$ 274 mil |
| Venturosa | 2.380 | — | — | R$ 250 mil | R$ 869 mil | PAPELARIA COMPASSO EIRELI | ··✓✓✓ | R$ 0,00 | R$ 2,6 mi | 6,4 (2025) | R$ 141 mil a R$ 440 mil |
| Verdejante | 1.522 | — | — | R$ 110 mil | R$ 60 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 783 mil | 5,1 (2025) | R$ 90 mil a R$ 281 mil |
| Vertente do Lério | 1.639 | R$ 54 mil | R$ 521 mil | R$ 617 mil | R$ 3,5 mi | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVIÇOS EDUCACIONAIS EIRELI | ✓✓✓✓✓ | R$ 0,00 | R$ 650 mil | 7,2 (2025) | R$ 97 mil a R$ 303 mil |
| Vertentes | 3.153 | — | R$ 1,1 mi | — | R$ 786 mil | TOP WORK LTDA | ··✓✓✓ | R$ 0,00 | R$ 106 mil | 5,4 (2025) | R$ 187 mil a R$ 582 mil |
| Vicência | 4.171 | — | R$ 102 mil | R$ 264 mil | — | empresa individual | ····✓ | R$ 1,6 mi | R$ 767 mil | 5,1 (2025) | R$ 247 mil a R$ 770 mil |
| Vitória de Santo Antão | 14.503 | — | R$ 5,6 mi | R$ 11,6 mi | R$ 15,0 mi | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 913 mil | 5,5 (2025) | R$ 860 mil a R$ 2,7 mi |
| Xexéu | 2.740 | — | — | — | — | — | ··✓✓· | R$ 645 mil | R$ 0,00 | 5,6 (2025) | R$ 163 mil a R$ 506 mil |
| Água Preta | 3.636 | — | R$ 160 mil | R$ 58 mil | — | empresa individual | ✓✓✓✓· | R$ 816 mil | R$ 624 mil | 5,2 (2025) | R$ 216 mil a R$ 671 mil |
| Águas Belas | 6.495 | — | — | — | — | — | ··✓✓· | R$ 1,5 mi | R$ 2,6 mi | 5,2 (2025) | R$ 385 mil a R$ 1,2 mi |
