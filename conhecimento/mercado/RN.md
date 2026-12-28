# Especialista em oportunidade: Rio Grande do Norte (RN)

> **Base interna da equipe do EduTrilha.** Não é para o gestor da rede. Responde: quem compra o quê, quem vende para várias redes (concorrentes), o que se vende e por quanto, quem perdeu dinheiro com o VAAR e o ICMS educacional, e onde o EduTrilha cabe e a que preço. Gerado em 28/12/2026 por `specs/20261225-1800-mercado-pe-se-pb-rn/scripts/especialista_mercado.py --uf RN`. Regenerar quando chegar compra nova. Como ler e regras: [README.md](README.md).

**Fato** é número com fonte e ano. **Leitura** (marcada com 💡) é interpretação ou hipótese para conversar, não dado.

## 0. Cobertura e filtro

- **Compras**: PNCP, arquivo `compras_educacao_RN.jsonl`, 3135 linhas (compra × fornecedor), 155 redes municipais e a secretaria estadual. Por ano: 2022: 2, 2023: 37, 2024: 702, 2025: 1208, 2026: 1186. 2023 quase não aparece: o PNCP só virou obrigatório para os municípios em 2024. 2026 vai até a data da coleta (dezembro).
- **Valor** é o homologado ou contratado, não o pago.
- **Fora da coleta**: merenda, transporte escolar, obra, uniforme e limpeza (o coletor não guarda). Compra feita fora do PNCP (portal próprio, empenho sem processo) também não aparece.
- **VAAR**: FNDE, valor de 2023 a 2025, previsto de 2026, habilitação de 2027 com motivo. **ICMS**: portaria do estado (ver seção 5). **Ideb**: rede municipal, última edição. **Matrículas**: rede municipal, Censo Escolar.

Filtro do que é educação (o que ficou fora da soma, por camada):

| Camada | Linhas | Valor |
|---|---|---|
| ok | 1281 | R$ 280,9 mi |
| software de outra área (saúde, tributos, folha…) | 1025 | R$ 183,0 mi |
| comprado por unidade de outra área (saúde, assistência, cultura…) | 220 | R$ 32,7 mi |
| objeto não é solução educacional (show, hotel, buffet, aluguel, serviço jurídico) | 231 | R$ 22,0 mi |
| serviço administrativo ou de outra área (contábil, licitação, RH, convênios, engenharia, energia) | 58 | R$ 7,6 mi |
| valor fora do comum (mais de R$ 3.000 por aluno da rede): a conferir | 1 | R$ 3,3 mi |
| fornecedor é banco (boleto, cartão, pagamento ou registro errado no PNCP) | 2 | R$ 231 mil |
| mobiliário (mesa, cadeira, armário): não é solução educacional | 14 | R$ 158 mil |
| unidade genérica e objeto sem menção à educação | 1 | R$ 38 mil |
| sem valor homologado (aberta, sem resultado ou cancelada) | 302 | — |

**Entram nas contas: 1281 linhas de 2023 a 2026, R$ 280,9 mi** (R$ 162,6 mi das prefeituras e R$ 118,3 mi da secretaria estadual).

Valores fora do comum (fora da soma; quase sempre erro de digitação, conferir no link):

| Rede | Ano | Valor publicado | Matrículas | Objeto | Link |
|---|---|---|---|---|---|
| Florânia | 2025 | R$ 3,3 mi | 1.059 | AQUISIÇÃO DE KIT MATERIAL ESCOLAR | https://pncp.gov.br/app/editais/08181562000190/2025/11 |

## 1. Resumo

**Fatos**

- Prefeituras de RN, compras de educação no PNCP: 2023: R$ 728 mil (10 redes); 2024: R$ 29,8 mi (77 redes); 2025: R$ 72,5 mi (107 redes); 2026: R$ 59,6 mi (111 redes).
- No que o EduTrilha oferece (formação, material didático, avaliação e questões, plataforma, programa pedagógico): 2023: R$ 112 mil; 2024: R$ 18,1 mi; 2025: R$ 54,5 mi; 2026: R$ 46,9 mi.
- Sem disputa (dispensa ou inexigibilidade): 59% do valor nessas categorias.

- VAAR: em 2025, 74 de 167 redes ficaram sem; 61 perderam o VAAR que já recebiam em algum ano de 2024 a 2027; 24 não estão habilitadas para 2027.
- ICMS: 105 redes abaixo da média do estado no índice educacional, R$ 52,0 mi por ano em jogo.
- Preço que o mercado paga no que o EduTrilha oferece: mediana R$ 104,60 por aluno por ano; teto da dispensa R$ 70 mil.

**Leitura 💡**: Natal, Parnamirim, Macaíba, Mossoró, Santa Cruz, São Vicente, Pedra Grande, Senador Elói de Souza são as redes com mais dinheiro em jogo (seção 6). Os fornecedores presentes em mais redes estão na seção 3.


## 2. Quem compra

### Por esfera e ano

| Esfera | 2023 | 2024 | 2025 | 2026 | Total |
|---|---|---|---|---|---|
| Prefeituras | R$ 728 mil | R$ 29,8 mi | R$ 72,5 mi | R$ 59,6 mi | R$ 162,6 mi |
| Secretaria estadual | R$ 0,00 | R$ 0,00 | R$ 58,7 mi | R$ 59,6 mi | R$ 118,3 mi |

### As 30 redes que mais compraram (2023–2026)

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 | Total | R$ por aluno/ano (média 2024–26) |
|---|---|---|---|---|---|---|---|
| Passa e Fica | 2.494 | — | R$ 3,6 mi | R$ 8,4 mi | R$ 5,2 mi | R$ 17,2 mi | R$ 2 mil |
| Serra do Mel | 2.751 | — | R$ 23 mil | R$ 11,3 mi | R$ 2,1 mi | R$ 13,4 mi | R$ 2 mil |
| Nísia Floresta | 6.043 | — | R$ 364 mil | R$ 10,4 mi | R$ 1,8 mi | R$ 12,6 mi | R$ 695,23 |
| Nova Cruz | 4.151 | — | R$ 2,1 mi | R$ 2,1 mi | R$ 7,5 mi | R$ 11,7 mi | R$ 942,56 |
| Touros | 6.024 | R$ 22 mil | R$ 991 mil | R$ 5,7 mi | R$ 2,3 mi | R$ 9,0 mi | R$ 496,74 |
| São José de Mipibu | 8.591 | — | R$ 28 mil | R$ 4,5 mi | R$ 703 mil | R$ 5,2 mi | R$ 201,96 |
| Extremoz | 9.991 | R$ 47 mil | R$ 109 mil | R$ 3,8 mi | R$ 959 mil | R$ 4,9 mi | R$ 163,49 |
| São Gonçalo do Amarante | 13.089 | — | — | R$ 750 mil | R$ 3,8 mi | R$ 4,6 mi | R$ 115,98 |
| Natal | 54.645 | — | R$ 3,9 mi | R$ 90 mil | R$ 239 mil | R$ 4,3 mi | R$ 25,98 |
| Mossoró | 18.991 | R$ 481 mil | R$ 2,2 mi | R$ 1,2 mi | R$ 119 mil | R$ 4,0 mi | R$ 61,06 |
| Macaíba | 8.213 | — | R$ 227 mil | R$ 1,1 mi | R$ 2,4 mi | R$ 3,7 mi | R$ 151,24 |
| Apodi | 2.761 | — | — | — | R$ 3,1 mi | R$ 3,1 mi | R$ 371,79 |
| Carnaúba dos Dantas | 1.188 | — | R$ 373 mil | R$ 692 mil | R$ 1,9 mi | R$ 2,9 mi | R$ 821,83 |
| Lagoa Nova | 2.719 | R$ 24 mil | R$ 1,0 mi | R$ 810 mil | R$ 959 mil | R$ 2,8 mi | R$ 345,15 |
| Vera Cruz | 2.459 | — | R$ 2,7 mi | — | — | R$ 2,7 mi | R$ 364,69 |
| Bom Jesus | 1.807 | — | R$ 1,3 mi | R$ 2 mil | R$ 1,2 mi | R$ 2,5 mi | R$ 469,27 |
| Ceará-Mirim | 9.851 | R$ 46 mil | R$ 1,8 mi | R$ 106 mil | R$ 221 mil | R$ 2,2 mi | R$ 73,11 |
| Ielmo Marinho | 2.569 | R$ 29 mil | — | R$ 1,7 mi | R$ 368 mil | R$ 2,1 mi | R$ 268,39 |
| Canguaretama | 5.823 | — | R$ 1,5 mi | R$ 552 mil | — | R$ 2,1 mi | R$ 117,47 |
| Baía Formosa | 1.311 | — | — | R$ 264 mil | R$ 1,7 mi | R$ 2,0 mi | R$ 503,43 |
| Serra Caiada | 2.505 | — | R$ 199 mil | R$ 1,3 mi | R$ 427 mil | R$ 1,9 mi | R$ 257,62 |
| Currais Novos | 4.214 | — | R$ 243 mil | R$ 635 mil | R$ 1,0 mi | R$ 1,9 mi | R$ 150,00 |
| Santo Antônio | 2.072 | — | — | R$ 703 mil | R$ 1,2 mi | R$ 1,9 mi | R$ 301,68 |
| Janduís | 924 | — | R$ 1,0 mi | R$ 546 mil | R$ 193 mil | R$ 1,8 mi | R$ 638,07 |
| Santa Cruz | 3.985 | — | R$ 493 mil | R$ 1,0 mi | R$ 72 mil | R$ 1,6 mi | R$ 133,66 |
| Martins | 1.098 | — | — | R$ 1,0 mi | R$ 402 mil | R$ 1,4 mi | R$ 437,85 |
| Goianinha | 6.142 | — | R$ 502 mil | R$ 106 mil | R$ 797 mil | R$ 1,4 mi | R$ 76,30 |
| Caraúbas | 2.492 | — | R$ 4 mil | — | R$ 1,4 mi | R$ 1,4 mi | R$ 186,79 |
| Serra Negra do Norte | 794 | — | R$ 260 mil | R$ 538 mil | R$ 572 mil | R$ 1,4 mi | R$ 574,71 |
| Areia Branca | 2.861 | — | — | R$ 1,0 mi | R$ 329 mil | R$ 1,4 mi | R$ 159,13 |

35 de 167 redes não têm compra de educação no PNCP de 2023 a 2026 (anexo).

### Secretaria estadual: maiores compras

| Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto |
|---|---|---|---|---|---|
| 2026 | R$ 31,0 mi | formação e acompanhamento | FUNDACAO GETULIO VARGAS | Inexigibilidade | Contratação de serviços técnicos especializados, de natureza intelectual e continuidade, para apoiar a melhoria do fluxo… |
| 2025 | R$ 31,0 mi | material didático e sistema de ensino | FUNDACAO GETULIO VARGAS | Inexigibilidade | Contratação de Instituição Brasileira de inquestionável reputação ética e profissional e notórios saberes para realizar … |
| 2026 | R$ 28,6 mi | formação e acompanhamento | FUNDACAO GETULIO VARGAS | Inexigibilidade | Contratação de serviços para realização de formações de profissionais dos anos iniciais do Ensino Fundamental, no contex… |
| 2025 | R$ 21,7 mi | software de gestão escolar | FUNDACAO GETULIO VARGAS | Inexigibilidade | Contratação de serviços técnicos especializados para apoiar a gestão da aprendizagem e do fluxo escolar dos estudantes d… |
| 2025 | R$ 6,0 mi | formação e acompanhamento | FUNDACAO GETULIO VARGAS | Inexigibilidade | Contratação de serviços técnicos especializados para apoio à implementação do Programa Brasil Alfabetizado (PBA) no Esta… |

## 3. Quem vende para várias redes (concorrentes)

**Fato**: 522 fornecedores com CNPJ venderam; 141 venderam para 2 redes ou mais. Ordem: número de redes, depois valor. Empresa com nome de pessoa aparece como "empresa individual", sem CNPJ.

| Fornecedor | CNPJ | Redes | Valor | Compras | Anos | O que vende (valor) | Sem disputa | Ata ou adesão | Maiores clientes |
|---|---|---|---|---|---|---|---|---|---|
| SIG SOFTWARE  CONSULTORIA EM TECNOLOGIA DA INFORMACAO LTDA | 13406686000167 | 36 | R$ 2,6 mi | 50 | 2023–2026 | software de gestão escolar R$ 2,4 mi; formação e acompanhamento R$ 160 mil | 35% | 7 | Açu, Lagoa Nova, Areia Branca, Goianinha |
| empresa individual | — | 34 | R$ 288 mil | 78 | 2024–2026 | formação e acompanhamento R$ 254 mil; programa pedagógico (projetos, kits) R$ 34 mil | 100% | 0 | Açu, Carnaúba dos Dantas, São José de Mipibu, Martins |
| Pronai - Comércio de Livros - Ltda ME | 10748147000118 | 21 | R$ 387 mil | 22 | 2025–2026 | programa pedagógico (projetos, kits) R$ 258 mil; material didático e sistema de ensino R$ 129 mil | 98% | 1 | Lajes, Ielmo Marinho, Baía Formosa, Encanto |
| TOP DOWN Consultoria ltda | 40998734000126 | 19 | R$ 6,7 mi | 23 | 2024–2026 | software de gestão escolar R$ 6,7 mi | 41% | 8 | Bom Jesus, Areia Branca, Nísia Floresta, São José do Campestre |
| AGIR SOLUÇÕES EDUCACIONAIS E COMUNICAÇÃO LTDA | 45945910000185 | 16 | R$ 923 mil | 23 | 2024–2026 | formação e acompanhamento R$ 461 mil; programa pedagógico (projetos, kits) R$ 266 mil; material didático e sistema de ensino R$ 95 mil | 100% | 0 | Francisco Dantas, Baía Formosa, Baraúna, Fernando Pedroza |
| PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | 01146871000180 | 14 | R$ 6,0 mi | 19 | 2024–2026 | programa pedagógico (projetos, kits) R$ 3,8 mi; material didático e sistema de ensino R$ 2,3 mi | 90% | 1 | Santo Antônio, Extremoz, Vera Cruz, São Paulo do Potengi |
| GRAFICA E EDITORA POSIGRAF LTDA | 75104422000882 | 14 | R$ 2,2 mi | 19 | 2024–2026 | material didático e sistema de ensino R$ 1,7 mi; plataforma e conteúdo digital R$ 401 mil; software de gestão escolar R$ 56 mil | 96% | 1 | Caicó, Portalegre, Tangará, Ielmo Marinho |
| SERVICO NACIONAL DE APRENDIZAGEM COMERCIAL - SENAC - AR/RN | 03640285000113 | 13 | R$ 340 mil | 15 | 2024–2026 | cursos para alunos (profissionalizante, preparatório) R$ 217 mil; formação e acompanhamento R$ 123 mil | 100% | 0 | Macaíba, Várzea, Pau dos Ferros, Mossoró |
| CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | 07681440000109 | 12 | R$ 3,8 mi | 18 | 2024–2026 | material didático e sistema de ensino R$ 2,2 mi; software de gestão escolar R$ 1,3 mi; programa pedagógico (projetos, kits) R$ 333 mil | 100% | 1 | Carnaúba dos Dantas, Lagoa Nova, Encanto, Martins |
| PAPELARIA SANTA DULCE LTDA | 19210207000119 | 11 | R$ 652 mil | 14 | 2024–2026 | material escolar (consumo) R$ 553 mil; programa pedagógico (projetos, kits) R$ 100 mil | 24% | 8 | Ipanguaçu, Jucurutu, Serra Caiada, Caicó |
| FEELING COMERCIO E SERVICOS LTDA | 13578203000101 | 10 | R$ 20,0 mi | 12 | 2024–2026 | programa pedagógico (projetos, kits) R$ 11,4 mi; robótica e equipamento R$ 4,0 mi; material didático e sistema de ensino R$ 3,7 mi | 100% | 1 | Nova Cruz, Natal, Touros, Vera Cruz |
| EDITORA LUME LTDA | 37569205000100 | 10 | R$ 6,4 mi | 13 | 2024–2026 | material didático e sistema de ensino R$ 6,4 mi | 100% | 0 | Touros, Ceará-Mirim, Apodi, Caraúbas |
| empresa individual | — | 9 | R$ 7,4 mi | 13 | 2024–2026 | material didático e sistema de ensino R$ 3,7 mi; avaliação, simulado e questões R$ 3,4 mi; software de gestão escolar R$ 208 mil | 100% | 0 | Extremoz, Currais Novos, Ielmo Marinho, Vera Cruz |
| empresa individual | — | 9 | R$ 542 mil | 18 | 2024–2026 | material escolar (consumo) R$ 279 mil; programa pedagógico (projetos, kits) R$ 143 mil; material didático e sistema de ensino R$ 67 mil | 49% | 8 | José da Penha, Riacho da Cruz, Portalegre, Apodi |
| ACADEMIA DE ROBÓTICA LTDA | 39715650000159 | 8 | R$ 973 mil | 9 | 2024–2026 | robótica e equipamento R$ 797 mil; material didático e sistema de ensino R$ 176 mil | 39% | 3 | João Câmara, Goianinha, Serra Negra do Norte, São Francisco do Oeste |
| empresa individual | — | 8 | R$ 175 mil | 11 | 2024–2026 | programa pedagógico (projetos, kits) R$ 113 mil; material didático e sistema de ensino R$ 59 mil; formação e acompanhamento R$ 4 mil | 69% | 2 | Marcelino Vieira, Lajes, Coronel João Pessoa, Pau dos Ferros |
| empresa individual | — | 7 | R$ 645 mil | 11 | 2024–2026 | programa pedagógico (projetos, kits) R$ 575 mil; material didático e sistema de ensino R$ 49 mil; material escolar (consumo) R$ 21 mil | 19% | 5 | Jucurutu, Tenente Laurentino Cruz, Carnaúba dos Dantas, São Paulo do Potengi |
| empresa individual | — | 7 | R$ 343 mil | 8 | 2024–2026 | formação e acompanhamento R$ 281 mil; programa pedagógico (projetos, kits) R$ 62 mil | 100% | 0 | Serra Caiada, Santa Cruz, Caraúbas, Pedro Avelino |
| empresa individual | — | 7 | R$ 203 mil | 8 | 2025–2026 | programa pedagógico (projetos, kits) R$ 203 mil | 100% | 0 | Ruy Barbosa, Martins, Carnaúba dos Dantas, Currais Novos |
| empresa individual | — | 7 | R$ 193 mil | 7 | 2024–2026 | formação e acompanhamento R$ 150 mil; avaliação, simulado e questões R$ 31 mil; programa pedagógico (projetos, kits) R$ 11 mil | 100% | 0 | Ipanguaçu, Ceará-Mirim, Jucurutu, Monte Alegre |
| empresa individual | — | 6 | R$ 436 mil | 7 | 2024–2026 | material escolar (consumo) R$ 404 mil; programa pedagógico (projetos, kits) R$ 32 mil | 21% | 3 | Jandaíra, João Câmara, Poço Branco, Serra Negra do Norte |
| empresa individual | — | 6 | R$ 390 mil | 8 | 2024–2026 | formação e acompanhamento R$ 224 mil; software de gestão escolar R$ 166 mil | 100% | 0 | Currais Novos, Senador Elói de Souza, Passagem, Angicos |
| SEBRAE/RN - SERVIÇO DE APOIO A MICRO E PEQ.EMP. | 08060774000110 | 6 | R$ 226 mil | 6 | 2024–2026 | avaliação, simulado e questões R$ 95 mil; software de gestão escolar R$ 65 mil; formação e acompanhamento R$ 65 mil | 100% | 0 | Touros, Ielmo Marinho, Lajes, Ceará-Mirim |
| R & L REPRESENTAÇÕES E CONSULTORIA EDUCACIONAL LTDA | 34834634000161 | 6 | R$ 216 mil | 6 | 2024–2026 | formação e acompanhamento R$ 156 mil; programa pedagógico (projetos, kits) R$ 60 mil | 100% | 0 | Lagoa Nova, Martins, Serra Negra do Norte, Olho d'Água do Borges |
| SISAEDUC SISTEMAS LTDA | 37512587000128 | 6 | R$ 123 mil | 7 | 2024–2026 | software de gestão escolar R$ 123 mil | 100% | 0 | João Câmara, Equador, Olho d'Água do Borges, Serra Negra do Norte |
| SERVIÇO NACIONAL DE APRENDIZAGEM INDUSTRIAL | 03784680000170 | 6 | R$ 86 mil | 7 | 2023–2026 | cursos para alunos (profissionalizante, preparatório) R$ 73 mil; formação e acompanhamento R$ 13 mil | 100% | 0 | Lagoa Nova, Lajes Pintadas, Currais Novos, Jardim do Seridó |
| POLO-TECNOLOGIA EM EDUCACAO LTDA | 15304836000157 | 5 | R$ 2,4 mi | 8 | 2024–2026 | cursos para alunos (profissionalizante, preparatório) R$ 1,1 mi; programa pedagógico (projetos, kits) R$ 840 mil; software de gestão escolar R$ 360 mil | 69% | 0 | São Gonçalo do Amarante, Nísia Floresta, São José de Mipibu, Monte Alegre |
| empresa individual | — | 5 | R$ 660 mil | 7 | 2024–2026 | software de gestão escolar R$ 399 mil; material didático e sistema de ensino R$ 188 mil; material escolar (consumo) R$ 74 mil | 14% | 4 | Riachuelo, São Paulo do Potengi, Ruy Barbosa, Jardim de Angicos |
| empresa individual | — | 5 | R$ 244 mil | 5 | 2025–2026 | formação e acompanhamento R$ 139 mil; programa pedagógico (projetos, kits) R$ 106 mil | 100% | 0 | Angicos, Serra Caiada, Ceará-Mirim, Touros |
| Rejane Comercio de Produtos Pedagogicos Ltda | 01763210000102 | 5 | R$ 83 mil | 6 | 2025–2026 | programa pedagógico (projetos, kits) R$ 72 mil; material didático e sistema de ensino R$ 11 mil | 14% | 1 | Janduís, João Dias, São Paulo do Potengi, Pau dos Ferros |
| empresa individual | — | 5 | R$ 78 mil | 5 | 2026–2026 | programa pedagógico (projetos, kits) R$ 78 mil | 100% | 0 | Lajes, Caraúbas, Lagoa Nova, Santa Cruz |
| DOMUS CENTRO DE AVALIACAO, ESTIMULACAO E FORMACAO NEUROCOGNITIVO LTDA | 02543804000162 | 5 | R$ 21 mil | 6 | 2024–2026 | programa pedagógico (projetos, kits) R$ 14 mil; formação e acompanhamento R$ 7 mil | 100% | 0 | Macau, Touros, Cruzeta, São José de Mipibu |
| EFATA SOLUCOES LTDA | 51376627000182 | 4 | R$ 2,2 mi | 4 | 2025–2026 | avaliação, simulado e questões R$ 1,8 mi; robótica e equipamento R$ 396 mil | 24% | 0 | Serra do Mel, Baraúna, Ielmo Marinho, Jardim do Seridó |
| EDICOES IPDH-GRAFICA, EDITORA E SERVICOS LTDA | 09596757000164 | 4 | R$ 1,0 mi | 5 | 2025–2026 | material didático e sistema de ensino R$ 824 mil; programa pedagógico (projetos, kits) R$ 202 mil | 100% | 0 | Jardim do Seridó, Baía Formosa, Extremoz, Florânia |
| ESCOLA  ESCRITORIO LIVRARIA E PAPELARIA LTDA | 00800611000114 | 4 | R$ 854 mil | 4 | 2024–2026 | material escolar (consumo) R$ 852 mil; material didático e sistema de ensino R$ 1 mil | 5% | 3 | Bom Jesus, Tangará, João Câmara, Carnaúba dos Dantas |
| EDITORA E GRÁFICA NA ESCOLA LTDA | 15773966000139 | 4 | R$ 335 mil | 5 | 2025–2026 | material didático e sistema de ensino R$ 230 mil; software de gestão escolar R$ 62 mil; avaliação, simulado e questões R$ 42 mil | 19% | 3 | Pau dos Ferros, Lucrécia, Rafael Godeiro, Pedro Avelino |
| empresa individual | — | 4 | R$ 292 mil | 5 | 2024–2026 | programa pedagógico (projetos, kits) R$ 197 mil; material escolar (consumo) R$ 95 mil | 0% | 4 | Jucurutu, Governador Dix-Sept Rosado, Galinhos, Lagoa Nova |
| AGIR CONSULTORIA E ASSESSORIA LTDA | 41922079000195 | 4 | R$ 269 mil | 6 | 2024–2026 | programa pedagógico (projetos, kits) R$ 121 mil; formação e acompanhamento R$ 116 mil; software de gestão escolar R$ 32 mil | 100% | 0 | Passa e Fica, Pedro Velho, Lagoa Salgada, Nova Cruz |
| empresa individual | — | 4 | R$ 156 mil | 6 | 2024–2025 | programa pedagógico (projetos, kits) R$ 126 mil; formação e acompanhamento R$ 30 mil | 100% | 1 | Serra Caiada, Goianinha, Nísia Floresta, Jundiá |
| UNIAO COMERCIO E SERVICOS LTDA | 10685202000178 | 4 | R$ 151 mil | 4 | 2023–2026 | material escolar (consumo) R$ 87 mil; programa pedagógico (projetos, kits) R$ 64 mil | 100% | 1 | São Rafael, Santana do Matos, Espírito Santo, Acari |
| MAIS ESPORTE COMERCIO DE ARTIGOS ESPORTIVOS LTDA | 47484691000100 | 4 | R$ 99 mil | 4 | 2025–2026 | formação e acompanhamento R$ 46 mil; programa pedagógico (projetos, kits) R$ 36 mil; material didático e sistema de ensino R$ 17 mil | 0% | 3 | Janduís, Galinhos, Carnaúba dos Dantas, Jardim do Seridó |
| ARTE MUSICAL DISTRIBUIDORA DE INSTRUMENTOS MUSICAIS LTDA | 42676495000113 | 4 | R$ 54 mil | 5 | 2024–2026 | programa pedagógico (projetos, kits) R$ 46 mil; material didático e sistema de ensino R$ 7 mil | 15% | 3 | Tangará, Mossoró, Passa e Fica, Campo Grande |
| empresa individual | — | 4 | R$ 22 mil | 4 | 2025–2026 | formação e acompanhamento R$ 17 mil; programa pedagógico (projetos, kits) R$ 6 mil | 100% | 0 | Goianinha, Parelhas, Lagoa Nova, Santana do Seridó |
| FUTURA SOLUCOES EDUCACIONAIS LTDA | 25258056000171 | 3 | R$ 2,4 mi | 4 | 2025–2026 | material didático e sistema de ensino R$ 1,4 mi; plataforma e conteúdo digital R$ 942 mil | 8% | 2 | Serra do Mel, Passa e Fica, Pedro Avelino |
| OTTO SOLUÇÕES E PLANEJAMENTOS LTDA | 63289666000121 | 3 | R$ 1,2 mi | 3 | 2025–2026 | material didático e sistema de ensino R$ 871 mil; robótica e equipamento R$ 300 mil | 26% | 1 | Serra do Mel, Pureza, Felipe Guerra |

### Os maiores por tipo de solução (concorrência direta do EduTrilha)

**formação e acompanhamento** (R$ 75,8 mi; os 3 maiores têm 92%): FUNDACAO GETULIO VARGAS R$ 65,6 mi (1 rede: Secretaria estadual); FOCO PROJETOS EDUCACIONAIS E COMÉRCIO VAREJISTA DE MÓVEIS EIRELLI R$ 3,3 mi (1 rede: Passa e Fica); AGIR SOLUÇÕES EDUCACIONAIS E COMUNICAÇÃO LTDA R$ 461 mil (8 redes: Apodi, Baraúna, Baía Formosa…); empresa individual R$ 281 mil (4 redes: Caraúbas, Coronel Ezequiel, Santa Cruz…); DISTRIBUIDORA DE LIVROS SIMOES LTDA R$ 271 mil (2 redes: Ipueira, Pedro Velho); empresa individual R$ 254 mil (32 redes: Açu, Baía Formosa, Bodó…); BSB CONSULTORIA E CAPACITACAO LTDA R$ 240 mil (1 rede: Nova Cruz); WT Distribuidora EIRELI R$ 239 mil (1 rede: Natal).

**material didático e sistema de ensino** (R$ 90,6 mi; os 3 maiores têm 58%): FUNDACAO GETULIO VARGAS R$ 31,0 mi (1 rede: Secretaria estadual); ECO COMERCIO E SERVICOS LTDA R$ 15,1 mi (2 redes: Nísia Floresta, Passa e Fica); EDITORA LUME LTDA R$ 6,4 mi (10 redes: Acari, Apodi, Caraúbas…); INTERDISCIPLINAR EDUCACIONAL LTDA R$ 4,0 mi (1 rede: São José de Mipibu); HALYA TECNOLOGIAS EDUCACIONAIS E SOLUCOES EMPRESARIAIS LTDA R$ 3,8 mi (1 rede: São Gonçalo do Amarante); FEELING COMERCIO E SERVICOS LTDA R$ 3,7 mi (3 redes: Nísia Floresta, Serra Caiada, Touros); empresa individual R$ 3,7 mi (5 redes: Currais Novos, Goianinha, Serra Caiada…); GOMES & SILVA ASSESSORIA E COMERCIO DE LIVROS LTDA R$ 2,9 mi (2 redes: Carnaúba dos Dantas, Macaíba).

**avaliação, simulado e questões** (R$ 8,6 mi; os 3 maiores têm 79%): empresa individual R$ 3,4 mi (3 redes: Extremoz, Ielmo Marinho, Pedro Avelino); EFATA SOLUCOES LTDA R$ 1,8 mi (2 redes: Ielmo Marinho, Serra do Mel); ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA R$ 1,5 mi (1 rede: Canguaretama); DINAMICA EDITORA E DISTRIBUIDORA DE LIVROS LTDA R$ 1,1 mi (1 rede: Macaíba); empresa individual R$ 143 mil (3 redes: Almino Afonso, José da Penha, Portalegre); MAXIMA DISTRIBUIDORA DE LIVROS LTDA. R$ 113 mil (1 rede: Francisco Dantas); SEBRAE/RN - SERVIÇO DE APOIO A MICRO E PEQ.EMP. R$ 95 mil (3 redes: Ceará-Mirim, Itajá, Lajes); POLO-TECNOLOGIA EM EDUCACAO LTDA R$ 83 mil (2 redes: Serrinha dos Pintos, São José de Mipibu).

**plataforma e conteúdo digital** (R$ 4,9 mi; os 3 maiores têm 43%): FUTURA SOLUCOES EDUCACIONAIS LTDA R$ 942 mil (1 rede: Passa e Fica); INTEGRATIVA ASSESSORIA E FORMACOES LTDA R$ 630 mil (1 rede: Poço Branco); empresa individual R$ 567 mil (1 rede: Apodi); B2W INFORMATICA LTDA R$ 520 mil (1 rede: Apodi); EDITORA CONTEUDO DIGITAL LTDA R$ 436 mil (1 rede: Janduís); empresa individual R$ 427 mil (2 redes: Lagoa Nova, Portalegre); GRAFICA E EDITORA POSIGRAF LTDA R$ 401 mil (4 redes: Coronel Ezequiel, Pau dos Ferros, Portalegre…); BELVEDERE EDITORA E CURSOS DE IDIOMAS LTDA R$ 231 mil (1 rede: Lagoa Nova).

**programa pedagógico (projetos, kits)** (R$ 36,3 mi; os 3 maiores têm 52%): FEELING COMERCIO E SERVICOS LTDA R$ 11,4 mi (3 redes: Felipe Guerra, Nova Cruz, Vera Cruz); NALINHA CONFECCOES E TECNOLOGIA TEXTIL LTDA R$ 3,9 mi (1 rede: Passa e Fica); PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA R$ 3,8 mi (9 redes: Extremoz, Florânia, João Dias…); FOCO PROJETOS EDUCACIONAIS E COMÉRCIO VAREJISTA DE MÓVEIS EIRELLI R$ 1,8 mi (1 rede: Passa e Fica); ALEA COMERCIAL LTDA R$ 1,1 mi (1 rede: Mossoró); POLO-TECNOLOGIA EM EDUCACAO LTDA R$ 840 mil (2 redes: Serrinha dos Pintos, São Gonçalo do Amarante); empresa individual R$ 575 mil (5 redes: Arês, Jucurutu, Lagoa Nova…); empresa individual R$ 564 mil (1 rede: Extremoz).

## 4. O que se vende

### Por tipo de solução e ano (prefeituras)

| Tipo (em negrito: o EduTrilha oferece) | 2023 | 2024 | 2025 | 2026 | 2026 contra 2024 | Redes que compraram em 2025–26 | R$ por aluno em 2025 (mediana de quem comprou) | Sem disputa |
|---|---|---|---|---|---|---|---|---|
| **material didático e sistema de ensino** | R$ 8 mil | R$ 7,0 mi | R$ 26,3 mi | R$ 26,3 mi | +274% | 63 | R$ 87,42 | 53% |
| **programa pedagógico (projetos, kits)** | R$ 4 mil | R$ 6,4 mi | R$ 15,4 mi | R$ 14,6 mi | +128% | 95 | R$ 32,55 | 57% |
| software de gestão escolar | R$ 98 mil | R$ 3,0 mi | R$ 14,7 mi | R$ 8,1 mi | +169% | 71 | R$ 35,20 | 43% |
| **formação e acompanhamento** | R$ 101 mil | R$ 2,0 mi | R$ 4,7 mi | R$ 3,4 mi | +66% | 84 | R$ 16,58 | 91% |
| material escolar (consumo) | R$ 501 mil | R$ 3,6 mi | R$ 1,7 mi | R$ 2,9 mi | -19% | 33 | R$ 46,77 | 18% |
| **avaliação, simulado e questões** | R$ 0,00 | R$ 1,6 mi | R$ 6,6 mi | R$ 446 mil | -72% | 18 | R$ 41,59 | 80% |
| robótica e equipamento | R$ 0,00 | R$ 5,0 mi | R$ 468 mil | R$ 1,3 mi | -73% | 19 | R$ 34,47 | 78% |
| **plataforma e conteúdo digital** | R$ 0,00 | R$ 1,1 mi | R$ 1,6 mi | R$ 2,2 mi | +109% | 22 | R$ 23,97 | 36% |
| cursos para alunos (profissionalizante, preparatório) | R$ 17 mil | R$ 118 mil | R$ 1,0 mi | R$ 444 mil | +278% | 16 | R$ 10,08 | 100% |

### Os 20 maiores contratos (prefeituras e estado)

| Rede | Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|---|
| Secretaria estadual | 2026 | R$ 31,0 mi | formação e acompanhamento | FUNDACAO GETULIO VARGAS | Inexigibilidade | Contratação de serviços técnicos especializados, de natureza intelectual e continuidade, para apoiar a melhoria do fluxo escolar e da aprend… | https://pncp.gov.br/app/editais/08241804000194/2026/16 |
| Secretaria estadual | 2025 | R$ 31,0 mi | material didático e sistema de ensino | FUNDACAO GETULIO VARGAS | Inexigibilidade | Contratação de Instituição Brasileira de inquestionável reputação ética e profissional e notórios saberes para realizar formações de profiss… | https://pncp.gov.br/app/editais/08241739000105/2025/1 |
| Secretaria estadual | 2026 | R$ 28,6 mi | formação e acompanhamento | FUNDACAO GETULIO VARGAS | Inexigibilidade | Contratação de serviços para realização de formações de profissionais dos anos iniciais do Ensino Fundamental, no contexto do Compromisso Na… | https://pncp.gov.br/app/editais/08241804000194/2026/10 |
| Secretaria estadual | 2025 | R$ 21,7 mi | software de gestão escolar | FUNDACAO GETULIO VARGAS | Inexigibilidade | Contratação de serviços técnicos especializados para apoiar a gestão da aprendizagem e do fluxo escolar dos estudantes do 9º ano do Ensino F… | https://pncp.gov.br/app/editais/08241804000194/2025/2 |
| Serra do Mel | 2025 | R$ 7,2 mi | software de gestão escolar | EDITORA CONTEUDO DIGITAL LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - 1.1. Registro de Preços para futura e eventual aquisição de projeto de educação em tecnologia, ciências e cul… | https://pncp.gov.br/app/editais/12755971000120/2025/108 |
| Nova Cruz | 2026 | R$ 7,0 mi | programa pedagógico (projetos, kits) | FEELING COMERCIO E SERVICOS LTDA | Inexigibilidade | Contratação de Pessoa Jurídica especializada na aquisição gradual, por fornecedor exclusivo, de projetos pedagógicos específicos, produzidos… | https://pncp.gov.br/app/editais/08144784000133/2026/46 |
| Secretaria estadual | 2025 | R$ 6,0 mi | formação e acompanhamento | FUNDACAO GETULIO VARGAS | Inexigibilidade | Contratação de serviços técnicos especializados para apoio à implementação do Programa Brasil Alfabetizado (PBA) no Estado do Rio Grande do … | https://pncp.gov.br/app/editais/08241804000194/2025/1 |
| Nísia Floresta | 2025 | R$ 5,8 mi | material didático e sistema de ensino | ECO COMERCIO E SERVICOS LTDA | Pregão - Eletrônico | Eventual e Futura aquisição de material didático pedagógico sistematizado no aprendizado dos alunos das escolas e creches da rede municipal … | https://pncp.gov.br/app/editais/08167306000149/2025/78 |
| Passa e Fica | 2026 | R$ 5,1 mi | material didático e sistema de ensino | ECO COMERCIO E SERVICOS LTDA | Pregão - Eletrônico | Futura e eventual contratação de empresa especializada para aquisição de material didático pedagógico sistematizado no processo de ensino-ap… | https://pncp.gov.br/app/editais/08144982000105/2026/25 |
| São José de Mipibu | 2025 | R$ 4,0 mi | material didático e sistema de ensino | INTERDISCIPLINAR EDUCACIONAL LTDA | Pregão - Eletrônico | CONTRATAÇÃO DE PESSOA JURIDICA PARA AQUISIÇÃO DE ESTAÇÃO DIDÁTICA MÓVEL DE MATEMÁTICA. | https://pncp.gov.br/app/editais/08365850000103/2025/177 |
| Nísia Floresta | 2025 | R$ 3,9 mi | material didático e sistema de ensino | ECO COMERCIO E SERVICOS LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - Eventual e Futura aquisição de material didático pedagógico sistematizado no aprendizado dos alunos das escol… | https://pncp.gov.br/app/editais/08167306000149/2025/77 |
| Natal | 2024 | R$ 3,9 mi | robótica e equipamento | FEELING COMERCIO E SERVICOS LTDA | Inexigibilidade | [Portal de Compras Públicas] - O objeto do presente instrumento é a contratação de empresa especializada para Aquisição de Laboratório de Ro… | https://pncp.gov.br/app/editais/08241747000577/2024/16 |
| Passa e Fica | 2025 | R$ 3,8 mi | programa pedagógico (projetos, kits) | NALINHA CONFECCOES E TECNOLOGIA TEXTIL LTDA | Pregão - Eletrônico | A presente licitação tem por objeto a aquisição de tecidos, aviamentos, artigos de armarinhos, materiais para artesanato e decoração, destin… | https://pncp.gov.br/app/editais/08144982000105/2025/113 |
| São Gonçalo do Amarante | 2026 | R$ 3,8 mi | material didático e sistema de ensino | HALYA TECNOLOGIAS EDUCACIONAIS E SOLUCOES EMPRESARIAIS LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - Aquisição de estação didática móvel de matemática, destinada aos alunos de Fundamental I e II da rede municip… | https://pncp.gov.br/app/editais/08079402000135/2026/45 |
| Passa e Fica | 2025 | R$ 2,7 mi | formação e acompanhamento | FOCO PROJETOS EDUCACIONAIS E COMÉRCIO VAREJISTA DE MÓVEIS EIRELLI | Inexigibilidade | Contratação de empresa especializada para aquisição de material ilustrativo lúdico pedagógico destinado ao processo de letramento dos alunos… | https://pncp.gov.br/app/editais/08144982000105/2025/62 |
| Extremoz | 2025 | R$ 2,4 mi | avaliação, simulado e questões | empresa individual | Inexigibilidade | Aquisição de Material Pedagógico de Língua Portuguesa e Matemática - Livros Preparatórios do SAEB - para os alunos do ensino fundamental do … | https://pncp.gov.br/app/editais/08204497000171/2025/153 |
| Macaíba | 2026 | R$ 2,4 mi | material didático e sistema de ensino | GOMES & SILVA ASSESSORIA E COMERCIO DE LIVROS LTDA | Inexigibilidade | Contratação de empresa especializada para o fornecimento de materiais didáticos e pedagógicos destinados ao atendimento da Rede Municipal de… | https://pncp.gov.br/app/editais/08234148000100/2026/133 |
| Touros | 2025 | R$ 2,3 mi | material didático e sistema de ensino | FEELING COMERCIO E SERVICOS LTDA | Inexigibilidade | Aquisição e implementação de materiais e conjuntos didático-pedagógicos destinados à Educação Infantil e ao Ensino Fundamental da Rede Munic… | https://pncp.gov.br/app/editais/08234155000102/2025/117 |
| Nova Cruz | 2024 | R$ 1,8 mi | programa pedagógico (projetos, kits) | FEELING COMERCIO E SERVICOS LTDA | Inexigibilidade | Registro de Preços de visando a aquisição gradual, por fornecedor exclusivo, de projetos pedagógicos específicos, produzidos por empesa espe… | https://pncp.gov.br/app/editais/08144784000133/2024/136 |
| Passa e Fica | 2024 | R$ 1,8 mi | programa pedagógico (projetos, kits) | FOCO PROJETOS EDUCACIONAIS E COMÉRCIO VAREJISTA DE MÓVEIS EIRELLI | Pregão - Eletrônico | Contratação de empresa especializada para aquisição de Projetos Pedagógicos destinados ao uso em sala de aula dos alunos matriculados na Edu… | https://pncp.gov.br/app/editais/08144982000105/2024/52 |

### Preço unitário por produto (itens das compras que entraram)

Produto lido na descrição de cada item (papelaria, buffet, equipamento e aluguel ficam fora). Quartis do preço unitário homologado: 25% pagaram até o primeiro número, metade até o do meio, 75% até o último. Só combinações com 5 itens ou mais.

| Produto | Unidade | Itens | Redes | Preço unitário (25% / mediana / 75%) | Exemplo perto da mediana |
|---|---|---|---|---|---|
| banco de questões, simulado e avaliação | unidade | 24 | 6 | R$ 155,61 / R$ 286,97 / R$ 450,00 | Livro suplementar  2º ANO  Coleção: Avança Mais (Preparatório SAEB por |
| banco de questões, simulado e avaliação | kit | 5 | 2 | R$ 414,00 / R$ 454,00 / R$ 95 mil | 1º ANO PORTUGUÊS E MATEMÁTICA LIVRO DO PROFESSOR: PLANEJAMENTO DE USO  |
| banco de questões, simulado e avaliação | hora | 5 | 4 | R$ 42,02 / R$ 49,41 / R$ 235,54 | Cursinho Preparatório para SAEB 5° ANOS = 510 (3 turmas: duas na Escol |
| formação de professores | unidade | 23 | 13 | R$ 190,00 / R$ 388,00 / R$ 1 mil | Solução educacional integrada – Educação Infantil – Infantil 3 Compone |
| formação de professores | mês | 8 | 7 | R$ 3 mil / R$ 4 mil / R$ 5 mil | Prestação de serviços técnicos especializados de assessoria pedagógica |
| formação de professores | hora | 5 | 3 | R$ 445,76 / R$ 567,53 / R$ 5 mil | PALESTRA/SEMINÁRIO COM APRESENTAÇÃO ORAL, DE FORMA PRESENCIAL PARA FOR |
| kit pedagógico do aluno | unidade | 8 | 7 | R$ 45,21 / R$ 4 mil / R$ 7 mil | KIT DIDÁTICO ATENÇÃO BÁSICA, composto por: Manual didático preservativ |
| kit pedagógico do aluno | kit | 8 | 8 | R$ 7 mil / R$ 7 mil / R$ 7 mil | KIT EDUCAÇÃO INCLUSIVA, COMPOSTO POR: 11 (ONZE) MANUAIS DIDÁTICOS, CON |
| livro didático, apostila e sistema de ensino | unidade | 354 | 24 | R$ 197,50 / R$ 197,50 / R$ 197,50 | LIVRO DO ALUNO – LIVRO DE PORTUGUÊS PARA O ALUNO DO 1º ANO |
| livro didático, apostila e sistema de ensino | kit | 15 | 6 | R$ 84,30 / R$ 399,00 / R$ 559,00 | Lote 1 - Coleção didática suplementar voltada para alunos do 4° ano do |
| livro didático, apostila e sistema de ensino | aluno | 9 | 1 | R$ 259,00 / R$ 259,00 / R$ 259,00 | Livro didático da Coleção Brasil Plural – 1º Ano |
| livro paradidático e literatura | unidade | 403 | 45 | R$ 39,00 / R$ 110,00 / R$ 438,00 | Livro: Cirandar, Vivências e Experiências na Educação Infantil |
| livro paradidático e literatura | kit | 112 | 19 | R$ 144,95 / R$ 299,90 / R$ 859,00 | Kit – Livro de Língua Portuguesa e Matemática para apoiar à recomposiç |
| plataforma e licença digital | unidade | 109 | 18 | R$ 437,79 / R$ 752,60 / R$ 2 mil | Lote 1 - Happy English - Teacher’s book – Livro do Professor Baseado e |
| plataforma e licença digital | mês | 57 | 21 | R$ 2 mil / R$ 4 mil / R$ 6 mil | Lote 1 - Cessão de Direito de Uso de Aplicativo Mobile Integrado de At |
| plataforma e licença digital | kit | 8 | 4 | R$ 170,43 / R$ 915,74 / R$ 936,93 | Livro educação inclusiva - Volume 1 – Coleção: Meu Mundo Extraordinári |
| plataforma e licença digital | hora | 6 | 2 | R$ 419,20 / R$ 469,85 / R$ 520,50 | Oficina: Gestão de Resultados: Plataformas digitais: análise e planeja |
| robótica | unidade | 7 | 5 | R$ 103,45 / R$ 590,00 / R$ 1 mil | Criar, Pensar e Programar Robótica Sustentável |

### Compras de 2026 sem resultado publicado (possível janela)

**Fato**: 39 compras de 2026 nas categorias do EduTrilha estão no PNCP sem fornecedor nem valor homologado, R$ 45,7 mi estimados. Podem estar em andamento, desertas ou só sem atualização: conferir no link.

| Rede | Publicada | Estimado | Tipo | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|
| São Gonçalo do Amarante | 2026-02-06 | R$ 29,5 mi | avaliação, simulado e questões | Pregão - Eletrônico | [Portal de Compras Públicas] - Registro de preços para Aquisição futura e parcelada de material didático, livros e cader… | https://pncp.gov.br/app/editais/08079402000135/2026/8 |
| Passa e Fica | 2026-03-11 | R$ 5,1 mi | material didático e sistema de ensino | Pregão - Eletrônico | [Portal de Compras Públicas] - REGISTRO DE PREÇO PARA FUTURA E EVENTUAL CONTRATAÇÃO DE EMPRESA ESPECIALIZADA PARA AQUISI… | https://pncp.gov.br/app/editais/08144982000105/2026/12 |
| Natal | 2026-11-09 | R$ 5,0 mi | plataforma e conteúdo digital | Inexigibilidade | [Portal de Compras Públicas] - Aquisição de materiais didáticos complementares híbridos destinados aos estudantes e prof… | https://pncp.gov.br/app/editais/08241747000577/2026/20 |
| Natal | 2026-06-24 | R$ 1,7 mi | programa pedagógico (projetos, kits) | Dispensa | Contratação de instituição especializada, fundação de apoio vinculada a Instituição de Ensino Superior, para a prestação… | https://pncp.gov.br/app/editais/08241747000496/2026/210 |
| Caicó | 2026-10-23 | R$ 853 mil | material didático e sistema de ensino | Pregão - Eletrônico | [Portal de Compras Públicas] - Pregão Eletrônico para formalização de registro de preço visando a possível aquisição de … | https://pncp.gov.br/app/editais/08096570000139/2026/124 |
| Serra Negra do Norte | 2026-05-14 | R$ 448 mil | material didático e sistema de ensino | Pregão - Eletrônico | [Portal de Compras Públicas] - CONTRATAÇÃO DE EMPRESA ESPECIALIZADA PARA O FORNECIMENTO DE LABORATÓRIOS MÓVEIS CIENTÍFIC… | https://pncp.gov.br/app/editais/08096372000175/2026/53 |
| Caraúbas | 2026-04-28 | R$ 444 mil | formação e acompanhamento | Pregão - Eletrônico | CONTRATAÇÃO DE PESSOA JURÍDICA VISANDO À AQUISIÇÃO DE MATERIAIS ESPORTIVOS, destinados ao atendimento das unidades da re… | https://pncp.gov.br/app/editais/08349102000129/2026/58 |
| Espírito Santo | 2026-12-18 | R$ 310 mil | material didático e sistema de ensino | Inexigibilidade | AQUISIÇÃO DE KITS DE LIVROS DESTINADOS ÀS CRIANÇAS MATRICULADAS NA EDUCAÇÃO INFANTIL DA REDE MUNICIPAL DE ENSINO, BEM CO… | https://pncp.gov.br/app/editais/08362287000101/2026/115 |
| Pedro Velho | 2026-08-25 | R$ 256 mil | formação e acompanhamento | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA FUTURA E EVENTUAL AQUISIÇÃO E INSTALAÇÃO DE PAINÉIS ELETRÔNICOS DE LED OUTDOOR, ACOMPANHADOS DE … | https://pncp.gov.br/app/editais/08354896000119/2026/118 |
| Serrinha dos Pintos | 2026-12-03 | R$ 245 mil | programa pedagógico (projetos, kits) | Pregão - Eletrônico | Registro de preços para futura e eventual aquisição de materiais de expediente destinados ao atendimento das necessidade… | https://pncp.gov.br/app/editais/01613858000194/2026/136 |
| Alexandria | 2026-11-04 | R$ 230 mil | material didático e sistema de ensino | Dispensa | Aquisição de Livros didáticos através de ATA DE REGISTRO DE PREÇO Nº 005/2026 - CIMOP, referente ao Registro de Preços n… | https://pncp.gov.br/app/editais/08148462000162/2026/85 |
| Pedra Preta | 2026-05-15 | R$ 219 mil | formação e acompanhamento | Pregão - Eletrônico | [Portal de Compras Públicas] - REGISTRO DE PREÇOS PARA A FUTURA E EVENTUAL CONTRATAÇÃO DE EMPRESA ESPECIALIZADA E DO RAM… | https://pncp.gov.br/app/editais/08113995000109/2026/8 |
| Lagoa de Pedras | 2026-11-11 | R$ 183 mil | programa pedagógico (projetos, kits) | Pregão - Eletrônico | [Portal de Compras Públicas] - Formação de Registro de Preços para futura contratação de empresa para aquisição e instal… | https://pncp.gov.br/app/editais/08143026000109/2026/75 |
| Santa Cruz | 2026-12-23 | R$ 170 mil | formação e acompanhamento | Inexigibilidade | Aquisição do Projeto "Ler, Brincar e Desenvolver - 2" produzido com exclusividade por esta Editora, para atender alunos … | https://pncp.gov.br/app/editais/08358889000195/2026/222 |
| Acari | 2026-12-18 | R$ 123 mil | programa pedagógico (projetos, kits) | Pregão - Eletrônico | [Portal de Compras Públicas] - REGISTRO DE PREÇOS PARA FUTURA E EVENTUAL AQUISIÇÃO DE MATERIAIS PEDAGÓGICOS E RECREATIVO… | https://pncp.gov.br/app/editais/08097008000120/2026/174 |
| Santa Cruz | 2026-12-23 | R$ 107 mil | material didático e sistema de ensino | Inexigibilidade | aquisição de acervo bibliográfico de livros paradidáticos para Educação Infantil e Ensino Fundamental I e II (Biblioteca… | https://pncp.gov.br/app/editais/08358889000195/2026/223 |
| Alexandria | 2026-06-11 | R$ 106 mil | formação e acompanhamento | Pregão - Eletrônico | [Portal de Compras Públicas] - AQUISIÇÃO DE MATERIAIS ESPORTIVOS DIVERSOS, DESTINADOS A ATENDER ÀS NECESSIDADES DAS ATIV… | https://pncp.gov.br/app/editais/08148462000162/2026/57 |
| Jardim de Angicos | 2026-06-18 | R$ 65 mil | programa pedagógico (projetos, kits) | Dispensa | [Portal de Compras Públicas] - AQUISIÇÃO DE EQUIPAMENTOS E MATERIAIS DE INFORMÁTICA, VISANDO ATENDER ÀS NECESSIDADES ADM… | https://pncp.gov.br/app/editais/08111338000122/2026/91 |
| Taipu | 2026-11-25 | R$ 64 mil | programa pedagógico (projetos, kits) | Dispensa | Abertura de Procedimento licitatória para contratação de empresa especializada no Fornecimento de KIT BRINCAR E INCLUIR … | https://pncp.gov.br/app/editais/08114753000130/2026/21 |
| São Paulo do Potengi | 2026-03-16 | R$ 58 mil | programa pedagógico (projetos, kits) | Dispensa | [Portal de Compras Públicas] - Aquisição de Jogos pedagógicos destinados a atender as necessidades das Escolas da rede M… | https://pncp.gov.br/app/editais/08079774000161/2026/18 |

## 5. Quem perdeu dinheiro

### 5a. VAAR do Fundeb

O VAAR é a parte do Fundeb paga pela União a quem cumpre condições (I: diretor escolhido por mérito ou consulta; II: 80% dos alunos no Saeb; III: reduzir a desigualdade de aprendizagem; IV: regime de colaboração com o estado; V: currículo pela BNCC) e melhora aprendizagem e atendimento. Quem não se habilita fica sem nada no ano.

**Fatos** (FNDE):

| Ano | Redes que receberam | Valor | Redes sem VAAR | Condição que mais falhou | VAAR por matrícula de quem recebeu (mediana) |
|---|---|---|---|---|---|
| 2023 | 71 | R$ 21,0 mi | 96 | — | R$ 63,01 |
| 2024 | 87 | R$ 43,1 mi | 80 | — | R$ 128,04 |
| 2025 | 93 | R$ 63,8 mi | 74 | III (28) | R$ 416,67 |
| 2026 (previsto) | 97 | R$ 110,4 mi | 70 | III (28) | R$ 652,72 |
| 2027 (habilitação) | 144 | — | 23 | II (16), III (7), I (3) | R$ 652,72 |

**Quem perdeu o VAAR que já recebia** (recebeu num ano e ficou sem em ano seguinte). Perda estimada, conservadora: o último VAAR que a própria rede recebeu, repetido em cada ano sem (o VAAR do estado quase dobrou de 2024 para 2026, então a perda real tende a ser maior). Quem nunca recebeu: mediana do VAAR por matrícula de quem recebeu no ano × matrículas da rede. 💡 Estimativa, não dado.

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 (previsto) | 2027 | Por quê (último ano sem) | Perda estimada 2023–27 |
|---|---|---|---|---|---|---|---|---|
| Natal | 54.645 | R$ 4,5 mi | R$ 8,0 mi | **sem** | **sem** | habilitado | falhou III | R$ 16,0 mi |
| Parnamirim | 24.139 | R$ 3,0 mi | R$ 5,5 mi | **sem** | **sem** | habilitado | falhou III | R$ 10,9 mi |
| Mossoró | 18.991 | R$ 2,3 mi | R$ 4,2 mi | **sem** | **sem** | habilitado | falhou III | R$ 8,5 mi |
| Goianinha | 6.142 | **sem** | R$ 1,3 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,6 mi |
| Nísia Floresta | 6.043 | **sem** | R$ 1,2 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,3 mi |
| São José do Campestre | 2.015 | R$ 221 mil | R$ 409 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 1,2 mi |
| Campo Redondo | 1.860 | **sem** | R$ 538 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 1,1 mi |
| Jucurutu | 2.057 | R$ 105 mil | R$ 197 mil | R$ 1,0 mi | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 1,0 mi |
| Ielmo Marinho | 2.569 | **sem** | **sem** | R$ 453 mil | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 907 mil |
| Areia Branca | 2.861 | R$ 257 mil | R$ 447 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 895 mil |
| Itajá | 1.135 | R$ 61 mil | **sem** | R$ 297 mil | R$ 793 mil | não habilitado | Não cumpriu a condicionalidade II | R$ 855 mil |
| Portalegre | 1.189 | R$ 159 mil | R$ 288 mil | R$ 320 mil | R$ 852 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 852 mil |
| Extremoz | 9.991 | R$ 827 mil | **sem** | R$ 1,6 mi | R$ 6,4 mi | habilitado | sem dado do motivo | R$ 827 mil |
| Lajes | 1.563 | R$ 202 mil | R$ 382 mil | **sem** | **sem** | habilitado | falhou III | R$ 763 mil |
| Upanema | 1.519 | R$ 200 mil | R$ 363 mil | **sem** | **sem** | habilitado | falhou III | R$ 726 mil |
| Macau | 2.627 | **sem** | R$ 223 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 669 mil |
| São Miguel do Gostoso | 2.236 | R$ 115 mil | R$ 210 mil | **sem** | **sem** | não habilitado | Não cumpriu as condicionalidades II e III | R$ 629 mil |
| Felipe Guerra | 861 | **sem** | **sem** | R$ 412 mil | R$ 596 mil | não habilitado | Não cumpriu a condicionalidade I | R$ 596 mil |
| São Paulo do Potengi | 2.550 | R$ 190 mil | **sem** | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 570 mil |
| São João do Sabugi | 753 | **sem** | **sem** | R$ 400 mil | R$ 568 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 568 mil |
| São Bento do Norte | 874 | **sem** | **sem** | R$ 438 mil | R$ 557 mil | não habilitado | Não cumpriu a condicionalidade I | R$ 557 mil |
| Marcelino Vieira | 818 | **sem** | **sem** | R$ 170 mil | R$ 525 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 525 mil |
| Tangará | 2.289 | R$ 135 mil | R$ 260 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 519 mil |
| Jardim de Piranhas | 2.398 | R$ 134 mil | R$ 252 mil | **sem** | **sem** | habilitado | falhou III | R$ 503 mil |
| Porto do Mangue | 1.033 | R$ 133 mil | R$ 232 mil | R$ 491 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 491 mil |
| Santo Antônio | 2.072 | R$ 117 mil | **sem** | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade I | R$ 467 mil |
| Pureza | 1.672 | R$ 127 mil | R$ 222 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 443 mil |
| Passa e Fica | 2.494 | R$ 106 mil | **sem** | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 424 mil |
| Ruy Barbosa | 578 | R$ 36 mil | R$ 66 mil | R$ 328 mil | R$ 419 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 419 mil |
| Governador Dix-Sept Rosado | 1.348 | **sem** | R$ 182 mil | R$ 327 mil | R$ 413 mil | não habilitado | Não cumpriu a condicionalidade II | R$ 413 mil |
| Florânia | 1.059 | **sem** | R$ 206 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 411 mil |
| Pau dos Ferros | 2.076 | **sem** | R$ 192 mil | **sem** | **sem** | habilitado | falhou III | R$ 384 mil |
| Messias Targino | 570 | **sem** | **sem** | **sem** | R$ 183 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 366 mil |
| Arês | 2.448 | R$ 120 mil | **sem** | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 360 mil |
| Maxaranguape | 1.959 | R$ 100 mil | R$ 176 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 352 mil |
| Rio do Fogo | 2.126 | **sem** | R$ 175 mil | **sem** | **sem** | habilitado | falhou III | R$ 351 mil |
| Lagoa Nova | 2.719 | R$ 349 mil | **sem** | R$ 1,3 mi | R$ 1,8 mi | habilitado | sem dado do motivo | R$ 349 mil |
| Serra do Mel | 2.751 | R$ 166 mil | R$ 328 mil | **sem** | R$ 1,7 mi | habilitado | não ganhou aprendizagem nem atendimento | R$ 328 mil |
| Jandaíra | 1.124 | R$ 54 mil | R$ 104 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 312 mil |
| Açu | 5.587 | R$ 277 mil | **sem** | R$ 2,6 mi | R$ 3,6 mi | habilitado | sem dado do motivo | R$ 277 mil |
| Santa Maria | 981 | R$ 55 mil | R$ 121 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 241 mil |
| Januário Cicco | 1.748 | R$ 77 mil | **sem** | **sem** | **sem** | habilitado | falhou III | R$ 230 mil |
| Frutuoso Gomes | 502 | R$ 65 mil | R$ 113 mil | **sem** | **sem** | habilitado | falhou III | R$ 227 mil |
| Severiano Melo | 820 | R$ 60 mil | R$ 111 mil | **sem** | **sem** | habilitado | falhou III | R$ 222 mil |
| Tibau | 681 | **sem** | **sem** | R$ 318 mil | R$ 221 mil | não habilitado | Não cumpriu as condicionalidades II e III | R$ 221 mil |
| Lajes Pintadas | 1.130 | **sem** | R$ 108 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 216 mil |
| Jardim de Angicos | 560 | R$ 45 mil | R$ 94 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 188 mil |
| Pilões | 334 | **sem** | R$ 89 mil | **sem** | **sem** | habilitado | falhou III | R$ 178 mil |
| São Bento do Trairí | 587 | **sem** | R$ 85 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 170 mil |
| Parazinho | 1.029 | **sem** | R$ 82 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 164 mil |
| Bodó | 592 | **sem** | R$ 79 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 157 mil |
| Bento Fernandes | 810 | R$ 49 mil | R$ 75 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 150 mil |
| Coronel João Pessoa | 729 | R$ 41 mil | R$ 70 mil | **sem** | **sem** | habilitado | falhou III | R$ 140 mil |
| Várzea | 660 | **sem** | R$ 131 mil | **sem** | R$ 191 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 131 mil |
| Riacho da Cruz | 466 | **sem** | R$ 42 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 126 mil |
| São Rafael | 662 | R$ 36 mil | **sem** | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 108 mil |
| Caiçara do Rio do Vento | 574 | R$ 27 mil | R$ 53 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 106 mil |
| Lagoa de Pedras | 1.403 | R$ 55 mil | R$ 95 mil | **sem** | R$ 461 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 95 mil |
| Viçosa | 350 | R$ 17 mil | R$ 35 mil | **sem** | **sem** | habilitado | falhou III | R$ 69 mil |
| Santana do Matos | 1.402 | R$ 63 mil | **sem** | R$ 584 mil | R$ 428 mil | habilitado | sem dado do motivo | R$ 63 mil |
| Fernando Pedroza | 475 | R$ 47 mil | **sem** | R$ 172 mil | R$ 316 mil | habilitado | sem dado do motivo | R$ 47 mil |

**Nunca recebeu de 2023 a 2026**: 27 redes. As 25 maiores pela perda estimada de 2025 a 2027:

| Rede | Matrículas | Por quê em 2025 | Por quê em 2026 | 2027 | Perda estimada 2025–27 |
|---|---|---|---|---|---|
| Macaíba | 8.213 | falhou III | falhou III | habilitado | R$ 8,8 mi |
| Santa Cruz | 3.985 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 4,3 mi |
| Pedro Velho | 3.333 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 3,6 mi |
| Parelhas | 1.883 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 2,0 mi |
| Bom Jesus | 1.807 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,9 mi |
| Taipu | 1.480 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,6 mi |
| Serra Negra do Norte | 794 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | não habilitado | R$ 1,4 mi |
| Espírito Santo | 1.264 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,4 mi |
| Carnaúba dos Dantas | 1.188 | falhou III | falhou III | habilitado | R$ 1,3 mi |
| São Vicente | 732 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | não habilitado | R$ 1,3 mi |
| Grossos | 1.154 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,2 mi |
| Barcelona | 716 | falhou III | falhou III | não habilitado | R$ 1,2 mi |
| Patu | 1.152 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,2 mi |
| Lagoa d'Anta | 1.070 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,1 mi |
| Vila Flor | 656 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | não habilitado | R$ 1,1 mi |
| Senador Elói de Souza | 942 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,0 mi |
| Sítio Novo | 903 | falhou III | falhou III | habilitado | R$ 966 mil |
| Pedra Grande | 847 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 906 mil |
| São José do Seridó | 710 | falhou III | falhou III | habilitado | R$ 759 mil |
| Triunfo Potiguar | 666 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 712 mil |
| Ouro Branco | 653 | falhou III | falhou III | habilitado | R$ 698 mil |
| Francisco Dantas | 371 | falhou III | falhou III | não habilitado | R$ 639 mil |
| Rafael Fernandes | 596 | falhou III | falhou III | habilitado | R$ 637 mil |
| Água Nova | 546 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 584 mil |
| Paraú | 338 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | não habilitado | R$ 582 mil |

**Não habilitadas para 2027** (24): Barcelona (não cumpriu a condicionalidade ii); Felipe Guerra (não cumpriu a condicionalidade i); Francisco Dantas (não cumpriu a condicionalidade ii); Governador Dix-Sept Rosado (não cumpriu a condicionalidade ii); Ielmo Marinho (não cumpriu a condicionalidade ii); Itajá (não cumpriu a condicionalidade ii); Jandaíra (não cumpriu a condicionalidade ii); Macau (não cumpriu a condicionalidade ii); Marcelino Vieira (não cumpriu a condicionalidade iii); Messias Targino (não cumpriu a condicionalidade iii); Paraú (não cumpriu a condicionalidade ii); Passa e Fica (não cumpriu a condicionalidade ii); Portalegre (não cumpriu a condicionalidade iii); Riacho da Cruz (não cumpriu a condicionalidade ii); Ruy Barbosa (não cumpriu a condicionalidade iii); Santo Antônio (não cumpriu a condicionalidade i); Serra Negra do Norte (não cumpriu a condicionalidade ii); São Bento do Norte (não cumpriu a condicionalidade i); São José do Campestre (não cumpriu a condicionalidade ii); São João do Sabugi (não cumpriu a condicionalidade iii); São Miguel do Gostoso (não cumpriu as condicionalidades ii e iii); São Vicente (não cumpriu a condicionalidade ii); Tibau (não cumpriu as condicionalidades ii e iii); Vila Flor (não cumpriu a condicionalidade ii).

### 5b. ICMS educacional

**Regra (fato)**: Lei 11.253/2022, com a Lei 11.657/2023; Decreto 33.438/2024. Índice Índice de Participação dos Municípios, parte da educação (IPM-Educação), 10% da cota municipal do ICMS, ano 2027. Fonte: SEEC-RN, Portaria-SEI 6605/2026 (DOE-RN de 05/11/2026, Anexo Único). O bolo é fixo: o que uma rede ganha, outra perde. Um passo = participação no IPM-Educação subir 0,1 ponto.

**Fatos**: 105 de 167 redes estão abaixo da média do estado no índice educacional. Se todas chegassem à média, entrariam R$ 52,0 mi por ano nessas redes (dinheiro que hoje vai para as acima da média).

Só há o ano 2027 no banco: não dá para medir queda da nota ainda.

As 30 redes que mais deixam de ganhar (distância até a média do estado, em R$ por ano):

| Rede | Matrículas | Posição no estado | Índice educacional | ICMS educacional estimado | Parte do ICMS da rede que vem da educação | Valor de um passo/ano | Deixa de ganhar até a média/ano |
|---|---|---|---|---|---|---|---|
| São Fernando | 501 | 167º de 167 | 0,0009 | R$ 216 mil | —% | R$ 235 mil | R$ 1,2 mi |
| Água Nova | 546 | 166º de 167 | 0,0010 | R$ 224 mil | —% | R$ 235 mil | R$ 1,2 mi |
| Pedra Grande | 847 | 165º de 167 | 0,0012 | R$ 283 mil | —% | R$ 235 mil | R$ 1,1 mi |
| Timbaúba dos Batistas | 310 | 164º de 167 | 0,0014 | R$ 333 mil | —% | R$ 235 mil | R$ 1,1 mi |
| São Vicente | 732 | 163º de 167 | 0,0015 | R$ 347 mil | —% | R$ 235 mil | R$ 1,1 mi |
| Senador Elói de Souza | 942 | 162º de 167 | 0,0016 | R$ 364 mil | —% | R$ 235 mil | R$ 1,0 mi |
| Viçosa | 350 | 161º de 167 | 0,0017 | R$ 392 mil | —% | R$ 235 mil | R$ 1,0 mi |
| Olho d'Água do Borges | 436 | 160º de 167 | 0,0017 | R$ 392 mil | —% | R$ 235 mil | R$ 1,0 mi |
| São José do Seridó | 710 | 159º de 167 | 0,0018 | R$ 433 mil | —% | R$ 235 mil | R$ 972 mil |
| Taboleiro Grande | 391 | 158º de 167 | 0,0019 | R$ 437 mil | —% | R$ 235 mil | R$ 968 mil |
| Japi | 849 | 157º de 167 | 0,0019 | R$ 443 mil | —% | R$ 235 mil | R$ 962 mil |
| Severiano Melo | 820 | 156º de 167 | 0,0019 | R$ 449 mil | —% | R$ 235 mil | R$ 956 mil |
| Almino Afonso | 371 | 155º de 167 | 0,0020 | R$ 464 mil | —% | R$ 235 mil | R$ 941 mil |
| Porto do Mangue | 1.033 | 154º de 167 | 0,0021 | R$ 486 mil | —% | R$ 235 mil | R$ 918 mil |
| Ruy Barbosa | 578 | 153º de 167 | 0,0023 | R$ 533 mil | —% | R$ 235 mil | R$ 872 mil |
| Rodolfo Fernandes | 664 | 152º de 167 | 0,0023 | R$ 540 mil | —% | R$ 235 mil | R$ 865 mil |
| Sítio Novo | 903 | 151º de 167 | 0,0025 | R$ 581 mil | —% | R$ 235 mil | R$ 824 mil |
| Serrinha dos Pintos | 734 | 150º de 167 | 0,0025 | R$ 589 mil | —% | R$ 235 mil | R$ 816 mil |
| Pilões | 334 | 149º de 167 | 0,0026 | R$ 604 mil | —% | R$ 235 mil | R$ 801 mil |
| Pedro Avelino | 895 | 148º de 167 | 0,0026 | R$ 612 mil | —% | R$ 235 mil | R$ 793 mil |
| Jardim do Seridó | 1.017 | 147º de 167 | 0,0026 | R$ 621 mil | —% | R$ 235 mil | R$ 783 mil |
| Jardim de Angicos | 560 | 146º de 167 | 0,0027 | R$ 623 mil | —% | R$ 235 mil | R$ 782 mil |
| São Bento do Trairí | 587 | 145º de 167 | 0,0028 | R$ 647 mil | —% | R$ 235 mil | R$ 757 mil |
| Cruzeta | 1.030 | 144º de 167 | 0,0028 | R$ 654 mil | —% | R$ 235 mil | R$ 750 mil |
| Florânia | 1.059 | 143º de 167 | 0,0028 | R$ 656 mil | —% | R$ 235 mil | R$ 749 mil |
| José da Penha | 805 | 142º de 167 | 0,0028 | R$ 657 mil | —% | R$ 235 mil | R$ 748 mil |
| Pendências | 1.521 | 141º de 167 | 0,0029 | R$ 675 mil | —% | R$ 235 mil | R$ 729 mil |
| São Francisco do Oeste | 720 | 140º de 167 | 0,0029 | R$ 677 mil | —% | R$ 235 mil | R$ 728 mil |
| Ipueira | 295 | 139º de 167 | 0,0029 | R$ 678 mil | —% | R$ 235 mil | R$ 727 mil |
| Espírito Santo | 1.264 | 138º de 167 | 0,0029 | R$ 688 mil | —% | R$ 235 mil | R$ 717 mil |

## 6. Cruzamento: quem perde, o que compra, e o preço do EduTrilha

**Parâmetros de preço (fatos do próprio mercado)**

- Quanto uma rede de RN que compra gasta por aluno por ano no que o EduTrilha oferece (2024–26, média dos anos com compra): 25% até R$ 42,83, metade até R$ 104,60, 75% até R$ 218,71 (118 redes).
- Teto da dispensa por valor (Lei 14.133, art. 75, II), maior valor visto em RN em 2026: R$ 70 mil. Abaixo dele a rede compra direto, com três orçamentos, sem licitação.
- Preço unitário de referência por produto: seção 4 (livro, kit, licença, hora de formação, avaliação).

**Como as redes compram o que o EduTrilha oferece (fato)**:

| Caminho | Valor | Parte |
|---|---|---|
| inexigibilidade: fornecedor exclusivo (art. 74, I) | R$ 54,8 mi | 46% |
| pregão por ata de registro de preço ou adesão | R$ 38,2 mi | 32% |
| pregão ou concorrência | R$ 11,0 mi | 9% |
| dispensa por valor (art. 75, II) | R$ 8,0 mi | 7% |
| inexigibilidade: notória especialização ou treinamento (art. 74, III) | R$ 5,5 mi | 5% |
| inexigibilidade: outra | R$ 1,1 mi | 1% |
| dispensa: outra | R$ 739 mil | 1% |
| dispensa: instituição sem fins lucrativos, pesquisa ou ensino (art. 75, XV) | R$ 250 mil | 0% |

### Lista de oportunidade

Ordem: dinheiro em jogo por ano = VAAR estimado que a rede deixa de receber (média dos anos sem, 2025–27) + o que deixa de ganhar no ICMS até a média. Não é nota: cada coluna fica visível. Faixa de preço = matrículas × R$ por aluno do mercado (25% a mediana), só como parâmetro. R$ por aluno que cabe na dispensa = teto da dispensa ÷ matrículas (abaixo disso, compra direta). 💡 Retorno = dinheiro em jogo ÷ preço do meio da faixa.

| Rede | Matrículas | VAAR perdido/ano (est.) | ICMS até a média/ano | Sem VAAR em 2027 | Ideb anos iniciais | O que comprou 2024–26 (maiores) | Principal fornecedor no que o EduTrilha oferece | Faixa de preço/ano | R$ por aluno/ano que cabe na dispensa | 💡 Retorno |
|---|---|---|---|---|---|---|---|---|---|---|
| Natal | 54.645 | R$ 5,3 mi | R$ 0,00 | — | 4,8 (2025, abaixo do Brasil) | robótica e equipamento R$ 3,9 mi; formação e acompanhamento R$ 350 mil; programa pedagógico (projetos, kits) R$ 52 mil | WT Distribuidora EIRELI | R$ 2,3 mi a R$ 5,7 mi | R$ 1,27 | 0,9× |
| Parnamirim | 24.139 | R$ 3,6 mi | R$ 0,00 | — | 5,1 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 25 mil; formação e acompanhamento R$ 4 mil; plataforma e conteúdo digital R$ 3 mil | pessoa física | R$ 1,0 mi a R$ 2,5 mi | R$ 2,88 | 1,4× |
| Macaíba | 8.213 | R$ 2,9 mi | R$ 0,00 | — | 4,9 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 2,4 mi; avaliação, simulado e questões R$ 1,1 mi; formação e acompanhamento R$ 227 mil | GOMES & SILVA ASSESSORIA E COMERCIO DE LIVROS LTDA | R$ 352 mil a R$ 859 mil | R$ 8,47 | 3,4× |
| Mossoró | 18.991 | R$ 2,8 mi | R$ 0,00 | — | 6,1 (2025, na média do Brasil) | material escolar (consumo) R$ 2,1 mi; programa pedagógico (projetos, kits) R$ 1,1 mi; software de gestão escolar R$ 118 mil | ALEA COMERCIAL LTDA | R$ 813 mil a R$ 2,0 mi | R$ 3,66 | 1,4× |
| Santa Cruz | 3.985 | R$ 1,4 mi | R$ 201 mil | — | 4,8 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 696 mil; material didático e sistema de ensino R$ 477 mil; software de gestão escolar R$ 306 mil | DIDATICOS EDITORA LTDA | R$ 171 mil a R$ 417 mil | R$ 17,46 | 3,9× |
| São Vicente | 732 | R$ 420 mil | R$ 1,1 mi | sim | 5,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 31 mil a R$ 77 mil | R$ 95,04 | 19,3× |
| Pedra Grande | 847 | R$ 302 mil | R$ 1,1 mi | — | 5,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 36 mil a R$ 89 mil | R$ 82,14 | 16,1× |
| Senador Elói de Souza | 942 | R$ 336 mil | R$ 1,0 mi | — | 4,4 (2025, abaixo do Brasil) | formação e acompanhamento R$ 68 mil; programa pedagógico (projetos, kits) R$ 61 mil; software de gestão escolar R$ 30 mil | empresa individual | R$ 40 mil a R$ 99 mil | R$ 73,86 | 14,0× |
| Água Nova | 546 | R$ 195 mil | R$ 1,2 mi | — | 5,9 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 23 mil a R$ 57 mil | R$ 127,42 | 24,1× |
| São Fernando | 501 | R$ 179 mil | R$ 1,2 mi | — | 5,8 (2025, abaixo do Brasil) | formação e acompanhamento R$ 12 mil | empresa individual | R$ 21 mil a R$ 52 mil | R$ 138,87 | 26,1× |
| São José do Seridó | 710 | R$ 253 mil | R$ 972 mil | — | 5,7 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 64 mil | CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | R$ 30 mil a R$ 74 mil | R$ 97,99 | 16,5× |
| Pedro Velho | 3.333 | R$ 1,2 mi | R$ 0,00 | — | 3,5 (2025, abaixo do Brasil) | formação e acompanhamento R$ 262 mil; programa pedagógico (projetos, kits) R$ 60 mil | DISTRIBUIDORA DE LIVROS SIMOES LTDA | R$ 143 mil a R$ 349 mil | R$ 20,87 | 3,4× |
| Espírito Santo | 1.264 | R$ 451 mil | R$ 717 mil | — | 4,3 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 254 mil; material escolar (consumo) R$ 28 mil; software de gestão escolar R$ 21 mil | EDITORA AIMA LTDA | R$ 54 mil a R$ 132 mil | R$ 55,04 | 8,8× |
| Sítio Novo | 903 | R$ 322 mil | R$ 824 mil | — | 5,1 (2025, abaixo do Brasil) | software de gestão escolar R$ 101 mil | — | R$ 39 mil a R$ 94 mil | R$ 77,05 | 12,1× |
| Porto do Mangue | 1.033 | R$ 164 mil | R$ 918 mil | — | 5,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 44 mil a R$ 108 mil | R$ 67,35 | 10,0× |
| Timbaúba dos Batistas | 310 | R$ 0,00 | R$ 1,1 mi | — | 5,4 (2025, abaixo do Brasil) | software de gestão escolar R$ 24 mil; material escolar (consumo) R$ 12 mil | — | R$ 13 mil a R$ 32 mil | R$ 224,43 | 33,0× |
| Viçosa | 350 | R$ 23 mil | R$ 1,0 mi | — | 6,4 (2025, acima do Brasil) | material didático e sistema de ensino R$ 122 mil; software de gestão escolar R$ 16 mil; programa pedagógico (projetos, kits) R$ 10 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | R$ 15 mil a R$ 37 mil | R$ 198,78 | 28,3× |
| Severiano Melo | 820 | R$ 74 mil | R$ 956 mil | — | 4,8 (2025, abaixo do Brasil) | formação e acompanhamento R$ 16 mil; plataforma e conteúdo digital R$ 11 mil | empresa individual | R$ 35 mil a R$ 86 mil | R$ 84,84 | 12,0× |
| Parelhas | 1.883 | R$ 671 mil | R$ 356 mil | — | 6,0 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 193 mil; material escolar (consumo) R$ 175 mil; formação e acompanhamento R$ 141 mil | PAE Editora e Distribuidora de Livros Ltda | R$ 81 mil a R$ 197 mil | R$ 36,95 | 5,2× |
| Lagoa d'Anta | 1.070 | R$ 381 mil | R$ 642 mil | — | 3,5 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 46 mil a R$ 112 mil | R$ 65,02 | 9,1× |
| Olho d'Água do Borges | 436 | R$ 0,00 | R$ 1,0 mi | — | 4,4 (2025, abaixo do Brasil) | formação e acompanhamento R$ 34 mil; software de gestão escolar R$ 16 mil; programa pedagógico (projetos, kits) R$ 7 mil | R & L REPRESENTACOES E CONSULTORIA EDUCACIONAL LTDA | R$ 19 mil a R$ 46 mil | R$ 159,57 | 22,2× |
| Ruy Barbosa | 578 | R$ 140 mil | R$ 872 mil | sim | 6,4 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 192 mil; software de gestão escolar R$ 109 mil; material didático e sistema de ensino R$ 64 mil | empresa individual | R$ 25 mil a R$ 60 mil | R$ 120,37 | 16,7× |
| Cruzeta | 1.030 | R$ 242 mil | R$ 750 mil | — | 6,8 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 500 mil; software de gestão escolar R$ 90 mil; formação e acompanhamento R$ 14 mil | INSTITUTO PANAMERICANO DE SAUDE- IPAS | R$ 44 mil a R$ 108 mil | R$ 67,55 | 9,2× |
| Taboleiro Grande | 391 | R$ 0,00 | R$ 968 mil | — | 6,0 (2025, abaixo do Brasil) | formação e acompanhamento R$ 112 mil; material escolar (consumo) R$ 75 mil; programa pedagógico (projetos, kits) R$ 13 mil | empresa individual | R$ 17 mil a R$ 41 mil | R$ 177,93 | 23,7× |
| Bom Jesus | 1.807 | R$ 644 mil | R$ 319 mil | — | 4,8 (2025, abaixo do Brasil) | software de gestão escolar R$ 1,3 mi; material escolar (consumo) R$ 1,0 mi; material didático e sistema de ensino R$ 192 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | R$ 77 mil a R$ 189 mil | R$ 38,50 | 5,1× |
| Japi | 849 | R$ 0,00 | R$ 962 mil | — | 4,4 (2025, abaixo do Brasil) | formação e acompanhamento R$ 110 mil; software de gestão escolar R$ 19 mil | PARAIBANA SPORTES LTDA EPP | R$ 36 mil a R$ 89 mil | R$ 81,95 | 10,8× |
| Almino Afonso | 371 | R$ 0,00 | R$ 941 mil | — | 6,5 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 93 mil; avaliação, simulado e questões R$ 14 mil; material didático e sistema de ensino R$ 10 mil | empresa individual | R$ 16 mil a R$ 39 mil | R$ 187,53 | 24,2× |
| Itajá | 1.135 | R$ 264 mil | R$ 660 mil | sim | 5,3 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 82 mil; formação e acompanhamento R$ 34 mil; software de gestão escolar R$ 16 mil | BALBINOS COMERCIO E SERVICOS LTDA | R$ 49 mil a R$ 119 mil | R$ 61,30 | 7,8× |
| Jucurutu | 2.057 | R$ 337 mil | R$ 572 mil | — | 5,5 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 1,1 mi; material escolar (consumo) R$ 96 mil; software de gestão escolar R$ 72 mil | empresa individual | R$ 88 mil a R$ 215 mil | R$ 33,82 | 4,2× |
| Florânia | 1.059 | R$ 137 mil | R$ 749 mil | — | 4,9 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 597 mil; material escolar (consumo) R$ 41 mil; material didático e sistema de ensino R$ 7 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | R$ 45 mil a R$ 111 mil | R$ 65,70 | 8,0× |
| Goianinha | 6.142 | R$ 867 mil | R$ 0,00 | — | 4,9 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 738 mil; robótica e equipamento R$ 288 mil; programa pedagógico (projetos, kits) R$ 181 mil | empresa individual | R$ 263 mil a R$ 642 mil | R$ 11,33 | 1,4× |
| Rodolfo Fernandes | 664 | R$ 0,00 | R$ 865 mil | — | 5,8 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 28 mil a R$ 69 mil | R$ 104,78 | 12,5× |
| Pilões | 334 | R$ 59 mil | R$ 801 mil | — | 6,1 (2025, na média do Brasil) | nada no PNCP | — | R$ 14 mil a R$ 35 mil | R$ 208,30 | 24,6× |
| Jardim de Angicos | 560 | R$ 63 mil | R$ 782 mil | — | 4,7 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 125 mil; material escolar (consumo) R$ 74 mil; software de gestão escolar R$ 37 mil | empresa individual | R$ 24 mil a R$ 59 mil | R$ 124,24 | 14,4× |
| Pureza | 1.672 | R$ 148 mil | R$ 684 mil | — | 5,1 (2025, abaixo do Brasil) | robótica e equipamento R$ 150 mil; material escolar (consumo) R$ 64 mil; software de gestão escolar R$ 59 mil | empresa individual | R$ 72 mil a R$ 175 mil | R$ 41,61 | 4,8× |
| São Miguel do Gostoso | 2.236 | R$ 210 mil | R$ 611 mil | sim | 4,8 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 96 mil a R$ 234 mil | R$ 31,11 | 3,5× |
| Serrinha dos Pintos | 734 | R$ 0,00 | R$ 816 mil | — | 6,2 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 134 mil; software de gestão escolar R$ 64 mil; material escolar (consumo) R$ 64 mil | POLO-TECNOLOGIA EM EDUCACAO LTDA | R$ 31 mil a R$ 77 mil | R$ 94,78 | 10,6× |
| São Bento do Trairí | 587 | R$ 57 mil | R$ 757 mil | — | 4,6 (2025, abaixo do Brasil) | software de gestão escolar R$ 64 mil; material escolar (consumo) R$ 59 mil; formação e acompanhamento R$ 36 mil | COCENTINO SERVIÇOS LTDA | R$ 25 mil a R$ 61 mil | R$ 118,52 | 13,3× |
| Pedro Avelino | 895 | R$ 0,00 | R$ 793 mil | — | 5,1 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 193 mil; software de gestão escolar R$ 191 mil; avaliação, simulado e questões R$ 175 mil | empresa individual | R$ 38 mil a R$ 94 mil | R$ 77,73 | 8,5× |
| Campo Redondo | 1.860 | R$ 359 mil | R$ 432 mil | — | 5,4 (2025, abaixo do Brasil) | software de gestão escolar R$ 44 mil; programa pedagógico (projetos, kits) R$ 21 mil | PRONAI Comércio de Livros Ltda. | R$ 80 mil a R$ 195 mil | R$ 37,40 | 4,1× |
| Jardim do Seridó | 1.017 | R$ 0,00 | R$ 783 mil | — | 6,2 (2025, acima do Brasil) | material didático e sistema de ensino R$ 440 mil; software de gestão escolar R$ 232 mil; robótica e equipamento R$ 96 mil | EDICOES IPDH-GRAFICA, EDITORA E SERVICOS LTDA | R$ 44 mil a R$ 106 mil | R$ 68,41 | 7,4× |
| São Pedro | 933 | R$ 96 mil | R$ 679 mil | — | 4,9 (2025, abaixo do Brasil) | material escolar (consumo) R$ 102 mil; formação e acompanhamento R$ 22 mil | empresa individual | R$ 40 mil a R$ 98 mil | R$ 74,57 | 7,9× |
| Nísia Floresta | 6.043 | R$ 769 mil | R$ 0,00 | — | 5,5 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 11,2 mi; software de gestão escolar R$ 702 mil; cursos para alunos (profissionalizante, preparatório) R$ 660 mil | ECO COMERCIO E SERVICOS LTDA | R$ 259 mil a R$ 632 mil | R$ 11,51 | 1,2× |
| Lajes | 1.563 | R$ 254 mil | R$ 494 mil | — | 5,4 (2025, abaixo do Brasil) | software de gestão escolar R$ 273 mil; programa pedagógico (projetos, kits) R$ 114 mil; material escolar (consumo) R$ 105 mil | empresa individual | R$ 67 mil a R$ 163 mil | R$ 44,51 | 4,6× |
| José da Penha | 805 | R$ 0,00 | R$ 748 mil | — | 5,9 (2025, abaixo do Brasil) | material escolar (consumo) R$ 164 mil; material didático e sistema de ensino R$ 138 mil; avaliação, simulado e questões R$ 106 mil | empresa individual | R$ 34 mil a R$ 84 mil | R$ 86,42 | 8,9× |
| Pendências | 1.521 | R$ 0,00 | R$ 729 mil | — | 5,1 (2025, abaixo do Brasil) | material escolar (consumo) R$ 83 mil; software de gestão escolar R$ 53 mil; formação e acompanhamento R$ 2 mil | UNDIME - UNIAO DOS DIRIGENTES MUNIC. DE EDUCAÇÃO D | R$ 65 mil a R$ 159 mil | R$ 45,74 | 4,6× |
| São Francisco do Oeste | 720 | R$ 0,00 | R$ 728 mil | — | 5,7 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 265 mil; software de gestão escolar R$ 33 mil; formação e acompanhamento R$ 7 mil | ACADEMIA DE ROBOTICA LTDA | R$ 31 mil a R$ 75 mil | R$ 96,63 | 9,7× |
| Ipueira | 295 | R$ 0,00 | R$ 727 mil | — | 7,3 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 14 mil; formação e acompanhamento R$ 10 mil | PRONAI COMERCIO DE LIVROS LTDA | R$ 13 mil a R$ 31 mil | R$ 235,84 | 23,6× |
| Acari | 1.210 | R$ 0,00 | R$ 714 mil | — | 6,4 (2025, acima do Brasil) | formação e acompanhamento R$ 62 mil; robótica e equipamento R$ 55 mil; material didático e sistema de ensino R$ 36 mil | CENTRO DE AÇÃO COMUNITÁRIA DE ENTIDADES ORGANIZACIONAIS | R$ 52 mil a R$ 127 mil | R$ 57,50 | 5,6× |
| Serrinha | 1.148 | R$ 0,00 | R$ 712 mil | — | 5,7 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 49 mil a R$ 120 mil | R$ 60,60 | 5,9× |
| Santana do Matos | 1.402 | R$ 0,00 | R$ 705 mil | — | 4,5 (2025, abaixo do Brasil) | material escolar (consumo) R$ 49 mil | — | R$ 60 mil a R$ 147 mil | R$ 49,62 | 4,8× |
| Serra Negra do Norte | 794 | R$ 456 mil | R$ 244 mil | sim | 5,0 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 612 mil; software de gestão escolar R$ 567 mil; robótica e equipamento R$ 115 mil | FRACTAL - INDUSTRIA COMERCIO E SERVICOS LTDA | R$ 34 mil a R$ 83 mil | R$ 87,62 | 8,4× |
| Felipe Guerra | 861 | R$ 199 mil | R$ 485 mil | sim | 5,8 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 428 mil; robótica e equipamento R$ 210 mil; cursos para alunos (profissionalizante, preparatório) R$ 84 mil | FEELING COMERCIO E SERVICOS LTDA | R$ 37 mil a R$ 90 mil | R$ 80,80 | 7,6× |
| Macau | 2.627 | R$ 223 mil | R$ 459 mil | sim | 5,4 (2025, abaixo do Brasil) | software de gestão escolar R$ 366 mil; programa pedagógico (projetos, kits) R$ 95 mil; material escolar (consumo) R$ 26 mil | CANADA SERVICOS LTDA | R$ 113 mil a R$ 275 mil | R$ 26,48 | 2,5× |
| Equador | 842 | R$ 0,00 | R$ 675 mil | — | 6,2 (2025, acima do Brasil) | material didático e sistema de ensino R$ 119 mil; programa pedagógico (projetos, kits) R$ 112 mil; software de gestão escolar R$ 29 mil | GRAFICA E EDITORA POSIGRAF LTDA | R$ 36 mil a R$ 88 mil | R$ 82,63 | 7,7× |
| Paraú | 338 | R$ 194 mil | R$ 478 mil | sim | 4,1 (2017, abaixo do Brasil) | software de gestão escolar R$ 47 mil; material escolar (consumo) R$ 11 mil; robótica e equipamento R$ 7 mil | — | R$ 14 mil a R$ 35 mil | R$ 205,83 | 19,0× |
| Triunfo Potiguar | 666 | R$ 237 mil | R$ 434 mil | — | 4,8 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 6 mil | empresa individual | R$ 29 mil a R$ 70 mil | R$ 104,46 | 9,6× |
| Areia Branca | 2.861 | R$ 298 mil | R$ 367 mil | — | 5,1 (2025, abaixo do Brasil) | software de gestão escolar R$ 1,1 mi; programa pedagógico (projetos, kits) R$ 119 mil; material didático e sistema de ensino R$ 78 mil | PH Comércio e Serviços LTDA | R$ 123 mil a R$ 299 mil | R$ 24,32 | 2,2× |
| Lagoa de Velhos | 626 | R$ 0,00 | R$ 629 mil | — | 4,5 (2025, abaixo do Brasil) | software de gestão escolar R$ 99 mil; material escolar (consumo) R$ 5 mil | — | R$ 27 mil a R$ 65 mil | R$ 111,14 | 9,6× |
| Arês | 2.448 | R$ 80 mil | R$ 545 mil | — | 4,8 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 45 mil; robótica e equipamento R$ 34 mil | DANDARA SPORT LTDA | R$ 105 mil a R$ 256 mil | R$ 28,42 | 2,4× |

## 7. Leituras para a conversa 💡

Hipóteses a partir dos fatos acima, para discutir; não são dado.

- **Argumento por tipo de rede**:
  - *Perdeu VAAR pela condição III (desigualdade)*: o problema é aprendizagem medida no Saeb, com recorte por raça e nível socioeconômico. Oferta: diagnóstico com o banco de questões na plataforma + trilha para os alunos que ficaram para trás + formação do professor em cima do resultado.
  - *Perdeu pela condição II (participação no Saeb)*: problema de mobilização e de rotina de prova; simulado periódico na plataforma ajuda a criar a rotina. Condição I (diretor) e V (BNCC) são de gestão e lei: o EduTrilha não resolve sozinho.
  - *Abaixo da média no ICMS*: o índice educacional do estado puxa o resultado de aprendizagem; cada passo tem valor em reais por ano (seção 5b). O argumento é "a solução se paga com um passo".
  - *Já compra material ou sistema de ensino de um concorrente*: não disputar o livro; oferecer o acompanhamento que mede se o material chega à sala (diagnóstico, questões, formação), que o pacote fechado não mostra.
- **Como entrar** (caminhos da seção 6): 41% do dinheiro passa por pregão (dos quais 32% do total por ata de registro de preço ou adesão a ata de outro ente, como consórcio ou associação de municípios, inclusive de fora do estado) e 59% sem disputa. Sem disputa por tipo: formação 91%, material didático 53%, avaliação 80%, plataforma 36%. Caminhos: (1) rede pequena, proposta abaixo do teto da dispensa; (2) formação e acompanhamento por inexigibilidade, com atestados de resultado; (3) ata de registro de preço numa rede âncora ou num consórcio, que as outras aderem: é como os concorrentes se espalham.
- **Posicionamento**: com formação, material didático e banco de questões, o EduTrilha fica parecido com os pacotes no formato; a diferença está nos recursos que eles não têm: tutor para o professor, dados da própria rede (VAAR, ICMS, Ideb, finanças) no Observatório, e acompanhamento com resultado medido. Vender a parte medida separada do material evita o "pacote fechado" que a rede não consegue avaliar.
- **Preço**: os números da seção 6 são o que o mercado paga hoje, não o preço do EduTrilha. Decisão da equipe.

## Anexo: ficha curta de cada rede

VAAR: ✓ recebeu (ou, em 2027, habilitada), · sem, na ordem 2023 2024 2025 2026 2027.

| Rede | Matrículas | Compras 2023 | Compras 2024 | Compras 2025 | Compras 2026 | Principal fornecedor | VAAR 23–27 | VAAR perdido/ano (est.) | ICMS até a média/ano | Ideb anos iniciais | Faixa de preço/ano (mercado) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Acari | 1.210 | R$ 20 mil | — | R$ 153 mil | R$ 37 mil | CENTRO DE AÇÃO COMUNITÁRIA DE ENTIDADES ORGANIZACIONAIS | ✓✓✓✓✓ | R$ 0,00 | R$ 714 mil | 6,4 (2025) | R$ 52 mil a R$ 127 mil |
| Afonso Bezerra | 1.436 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 4,1 (2025) | R$ 61 mil a R$ 150 mil |
| Alexandria | 1.724 | — | R$ 100 mil | — | R$ 72,00 | CAVALCANTE SOUTO ARTIGOS DE PAPELARIA LTDA | ··✓✓✓ | R$ 0,00 | R$ 520 mil | 5,4 (2025) | R$ 74 mil a R$ 180 mil |
| Almino Afonso | 371 | — | R$ 54 mil | R$ 53 mil | R$ 10 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 941 mil | 6,5 (2025) | R$ 16 mil a R$ 39 mil |
| Alto do Rodrigues | 2.290 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 458 mil | 6,3 (2025) | R$ 98 mil a R$ 240 mil |
| Angicos | 1.109 | — | — | — | R$ 180 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 431 mil | 4,5 (2025) | R$ 47 mil a R$ 116 mil |
| Antônio Martins | 823 | — | R$ 21 mil | — | R$ 189 mil | CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 4,4 (2025) | R$ 35 mil a R$ 86 mil |
| Apodi | 2.761 | — | — | — | R$ 3,1 mi | EDITORA LUME LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 421 mil | 5,9 (2025) | R$ 118 mil a R$ 289 mil |
| Areia Branca | 2.861 | — | — | R$ 1,0 mi | R$ 329 mil | PH Comércio e Serviços LTDA | ✓✓··✓ | R$ 298 mil | R$ 367 mil | 5,1 (2025) | R$ 123 mil a R$ 299 mil |
| Arês | 2.448 | — | R$ 22 mil | R$ 37 mil | R$ 19 mil | DANDARA SPORT LTDA | ✓···✓ | R$ 80 mil | R$ 545 mil | 4,8 (2025) | R$ 105 mil a R$ 256 mil |
| Açu | 5.587 | — | R$ 8 mil | R$ 492 mil | R$ 200 mil | VALOREM - PROJETOS, ESTRATEGIA E GESTAO LTDA | ✓·✓✓✓ | R$ 0,00 | R$ 114 mil | 4,8 (2025) | R$ 239 mil a R$ 584 mil |
| Baraúna | 3.778 | — | R$ 11 mil | R$ 507 mil | R$ 591 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 273 mil | 5,7 (2025) | R$ 162 mil a R$ 395 mil |
| Barcelona | 716 | — | R$ 120 mil | — | — | — | ····· | R$ 411 mil | R$ 41 mil | 4,8 (2023) | R$ 31 mil a R$ 75 mil |
| Baía Formosa | 1.311 | — | — | R$ 264 mil | R$ 1,7 mi | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,6 (2025) | R$ 56 mil a R$ 137 mil |
| Bento Fernandes | 810 | — | R$ 19 mil | R$ 128 mil | R$ 104 mil | COMERCIAL M & M SERVICOS E MANUTENCAO LTDA | ✓✓··✓ | R$ 50 mil | R$ 103 mil | 3,8 (2025) | R$ 35 mil a R$ 85 mil |
| Bodó | 592 | — | — | — | R$ 123 mil | INVEST SUPRIMENTOS LTDA | ·✓··✓ | R$ 52 mil | R$ 135 mil | 5,3 (2025) | R$ 25 mil a R$ 62 mil |
| Bom Jesus | 1.807 | — | R$ 1,3 mi | R$ 2 mil | R$ 1,2 mi | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ····✓ | R$ 644 mil | R$ 319 mil | 4,8 (2025) | R$ 77 mil a R$ 189 mil |
| Brejinho | 1.424 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 498 mil | 4,7 (2025) | R$ 61 mil a R$ 149 mil |
| Caicó | 4.899 | — | R$ 134 mil | R$ 610 mil | R$ 160 mil | GRAFICA E EDITORA POSIGRAF LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,8 (2025) | R$ 210 mil a R$ 512 mil |
| Caiçara do Norte | 777 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 180 mil | 4,3 (2025) | R$ 33 mil a R$ 81 mil |
| Caiçara do Rio do Vento | 574 | — | — | — | — | — | ✓✓··✓ | R$ 35 mil | R$ 128 mil | 4,5 (2025) | R$ 25 mil a R$ 60 mil |
| Campo Grande | 1.101 | — | R$ 121 mil | R$ 80 mil | R$ 113 mil | AGIR SOLUCOES EDUCACIONAIS E COMUNICACAO LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,4 (2025) | R$ 47 mil a R$ 115 mil |
| Campo Redondo | 1.860 | — | R$ 44 mil | R$ 21 mil | — | PRONAI Comércio de Livros Ltda. | ·✓··✓ | R$ 359 mil | R$ 432 mil | 5,4 (2025) | R$ 80 mil a R$ 195 mil |
| Canguaretama | 5.823 | — | R$ 1,5 mi | R$ 552 mil | — | ELEVA CAPACITACAO E REPRESENTACAO EDUCACIONAL LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 4,9 (2025) | R$ 249 mil a R$ 609 mil |
| Caraúbas | 2.492 | — | R$ 4 mil | — | R$ 1,4 mi | EDITORA LUME LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 298 mil | 5,5 (2025) | R$ 107 mil a R$ 261 mil |
| Carnaubais | 1.318 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,1 (2025) | R$ 56 mil a R$ 138 mil |
| Carnaúba dos Dantas | 1.188 | — | R$ 373 mil | R$ 692 mil | R$ 1,9 mi | CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | ····✓ | R$ 423 mil | R$ 0,00 | 6,2 (2025) | R$ 51 mil a R$ 124 mil |
| Ceará-Mirim | 9.851 | R$ 46 mil | R$ 1,8 mi | R$ 106 mil | R$ 221 mil | EDITORA LUME LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 4,4 (2025) | R$ 422 mil a R$ 1,0 mi |
| Cerro Corá | 1.668 | — | R$ 225 mil | R$ 39 mil | R$ 476 mil | EDITORA LUME LTDA | ··✓✓✓ | R$ 0,00 | R$ 604 mil | 5,2 (2025) | R$ 71 mil a R$ 174 mil |
| Coronel Ezequiel | 920 | — | R$ 84 mil | R$ 81 mil | R$ 356 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 135 mil | 5,0 (2025) | R$ 39 mil a R$ 96 mil |
| Coronel João Pessoa | 729 | — | — | — | R$ 282 mil | empresa individual | ✓✓··✓ | R$ 47 mil | R$ 0,00 | 5,6 (2025) | R$ 31 mil a R$ 76 mil |
| Cruzeta | 1.030 | — | R$ 24 mil | R$ 494 mil | R$ 86 mil | INSTITUTO PANAMERICANO DE SAUDE- IPAS | ···✓✓ | R$ 242 mil | R$ 750 mil | 6,8 (2025) | R$ 44 mil a R$ 108 mil |
| Currais Novos | 4.214 | — | R$ 243 mil | R$ 635 mil | R$ 1,0 mi | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 11 mil | 5,8 (2025) | R$ 180 mil a R$ 441 mil |
| Doutor Severiano | 1.328 | — | — | R$ 5 mil | — | FISIC SPORTS EMPREENDIMENTOS LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 515 mil | 6,2 (2025) | R$ 57 mil a R$ 139 mil |
| Encanto | 1.040 | — | R$ 286 mil | R$ 82 mil | R$ 418 mil | CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 278 mil | 5,5 (2025) | R$ 45 mil a R$ 109 mil |
| Equador | 842 | — | R$ 178 mil | R$ 32 mil | R$ 50 mil | GRAFICA E EDITORA POSIGRAF LTDA | ··✓✓✓ | R$ 0,00 | R$ 675 mil | 6,2 (2025) | R$ 36 mil a R$ 88 mil |
| Espírito Santo | 1.264 | — | R$ 21 mil | R$ 285 mil | R$ 2 mil | EDITORA AIMA LTDA | ····✓ | R$ 451 mil | R$ 717 mil | 4,3 (2025) | R$ 54 mil a R$ 132 mil |
| Extremoz | 9.991 | R$ 47 mil | R$ 109 mil | R$ 3,8 mi | R$ 959 mil | empresa individual | ✓·✓✓✓ | R$ 0,00 | R$ 0,00 | 5,0 (2025) | R$ 428 mil a R$ 1,0 mi |
| Felipe Guerra | 861 | — | — | R$ 260 mil | R$ 565 mil | FEELING COMERCIO E SERVICOS LTDA | ··✓✓· | R$ 199 mil | R$ 485 mil | 5,8 (2025) | R$ 37 mil a R$ 90 mil |
| Fernando Pedroza | 475 | — | — | — | R$ 119 mil | AGIR SOLUÇÕES EDUCACIONAIS E COMUNICAÇÃO LTDA | ✓·✓✓✓ | R$ 0,00 | R$ 426 mil | 4,0 (2025) | R$ 20 mil a R$ 50 mil |
| Florânia | 1.059 | — | R$ 1 mil | R$ 218 mil | R$ 425 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ·✓··✓ | R$ 137 mil | R$ 749 mil | 4,9 (2025) | R$ 45 mil a R$ 111 mil |
| Francisco Dantas | 371 | — | — | R$ 25 mil | R$ 502 mil | AGIR SOLUCOES EDUCACIONAIS E COMUNICACAO LTDA | ····· | R$ 213 mil | R$ 196 mil | 5,7 (2025) | R$ 16 mil a R$ 39 mil |
| Frutuoso Gomes | 502 | — | — | — | — | — | ✓✓··✓ | R$ 76 mil | R$ 1 mil | 5,5 (2025) | R$ 21 mil a R$ 53 mil |
| Galinhos | 565 | — | — | R$ 98 mil | R$ 188 mil | EDITORA LUME LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 176 mil | 5,1 (2025) | R$ 24 mil a R$ 59 mil |
| Goianinha | 6.142 | — | R$ 502 mil | R$ 106 mil | R$ 797 mil | empresa individual | ·✓··✓ | R$ 867 mil | R$ 0,00 | 4,9 (2025) | R$ 263 mil a R$ 642 mil |
| Governador Dix-Sept Rosado | 1.348 | — | — | R$ 412 mil | — | — | ·✓✓✓· | R$ 138 mil | R$ 46 mil | 4,6 (2025) | R$ 58 mil a R$ 141 mil |
| Grossos | 1.154 | — | R$ 90 mil | — | R$ 42 mil | empresa individual | ····✓ | R$ 411 mil | R$ 0,00 | 5,9 (2025) | R$ 49 mil a R$ 121 mil |
| Guamaré | 2.986 | — | — | — | R$ 173 mil | MIX MAIS PRODUTOS E SERVIÇOS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,5 (2025) | R$ 128 mil a R$ 312 mil |
| Ielmo Marinho | 2.569 | R$ 29 mil | — | R$ 1,7 mi | R$ 368 mil | empresa individual | ··✓·· | R$ 302 mil | R$ 0,00 | 4,1 (2025) | R$ 110 mil a R$ 269 mil |
| Ipanguaçu | 1.769 | — | R$ 24 mil | R$ 215 mil | R$ 128 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,0 (2025) | R$ 76 mil a R$ 185 mil |
| Ipueira | 295 | — | — | R$ 14 mil | R$ 10 mil | PRONAI COMERCIO DE LIVROS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 727 mil | 7,3 (2025) | R$ 13 mil a R$ 31 mil |
| Itajá | 1.135 | — | R$ 9 mil | R$ 113 mil | R$ 40 mil | BALBINOS COMERCIO E SERVICOS LTDA | ✓·✓✓· | R$ 264 mil | R$ 660 mil | 5,3 (2025) | R$ 49 mil a R$ 119 mil |
| Itaú | 695 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 68 mil | 6,2 (2025) | R$ 30 mil a R$ 73 mil |
| Jandaíra | 1.124 | — | R$ 30 mil | R$ 236 mil | R$ 55 mil | AGIR SOLUCOES EDUCACIONAIS E COMUNICACAO LTDA | ✓✓··· | R$ 104 mil | R$ 132 mil | 4,9 (2025) | R$ 48 mil a R$ 118 mil |
| Janduís | 924 | — | R$ 1,0 mi | R$ 546 mil | R$ 193 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 588 mil | 6,2 (2025) | R$ 40 mil a R$ 97 mil |
| Januário Cicco | 1.748 | — | — | — | — | — | ✓···✓ | R$ 51 mil | R$ 0,00 | 5,8 (2025) | R$ 75 mil a R$ 183 mil |
| Japi | 849 | R$ 40 mil | R$ 67 mil | R$ 62 mil | — | PARAIBANA SPORTES LTDA EPP | ··✓✓✓ | R$ 0,00 | R$ 962 mil | 4,4 (2025) | R$ 36 mil a R$ 89 mil |
| Jardim de Angicos | 560 | — | — | R$ 118 mil | R$ 137 mil | empresa individual | ✓✓··✓ | R$ 63 mil | R$ 782 mil | 4,7 (2025) | R$ 24 mil a R$ 59 mil |
| Jardim de Piranhas | 2.398 | — | R$ 27 mil | R$ 48 mil | R$ 62 mil | empresa individual | ✓✓··✓ | R$ 168 mil | R$ 22 mil | 5,1 (2025) | R$ 103 mil a R$ 251 mil |
| Jardim do Seridó | 1.017 | — | R$ 13 mil | R$ 418 mil | R$ 431 mil | EDICOES IPDH-GRAFICA, EDITORA E SERVICOS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 783 mil | 6,2 (2025) | R$ 44 mil a R$ 106 mil |
| Jaçanã | 1.227 | — | — | R$ 52 mil | R$ 65 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,6 (2025) | R$ 53 mil a R$ 128 mil |
| José da Penha | 805 | — | R$ 46 mil | R$ 220 mil | R$ 307 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 748 mil | 5,9 (2025) | R$ 34 mil a R$ 84 mil |
| João Câmara | 5.031 | — | R$ 271 mil | R$ 46 mil | R$ 382 mil | FOUR TECH SUPRIMENTOS PARA IMPRESSAO E INFORMATICA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 4,6 (2025) | R$ 215 mil a R$ 526 mil |
| João Dias | 417 | — | — | R$ 195 mil | R$ 10 mil | J & D ARTIGOS ESPORTIVOS LTDA - ME | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 4,6 (2025) | R$ 18 mil a R$ 44 mil |
| Jucurutu | 2.057 | R$ 4 mil | R$ 103 mil | R$ 525 mil | R$ 643 mil | empresa individual | ✓✓✓·✓ | R$ 337 mil | R$ 572 mil | 5,5 (2025) | R$ 88 mil a R$ 215 mil |
| Jundiá | 721 | — | R$ 3 mil | R$ 60 mil | — | EDITORA LUME LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 222 mil | 5,5 (2025) | R$ 31 mil a R$ 75 mil |
| Lagoa Nova | 2.719 | R$ 24 mil | R$ 1,0 mi | R$ 810 mil | R$ 959 mil | empresa individual | ✓·✓✓✓ | R$ 0,00 | R$ 247 mil | 5,3 (2025) | R$ 116 mil a R$ 284 mil |
| Lagoa Salgada | 1.417 | — | — | R$ 124 mil | R$ 67 mil | AGIR CONSULTORIA E ASSESSORIA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 227 mil | 4,7 (2025) | R$ 61 mil a R$ 148 mil |
| Lagoa d'Anta | 1.070 | — | — | — | — | — | ····✓ | R$ 381 mil | R$ 642 mil | 3,5 (2025) | R$ 46 mil a R$ 112 mil |
| Lagoa de Pedras | 1.403 | — | R$ 124 mil | — | — | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ✓✓·✓✓ | R$ 32 mil | R$ 0,00 | 4,9 (2025) | R$ 60 mil a R$ 147 mil |
| Lagoa de Velhos | 626 | — | — | — | R$ 104 mil | — | ··✓✓✓ | R$ 0,00 | R$ 629 mil | 4,5 (2025) | R$ 27 mil a R$ 65 mil |
| Lajes | 1.563 | — | R$ 52 mil | R$ 419 mil | R$ 175 mil | empresa individual | ✓✓··✓ | R$ 254 mil | R$ 494 mil | 5,4 (2025) | R$ 67 mil a R$ 163 mil |
| Lajes Pintadas | 1.130 | — | R$ 16 mil | — | — | — | ·✓··✓ | R$ 72 mil | R$ 0,00 | 5,2 (2025) | R$ 48 mil a R$ 118 mil |
| Lucrécia | 506 | — | — | R$ 121 mil | — | EDITORA E GRAFICA NAESCOLA LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 155 mil | 5,1 (2025) | R$ 22 mil a R$ 53 mil |
| Luís Gomes | 1.321 | — | — | — | R$ 103 mil | — | ··✓✓✓ | R$ 0,00 | R$ 569 mil | 5,3 (2025) | R$ 57 mil a R$ 138 mil |
| Macau | 2.627 | — | — | R$ 38 mil | R$ 456 mil | CANADA SERVICOS LTDA | ·✓··· | R$ 223 mil | R$ 459 mil | 5,4 (2025) | R$ 113 mil a R$ 275 mil |
| Macaíba | 8.213 | — | R$ 227 mil | R$ 1,1 mi | R$ 2,4 mi | GOMES & SILVA ASSESSORIA E COMERCIO DE LIVROS LTDA | ····✓ | R$ 2,9 mi | R$ 0,00 | 4,9 (2025) | R$ 352 mil a R$ 859 mil |
| Major Sales | 809 | — | — | — | R$ 112 mil | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,1 (2025) | R$ 35 mil a R$ 85 mil |
| Marcelino Vieira | 818 | — | — | R$ 6 mil | R$ 277 mil | Editora Na Escola Ltda | ··✓✓· | R$ 175 mil | R$ 0,00 | 4,9 (2025) | R$ 35 mil a R$ 86 mil |
| Martins | 1.098 | — | — | R$ 1,0 mi | R$ 402 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 440 mil | 6,3 (2025) | R$ 47 mil a R$ 115 mil |
| Maxaranguape | 1.959 | — | — | R$ 500,00 | R$ 390 mil | CEI Editora &amp; Distribuidora | ✓✓··✓ | R$ 117 mil | R$ 0,00 | 4,5 (2025) | R$ 84 mil a R$ 205 mil |
| Messias Targino | 570 | — | — | — | — | — | ···✓· | R$ 122 mil | R$ 155 mil | 4,7 (2025) | R$ 24 mil a R$ 60 mil |
| Montanhas | 1.807 | — | R$ 37 mil | — | R$ 326 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 257 mil | 5,4 (2025) | R$ 77 mil a R$ 189 mil |
| Monte Alegre | 4.120 | — | — | R$ 86 mil | R$ 544 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,0 (2025) | R$ 176 mil a R$ 431 mil |
| Monte das Gameleiras | 617 | — | — | R$ 18 mil | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 125 mil | 5,5 (2025) | R$ 26 mil a R$ 65 mil |
| Mossoró | 18.991 | R$ 481 mil | R$ 2,2 mi | R$ 1,2 mi | R$ 119 mil | ALEA COMERCIAL LTDA | ✓✓··✓ | R$ 2,8 mi | R$ 0,00 | 6,1 (2025) | R$ 813 mil a R$ 2,0 mi |
| Natal | 54.645 | — | R$ 3,9 mi | R$ 90 mil | R$ 239 mil | WT Distribuidora EIRELI | ✓✓··✓ | R$ 5,3 mi | R$ 0,00 | 4,8 (2025) | R$ 2,3 mi a R$ 5,7 mi |
| Nova Cruz | 4.151 | — | R$ 2,1 mi | R$ 2,1 mi | R$ 7,5 mi | FEELING COMERCIO E SERVICOS LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,0 (2025) | R$ 178 mil a R$ 434 mil |
| Nísia Floresta | 6.043 | — | R$ 364 mil | R$ 10,4 mi | R$ 1,8 mi | ECO COMERCIO E SERVICOS LTDA | ·✓··✓ | R$ 769 mil | R$ 0,00 | 5,5 (2025) | R$ 259 mil a R$ 632 mil |
| Olho d'Água do Borges | 436 | — | — | R$ 23 mil | R$ 34 mil | R & L REPRESENTACOES E CONSULTORIA EDUCACIONAL LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 1,0 mi | 4,4 (2025) | R$ 19 mil a R$ 46 mil |
| Ouro Branco | 653 | — | — | — | R$ 117 mil | pessoa física | ····✓ | R$ 233 mil | R$ 0,00 | 6,9 (2025) | R$ 28 mil a R$ 68 mil |
| Paraná | 602 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 4,9 (2025) | R$ 26 mil a R$ 63 mil |
| Parazinho | 1.029 | — | — | — | — | — | ·✓··✓ | R$ 55 mil | R$ 0,00 | 5,0 (2025) | R$ 44 mil a R$ 108 mil |
| Paraú | 338 | — | — | R$ 18 mil | R$ 47 mil | — | ····· | R$ 194 mil | R$ 478 mil | 4,1 (2017) | R$ 14 mil a R$ 35 mil |
| Parelhas | 1.883 | — | R$ 198 mil | R$ 212 mil | R$ 231 mil | PAE Editora e Distribuidora de Livros Ltda | ····✓ | R$ 671 mil | R$ 356 mil | 6,0 (2025) | R$ 81 mil a R$ 197 mil |
| Parnamirim | 24.139 | — | — | R$ 21 mil | R$ 12 mil | pessoa física | ✓✓··✓ | R$ 3,6 mi | R$ 0,00 | 5,1 (2025) | R$ 1,0 mi a R$ 2,5 mi |
| Passa e Fica | 2.494 | — | R$ 3,6 mi | R$ 8,4 mi | R$ 5,2 mi | ECO COMERCIO E SERVICOS LTDA | ✓···· | R$ 106 mil | R$ 0,00 | 4,8 (2025) | R$ 107 mil a R$ 261 mil |
| Passagem | 724 | — | R$ 36 mil | R$ 221 mil | — | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 4,7 (2025) | R$ 31 mil a R$ 76 mil |
| Patu | 1.152 | — | — | — | — | — | ····✓ | R$ 411 mil | R$ 0,00 | 5,5 (2025) | R$ 49 mil a R$ 120 mil |
| Pau dos Ferros | 2.076 | — | R$ 98 mil | R$ 479 mil | R$ 690 mil | EDITORA FIXAR LTDA | ·✓··✓ | R$ 128 mil | R$ 401 mil | 6,2 (2025) | R$ 89 mil a R$ 217 mil |
| Pedra Grande | 847 | — | — | — | — | — | ····✓ | R$ 302 mil | R$ 1,1 mi | 5,0 (2025) | R$ 36 mil a R$ 89 mil |
| Pedra Preta | 455 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 215 mil | 4,8 (2025) | R$ 19 mil a R$ 48 mil |
| Pedro Avelino | 895 | — | R$ 57 mil | R$ 14 mil | R$ 566 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 793 mil | 5,1 (2025) | R$ 38 mil a R$ 94 mil |
| Pedro Velho | 3.333 | — | — | R$ 60 mil | R$ 262 mil | DISTRIBUIDORA DE LIVROS SIMOES LTDA | ····✓ | R$ 1,2 mi | R$ 0,00 | 3,5 (2025) | R$ 143 mil a R$ 349 mil |
| Pendências | 1.521 | — | R$ 83 mil | R$ 54 mil | R$ 378,00 | UNDIME - UNIAO DOS DIRIGENTES MUNIC. DE EDUCAÇÃO D | ·✓✓✓✓ | R$ 0,00 | R$ 729 mil | 5,1 (2025) | R$ 65 mil a R$ 159 mil |
| Pilões | 334 | — | — | — | — | — | ·✓··✓ | R$ 59 mil | R$ 801 mil | 6,1 (2025) | R$ 14 mil a R$ 35 mil |
| Portalegre | 1.189 | — | R$ 214 mil | R$ 379 mil | R$ 384 mil | GRAFICA E EDITORA POSIGRAF LTDA | ✓✓✓✓· | R$ 284 mil | R$ 0,00 | 5,3 (2025) | R$ 51 mil a R$ 124 mil |
| Porto do Mangue | 1.033 | — | — | — | — | — | ✓✓✓·✓ | R$ 164 mil | R$ 918 mil | 5,0 (2025) | R$ 44 mil a R$ 108 mil |
| Poço Branco | 1.938 | — | R$ 25 mil | R$ 76 mil | R$ 751 mil | INTEGRATIVA ASSESSORIA E FORMAÇÕES LTDA | ···✓✓ | R$ 188 mil | R$ 0,00 | 3,9 (2025) | R$ 83 mil a R$ 203 mil |
| Pureza | 1.672 | — | — | R$ 59 mil | R$ 324 mil | empresa individual | ✓✓··✓ | R$ 148 mil | R$ 684 mil | 5,1 (2025) | R$ 72 mil a R$ 175 mil |
| Rafael Fernandes | 596 | — | — | — | — | — | ····✓ | R$ 212 mil | R$ 0,00 | 5,3 (2025) | R$ 26 mil a R$ 62 mil |
| Rafael Godeiro | 647 | — | — | — | R$ 68 mil | EDITORA E GRAFICA NAESCOLA LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,4 (2025) | R$ 28 mil a R$ 68 mil |
| Riacho da Cruz | 466 | — | R$ 255 mil | R$ 124 mil | R$ 93 mil | empresa individual | ·✓··· | R$ 42 mil | R$ 0,00 | 4,7 (2025) | R$ 20 mil a R$ 49 mil |
| Riacho de Santana | 541 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 180 mil | 5,5 (2025) | R$ 23 mil a R$ 57 mil |
| Riachuelo | 1.265 | — | — | R$ 148 mil | R$ 160 mil | — | ✓✓✓✓✓ | R$ 0,00 | R$ 518 mil | 4,5 (2025) | R$ 54 mil a R$ 132 mil |
| Rio do Fogo | 2.126 | — | — | — | — | — | ·✓··✓ | R$ 117 mil | R$ 0,00 | 4,5 (2025) | R$ 91 mil a R$ 222 mil |
| Rodolfo Fernandes | 664 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 865 mil | 5,8 (2025) | R$ 28 mil a R$ 69 mil |
| Ruy Barbosa | 578 | — | R$ 18 mil | R$ 189 mil | R$ 200 mil | empresa individual | ✓✓✓✓· | R$ 140 mil | R$ 872 mil | 6,4 (2025) | R$ 25 mil a R$ 60 mil |
| Santa Cruz | 3.985 | — | R$ 493 mil | R$ 1,0 mi | R$ 72 mil | DIDATICOS EDITORA LTDA | ····✓ | R$ 1,4 mi | R$ 201 mil | 4,8 (2025) | R$ 171 mil a R$ 417 mil |
| Santa Maria | 981 | — | — | — | R$ 115 mil | — | ✓✓··✓ | R$ 80 mil | R$ 0,00 | 4,7 (2025) | R$ 42 mil a R$ 103 mil |
| Santana do Matos | 1.402 | — | — | R$ 49 mil | — | — | ✓·✓✓✓ | R$ 0,00 | R$ 705 mil | 4,5 (2025) | R$ 60 mil a R$ 147 mil |
| Santana do Seridó | 291 | — | — | R$ 94 mil | R$ 8 mil | GRAFICA E EDITORA POSIGRAF LTDA | ····✓ | R$ 104 mil | R$ 182 mil | 6,4 (2025) | R$ 12 mil a R$ 30 mil |
| Santo Antônio | 2.072 | — | — | R$ 703 mil | R$ 1,2 mi | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ✓···· | R$ 117 mil | R$ 0,00 | 4,5 (2025) | R$ 89 mil a R$ 217 mil |
| Senador Elói de Souza | 942 | — | — | R$ 111 mil | R$ 59 mil | empresa individual | ····✓ | R$ 336 mil | R$ 1,0 mi | 4,4 (2025) | R$ 40 mil a R$ 99 mil |
| Senador Georgino Avelino | 884 | — | — | R$ 22 mil | — | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,0 (2025) | R$ 38 mil a R$ 92 mil |
| Serra Caiada | 2.505 | — | R$ 199 mil | R$ 1,3 mi | R$ 427 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 177 mil | 4,9 (2025) | R$ 107 mil a R$ 262 mil |
| Serra Negra do Norte | 794 | — | R$ 260 mil | R$ 538 mil | R$ 572 mil | FRACTAL - INDUSTRIA COMERCIO E SERVICOS LTDA | ····· | R$ 456 mil | R$ 244 mil | 5,0 (2025) | R$ 34 mil a R$ 83 mil |
| Serra de São Bento | 814 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 71 mil | 6,5 (2025) | R$ 35 mil a R$ 85 mil |
| Serra do Mel | 2.751 | — | R$ 23 mil | R$ 11,3 mi | R$ 2,1 mi | EFATA SOLUCOES LTDA | ✓✓·✓✓ | R$ 109 mil | R$ 0,00 | 5,7 (2025) | R$ 118 mil a R$ 288 mil |
| Serrinha | 1.148 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 712 mil | 5,7 (2025) | R$ 49 mil a R$ 120 mil |
| Serrinha dos Pintos | 734 | — | R$ 32 mil | R$ 128 mil | R$ 136 mil | POLO-TECNOLOGIA EM EDUCACAO LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 816 mil | 6,2 (2025) | R$ 31 mil a R$ 77 mil |
| Severiano Melo | 820 | — | R$ 27 mil | — | — | empresa individual | ✓✓··✓ | R$ 74 mil | R$ 956 mil | 4,8 (2025) | R$ 35 mil a R$ 86 mil |
| São Bento do Norte | 874 | — | — | — | — | — | ··✓✓· | R$ 186 mil | R$ 126 mil | 4,7 (2025) | R$ 37 mil a R$ 91 mil |
| São Bento do Trairí | 587 | — | — | R$ 129 mil | R$ 36 mil | COCENTINO SERVIÇOS LTDA | ·✓··✓ | R$ 57 mil | R$ 757 mil | 4,6 (2025) | R$ 25 mil a R$ 61 mil |
| São Fernando | 501 | — | R$ 12 mil | — | — | empresa individual | ····✓ | R$ 179 mil | R$ 1,2 mi | 5,8 (2025) | R$ 21 mil a R$ 52 mil |
| São Francisco do Oeste | 720 | — | R$ 81 mil | R$ 182 mil | R$ 47 mil | ACADEMIA DE ROBOTICA LTDA | ··✓✓✓ | R$ 0,00 | R$ 728 mil | 5,7 (2025) | R$ 31 mil a R$ 75 mil |
| São Gonçalo do Amarante | 13.089 | — | — | R$ 750 mil | R$ 3,8 mi | HALYA TECNOLOGIAS EDUCACIONAIS E SOLUCOES EMPRESARIAIS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 4,7 (2025) | R$ 561 mil a R$ 1,4 mi |
| São José de Mipibu | 8.591 | — | R$ 28 mil | R$ 4,5 mi | R$ 703 mil | INTERDISCIPLINAR EDUCACIONAL LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,1 (2025) | R$ 368 mil a R$ 899 mil |
| São José do Campestre | 2.015 | — | — | R$ 600 mil | R$ 114 mil | empresa individual | ✓✓··· | R$ 409 mil | R$ 45 mil | 4,4 (2025) | R$ 86 mil a R$ 211 mil |
| São José do Seridó | 710 | — | — | — | R$ 64 mil | CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | ····✓ | R$ 253 mil | R$ 972 mil | 5,7 (2025) | R$ 30 mil a R$ 74 mil |
| São João do Sabugi | 753 | — | — | — | — | — | ··✓✓· | R$ 189 mil | R$ 0,00 | 6,8 (2025) | R$ 32 mil a R$ 79 mil |
| São Miguel | 3.758 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 362 mil | 6,2 (2025) | R$ 161 mil a R$ 393 mil |
| São Miguel do Gostoso | 2.236 | — | — | — | — | — | ✓✓··· | R$ 210 mil | R$ 611 mil | 4,8 (2025) | R$ 96 mil a R$ 234 mil |
| São Paulo do Potengi | 2.550 | — | R$ 816 mil | R$ 78 mil | R$ 110 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ✓···✓ | R$ 127 mil | R$ 100 mil | 4,7 (2025) | R$ 109 mil a R$ 267 mil |
| São Pedro | 933 | — | — | R$ 84 mil | R$ 40 mil | empresa individual | ···✓✓ | R$ 96 mil | R$ 679 mil | 4,9 (2025) | R$ 40 mil a R$ 98 mil |
| São Rafael | 662 | — | R$ 29 mil | R$ 132 mil | R$ 164 mil | empresa individual | ✓···✓ | R$ 24 mil | R$ 0,00 | 5,3 (2025) | R$ 28 mil a R$ 69 mil |
| São Tomé | 2.007 | — | — | R$ 146 mil | — | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 4,5 (2025) | R$ 86 mil a R$ 210 mil |
| São Vicente | 732 | — | — | — | — | — | ····· | R$ 420 mil | R$ 1,1 mi | 5,6 (2025) | R$ 31 mil a R$ 77 mil |
| Sítio Novo | 903 | — | — | R$ 101 mil | — | — | ····✓ | R$ 322 mil | R$ 824 mil | 5,1 (2025) | R$ 39 mil a R$ 94 mil |
| Taboleiro Grande | 391 | R$ 16 mil | R$ 72 mil | R$ 49 mil | R$ 79 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 968 mil | 6,0 (2025) | R$ 17 mil a R$ 41 mil |
| Taipu | 1.480 | — | — | R$ 474 mil | — | — | ····✓ | R$ 528 mil | R$ 0,00 | 3,5 (2025) | R$ 63 mil a R$ 155 mil |
| Tangará | 2.289 | — | R$ 30 mil | R$ 94 mil | R$ 982 mil | GRAFICA E EDITORA POSIGRAF LTDA | ✓✓··✓ | R$ 173 mil | R$ 0,00 | 4,2 (2025) | R$ 98 mil a R$ 239 mil |
| Tenente Ananias | 1.706 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 388 mil | 6,4 (2025) | R$ 73 mil a R$ 178 mil |
| Tenente Laurentino Cruz | 1.294 | — | R$ 51 mil | R$ 95 mil | R$ 81 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 4,8 (2025) | R$ 55 mil a R$ 135 mil |
| Tibau | 681 | — | R$ 59 mil | — | R$ 135 mil | empresa individual | ··✓✓· | R$ 74 mil | R$ 108 mil | 5,1 (2025) | R$ 29 mil a R$ 71 mil |
| Tibau do Sul | 2.845 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 149 mil | 5,0 (2025) | R$ 122 mil a R$ 298 mil |
| Timbaúba dos Batistas | 310 | — | — | R$ 16 mil | R$ 20 mil | — | ··✓✓✓ | R$ 0,00 | R$ 1,1 mi | 5,4 (2025) | R$ 13 mil a R$ 32 mil |
| Touros | 6.024 | R$ 22 mil | R$ 991 mil | R$ 5,7 mi | R$ 2,3 mi | FEELING COMERCIO E SERVICOS LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 4,9 (2025) | R$ 258 mil a R$ 630 mil |
| Triunfo Potiguar | 666 | — | — | R$ 6 mil | — | empresa individual | ····✓ | R$ 237 mil | R$ 434 mil | 4,8 (2025) | R$ 29 mil a R$ 70 mil |
| Umarizal | 904 | — | R$ 67 mil | R$ 162 mil | R$ 67 mil | GRAFICA E EDITORA POSIGRAF LTDA | ··✓✓✓ | R$ 0,00 | R$ 347 mil | 5,9 (2025) | R$ 39 mil a R$ 95 mil |
| Upanema | 1.519 | — | — | — | — | — | ✓✓··✓ | R$ 242 mil | R$ 0,00 | 5,0 (2025) | R$ 65 mil a R$ 159 mil |
| Venha-Ver | 831 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,1 (2025) | R$ 36 mil a R$ 87 mil |
| Vera Cruz | 2.459 | — | R$ 2,7 mi | — | — | FEELING COMERCIO E SERVICOS LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 476 mil | 5,1 (2025) | R$ 105 mil a R$ 257 mil |
| Vila Flor | 656 | — | — | — | — | — | ····· | R$ 377 mil | R$ 0,00 | 4,4 (2025) | R$ 28 mil a R$ 69 mil |
| Viçosa | 350 | — | R$ 26 mil | R$ 620,00 | R$ 124 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ✓✓··✓ | R$ 23 mil | R$ 1,0 mi | 6,4 (2025) | R$ 15 mil a R$ 37 mil |
| Várzea | 660 | — | — | R$ 46 mil | R$ 74 mil | empresa individual | ·✓·✓✓ | R$ 44 mil | R$ 0,00 | 4,6 (2025) | R$ 28 mil a R$ 69 mil |
| Água Nova | 546 | — | — | — | — | — | ····✓ | R$ 195 mil | R$ 1,2 mi | 5,9 (2025) | R$ 23 mil a R$ 57 mil |
