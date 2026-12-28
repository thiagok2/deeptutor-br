# Especialista em oportunidade: Paraíba (PB)

> **Base interna da equipe do EduTrilha.** Não é para o gestor da rede. Responde: quem compra o quê, quem vende para várias redes (concorrentes), o que se vende e por quanto, quem perdeu dinheiro com o VAAR e o ICMS educacional, e onde o EduTrilha cabe e a que preço. Gerado em 28/12/2026 por `specs/20261225-1800-mercado-pe-se-pb-rn/scripts/especialista_mercado.py --uf PB`. Regenerar quando chegar compra nova. Como ler e regras: [README.md](README.md).

**Fato** é número com fonte e ano. **Leitura** (marcada com 💡) é interpretação ou hipótese para conversar, não dado.

## 0. Cobertura e filtro

- **Compras**: PNCP, arquivo `compras_educacao_PB.jsonl`, 2889 linhas (compra × fornecedor), 195 redes municipais e a secretaria estadual. Por ano: 2022: 3, 2023: 84, 2024: 631, 2025: 1167, 2026: 996, 2027: 8. 2023 quase não aparece: o PNCP só virou obrigatório para os municípios em 2024. 2026 vai até a data da coleta (dezembro).
- **Valor** é o homologado ou contratado, não o pago.
- **Fora da coleta**: merenda, transporte escolar, obra, uniforme e limpeza (o coletor não guarda). Compra feita fora do PNCP (portal próprio, empenho sem processo) também não aparece.
- **VAAR**: FNDE, valor de 2023 a 2025, previsto de 2026, habilitação de 2027 com motivo. **ICMS**: portaria do estado (ver seção 5). **Ideb**: rede municipal, última edição. **Matrículas**: rede municipal, Censo Escolar.

Filtro do que é educação (o que ficou fora da soma, por camada):

| Camada | Linhas | Valor |
|---|---|---|
| comprado por unidade de outra área (saúde, assistência, cultura…) | 40 | R$ 872,7 mi |
| ok | 1118 | R$ 456,0 mi |
| software de outra área (saúde, tributos, folha…) | 729 | R$ 57,2 mi |
| objeto não é solução educacional (show, hotel, buffet, aluguel, serviço jurídico) | 156 | R$ 17,4 mi |
| valor fora do comum (mais de R$ 3.000 por aluno da rede): a conferir | 3 | R$ 8,6 mi |
| serviço administrativo ou de outra área (contábil, licitação, RH, convênios, engenharia, energia) | 54 | R$ 7,0 mi |
| compra repetida no PNCP (mesma empresa, rede, ano e valor): contada uma vez | 1 | R$ 6,8 mi |
| mobiliário (mesa, cadeira, armário): não é solução educacional | 4 | R$ 782 mil |
| unidade genérica e objeto sem menção à educação | 7 | R$ 92 mil |
| sem valor homologado (aberta, sem resultado ou cancelada) | 777 | — |

**Entram nas contas: 1114 linhas de 2023 a 2026, R$ 455,9 mi** (R$ 326,2 mi das prefeituras e R$ 129,7 mi da secretaria estadual).

Valores fora do comum (fora da soma; quase sempre erro de digitação, conferir no link):

| Rede | Ano | Valor publicado | Matrículas | Objeto | Link |
|---|---|---|---|---|---|
| Bom Jesus | 2025 | R$ 3,0 mi | 721 | [Portal de Compras Públicas] - Contração de empresa visando a implantação de Sala de Educação Tecnológica com … | https://pncp.gov.br/app/editais/08923989000117/2025/14 |
| Santa Helena | 2025 | R$ 2,9 mi | 899 | IMPLANTAÇÃO DE SALA DE EDUCAÇÃO CIENTÍFICA COM METODOLOGIAS ATIVAS, COM A UTILIZAÇÃO DE RECURSOS QUE DESENVOLV… | https://pncp.gov.br/app/editais/08764284000102/2025/57 |
| Diamante | 2025 | R$ 2,7 mi | 787 | [Portal de Compras Públicas] - contratação de empresa visando a implantação de Sala de Educação Tecnológica co… | https://pncp.gov.br/app/editais/08942229000157/2025/51 |

## 1. Resumo

**Fatos**

- Prefeituras de PB, compras de educação no PNCP: 2023: R$ 2,2 mi (13 redes); 2024: R$ 66,7 mi (75 redes); 2025: R$ 156,6 mi (104 redes); 2026: R$ 100,6 mi (99 redes).
- No que o EduTrilha oferece (formação, material didático, avaliação e questões, plataforma, programa pedagógico): 2023: R$ 2,0 mi; 2024: R$ 59,6 mi; 2025: R$ 100,8 mi; 2026: R$ 75,9 mi.
- Sem disputa (dispensa ou inexigibilidade): 32% do valor nessas categorias.

- VAAR: em 2025, 87 de 223 redes ficaram sem; 73 perderam o VAAR que já recebiam em algum ano de 2024 a 2027; 20 não estão habilitadas para 2027.
- ICMS: 141 redes abaixo da média do estado no índice educacional, R$ 75,7 mi por ano em jogo.
- Preço que o mercado paga no que o EduTrilha oferece: mediana R$ 258,43 por aluno por ano; teto da dispensa R$ 65 mil.

**Leitura 💡**: João Pessoa, Campina Grande, Santa Rita, Bayeux, Sapé, Alagoa Grande, Baía da Traição, São Bento são as redes com mais dinheiro em jogo (seção 6). Os fornecedores presentes em mais redes estão na seção 3.


## 2. Quem compra

### Por esfera e ano

| Esfera | 2023 | 2024 | 2025 | 2026 | Total |
|---|---|---|---|---|---|
| Prefeituras | R$ 2,2 mi | R$ 66,7 mi | R$ 156,6 mi | R$ 100,6 mi | R$ 326,2 mi |
| Secretaria estadual | R$ 30,9 mi | R$ 58,4 mi | R$ 15,0 mi | R$ 25,5 mi | R$ 129,7 mi |

### As 30 redes que mais compraram (2023–2026)

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 | Total | R$ por aluno/ano (média 2024–26) |
|---|---|---|---|---|---|---|---|
| Catolé do Rocha | 3.524 | — | R$ 5,5 mi | R$ 12,9 mi | R$ 7,0 mi | R$ 25,5 mi | R$ 2 mil |
| São Bento | 9.542 | — | R$ 4,7 mi | R$ 12,5 mi | R$ 3,2 mi | R$ 20,4 mi | R$ 711,80 |
| São João do Rio do Peixe | 3.633 | — | R$ 4,1 mi | R$ 11,9 mi | R$ 3,5 mi | R$ 19,4 mi | R$ 2 mil |
| Queimadas | 8.690 | — | R$ 9,2 mi | R$ 300 mil | R$ 6,1 mi | R$ 15,6 mi | R$ 598,72 |
| João Pessoa | 76.947 | — | R$ 2,0 mi | R$ 10,6 mi | — | R$ 12,6 mi | R$ 54,78 |
| Cajazeiras | 8.238 | — | R$ 600 mil | R$ 10,1 mi | R$ 57 mil | R$ 10,7 mi | R$ 434,20 |
| Patos | 11.571 | — | R$ 40 mil | R$ 3,5 mi | R$ 6,8 mi | R$ 10,3 mi | R$ 295,39 |
| Mari | 3.629 | — | R$ 3,6 mi | R$ 5,7 mi | — | R$ 9,3 mi | R$ 853,21 |
| Esperança | 5.614 | — | R$ 503 mil | R$ 1,9 mi | R$ 6,1 mi | R$ 8,5 mi | R$ 505,02 |
| Itaporanga | 2.062 | — | R$ 4,5 mi | R$ 2,9 mi | — | R$ 7,4 mi | R$ 1 mil |
| Santa Luzia | 1.900 | — | — | R$ 3,0 mi | R$ 3,4 mi | R$ 6,4 mi | R$ 1 mil |
| Cuité | 2.739 | — | R$ 1,5 mi | R$ 3,6 mi | R$ 1,3 mi | R$ 6,4 mi | R$ 774,29 |
| Baía da Traição | 2.090 | — | — | R$ 2,0 mi | R$ 4,2 mi | R$ 6,2 mi | R$ 984,30 |
| Santa Rita | 13.452 | — | R$ 49 mil | R$ 2,7 mi | R$ 2,9 mi | R$ 5,7 mi | R$ 140,29 |
| Aparecida | 1.271 | — | R$ 75 mil | R$ 2,6 mi | R$ 2,9 mi | R$ 5,6 mi | R$ 1 mil |
| Pombal | 4.577 | — | — | — | R$ 5,4 mi | R$ 5,4 mi | R$ 394,64 |
| Rio Tinto | 3.287 | — | — | R$ 2,4 mi | R$ 2,3 mi | R$ 4,7 mi | R$ 475,59 |
| Aroeiras | 3.189 | — | R$ 23 mil | — | R$ 4,5 mi | R$ 4,6 mi | R$ 476,65 |
| Monteiro | 5.087 | — | — | R$ 4,6 mi | — | R$ 4,6 mi | R$ 298,21 |
| Alhandra | 3.755 | — | R$ 865 mil | R$ 3,3 mi | R$ 275 mil | R$ 4,5 mi | R$ 398,12 |
| Uiraúna | 2.731 | — | R$ 68 mil | R$ 3,6 mi | R$ 772 mil | R$ 4,4 mi | R$ 536,33 |
| Mamanguape | 5.505 | — | R$ 2,0 mi | R$ 2,3 mi | — | R$ 4,4 mi | R$ 264,30 |
| Alagoa Grande | 4.011 | — | — | R$ 3,1 mi | R$ 1,2 mi | R$ 4,3 mi | R$ 355,45 |
| Bernardino Batista | 1.292 | — | R$ 1,6 mi | R$ 2,5 mi | R$ 65 mil | R$ 4,2 mi | R$ 1 mil |
| São José da Lagoa Tapada | 1.165 | — | R$ 513 mil | R$ 3,5 mi | R$ 129 mil | R$ 4,2 mi | R$ 1 mil |
| Paulista | 2.553 | — | — | R$ 3,0 mi | R$ 1,0 mi | R$ 4,0 mi | R$ 522,32 |
| Sousa | 5.791 | — | R$ 2,5 mi | R$ 1,4 mi | R$ 148 mil | R$ 4,0 mi | R$ 229,38 |
| Teixeira | 2.294 | — | R$ 195 mil | R$ 2,2 mi | R$ 1,2 mi | R$ 3,6 mi | R$ 520,68 |
| Triunfo | 2.700 | — | R$ 3,0 mi | R$ 56 mil | R$ 80 mil | R$ 3,2 mi | R$ 392,80 |
| Sapé | 6.518 | — | R$ 150 mil | R$ 2,8 mi | R$ 208 mil | R$ 3,2 mi | R$ 162,27 |

80 de 223 redes não têm compra de educação no PNCP de 2023 a 2026 (anexo).

### Secretaria estadual: maiores compras

| Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto |
|---|---|---|---|---|---|
| 2023 | R$ 30,9 mi | avaliação, simulado e questões | UNIVERSIDADE FEDERAL DE JUIZ DE FORA UFJF | Dispensa | Contratação de instituição especializada em avaliação educacional em larga escala para a realização da avaliação diagnós… |
| 2024 | R$ 26,0 mi | formação e acompanhamento | FUNDACAO CULTURAL E DE FOMENTO A PESQUISA, ENSINO, EXTENSAO E INOVACAO - FADEX | Dispensa | CONTRATAÇÃO DE INSTITUIÇÃO PARA PROMOVER FORMAÇÃO CONTINUADA E CAPACITAÇÃO PARA OS PROFISSIONAIS DE EDUCAÇÃO |
| 2026 | R$ 24,8 mi | formação e acompanhamento | Fundação Sousândrade de Apoio ao Desenvolvimento da  Universidade Federal do Maranhão | Dispensa | CONTRATAÇÃO DE INSTITUIÇÃO PARA PROMOVER FORMAÇÃO CONTINUADA E CAPACITAÇÃO PARA OS PROFISSIONAIS DE EDUCAÇÃO. |
| 2024 | R$ 18,4 mi | formação e acompanhamento | FUNDACAO DE APOIO CIENTIFICO E TECNOLOGICO DO TOCANTINS | Dispensa | CONTRATAÇÃO DE SERVIÇO PARA EXECUÇÃO DO PROGRAMA BRASIL ALFABETIZADO - EDIÇÃO SALDO REMANESCENTE 2024 |
| 2024 | R$ 10,9 mi | robótica e equipamento | CIP SOLUCOES LTDA | Pregão - Eletrônico | AQUISIÇÃO DE LABORATÓRIOS DE PROTOTIPAGEM MAKER, COM INSTALAÇÃO DOS EQUIPAMENTOS E O TREINAMENTO PARA OS PROFESSORES, PA… |
| 2025 | R$ 10,6 mi | formação e acompanhamento | FUNDACAO GETULIO VARGAS | Inexigibilidade | CONTRATAÇÃO DE SERVIÇOS TÉCNICOS ESPECIALIZADOS PARA APOIO À SEE-PB NA MELHORIA DO FLUXO ESCOLAR E DA PROFICIÊNCIA DOS E… |
| 2025 | R$ 2,8 mi | programa pedagógico (projetos, kits) | MÁXIMA DISTRIBUIDORA EDUCACIONAL LTDA | Pregão - Eletrônico | AQUISIÇÃO DE MATERIAIS PEDAGÓGICOS COMPLEMENTARES PARA COMPOR BIBLIOTECAS INCLUSIVAS PARA AS SALAS DE RECURSOS MULTIFUNC… |
| 2024 | R$ 2,0 mi | software de gestão escolar | FUNDACAO CULTURAL E DE FOMENTO A PESQUISA, ENSINO, EXTENSAO E INOVACAO - FADEX | Dispensa | Contratação de serviços especializados para FORMAÇÃO INICIAL E CONTINUADA PRESENCIAL EM EDUCAÇÃO EMOCIONAL |
| 2025 | R$ 1,1 mi | programa pedagógico (projetos, kits) | PUBLIX EMPREENDIMENTOS COMERCIAIS LTDA | Pregão - Eletrônico | AQUISIÇÃO DE MATERIAIS PEDAGÓGICOS COMPLEMENTARES PARA COMPOR BIBLIOTECAS INCLUSIVAS PARA AS SALAS DE RECURSOS MULTIFUNC… |
| 2024 | R$ 1,0 mi | programa pedagógico (projetos, kits) | UNIVERSIDADE ESTADUAL DA PARAIBA | Dispensa | Contratação de empresa especializada em processo seletivo para composição de Banco de Gestores Escolares para provimento… |
| 2026 | R$ 238 mil | formação e acompanhamento | CULTURAL CURSOS E TREINAMENTO LTDA | Inexigibilidade | CONTRATAÇÃO DE LICENÇAS PARA CURSO COMPLETO DE GRAMÁTICA EAD, COM MATERIAIS IMPRESSOS, DESTINADO À FORMAÇÃO DE PROFESSOR… |
| 2026 | R$ 203 mil | formação e acompanhamento | INSTITUTO DE DESENVOLVIMENTO INTEGRADO DE ASSOCIATIVISMO SUSTENTVEL | Inexigibilidade | CONTRATAÇÃO DE SERVIÇO PARA EXECUÇÃO DE FORMAÇÃO DO PROGRAMA BRASIL ALFABETIZADO - NOVO CICLO 2025. |

## 3. Quem vende para várias redes (concorrentes)

**Fato**: 558 fornecedores com CNPJ venderam; 123 venderam para 2 redes ou mais. Ordem: número de redes, depois valor. Empresa com nome de pessoa aparece como "empresa individual", sem CNPJ.

| Fornecedor | CNPJ | Redes | Valor | Compras | Anos | O que vende (valor) | Sem disputa | Ata ou adesão | Maiores clientes |
|---|---|---|---|---|---|---|---|---|---|
| FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI | 30531122000175 | 25 | R$ 19,9 mi | 29 | 2024–2026 | material didático e sistema de ensino R$ 9,9 mi; programa pedagógico (projetos, kits) R$ 8,6 mi; plataforma e conteúdo digital R$ 1,4 mi | 37% | 9 | São Bento, Aroeiras, Itaporanga, Piancó |
| CIP SOLUCOES LTDA | 54421388000123 | 15 | R$ 45,9 mi | 15 | 2024–2026 | programa pedagógico (projetos, kits) R$ 26,1 mi; robótica e equipamento R$ 10,9 mi; software de gestão escolar R$ 4,5 mi | 8% | 9 | Secretaria estadual, Pombal, Monteiro, São Bento |
| CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | 07681440000109 | 14 | R$ 10,4 mi | 22 | 2023–2026 | material didático e sistema de ensino R$ 6,5 mi; software de gestão escolar R$ 3,4 mi; programa pedagógico (projetos, kits) R$ 424 mil | 35% | 4 | Santa Luzia, Ingá, Cajazeiras, São Bento |
| REDENET COMERCIO, SERVIÇOS DE TECNLOGIA LIMITADA - ME | 14968974000178 | 13 | R$ 2,6 mi | 14 | 2023–2026 | software de gestão escolar R$ 2,6 mi | 14% | 1 | Bayeux, Princesa Isabel, Lastro, São José de Caiana |
| CAVALCANTE SOUTO ARTIGOS DE PAPELARIA LTDA | 22526394000159 | 12 | R$ 2,6 mi | 19 | 2024–2026 | material escolar (consumo) R$ 1,1 mi; material didático e sistema de ensino R$ 883 mil; programa pedagógico (projetos, kits) R$ 615 mil | 9% | 5 | Nova Floresta, Gado Bravo, Cuité, Teixeira |
| ELLOELLA DISTRIBUIDORA LTDA | 53571459000101 | 12 | R$ 1,3 mi | 12 | 2025–2026 | programa pedagógico (projetos, kits) R$ 940 mil; material didático e sistema de ensino R$ 302 mil; material escolar (consumo) R$ 59 mil | 0% | 6 | Sousa, Solânea, Picuí, Cajazeiras |
| SISAEDUC SISTEMAS LTDA | 37512587000128 | 10 | R$ 191 mil | 10 | 2025–2026 | software de gestão escolar R$ 191 mil | 100% | 0 | Mari, Caiçara, Caraúbas, Mãe d'Água |
| VAGGON ACELERADORA PROFISSIONAL LTDA | 42434195000128 | 9 | R$ 22,0 mi | 9 | 2025–2026 | software de gestão escolar R$ 22,0 mi | 27% | 5 | São João do Rio do Peixe, Mari, Uiraúna, Aparecida |
| PRONAI COMERCIO DE LIVROS LTDA | 10748147000118 | 9 | R$ 1,1 mi | 11 | 2024–2026 | programa pedagógico (projetos, kits) R$ 886 mil; material didático e sistema de ensino R$ 119 mil; plataforma e conteúdo digital R$ 102 mil | 20% | 1 | Patos, São Bento, Esperança, Itaporanga |
| PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | 01146871000180 | 8 | R$ 11,7 mi | 11 | 2024–2026 | material didático e sistema de ensino R$ 5,4 mi; programa pedagógico (projetos, kits) R$ 5,2 mi; formação e acompanhamento R$ 1,1 mi | 48% | 0 | Mamanguape, Rio Tinto, Alagoa Grande, Natuba |
| FUTURA CONSULTORIA E SERVICOS EIRELI | 12359017000119 | 8 | R$ 5,6 mi | 20 | 2023–2026 | programa pedagógico (projetos, kits) R$ 2,9 mi; formação e acompanhamento R$ 2,7 mi | 100% | 0 | São Bento, Catolé do Rocha, Juru, Guarabira |
| ANTARES COMERCIO E REPRESENTAÇÕES LTDA | 51226647000177 | 8 | R$ 1,4 mi | 9 | 2025–2026 | programa pedagógico (projetos, kits) R$ 916 mil; material didático e sistema de ensino R$ 453 mil | 0% | 2 | Picuí, São Miguel de Taipu, Diamante, Joca Claudino |
| empresa individual | — | 8 | R$ 1,0 mi | 21 | 2024–2026 | programa pedagógico (projetos, kits) R$ 639 mil; formação e acompanhamento R$ 396 mil | 95% | 0 | Brejo do Cruz, Jericó, Mato Grosso, Lastro |
| DALBERTO TREINAMENTOS EDUCACIONAIS EIRELI | 20275382000173 | 8 | R$ 460 mil | 8 | 2024–2025 | software de gestão escolar R$ 392 mil; formação e acompanhamento R$ 68 mil | 100% | 0 | São João do Rio do Peixe, Santa Luzia, Uiraúna, Camalaú |
| SME SERVICOS ESPECIALIZADOS LTDA' | 13519354000199 | 8 | R$ 444 mil | 11 | 2024–2026 | plataforma e conteúdo digital R$ 408 mil; software de gestão escolar R$ 36 mil | 100% | 0 | Campina Grande, Alcantil, São Domingos do Cariri, São Sebastião de Lagoa de Roça |
| MAIS ESPORTE COMERCIO DE ARTIGOS ESPORTIVOS LTDA | 47484691000100 | 8 | R$ 321 mil | 8 | 2023–2026 | material didático e sistema de ensino R$ 283 mil; programa pedagógico (projetos, kits) R$ 38 mil | 0% | 1 | Santa Luzia, Baía da Traição, Pombal, Damião |
| empresa individual | — | 7 | R$ 1,9 mi | 14 | 2024–2026 | programa pedagógico (projetos, kits) R$ 883 mil; material escolar (consumo) R$ 688 mil; material didático e sistema de ensino R$ 274 mil | 14% | 6 | Cajazeiras, Santa Helena, São João do Rio do Peixe, Cachoeira dos Índios |
| empresa individual | — | 7 | R$ 1,8 mi | 10 | 2024–2026 | material didático e sistema de ensino R$ 870 mil; programa pedagógico (projetos, kits) R$ 526 mil; material escolar (consumo) R$ 430 mil | 0% | 1 | Santa Luzia, Santa Rita, São Bentinho, Pombal |
| PAPELARIA CAJAZEIRAS LTDA | 41883167000125 | 7 | R$ 504 mil | 8 | 2023–2026 | material escolar (consumo) R$ 339 mil; programa pedagógico (projetos, kits) R$ 96 mil; material didático e sistema de ensino R$ 70 mil | 0% | 3 | São José de Caiana, Conceição, Alcantil, Cacimbas |
| EDITORA LUNNA LTDA | 31260067000199 | 6 | R$ 1,5 mi | 6 | 2024–2026 | material didático e sistema de ensino R$ 1,5 mi | 0% | 2 | Tacima, Cacimbas, São Miguel de Taipu, Cuité |
| empresa individual | — | 6 | R$ 871 mil | 9 | 2025–2026 | programa pedagógico (projetos, kits) R$ 519 mil; material didático e sistema de ensino R$ 225 mil; material escolar (consumo) R$ 127 mil | 25% | 5 | Cajazeiras, Cachoeira dos Índios, Bernardino Batista, Santa Helena |
| SERVICO NACIONAL DE APRENDIZAGEM INDUSTRIAL SENAI | 03775588000143 | 6 | R$ 596 mil | 6 | 2024–2026 | cursos para alunos (profissionalizante, preparatório) R$ 459 mil; formação e acompanhamento R$ 137 mil | 100% | 0 | Rio Tinto, Nova Floresta, São Sebastião de Lagoa de Roça, Lagoa Seca |
| PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | 13344238000186 | 5 | R$ 3,0 mi | 6 | 2025–2026 | material didático e sistema de ensino R$ 2,6 mi; avaliação, simulado e questões R$ 404 mil | 73% | 0 | Esperança, Curral de Cima, Patos, Guarabira |
| FIXAR EDITORA LTDA | 59744645000181 | 5 | R$ 2,3 mi | 5 | 2025–2026 | material didático e sistema de ensino R$ 1,1 mi; software de gestão escolar R$ 811 mil; programa pedagógico (projetos, kits) R$ 375 mil | 49% | 0 | Catolé do Rocha, Conceição, Água Branca, Teixeira |
| GRAFICA E EDITORA POSIGRAF LTDA | 75104422000882 | 5 | R$ 1,8 mi | 6 | 2025–2026 | material didático e sistema de ensino R$ 1,4 mi; plataforma e conteúdo digital R$ 391 mil | 21% | 0 | Patos, Pocinhos, Sossêgo, Aparecida |
| empresa individual | — | 5 | R$ 1,4 mi | 5 | 2025–2026 | material didático e sistema de ensino R$ 770 mil; avaliação, simulado e questões R$ 648 mil | 0% | 0 | Igaracy, Catingueira, Boa Ventura, Passagem |
| AIR88 COMERCIO E SERVICOS DE LIVROS E EDUCACAO LTDA | 29503043000171 | 5 | R$ 948 mil | 5 | 2024–2026 | material didático e sistema de ensino R$ 809 mil; avaliação, simulado e questões R$ 139 mil | 46% | 0 | Serra Redonda, Itatuba, Cachoeira dos Índios, Jericó |
| empresa individual | — | 5 | R$ 510 mil | 6 | 2024–2026 | material didático e sistema de ensino R$ 276 mil; programa pedagógico (projetos, kits) R$ 234 mil | 24% | 1 | Cuité, Damião, Teixeira, Serra Redonda |
| empresa individual | — | 5 | R$ 371 mil | 6 | 2025–2026 | programa pedagógico (projetos, kits) R$ 229 mil; material escolar (consumo) R$ 87 mil; material didático e sistema de ensino R$ 55 mil | 23% | 3 | Coremas, Bernardino Batista, São José da Lagoa Tapada, Vieirópolis |
| FFX SOLUÇÕES LTDA | 37536601000123 | 4 | R$ 5,4 mi | 5 | 2024–2026 | formação e acompanhamento R$ 2,5 mi; material didático e sistema de ensino R$ 1,7 mi; avaliação, simulado e questões R$ 1,1 mi | 0% | 1 | Itaporanga, Pilar, Baía da Traição, São José de Caiana |
| ABC CULTURAL EDITORA LTDA | 40998759000120 | 4 | R$ 3,4 mi | 5 | 2024–2026 | material didático e sistema de ensino R$ 2,0 mi; software de gestão escolar R$ 1,4 mi | 82% | 0 | São Bento, Curral de Cima, Juazeirinho, Alcantil |
| EDITORA E DISTRIBUIDORA DIVERTOTECA LTDA | 19329015000126 | 4 | R$ 2,1 mi | 6 | 2024–2026 | avaliação, simulado e questões R$ 1,6 mi; material didático e sistema de ensino R$ 488 mil | 3% | 1 | Remígio, Água Branca, Princesa Isabel, Amparo |
| SOGO TECNOLOGIA E SERVICOS S/A | 29345698000169 | 4 | R$ 1,5 mi | 4 | 2025–2026 | software de gestão escolar R$ 1,5 mi | 59% | 3 | Esperança, Cuité, Nova Floresta, Prata |
| EDUCARE EDITORA E ATACADISTA DE LIVROS LTDA | 20299643000195 | 4 | R$ 1,1 mi | 4 | 2024–2026 | material didático e sistema de ensino R$ 986 mil; programa pedagógico (projetos, kits) R$ 142 mil | 0% | 1 | Santa Helena, Salgado de São Félix, Bernardino Batista, Mato Grosso |
| GALVAO MAGAZINE LTDA | 09605345000143 | 4 | R$ 1,1 mi | 6 | 2023–2025 | material escolar (consumo) R$ 732 mil; material didático e sistema de ensino R$ 340 mil; programa pedagógico (projetos, kits) R$ 16 mil | 0% | 5 | Cajazeiras, Conceição, Bernardino Batista, Poço de José de Moura |
| empresa individual | — | 4 | R$ 840 mil | 4 | 2023–2024 | material didático e sistema de ensino R$ 736 mil; material escolar (consumo) R$ 77 mil; programa pedagógico (projetos, kits) R$ 26 mil | 0% | 1 | Juripiranga, Guarabira, Itabaiana, Belém |
| empresa individual | — | 4 | R$ 197 mil | 5 | 2024–2026 | programa pedagógico (projetos, kits) R$ 133 mil; material escolar (consumo) R$ 64 mil | 62% | 0 | Belém, Patos, Santa Helena, Mãe d'Água |
| DISTRIBUIDORA DE PRODUTOS AGRESTE MERIDIONAL LTDA | 40876269000150 | 4 | R$ 191 mil | 4 | 2026–2026 | material didático e sistema de ensino R$ 138 mil; programa pedagógico (projetos, kits) R$ 46 mil; material escolar (consumo) R$ 7 mil | 0% | 0 | Uiraúna, Joca Claudino, Mãe d'Água, Sumé |
| FUNDACAO DE APOIO CIENTIFICO E TECNOLOGICO DO TOCANTINS | 06343763000111 | 3 | R$ 18,9 mi | 3 | 2024–2024 | formação e acompanhamento R$ 18,9 mi | 100% | 0 | Secretaria estadual, Ingá, Sapé |
| IMEDIATA LABEL LTDA | 57022545000116 | 3 | R$ 7,5 mi | 4 | 2024–2026 | material didático e sistema de ensino R$ 7,5 mi | 0% | 2 | Queimadas, Gado Bravo, Sousa |
| GOMES&SILVA ASSESSORIA E COMERCIO DE LIVROS LTDA | 44540421000180 | 3 | R$ 6,5 mi | 15 | 2024–2026 | material didático e sistema de ensino R$ 5,4 mi; avaliação, simulado e questões R$ 1,2 mi | 100% | 2 | Mari, Itatuba, Brejo do Cruz |
| ATIVA LABORATORIOS CRIATIVOS EDUCACIONAIS LTDA | 05365332000193 | 3 | R$ 5,4 mi | 3 | 2024–2025 | formação e acompanhamento R$ 2,9 mi; robótica e equipamento R$ 1,4 mi; plataforma e conteúdo digital R$ 1,1 mi | 27% | 1 | São João do Rio do Peixe, Santa Luzia, Sousa |
| BM COMERCIO E SERVICOS LTDA | 34044898000111 | 3 | R$ 4,0 mi | 3 | 2024–2025 | material didático e sistema de ensino R$ 2,7 mi; avaliação, simulado e questões R$ 1,3 mi | 5% | 2 | Cajazeiras, Bernardino Batista, Triunfo |
| empresa individual | — | 3 | R$ 2,4 mi | 3 | 2025–2026 | robótica e equipamento R$ 2,0 mi; material didático e sistema de ensino R$ 400 mil | 0% | 1 | Patos, Solânea, Dona Inês |
| EXIMIA CONSULTORIA LTDA | 55701225000167 | 3 | R$ 2,1 mi | 7 | 2024–2025 | formação e acompanhamento R$ 2,0 mi; programa pedagógico (projetos, kits) R$ 56 mil; material didático e sistema de ensino R$ 55 mil | 12% | 1 | Queimadas, Diamante, Algodão de Jandaíra |

### Os maiores por tipo de solução (concorrência direta do EduTrilha)

**formação e acompanhamento** (R$ 105,2 mi; os 3 maiores têm 66%): FUNDACAO CULTURAL E DE FOMENTO A PESQUISA, ENSINO, EXTENSAO E INOVACAO - FADEX R$ 26,0 mi (1 rede: Secretaria estadual); Fundação Sousândrade de Apoio ao Desenvolvimento da  Universidade Federal do Maranhão R$ 24,8 mi (1 rede: Secretaria estadual); FUNDACAO DE APOIO CIENTIFICO E TECNOLOGICO DO TOCANTINS R$ 18,9 mi (3 redes: Ingá, Sapé, Secretaria estadual); FUNDACAO GETULIO VARGAS R$ 10,6 mi (1 rede: Secretaria estadual); ATIVA LABORATORIOS CRIATIVOS EDUCACIONAIS LTDA R$ 2,9 mi (1 rede: São João do Rio do Peixe); FUTURA CONSULTORIA E SERVICOS EIRELI R$ 2,7 mi (7 redes: Alagoa Nova, Cacimba de Dentro, Catolé do Rocha…); FFX SOLUÇÕES LTDA R$ 2,5 mi (1 rede: Itaporanga); INNOVARE CONSULTORIA E TREINAMENTO LTDA R$ 2,4 mi (1 rede: Queimadas).

**material didático e sistema de ensino** (R$ 107,5 mi; os 3 maiores têm 25%): FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI R$ 9,9 mi (15 redes: Aparecida, Aroeiras, Bonito de Santa Fé…); ATTIVA DISTRIBUIDORA DE LIVROS LTDA R$ 9,1 mi (2 redes: Catolé do Rocha, São João do Rio do Peixe); IMEDIATA LABEL LTDA R$ 7,5 mi (3 redes: Gado Bravo, Queimadas, Sousa); CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA R$ 6,5 mi (10 redes: Cajazeiras, Catolé do Rocha, Cuité…); PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA R$ 5,4 mi (4 redes: Imaculada, Mamanguape, Natuba…); GOMES&SILVA ASSESSORIA E COMERCIO DE LIVROS LTDA R$ 5,4 mi (3 redes: Brejo do Cruz, Itatuba, Mari); BM COMERCIO E SERVICOS LTDA R$ 2,7 mi (1 rede: Cajazeiras); PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA R$ 2,6 mi (3 redes: Curral de Cima, Esperança, Solânea).

**avaliação, simulado e questões** (R$ 42,0 mi; os 3 maiores têm 84%): UNIVERSIDADE FEDERAL DE JUIZ DE FORA UFJF R$ 30,9 mi (1 rede: Secretaria estadual); RAMOS BRASIL DISTRIBUIDORA LTDA R$ 2,7 mi (1 rede: Santa Rita); EDITORA E DISTRIBUIDORA DIVERTOTECA LTDA R$ 1,6 mi (1 rede: Remígio); BM COMERCIO E SERVICOS LTDA R$ 1,3 mi (2 redes: Bernardino Batista, Triunfo); GOMES&SILVA ASSESSORIA E COMERCIO DE LIVROS LTDA R$ 1,2 mi (1 rede: Mari); FFX SOLUÇÕES LTDA R$ 1,1 mi (2 redes: Itaporanga, São José de Caiana); BL SOLUCOES LTDA R$ 812 mil (1 rede: Itaporanga); ECO COMERCIO E SERVICOS LTDA R$ 803 mil (1 rede: Pocinhos).

**plataforma e conteúdo digital** (R$ 16,3 mi; os 3 maiores têm 46%): CIP SOLUCOES LTDA R$ 4,4 mi (1 rede: São Bento); PRIME SOLUCOES LTDA R$ 1,8 mi (1 rede: São Bento); FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI R$ 1,4 mi (2 redes: Alhandra, Santana dos Garrotes); DIDATIKOS - EDUCACAO E TECNOLOGIA LTDA R$ 1,3 mi (1 rede: São Bento); empresa individual R$ 1,2 mi (1 rede: São Bento); ATIVA LABORATORIOS CRIATIVOS EDUCACIONAIS LTDA R$ 1,1 mi (1 rede: Sousa); INSPIRE SOLUCOES COMERCIAIS E REPRESENTACOES LTDA R$ 732 mil (1 rede: Cuité); INGLES FACIL EXPRESS LTDA R$ 715 mil (2 redes: Baraúna, Imaculada).

**programa pedagógico (projetos, kits)** (R$ 84,1 mi; os 3 maiores têm 47%): CIP SOLUCOES LTDA R$ 26,1 mi (12 redes: Aparecida, Baraúna, Baía da Traição…); FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI R$ 8,6 mi (10 redes: Alcantil, Catolé do Rocha, Diamante…); PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA R$ 5,2 mi (5 redes: Alagoa Grande, Mamanguape, Soledade…); FUTURA CONSULTORIA E SERVICOS EIRELI R$ 2,9 mi (4 redes: Catolé do Rocha, Guarabira, Juru…); MÁXIMA DISTRIBUIDORA EDUCACIONAL LTDA R$ 2,8 mi (1 rede: Secretaria estadual); empresa individual R$ 2,5 mi (1 rede: Catolé do Rocha); AGS COMERCIO E SERVIÇOS LTDA R$ 2,4 mi (1 rede: Santa Rita); CRIATIVAEDU LTDA R$ 2,0 mi (2 redes: Baía da Traição, Pilar).

## 4. O que se vende

### Por tipo de solução e ano (prefeituras)

| Tipo (em negrito: o EduTrilha oferece) | 2023 | 2024 | 2025 | 2026 | 2026 contra 2024 | Redes que compraram em 2025–26 | R$ por aluno em 2025 (mediana de quem comprou) | Sem disputa |
|---|---|---|---|---|---|---|---|---|
| **material didático e sistema de ensino** | R$ 1,7 mi | R$ 21,1 mi | R$ 38,1 mi | R$ 46,5 mi | +120% | 86 | R$ 175,51 | 39% |
| **programa pedagógico (projetos, kits)** | R$ 118 mil | R$ 17,5 mi | R$ 39,7 mi | R$ 21,6 mi | +23% | 77 | R$ 161,59 | 24% |
| software de gestão escolar | R$ 113 mil | R$ 4,4 mi | R$ 39,3 mi | R$ 14,1 mi | +221% | 55 | R$ 73,93 | 38% |
| **formação e acompanhamento** | R$ 156 mil | R$ 15,4 mi | R$ 5,5 mi | R$ 3,5 mi | -78% | 52 | R$ 46,18 | 48% |
| robótica e equipamento | R$ 0,00 | R$ 814 mil | R$ 10,0 mi | R$ 5,7 mi | +598% | 21 | R$ 28,49 | 36% |
| **plataforma e conteúdo digital** | R$ 0,00 | R$ 3,5 mi | R$ 11,4 mi | R$ 1,4 mi | -61% | 19 | R$ 56,31 | 13% |
| material escolar (consumo) | R$ 47 mil | R$ 1,3 mi | R$ 6,2 mi | R$ 4,8 mi | +264% | 38 | R$ 53,20 | 15% |
| **avaliação, simulado e questões** | R$ 8 mil | R$ 2,0 mi | R$ 6,1 mi | R$ 3,0 mi | +50% | 15 | R$ 198,04 | 14% |
| cursos para alunos (profissionalizante, preparatório) | R$ 0,00 | R$ 619 mil | R$ 312 mil | R$ 171 mil | -72% | 4 | R$ 45,84 | 46% |

### Os 20 maiores contratos (prefeituras e estado)

| Rede | Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|---|
| Secretaria estadual | 2023 | R$ 30,9 mi | avaliação, simulado e questões | UNIVERSIDADE FEDERAL DE JUIZ DE FORA UFJF | Dispensa | Contratação de instituição especializada em avaliação educacional em larga escala para a realização da avaliação diagnóstica, avaliação soma… | https://pncp.gov.br/app/editais/08761124000100/2023/568 |
| Secretaria estadual | 2024 | R$ 26,0 mi | formação e acompanhamento | FUNDACAO CULTURAL E DE FOMENTO A PESQUISA, ENSINO, EXTENSAO E INOVACAO - FADEX | Dispensa | CONTRATAÇÃO DE INSTITUIÇÃO PARA PROMOVER FORMAÇÃO CONTINUADA E CAPACITAÇÃO PARA OS PROFISSIONAIS DE EDUCAÇÃO | https://pncp.gov.br/app/editais/08778250000169/2024/64 |
| Secretaria estadual | 2026 | R$ 24,8 mi | formação e acompanhamento | Fundação Sousândrade de Apoio ao Desenvolvimento da  Universidade Federal do Maranhão | Dispensa | CONTRATAÇÃO DE INSTITUIÇÃO PARA PROMOVER FORMAÇÃO CONTINUADA E CAPACITAÇÃO PARA OS PROFISSIONAIS DE EDUCAÇÃO. | https://pncp.gov.br/app/editais/08778250000169/2026/57 |
| Secretaria estadual | 2024 | R$ 18,4 mi | formação e acompanhamento | FUNDACAO DE APOIO CIENTIFICO E TECNOLOGICO DO TOCANTINS | Dispensa | CONTRATAÇÃO DE SERVIÇO PARA EXECUÇÃO DO PROGRAMA BRASIL ALFABETIZADO - EDIÇÃO SALDO REMANESCENTE 2024 | https://pncp.gov.br/app/editais/08778250000169/2024/61 |
| Secretaria estadual | 2024 | R$ 10,9 mi | robótica e equipamento | CIP SOLUCOES LTDA | Pregão - Eletrônico | AQUISIÇÃO DE LABORATÓRIOS DE PROTOTIPAGEM MAKER, COM INSTALAÇÃO DOS EQUIPAMENTOS E O TREINAMENTO PARA OS PROFESSORES, PARA AS ESCOLAS ESTADU… | https://pncp.gov.br/app/editais/08778250000169/2024/68 |
| Secretaria estadual | 2025 | R$ 10,6 mi | formação e acompanhamento | FUNDACAO GETULIO VARGAS | Inexigibilidade | CONTRATAÇÃO DE SERVIÇOS TÉCNICOS ESPECIALIZADOS PARA APOIO À SEE-PB NA MELHORIA DO FLUXO ESCOLAR E DA PROFICIÊNCIA DOS ESTUDANTES DA REDE ES… | https://pncp.gov.br/app/editais/08778250000169/2025/38 |
| João Pessoa | 2025 | R$ 9,8 mi | software de gestão escolar | EDUK.AI LTDA | Inexigibilidade | Contratação tem por objeto a CONTRATAÇÃO DIRETA DE EMPRESA ESPECIALIZADA NO FORNECIMENTO DE SOLUÇÃO TECNOLÓGICA DE INTELIGÊNCIA ARTIFICIAL D… | https://pncp.gov.br/app/editais/06068960000170/2025/21 |
| São João do Rio do Peixe | 2025 | R$ 8,4 mi | software de gestão escolar | VAGGON ACELERADORA PROFISSIONAL LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - Contratação de plataforma de software para gerenciamento integrado dos processos de concessão e acompanhament… | https://pncp.gov.br/app/editais/08924029000171/2025/53 |
| Catolé do Rocha | 2025 | R$ 6,8 mi | robótica e equipamento | HALYA TECNOLOGIAS EDUCACIONAIS E SOLUCOES EMPRESARIAIS LTDA | Pregão - Eletrônico | Registro de Preços para eventual contratação de empresa especializada em fornecimento de Kit de Robótica Educacional para atender as demanda… | https://pncp.gov.br/app/editais/09067562000127/2025/169 |
| Queimadas | 2026 | R$ 5,1 mi | material didático e sistema de ensino | IMEDIATA LABEL LTDA | Pregão - Eletrônico | [LICITANET] - CONTRATAÇÃO DE EMPRESA ESPECIALIZADA PARA PRESTAÇÃO DE SERVIÇOS EM PRODUÇÃO DE MATERIAL DIDÁTICO-PEDAGÓGICO DA COLEÇÃO LYCEUM … | https://pncp.gov.br/app/editais/08742264000122/2026/8 |
| Pombal | 2026 | R$ 4,5 mi | software de gestão escolar | CIP SOLUCOES LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - CONTRATAÇÃO DE EMPRESA ESPECIALIZADA PARA A IMPLANTAÇÃO DE AMBIENTE TECNOLÓGICO DE EDUCAÇÃO CIENTÍFICA, EM ME… | https://pncp.gov.br/app/editais/08948697000139/2026/86 |
| Monteiro | 2025 | R$ 4,4 mi | programa pedagógico (projetos, kits) | CIP SOLUCOES LTDA | Pregão - Eletrônico | Sistema de registro de preço para eventual contração de empresa visando a implantação de ambiente tecnológico de educação científica com met… | https://pncp.gov.br/app/editais/09073628000191/2025/84 |
| São Bento | 2025 | R$ 4,4 mi | plataforma e conteúdo digital | CIP SOLUCOES LTDA | Pregão - Eletrônico | Registro De Preços Para Contratação De Empresa Visando A Implantação De Sala De Educação Tecnológica Com Metodologias Ativas, Com A Utilizaç… | https://pncp.gov.br/app/editais/09069709000118/2025/178 |
| Mari | 2025 | R$ 4,1 mi | software de gestão escolar | VAGGON ACELERADORA PROFISSIONAL LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - Eventual Contratação de plataforma de software para gerenciamento integrado dos processos de concessão e acom… | https://pncp.gov.br/app/editais/08917106000166/2025/58 |
| Uiraúna | 2025 | R$ 3,1 mi | software de gestão escolar | VAGGON ACELERADORA PROFISSIONAL LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - Contratação de plataforma de software para gerenciamento integrado dos processos de concessão e acompanhament… | https://pncp.gov.br/app/editais/08924078000104/2025/39 |
| São João do Rio do Peixe | 2025 | R$ 2,9 mi | programa pedagógico (projetos, kits) | CIP SOLUCOES LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - Contração de empresa visando a implantação de Projeto de Educação Tecnológica com Metodologias Ativas, com a … | https://pncp.gov.br/app/editais/08924029000171/2025/22 |
| São José da Lagoa Tapada | 2025 | R$ 2,9 mi | programa pedagógico (projetos, kits) | CIP SOLUCOES LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - Contratação de empresa para implantação de Projeto de Educação Científica com Metodologias Ativas, com a util… | https://pncp.gov.br/app/editais/08999682000108/2025/26 |
| São João do Rio do Peixe | 2024 | R$ 2,9 mi | formação e acompanhamento | ATIVA LABORATORIOS CRIATIVOS EDUCACIONAIS LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - CONTRATAÇÃO DE EMPRESA PARA FORNECIMENTO DE LABORATÓRIOS DE APRENDIZAGEM CRIATIVA MAKER E CAPACITAÇÃO DOS PRO… | https://pncp.gov.br/app/editais/08924029000171/2024/20 |
| Paulista | 2025 | R$ 2,9 mi | programa pedagógico (projetos, kits) | CIP SOLUCOES LTDA | Pregão - Eletrônico | [Portal de Compras Públicas] - REGISTRO DE PREÇOS para futura e eventual implantação de Projeto de Educação Tecnológica com Metodologias Ati… | https://pncp.gov.br/app/editais/08945727000153/2025/20 |
| Secretaria estadual | 2025 | R$ 2,8 mi | programa pedagógico (projetos, kits) | MÁXIMA DISTRIBUIDORA EDUCACIONAL LTDA | Pregão - Eletrônico | AQUISIÇÃO DE MATERIAIS PEDAGÓGICOS COMPLEMENTARES PARA COMPOR BIBLIOTECAS INCLUSIVAS PARA AS SALAS DE RECURSOS MULTIFUNCIONAIS DO ATENDIMENT… | https://pncp.gov.br/app/editais/08778250000169/2025/92 |

### Preço unitário por produto (itens das compras que entraram)

Produto lido na descrição de cada item (papelaria, buffet, equipamento e aluguel ficam fora). Quartis do preço unitário homologado: 25% pagaram até o primeiro número, metade até o do meio, 75% até o último. Só combinações com 5 itens ou mais.

| Produto | Unidade | Itens | Redes | Preço unitário (25% / mediana / 75%) | Exemplo perto da mediana |
|---|---|---|---|---|---|
| banco de questões, simulado e avaliação | kit | 91 | 3 | R$ 260,00 / R$ 319,00 / R$ 505,00 | COLEÇÃO MAIS SABER SAEB - EDITORA LUNIK - Aluno - Livros do 1º ANO: Li |
| banco de questões, simulado e avaliação | unidade | 40 | 9 | R$ 180,88 / R$ 208,84 / R$ 242,00 | LIVRO DE APOIO DIDÁTICO, PARTE DA COLEÇÃO ELEVA SAEB, DIRECIONADO ÀS A |
| formação de professores | unidade | 26 | 15 | R$ 230,00 / R$ 2 mil / R$ 35 mil | PALESTRAS TEMÁTICAS E ACOMPANHAMENTO PEDAGÓGICO |
| formação de professores | hora | 18 | 5 | R$ 180,80 / R$ 250,00 / R$ 281,25 | 1º ENCONTRO: Formação docente para professores e equipe pedagógica de  |
| formação de professores | mês | 14 | 6 | R$ 6 mil / R$ 6 mil / R$ 7 mil | Formação continuada para os professores de educação infantil é uma fer |
| kit pedagógico do aluno | unidade | 12 | 7 | R$ 381,80 / R$ 592,00 / R$ 7 mil | Kit do Aluno – 3 anos (em maleta) |
| kit pedagógico do aluno | kit | 10 | 7 | R$ 581,75 / R$ 7 mil / R$ 7 mil | DESCRIÇÃO DO ITEMKIT EDUCAÇÃO INCLUSIVA, COMPOSTO POR MATERIAIS PEDAGÓ |
| livro didático, apostila e sistema de ensino | unidade | 377 | 36 | R$ 79,50 / R$ 169,90 / R$ 299,90 | Livro didático |
| livro didático, apostila e sistema de ensino | kit | 76 | 11 | R$ 468,25 / R$ 518,00 / R$ 760,85 | Leio, Escrevo e Calculo - Lingua Portuguesa 1 Ano - * Leio, Escrevo e  |
| livro paradidático e literatura | unidade | 479 | 62 | R$ 70,00 / R$ 230,00 / R$ 520,00 | Lote 1 - LIVRO INTERAGINDO ENTRELINHAS KIDS 1º ANO, FORMATO ABERTO 27, |
| livro paradidático e literatura | kit | 213 | 23 | R$ 338,55 / R$ 474,00 / R$ 560,50 | Lote 1 - COLEÇÃO SISTEMA AVALIA – 8 ANO - PROFESSOR: COMPOSTO POR 01 L |
| plataforma e licença digital | unidade | 96 | 23 | R$ 207,00 / R$ 242,00 / R$ 590,00 | LOTE 02 - ENSINO FUNDAMENTAL - ACERTA BRASIL PLUS - 3 ANO - LiNGUA POR |
| plataforma e licença digital | mês | 43 | 17 | R$ 1 mil / R$ 2 mil / R$ 6 mil | PRESTAÇÃO DE SERVIÇOS COM LICENÇA PARA SOFTWARE - SISTEMA DE INTEGRADO |
| plataforma e licença digital | kit | 14 | 4 | R$ 169,50 / R$ 6 mil / R$ 6 mil | CONTRATAÇÃO DE EMPRESA TÉCNICA ESPECIALIZADA PARA REALIZAÇÃO DE FORNEC |

### Compras de 2026 sem resultado publicado (possível janela)

**Fato**: 146 compras de 2026 nas categorias do EduTrilha estão no PNCP sem fornecedor nem valor homologado, R$ 93,4 mi estimados. Podem estar em andamento, desertas ou só sem atualização: conferir no link.

| Rede | Publicada | Estimado | Tipo | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|
| João Pessoa | 2026-09-17 | R$ 7,4 mi | material didático e sistema de ensino | Pregão - Eletrônico | Registro de Preços para a aquisição de livros didáticos de Educação Física Escolar (livros do estudante e guias do profe… | https://pncp.gov.br/app/editais/06068960000170/2026/20 |
| Mamanguape | 2026-10-27 | R$ 7,2 mi | plataforma e conteúdo digital | Inexigibilidade | Contratação de serviços para a implementação de sistema de ensino bilíngue na rede pública municipal, bem como a capacit… | https://pncp.gov.br/app/editais/08898124000148/2026/70 |
| Santa Rita | 2026-11-12 | R$ 6,3 mi | material didático e sistema de ensino | Inexigibilidade | [Portal de Compras Públicas] - CONTRATAÇÃO DE SOLUÇÃO PEDAGÓGICA INTEGRADA, COMPOSTA PELO PROJETO SABER LÚDICO, COM BAÚ … | https://pncp.gov.br/app/editais/09159666000161/2026/205 |
| Mamanguape | 2026-11-23 | R$ 5,0 mi | avaliação, simulado e questões | Inexigibilidade | Aquisição de projetos/kits pedagógicos de incentivo à leitura e de revisão e recomposição da aprendizagem para o SAEB, d… | https://pncp.gov.br/app/editais/08898124000148/2026/92 |
| João Pessoa | 2026-01-21 | R$ 5,0 mi | material didático e sistema de ensino | Pregão - Eletrônico | Registro de Preços, para eventual e futura aquisição da “Coleção Learning Together”, da Editora SM, destinada a atender … | https://pncp.gov.br/app/editais/06068960000170/2026/1 |
| Santa Rita | 2026-03-05 | R$ 3,7 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | AQUISIÇÃO DE KIT ESCOLAR, PARA ATENDER O ANO LETIVO DE 2026, INCLUSO MONTAGEM E ENTREGA, COM LOGOMARCA DO MUNICÍPIO DE S… | https://pncp.gov.br/app/editais/09159666000161/2026/41 |
| Queimadas | 2026-10-22 | R$ 3,0 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | [LICITANET] - AQUISIÇÃO DE PROJETOS PEDAGÓGICOS PARA MONTAGENS DE SALAS MULTISSENSORIAL | https://pncp.gov.br/app/editais/08742264000122/2026/134 |
| Piancó | 2026-07-28 | R$ 2,8 mi | plataforma e conteúdo digital | Pregão - Eletrônico | [Portal de Compras Públicas] - Contratação de empresa especializada para a implantação de Ambiente Tecnológico de Educaç… | https://pncp.gov.br/app/editais/09148727000195/2026/38 |
| Marizópolis | 2026-08-13 | R$ 2,4 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | [Portal de Compras Públicas] - AQUISIÇÃO DE MATERIAIS DE APOIO PEDAGÓGICO DESTINADOS À REDE MUNICIPAL DE ENSINO DE MARIZ… | https://pncp.gov.br/app/editais/01612941000149/2026/28 |
| São Bento | 2026-10-21 | R$ 2,2 mi | plataforma e conteúdo digital | Inexigibilidade | IMPLEMENTAÇÃO DE SISTEMA DE ENSINO BILÍNGUE, COM CAPACITAÇÃO CONTINUADA DE PROFESSORES, FORMAÇÃO DE ALUNOS, FORNECIMENTO… | https://pncp.gov.br/app/editais/09069709000118/2026/134 |
| Sousa | 2026-10-21 | R$ 2,0 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | [Portal de Compras Públicas] - Aquisição de kits escolares e materiais pedagógicos para os alunos e profissionais do mag… | https://pncp.gov.br/app/editais/08999674000153/2026/185 |
| Guarabira | 2026-11-17 | R$ 1,8 mi | material didático e sistema de ensino | Pregão - Eletrônico | [Portal de Compras Públicas] - Aquisições eventuais de conjuntos de materiais didático-pedagógicos de uso individual, or… | https://pncp.gov.br/app/editais/08785479000120/2026/161 |
| Araçagi | 2026-01-30 | R$ 1,6 mi | material didático e sistema de ensino | Pregão - Eletrônico | [Portal de Compras Públicas] - Contratação de empresa do ramo pertinente para Aquisição de materiais de expediente e did… | https://pncp.gov.br/app/editais/08778029000100/2026/3 |
| Santa Rita | 2026-11-13 | R$ 1,5 mi | material didático e sistema de ensino | Pregão - Eletrônico | AQUISIÇÃO DE SISTEMA DE ENSINO APRENDENDO DO MEU JEITO - MODULO III, COMPOSTO POR CONJUNTO DE MATERIAIS DIDÁTICOS E PEDA… | https://pncp.gov.br/app/editais/09159666000161/2026/206 |
| Santa Rita | 2026-11-13 | R$ 1,5 mi | material didático e sistema de ensino | Pregão - Eletrônico | [Portal de Compras Públicas] - AQUISIÇÃO DE SISTEMA DE ENSINO APRENDENDO DO MEU JEITO - MODULO III, COMPOSTO POR CONJUNT… | https://pncp.gov.br/app/editais/09159666000161/2026/207 |
| Cajazeiras | 2026-05-27 | R$ 1,5 mi | plataforma e conteúdo digital | Inexigibilidade | ADESÃO A ATA DE REGISTRO DE PREÇOS DA ARP N°0007/2025 PROVENIENTE DO PREGÃO ELETRÔNICO N° 90600/2025 REALIZADA PELO MUNI… | https://pncp.gov.br/app/editais/08923971000115/2026/47 |
| Cabedelo | 2026-12-14 | R$ 1,4 mi | material didático e sistema de ensino | Inexigibilidade | Aquisição do Sistema de Ensino Inclusivo Aprendendo do Meu Jeito, composto por 27 (vinte e sete) kits dos Módulos I, II … | https://pncp.gov.br/app/editais/09012493000154/2026/150 |
| Alagoa Nova | 2026-11-06 | R$ 1,4 mi | material didático e sistema de ensino | Pregão - Eletrônico | [Portal de Compras Públicas] - AQUISIÇÃO DE LIVROS DIDÁTICOS PARA APOIAR A RECOMPOSIÇÃO DAS APRENDIZAGENS PARA ALUNOS DO… | https://pncp.gov.br/app/editais/08700684000146/2026/132 |
| Poço de José de Moura | 2026-10-28 | R$ 1,3 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | [Portal de Compras Públicas] - Aquisição de materiais de expediente, papelaria, materiais escolares e pedagógicos, artig… | https://pncp.gov.br/app/editais/01615784000125/2026/56 |
| Pombal | 2026-07-06 | R$ 1,2 mi | material didático e sistema de ensino | Inexigibilidade | Aquisição de livros e kits literários da coleção “Pombal, Minha História, Minha Gente - Valorização Cultural, Histórica … | https://pncp.gov.br/app/editais/08948697000139/2026/107 |

## 5. Quem perdeu dinheiro

### 5a. VAAR do Fundeb

O VAAR é a parte do Fundeb paga pela União a quem cumpre condições (I: diretor escolhido por mérito ou consulta; II: 80% dos alunos no Saeb; III: reduzir a desigualdade de aprendizagem; IV: regime de colaboração com o estado; V: currículo pela BNCC) e melhora aprendizagem e atendimento. Quem não se habilita fica sem nada no ano.

**Fatos** (FNDE):

| Ano | Redes que receberam | Valor | Redes sem VAAR | Condição que mais falhou | VAAR por matrícula de quem recebeu (mediana) |
|---|---|---|---|---|---|
| 2023 | 112 | R$ 36,9 mi | 111 | — | R$ 113,60 |
| 2024 | 137 | R$ 85,1 mi | 86 | — | R$ 211,04 |
| 2025 | 136 | R$ 105,9 mi | 87 | III (51) | R$ 432,72 |
| 2026 (previsto) | 148 | R$ 165,8 mi | 75 | III (51) | R$ 666,69 |
| 2027 (habilitação) | 204 | — | 19 | III (12), I (6), II (3) | R$ 666,69 |

**Quem perdeu o VAAR que já recebia** (recebeu num ano e ficou sem em ano seguinte). Perda estimada, conservadora: o último VAAR que a própria rede recebeu, repetido em cada ano sem (o VAAR do estado quase dobrou de 2024 para 2026, então a perda real tende a ser maior). Quem nunca recebeu: mediana do VAAR por matrícula de quem recebeu no ano × matrículas da rede. 💡 Estimativa, não dado.

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 (previsto) | 2027 | Por quê (último ano sem) | Perda estimada 2023–27 |
|---|---|---|---|---|---|---|---|---|
| João Pessoa | 76.947 | R$ 9,5 mi | R$ 18,3 mi | **sem** | **sem** | habilitado | falhou III | R$ 36,5 mi |
| Campina Grande | 36.050 | **sem** | R$ 8,9 mi | **sem** | **sem** | habilitado | falhou III | R$ 17,8 mi |
| São Bento | 9.542 | R$ 1,1 mi | R$ 2,2 mi | **sem** | **sem** | habilitado | falhou III | R$ 4,4 mi |
| Cajazeiras | 8.238 | R$ 1,0 mi | R$ 2,0 mi | **sem** | **sem** | habilitado | falhou III | R$ 4,0 mi |
| Esperança | 5.614 | R$ 772 mil | R$ 1,4 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,9 mi |
| Pedras de Fogo | 6.058 | R$ 740 mil | R$ 1,4 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,8 mi |
| São Vicente do Seridó | 1.929 | **sem** | **sem** | **sem** | R$ 1,3 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 2,6 mi |
| Pombal | 4.577 | R$ 621 mil | R$ 1,1 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,3 mi |
| Jacaraú | 2.941 | R$ 404 mil | R$ 743 mil | **sem** | **sem** | não habilitado | Não cumpriu a condicionalidade II | R$ 2,2 mi |
| Pitimbu | 3.326 | R$ 469 mil | R$ 838 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 1,7 mi |
| Juazeirinho | 3.130 | R$ 376 mil | R$ 696 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,4 mi |
| Bananeiras | 3.551 | R$ 303 mil | R$ 592 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,2 mi |
| Araruna | 3.103 | R$ 392 mil | **sem** | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 1,2 mi |
| Remígio | 2.875 | **sem** | R$ 583 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,2 mi |
| Lucena | 2.486 | R$ 338 mil | R$ 580 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,2 mi |
| Mogeiro | 2.668 | R$ 305 mil | R$ 573 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,1 mi |
| Juripiranga | 1.918 | R$ 285 mil | R$ 543 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,1 mi |
| Cruz do Espírito Santo | 2.826 | R$ 290 mil | R$ 527 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 1,1 mi |
| Itaporanga | 2.062 | R$ 246 mil | R$ 483 mil | **sem** | **sem** | habilitado | falhou III | R$ 966 mil |
| Marizópolis | 1.406 | R$ 71 mil | R$ 116 mil | R$ 745 mil | R$ 957 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 957 mil |
| Massaranduba | 2.000 | R$ 247 mil | R$ 430 mil | **sem** | **sem** | habilitado | falhou III | R$ 859 mil |
| Sobrado | 1.697 | **sem** | R$ 428 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 857 mil |
| Imaculada | 1.675 | R$ 191 mil | R$ 376 mil | **sem** | R$ 463 mil | não habilitado | Não cumpriu a condicionalidade I | R$ 839 mil |
| Dona Inês | 1.785 | R$ 220 mil | R$ 416 mil | **sem** | **sem** | habilitado | falhou III | R$ 833 mil |
| Junco do Seridó | 1.055 | R$ 156 mil | R$ 283 mil | R$ 578 mil | R$ 735 mil | não habilitado | Não cumpriu a condicionalidade II | R$ 735 mil |
| Damião | 1.008 | **sem** | **sem** | R$ 249 mil | R$ 714 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 714 mil |
| Riachão do Bacamarte | 1.322 | R$ 183 mil | R$ 342 mil | **sem** | **sem** | habilitado | falhou III | R$ 683 mil |
| Aguiar | 1.137 | R$ 46 mil | **sem** | R$ 601 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 647 mil |
| Santana dos Garrotes | 1.021 | R$ 170 mil | R$ 300 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 601 mil |
| Vieirópolis | 777 | **sem** | **sem** | R$ 390 mil | R$ 595 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 595 mil |
| Solânea | 3.251 | R$ 139 mil | R$ 289 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 577 mil |
| Soledade | 2.470 | **sem** | R$ 567 mil | **sem** | R$ 846 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 567 mil |
| Água Branca | 1.897 | R$ 155 mil | R$ 280 mil | **sem** | **sem** | habilitado | falhou III | R$ 561 mil |
| Riacho dos Cavalos | 1.993 | R$ 156 mil | R$ 278 mil | **sem** | **sem** | habilitado | falhou III | R$ 555 mil |
| Caturité | 1.037 | R$ 154 mil | R$ 273 mil | **sem** | **sem** | habilitado | falhou III | R$ 546 mil |
| Serraria | 838 | **sem** | **sem** | **sem** | R$ 272 mil | não habilitado | Não cumpriu a condicionalidade II | R$ 544 mil |
| Montadas | 1.255 | **sem** | **sem** | R$ 536 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 536 mil |
| Cachoeira dos Índios | 1.426 | R$ 153 mil | R$ 261 mil | **sem** | **sem** | habilitado | falhou III | R$ 522 mil |
| Santa Cruz | 709 | **sem** | R$ 69 mil | R$ 417 mil | R$ 515 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 515 mil |
| Bernardino Batista | 1.292 | R$ 139 mil | R$ 250 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 499 mil |
| Riachão do Poço | 1.029 | **sem** | R$ 244 mil | **sem** | **sem** | habilitado | falhou III | R$ 487 mil |
| Condado | 934 | R$ 125 mil | R$ 228 mil | **sem** | **sem** | habilitado | falhou III | R$ 455 mil |
| Serra Grande | 578 | **sem** | **sem** | R$ 308 mil | R$ 438 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 438 mil |
| São José da Lagoa Tapada | 1.165 | R$ 61 mil | R$ 115 mil | R$ 552 mil | R$ 420 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 420 mil |
| Barra de Santa Rosa | 2.252 | R$ 113 mil | R$ 208 mil | **sem** | **sem** | habilitado | falhou III | R$ 416 mil |
| Bom Sucesso | 670 | R$ 125 mil | R$ 208 mil | **sem** | **sem** | habilitado | falhou III | R$ 415 mil |
| Boqueirão | 2.386 | R$ 117 mil | R$ 204 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 408 mil |
| Itatuba | 1.702 | R$ 212 mil | R$ 390 mil | R$ 343 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 343 mil |
| Várzea | 377 | R$ 20 mil | R$ 41 mil | R$ 187 mil | R$ 294 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 294 mil |
| Pirpirituba | 1.347 | R$ 79 mil | R$ 143 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 286 mil |
| Santa Inês | 405 | **sem** | **sem** | R$ 176 mil | R$ 268 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 268 mil |
| Ibiara | 792 | R$ 35 mil | R$ 68 mil | R$ 328 mil | R$ 264 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 264 mil |
| Nova Floresta | 1.552 | **sem** | R$ 131 mil | **sem** | **sem** | habilitado | falhou III | R$ 262 mil |
| Zabelê | 478 | R$ 65 mil | R$ 123 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 247 mil |
| Cacimba de Dentro | 2.324 | R$ 117 mil | **sem** | **sem** | R$ 1,6 mi | habilitado | não ganhou aprendizagem nem atendimento | R$ 234 mil |
| Santa Helena | 899 | **sem** | R$ 115 mil | **sem** | **sem** | habilitado | falhou III | R$ 229 mil |
| Piancó | 1.318 | **sem** | R$ 114 mil | **sem** | **sem** | habilitado | falhou III | R$ 228 mil |
| Cacimba de Areia | 555 | **sem** | R$ 149 mil | R$ 146 mil | R$ 195 mil | não habilitado | Não cumpriu a condicionalidade III | R$ 195 mil |
| São José de Caiana | 1.068 | R$ 49 mil | R$ 96 mil | **sem** | **sem** | habilitado | falhou III | R$ 193 mil |
| Pedro Régis | 1.073 | **sem** | R$ 88 mil | **sem** | **sem** | habilitado | falhou III | R$ 176 mil |
| Frei Martinho | 441 | R$ 48 mil | R$ 85 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 170 mil |
| Matinhas | 918 | R$ 76 mil | **sem** | **sem** | R$ 595 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 152 mil |
| Emas | 581 | **sem** | R$ 50 mil | **sem** | **sem** | habilitado | falhou III | R$ 99 mil |
| Cajazeirinhas | 528 | **sem** | R$ 48 mil | **sem** | **sem** | habilitado | falhou III | R$ 97 mil |
| Brejo dos Santos | 830 | R$ 50 mil | R$ 90 mil | **sem** | R$ 591 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 90 mil |
| Desterro | 1.211 | R$ 84 mil | **sem** | R$ 282 mil | R$ 765 mil | habilitado | sem dado do motivo | R$ 84 mil |
| Santo André | 410 | R$ 22 mil | R$ 42 mil | **sem** | **sem** | habilitado | falhou III | R$ 83 mil |
| Boa Ventura | 729 | R$ 81 mil | **sem** | R$ 166 mil | R$ 213 mil | habilitado | sem dado do motivo | R$ 81 mil |
| Santana de Mangueira | 774 | R$ 36 mil | **sem** | **sem** | R$ 258 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 72 mil |
| Serra da Raiz | 678 | **sem** | R$ 60 mil | **sem** | R$ 241 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 60 mil |
| Areia de Baraúnas | 329 | R$ 28 mil | **sem** | **sem** | R$ 216 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 56 mil |
| Diamante | 787 | R$ 43 mil | **sem** | R$ 315 mil | R$ 500 mil | habilitado | sem dado do motivo | R$ 43 mil |
| Tenório | 618 | R$ 31 mil | **sem** | R$ 147 mil | R$ 411 mil | habilitado | sem dado do motivo | R$ 31 mil |

**Nunca recebeu de 2023 a 2026**: 27 redes. As 25 maiores pela perda estimada de 2025 a 2027:

| Rede | Matrículas | Por quê em 2025 | Por quê em 2026 | 2027 | Perda estimada 2025–27 |
|---|---|---|---|---|---|
| Santa Rita | 13.452 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 14,8 mi |
| Bayeux | 7.709 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 8,5 mi |
| Sapé | 6.518 | falhou III | falhou III | habilitado | R$ 7,2 mi |
| Alagoa Grande | 4.011 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 4,4 mi |
| Baía da Traição | 2.090 | falhou III | falhou III | não habilitado | R$ 3,7 mi |
| Itabaiana | 2.465 | falhou III | falhou III | habilitado | R$ 2,7 mi |
| São Sebastião de Lagoa de Roça | 1.461 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | não habilitado | R$ 2,6 mi |
| Natuba | 2.100 | falhou III | falhou III | habilitado | R$ 2,3 mi |
| Aparecida | 1.271 | falhou III | falhou III | não habilitado | R$ 2,2 mi |
| Fagundes | 1.592 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,8 mi |
| Areial | 1.564 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,7 mi |
| Cuité de Mamanguape | 1.519 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,7 mi |
| Sossêgo | 818 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | não habilitado | R$ 1,4 mi |
| Livramento | 1.291 | falhou III | falhou III | habilitado | R$ 1,4 mi |
| Belém do Brejo do Cruz | 1.217 | falhou III | falhou III | habilitado | R$ 1,3 mi |
| Nova Olinda | 1.202 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,3 mi |
| Alcantil | 1.127 | falhou III | falhou III | habilitado | R$ 1,2 mi |
| Malta | 1.123 | falhou III | falhou III | habilitado | R$ 1,2 mi |
| São Mamede | 1.040 | falhou III | falhou III | habilitado | R$ 1,1 mi |
| Logradouro | 815 | falhou III | falhou III | habilitado | R$ 896 mil |
| Bom Jesus | 721 | falhou III | falhou III | habilitado | R$ 793 mil |
| São José do Brejo do Cruz | 562 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 618 mil |
| Salgadinho | 528 | falhou III | falhou III | habilitado | R$ 580 mil |
| Passagem | 442 | falhou III | falhou III | habilitado | R$ 486 mil |
| Coxixola | 274 | falhou III | falhou III | não habilitado | R$ 484 mil |

**Não habilitadas para 2027** (20): Aparecida (não cumpriu a condicionalidade i); Baía da Traição (não cumpriu a condicionalidade i); Cacimba de Areia (não cumpriu a condicionalidade iii); Coxixola (não cumpriu a condicionalidade i); Damião (não cumpriu a condicionalidade iii); Ibiara (não cumpriu a condicionalidade iii); Imaculada (não cumpriu a condicionalidade i); Jacaraú (não cumpriu a condicionalidade ii); Junco do Seridó (não cumpriu a condicionalidade ii); Marizópolis (não cumpriu a condicionalidade iii); Santa Cruz (não cumpriu a condicionalidade iii); Santa Inês (não cumpriu a condicionalidade iii); Serra Grande (não cumpriu a condicionalidade iii); Serraria (não cumpriu a condicionalidade ii); Sossêgo (não cumpriu as condicionalidades i e iii); São José da Lagoa Tapada (não cumpriu a condicionalidade iii); São Sebastião de Lagoa de Roça (não cumpriu a condicionalidade i); São Vicente do Seridó (não cumpriu a condicionalidade iii); Vieirópolis (não cumpriu a condicionalidade iii); Várzea (não cumpriu a condicionalidade iii).

### 5b. ICMS educacional

**Regra (fato)**: Lei 12.373/2022, Decreto 45.139/2024. Índice Índice de Melhoria da Educação (IME), 18% da cota municipal do ICMS, ano 2026. Fonte: Sefaz-PB, Portaria 162/2025 (IPM 2026, definitivo). O bolo é fixo: o que uma rede ganha, outra perde. Um passo = participação no IME subir 0,1 ponto.

**Fatos**: 141 de 223 redes estão abaixo da média do estado no índice educacional. Se todas chegassem à média, entrariam R$ 75,7 mi por ano nessas redes (dinheiro que hoje vai para as acima da média).

Só há o ano 2026 no banco: não dá para medir queda da nota ainda.

As 30 redes que mais deixam de ganhar (distância até a média do estado, em R$ por ano):

| Rede | Matrículas | Posição no estado | Índice educacional | ICMS educacional estimado | Parte do ICMS da rede que vem da educação | Valor de um passo/ano | Deixa de ganhar até a média/ano |
|---|---|---|---|---|---|---|---|
| Cuité de Mamanguape | 1.519 | 223º de 223 | 0,0017 | R$ 735 mil | 33,8% | R$ 443 mil | R$ 1,3 mi |
| São José do Bonfim | 543 | 222º de 223 | 0,0019 | R$ 845 mil | 62,3% | R$ 443 mil | R$ 1,1 mi |
| Pedro Régis | 1.073 | 221º de 223 | 0,0021 | R$ 912 mil | 52,3% | R$ 443 mil | R$ 1,1 mi |
| Bayeux | 7.709 | 220º de 223 | 0,0021 | R$ 941 mil | 2,1% | R$ 443 mil | R$ 1,0 mi |
| Caaporã | 3.989 | 219º de 223 | 0,0022 | R$ 953 mil | 4,1% | R$ 443 mil | R$ 1,0 mi |
| Itatuba | 1.702 | 218º de 223 | 0,0022 | R$ 960 mil | 20,5% | R$ 443 mil | R$ 1,0 mi |
| Santa Rita | 13.452 | 217º de 223 | 0,0022 | R$ 966 mil | 1,1% | R$ 443 mil | R$ 1,0 mi |
| Cuitegi | 1.254 | 216º de 223 | 0,0022 | R$ 997 mil | 48,0% | R$ 443 mil | R$ 991 mil |
| Nova Olinda | 1.202 | 215º de 223 | 0,0023 | R$ 1,0 mi | 52,0% | R$ 443 mil | R$ 983 mil |
| Areia de Baraúnas | 329 | 214º de 223 | 0,0023 | R$ 1,0 mi | 54,9% | R$ 443 mil | R$ 978 mil |
| Boqueirão | 2.386 | 213º de 223 | 0,0023 | R$ 1,0 mi | 18,9% | R$ 443 mil | R$ 974 mil |
| Alagoa Grande | 4.011 | 212º de 223 | 0,0023 | R$ 1,0 mi | 16,1% | R$ 443 mil | R$ 973 mil |
| Itaporanga | 2.062 | 211º de 223 | 0,0023 | R$ 1,0 mi | 11,1% | R$ 443 mil | R$ 963 mil |
| Pirpirituba | 1.347 | 210º de 223 | 0,0023 | R$ 1,0 mi | 37,7% | R$ 443 mil | R$ 962 mil |
| Sapé | 6.518 | 209º de 223 | 0,0023 | R$ 1,0 mi | 5,4% | R$ 443 mil | R$ 962 mil |
| Serra da Raiz | 678 | 208º de 223 | 0,0023 | R$ 1,0 mi | 66,2% | R$ 443 mil | R$ 962 mil |
| Santana dos Garrotes | 1.021 | 207º de 223 | 0,0024 | R$ 1,0 mi | 50,9% | R$ 443 mil | R$ 940 mil |
| Caldas Brandão | 1.124 | 206º de 223 | 0,0024 | R$ 1,1 mi | 46,4% | R$ 443 mil | R$ 935 mil |
| Gurinhém | 3.127 | 205º de 223 | 0,0024 | R$ 1,1 mi | 26,0% | R$ 443 mil | R$ 909 mil |
| São José dos Ramos | 1.549 | 204º de 223 | 0,0025 | R$ 1,1 mi | 57,2% | R$ 443 mil | R$ 900 mil |
| Baía da Traição | 2.090 | 203º de 223 | 0,0025 | R$ 1,1 mi | 35,2% | R$ 443 mil | R$ 897 mil |
| Alhandra | 3.755 | 202º de 223 | 0,0025 | R$ 1,1 mi | 1,0% | R$ 443 mil | R$ 893 mil |
| Parari | 225 | 201º de 223 | 0,0025 | R$ 1,1 mi | 80,1% | R$ 443 mil | R$ 885 mil |
| Santo André | 410 | 200º de 223 | 0,0025 | R$ 1,1 mi | 70,4% | R$ 443 mil | R$ 873 mil |
| Cacimbas | 1.749 | 199º de 223 | 0,0026 | R$ 1,2 mi | 53,4% | R$ 443 mil | R$ 835 mil |
| Mato Grosso | 805 | 198º de 223 | 0,0026 | R$ 1,2 mi | 72,1% | R$ 443 mil | R$ 824 mil |
| Lucena | 2.486 | 197º de 223 | 0,0026 | R$ 1,2 mi | 15,2% | R$ 443 mil | R$ 821 mil |
| São José do Brejo do Cruz | 562 | 196º de 223 | 0,0026 | R$ 1,2 mi | 80,2% | R$ 443 mil | R$ 821 mil |
| Piancó | 1.318 | 195º de 223 | 0,0026 | R$ 1,2 mi | 24,1% | R$ 443 mil | R$ 820 mil |
| Araruna | 3.103 | 194º de 223 | 0,0027 | R$ 1,2 mi | 27,0% | R$ 443 mil | R$ 806 mil |

## 6. Cruzamento: quem perde, o que compra, e o preço do EduTrilha

**Parâmetros de preço (fatos do próprio mercado)**

- Quanto uma rede de PB que compra gasta por aluno por ano no que o EduTrilha oferece (2024–26, média dos anos com compra): 25% até R$ 109,61, metade até R$ 258,43, 75% até R$ 591,41 (133 redes).
- Teto da dispensa por valor (Lei 14.133, art. 75, II), maior valor visto em PB em 2026: R$ 65 mil. Abaixo dele a rede compra direto, com três orçamentos, sem licitação.
- Preço unitário de referência por produto: seção 4 (livro, kit, licença, hora de formação, avaliação).

**Como as redes compram o que o EduTrilha oferece (fato)**:

| Caminho | Valor | Parte |
|---|---|---|
| pregão ou concorrência | R$ 84,1 mi | 35% |
| pregão por ata de registro de preço ou adesão | R$ 78,2 mi | 33% |
| inexigibilidade: fornecedor exclusivo (art. 74, I) | R$ 41,5 mi | 17% |
| inexigibilidade: outra | R$ 15,5 mi | 6% |
| inexigibilidade: notória especialização ou treinamento (art. 74, III) | R$ 12,3 mi | 5% |
| dispensa por valor (art. 75, II) | R$ 6,0 mi | 3% |
| dispensa: instituição sem fins lucrativos, pesquisa ou ensino (art. 75, XV) | R$ 765 mil | 0% |
| dispensa: outra | R$ 86 mil | 0% |

### Lista de oportunidade

Ordem: dinheiro em jogo por ano = VAAR estimado que a rede deixa de receber (média dos anos sem, 2025–27) + o que deixa de ganhar no ICMS até a média. Não é nota: cada coluna fica visível. Faixa de preço = matrículas × R$ por aluno do mercado (25% a mediana), só como parâmetro. R$ por aluno que cabe na dispensa = teto da dispensa ÷ matrículas (abaixo disso, compra direta). 💡 Retorno = dinheiro em jogo ÷ preço do meio da faixa.

| Rede | Matrículas | VAAR perdido/ano (est.) | ICMS até a média/ano | Sem VAAR em 2027 | Ideb anos iniciais | O que comprou 2024–26 (maiores) | Principal fornecedor no que o EduTrilha oferece | Faixa de preço/ano | R$ por aluno/ano que cabe na dispensa | 💡 Retorno |
|---|---|---|---|---|---|---|---|---|---|---|
| João Pessoa | 76.947 | R$ 12,2 mi | R$ 463 mil | — | 5,7 (2025, abaixo do Brasil) | software de gestão escolar R$ 12,0 mi; robótica e equipamento R$ 587 mil; programa pedagógico (projetos, kits) R$ 78 mil | empresa individual | R$ 8,4 mi a R$ 19,9 mi | R$ 0,85 | 0,6× |
| Campina Grande | 36.050 | R$ 5,9 mi | R$ 634 mil | — | 6,0 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 267 mil; plataforma e conteúdo digital R$ 150 mil; formação e acompanhamento R$ 108 mil | ALEA COMERCIAL LTDA | R$ 4,0 mi a R$ 9,3 mi | R$ 1,81 | 0,7× |
| Santa Rita | 13.452 | R$ 4,9 mi | R$ 1,0 mi | — | 4,5 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 2,9 mi; avaliação, simulado e questões R$ 2,7 mi; formação e acompanhamento R$ 49 mil | RAMOS BRASIL DISTRIBUIDORA LTDA | R$ 1,5 mi a R$ 3,5 mi | R$ 4,86 | 1,7× |
| Bayeux | 7.709 | R$ 2,8 mi | R$ 1,0 mi | — | 5,0 (2025, abaixo do Brasil) | software de gestão escolar R$ 1,3 mi; programa pedagógico (projetos, kits) R$ 831 mil | DELTA ELETROMOVEIS LTDA | R$ 845 mil a R$ 2,0 mi | R$ 8,47 | 1,9× |
| Sapé | 6.518 | R$ 2,4 mi | R$ 962 mil | — | 5,0 (2025, abaixo do Brasil) | software de gestão escolar R$ 2,9 mi; programa pedagógico (projetos, kits) R$ 156 mil; formação e acompanhamento R$ 150 mil | FUNDACAO DE APOIO CIENTIFICO E TECNOLOGICO DO TOCANTINS | R$ 714 mil a R$ 1,7 mi | R$ 10,02 | 2,0× |
| Alagoa Grande | 4.011 | R$ 1,5 mi | R$ 973 mil | — | 5,4 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 2,7 mi; software de gestão escolar R$ 1,6 mi | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | R$ 440 mil a R$ 1,0 mi | R$ 16,28 | 2,4× |
| Baía da Traição | 2.090 | R$ 1,2 mi | R$ 897 mil | sim | 5,5 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 3,4 mi; material didático e sistema de ensino R$ 2,8 mi | CRIATIVAEDU LTDA | R$ 229 mil a R$ 540 mil | R$ 31,25 | 3,9× |
| São Bento | 9.542 | R$ 1,5 mi | R$ 618 mil | — | 6,3 (2025, acima do Brasil) | plataforma e conteúdo digital R$ 9,7 mi; material didático e sistema de ensino R$ 4,7 mi; programa pedagógico (projetos, kits) R$ 3,2 mi | CIP SOLUCOES LTDA | R$ 1,0 mi a R$ 2,5 mi | R$ 6,84 | 0,8× |
| Cuité de Mamanguape | 1.519 | R$ 557 mil | R$ 1,3 mi | — | 5,5 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 166 mil a R$ 393 mil | R$ 43,00 | 4,6× |
| Cajazeiras | 8.238 | R$ 1,3 mi | R$ 390 mil | — | 6,3 (2025, acima do Brasil) | material didático e sistema de ensino R$ 6,6 mi; programa pedagógico (projetos, kits) R$ 2,2 mi; material escolar (consumo) R$ 1,3 mi | BM COMERCIO E SERVICOS LTDA | R$ 903 mil a R$ 2,1 mi | R$ 7,93 | 0,8× |
| Itabaiana | 2.465 | R$ 903 mil | R$ 769 mil | — | 5,8 (2025, abaixo do Brasil) | formação e acompanhamento R$ 26 mil; programa pedagógico (projetos, kits) R$ 24 mil; plataforma e conteúdo digital R$ 16 mil | empresa individual | R$ 270 mil a R$ 637 mil | R$ 26,49 | 2,6× |
| Pedras de Fogo | 6.058 | R$ 929 mil | R$ 741 mil | — | 5,9 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 664 mil a R$ 1,6 mi | R$ 10,78 | 1,1× |
| Jacaraú | 2.941 | R$ 743 mil | R$ 729 mil | sim | 5,7 (2025, abaixo do Brasil) | software de gestão escolar R$ 36 mil | — | R$ 322 mil a R$ 760 mil | R$ 22,21 | 1,9× |
| Nova Olinda | 1.202 | R$ 440 mil | R$ 983 mil | — | 6,0 (2025, abaixo do Brasil) | software de gestão escolar R$ 317 mil; formação e acompanhamento R$ 155 mil; material didático e sistema de ensino R$ 55 mil | empresa individual | R$ 132 mil a R$ 311 mil | R$ 54,33 | 4,6× |
| Natuba | 2.100 | R$ 770 mil | R$ 634 mil | — | 5,3 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 712 mil | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | R$ 230 mil a R$ 543 mil | R$ 31,10 | 2,6× |
| Fagundes | 1.592 | R$ 583 mil | R$ 732 mil | — | 5,4 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 174 mil a R$ 411 mil | R$ 41,02 | 3,2× |
| Itaporanga | 2.062 | R$ 322 mil | R$ 963 mil | — | 5,6 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 3,3 mi; formação e acompanhamento R$ 2,5 mi; avaliação, simulado e questões R$ 1,5 mi | FFX SOLUÇÕES LTDA | R$ 226 mil a R$ 533 mil | R$ 31,67 | 2,4× |
| São Sebastião de Lagoa de Roça | 1.461 | R$ 860 mil | R$ 414 mil | sim | 5,9 (2025, abaixo do Brasil) | material escolar (consumo) R$ 121 mil; formação e acompanhamento R$ 72 mil; software de gestão escolar R$ 43 mil | SERVICO NACIONAL DE APRENDIZAGEM INDUSTRIAL SENAI | R$ 160 mil a R$ 378 mil | R$ 44,70 | 3,4× |
| Lucena | 2.486 | R$ 387 mil | R$ 821 mil | — | 5,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 272 mil a R$ 642 mil | R$ 26,27 | 1,9× |
| São Vicente do Seridó | 1.929 | R$ 881 mil | R$ 324 mil | sim | 5,7 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 122 mil; formação e acompanhamento R$ 48 mil | CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | R$ 211 mil a R$ 499 mil | R$ 33,86 | 2,4× |
| Alcantil | 1.127 | R$ 413 mil | R$ 742 mil | — | 5,9 (2025, abaixo do Brasil) | formação e acompanhamento R$ 896 mil; material didático e sistema de ensino R$ 850 mil; robótica e equipamento R$ 238 mil | BRITANICA EDUCACIONAL BRASIL LTDA | R$ 124 mil a R$ 291 mil | R$ 57,95 | 4,0× |
| São José do Bonfim | 543 | R$ 0,00 | R$ 1,1 mi | — | 6,3 (2025, acima do Brasil) | nada no PNCP | — | R$ 60 mil a R$ 140 mil | R$ 120,28 | 8,1× |
| Itatuba | 1.702 | R$ 114 mil | R$ 1,0 mi | — | 5,3 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 1,9 mi; avaliação, simulado e questões R$ 139 mil; formação e acompanhamento R$ 44 mil | GOMES&SILVA ASSESSORIA E COMERCIO DE LIVROS LTDA | R$ 187 mil a R$ 440 mil | R$ 38,37 | 2,6× |
| Santana dos Garrotes | 1.021 | R$ 200 mil | R$ 940 mil | — | 5,2 (2025, abaixo do Brasil) | formação e acompanhamento R$ 64 mil; plataforma e conteúdo digital R$ 50 mil | empresa individual | R$ 112 mil a R$ 264 mil | R$ 63,97 | 4,3× |
| Pedro Régis | 1.073 | R$ 59 mil | R$ 1,1 mi | — | 5,4 (2025, abaixo do Brasil) | material escolar (consumo) R$ 85 mil | — | R$ 118 mil a R$ 277 mil | R$ 60,87 | 4,1× |
| São Mamede | 1.040 | R$ 381 mil | R$ 729 mil | — | 6,5 (2025, acima do Brasil) | nada no PNCP | — | R$ 114 mil a R$ 269 mil | R$ 62,80 | 4,1× |
| Boqueirão | 2.386 | R$ 136 mil | R$ 974 mil | — | 6,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 262 mil a R$ 617 mil | R$ 27,37 | 1,8× |
| Juazeirinho | 3.130 | R$ 464 mil | R$ 632 mil | — | 5,3 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 136 mil | ABC CULTURAL EDITORA LTDA | R$ 343 mil a R$ 809 mil | R$ 20,87 | 1,4× |
| Araruna | 3.103 | R$ 261 mil | R$ 806 mil | — | 5,5 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 340 mil a R$ 802 mil | R$ 21,05 | 1,3× |
| Pirpirituba | 1.347 | R$ 95 mil | R$ 962 mil | — | 5,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 148 mil a R$ 348 mil | R$ 48,49 | 3,0× |
| Caaporã | 3.989 | R$ 0,00 | R$ 1,0 mi | — | 4,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 437 mil a R$ 1,0 mi | R$ 16,37 | 1,0× |
| São José do Brejo do Cruz | 562 | R$ 206 mil | R$ 821 mil | — | 4,7 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 62 mil a R$ 145 mil | R$ 116,21 | 7,1× |
| Massaranduba | 2.000 | R$ 286 mil | R$ 733 mil | — | 5,2 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 219 mil a R$ 517 mil | R$ 32,66 | 2,0× |
| Cuitegi | 1.254 | R$ 0,00 | R$ 991 mil | — | 5,1 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 137 mil a R$ 324 mil | R$ 52,08 | 3,1× |
| Areia de Baraúnas | 329 | R$ 9 mil | R$ 978 mil | — | 5,5 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 36 mil a R$ 85 mil | R$ 198,51 | 11,6× |
| Serra da Raiz | 678 | R$ 20 mil | R$ 962 mil | — | 6,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 74 mil a R$ 175 mil | R$ 96,33 | 5,6× |
| Aparecida | 1.271 | R$ 748 mil | R$ 221 mil | sim | 6,4 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 2,2 mi; software de gestão escolar R$ 2,0 mi; material didático e sistema de ensino R$ 1,2 mi | CIP SOLUCOES LTDA | R$ 139 mil a R$ 328 mil | R$ 51,38 | 3,0× |
| Esperança | 5.614 | R$ 959 mil | R$ 2 mil | — | 6,4 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 3,6 mi; material didático e sistema de ensino R$ 3,5 mi; software de gestão escolar R$ 723 mil | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | R$ 615 mil a R$ 1,5 mi | R$ 11,63 | 0,7× |
| Juripiranga | 1.918 | R$ 362 mil | R$ 593 mil | — | 5,9 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 1,5 mi | CENTRO DE FORMAÇÃO E CAPACITAÇÃO DE PROFISSIONAIS EM EDUCAÇÃO LTDA | R$ 210 mil a R$ 496 mil | R$ 34,05 | 1,9× |
| Soledade | 2.470 | R$ 189 mil | R$ 747 mil | — | 5,9 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 309 mil; formação e acompanhamento R$ 275 mil; avaliação, simulado e questões R$ 200 mil | empresa individual | R$ 271 mil a R$ 638 mil | R$ 26,44 | 1,5× |
| Caldas Brandão | 1.124 | R$ 0,00 | R$ 935 mil | — | 6,1 (2025, na média do Brasil) | material didático e sistema de ensino R$ 354 mil | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI | R$ 123 mil a R$ 290 mil | R$ 58,10 | 3,2× |
| Cruz do Espírito Santo | 2.826 | R$ 351 mil | R$ 569 mil | — | 4,4 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 310 mil a R$ 730 mil | R$ 23,11 | 1,3× |
| Gurinhém | 3.127 | R$ 0,00 | R$ 909 mil | — | 4,5 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 800 mil | FOCO PROJETOS EDUCACIONAIS E COMÉRCIO VAREJISTA DE MOVEIS LTDA | R$ 343 mil a R$ 808 mil | R$ 20,89 | 1,1× |
| Santo André | 410 | R$ 28 mil | R$ 873 mil | — | 5,4 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 45 mil a R$ 106 mil | R$ 159,29 | 8,5× |
| São José dos Ramos | 1.549 | R$ 0,00 | R$ 900 mil | — | 6,0 (2025, abaixo do Brasil) | software de gestão escolar R$ 1,7 mi | — | R$ 170 mil a R$ 400 mil | R$ 42,16 | 2,2× |
| Piancó | 1.318 | R$ 76 mil | R$ 820 mil | — | 5,1 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 1,4 mi; material didático e sistema de ensino R$ 310 mil | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI | R$ 144 mil a R$ 341 mil | R$ 49,55 | 2,6× |
| Alhandra | 3.755 | R$ 0,00 | R$ 893 mil | — | 5,2 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 1,8 mi; plataforma e conteúdo digital R$ 1,6 mi; programa pedagógico (projetos, kits) R$ 1,1 mi | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS LTDA | R$ 412 mil a R$ 970 mil | R$ 17,39 | 0,9× |
| Parari | 225 | R$ 0,00 | R$ 885 mil | — | 6,8 (2025, acima do Brasil) | nada no PNCP | — | R$ 25 mil a R$ 58 mil | R$ 290,27 | 15,2× |
| Riachão do Bacamarte | 1.322 | R$ 228 mil | R$ 645 mil | — | 5,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 145 mil a R$ 342 mil | R$ 49,40 | 2,6× |
| Sobrado | 1.697 | R$ 286 mil | R$ 580 mil | — | 6,4 (2025, acima do Brasil) | material didático e sistema de ensino R$ 250 mil | empresa individual | R$ 186 mil a R$ 439 mil | R$ 38,49 | 2,0× |
| Bananeiras | 3.551 | R$ 395 mil | R$ 470 mil | — | 6,1 (2025, na média do Brasil) | nada no PNCP | — | R$ 389 mil a R$ 918 mil | R$ 18,39 | 0,9× |
| Cachoeira dos Índios | 1.426 | R$ 174 mil | R$ 678 mil | — | 5,5 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 198 mil; material escolar (consumo) R$ 100 mil; software de gestão escolar R$ 60 mil | AIR88 COMERCIO E SERVICOS DE LIVROS E EDUCACAO LTDA | R$ 156 mil a R$ 369 mil | R$ 45,80 | 2,3× |
| Santa Inês | 405 | R$ 89 mil | R$ 757 mil | sim | 5,2 (2025, abaixo do Brasil) | formação e acompanhamento R$ 130 mil | MECA REALIZACOES LTDA | R$ 44 mil a R$ 105 mil | R$ 161,26 | 8,1× |
| Cacimbas | 1.749 | R$ 0,00 | R$ 835 mil | — | 5,3 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 857 mil; material escolar (consumo) R$ 49 mil | EFATA SOLUCOES LTDA | R$ 192 mil a R$ 452 mil | R$ 37,34 | 1,8× |
| Mato Grosso | 805 | R$ 0,00 | R$ 824 mil | — | 6,6 (2025, acima do Brasil) | material didático e sistema de ensino R$ 148 mil; software de gestão escolar R$ 135 mil; programa pedagógico (projetos, kits) R$ 124 mil | empresa individual | R$ 88 mil a R$ 208 mil | R$ 81,13 | 4,0× |
| Barra de Santa Rosa | 2.252 | R$ 139 mil | R$ 671 mil | — | 6,0 (2025, abaixo do Brasil) | software de gestão escolar R$ 38 mil | — | R$ 247 mil a R$ 582 mil | R$ 29,00 | 1,4× |
| Bom Jesus | 721 | R$ 264 mil | R$ 539 mil | — | 6,1 (2025, na média do Brasil) | programa pedagógico (projetos, kits) R$ 62 mil; formação e acompanhamento R$ 60 mil; avaliação, simulado e questões R$ 34 mil | empresa individual | R$ 79 mil a R$ 186 mil | R$ 90,58 | 4,3× |
| Santa Cecília | 1.378 | R$ 0,00 | R$ 796 mil | — | 6,0 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 318 mil; formação e acompanhamento R$ 56 mil | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS LTDA | R$ 151 mil a R$ 356 mil | R$ 47,39 | 2,2× |
| Remígio | 2.875 | R$ 389 mil | R$ 397 mil | — | 5,7 (2025, abaixo do Brasil) | avaliação, simulado e questões R$ 1,6 mi | EDITORA E DISTRIBUIDORA DIVERTOTECA LTDA | R$ 315 mil a R$ 743 mil | R$ 22,72 | 1,1× |
| Juarez Távora | 1.327 | R$ 0,00 | R$ 784 mil | — | 6,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 145 mil a R$ 343 mil | R$ 49,22 | 2,3× |

## 7. Leituras para a conversa 💡

Hipóteses a partir dos fatos acima, para discutir; não são dado.

- **Argumento por tipo de rede**:
  - *Perdeu VAAR pela condição III (desigualdade)*: o problema é aprendizagem medida no Saeb, com recorte por raça e nível socioeconômico. Oferta: diagnóstico com o banco de questões na plataforma + trilha para os alunos que ficaram para trás + formação do professor em cima do resultado.
  - *Perdeu pela condição II (participação no Saeb)*: problema de mobilização e de rotina de prova; simulado periódico na plataforma ajuda a criar a rotina. Condição I (diretor) e V (BNCC) são de gestão e lei: o EduTrilha não resolve sozinho.
  - *Abaixo da média no ICMS*: o índice educacional do estado puxa o resultado de aprendizagem; cada passo tem valor em reais por ano (seção 5b). O argumento é "a solução se paga com um passo".
  - *Já compra material ou sistema de ensino de um concorrente*: não disputar o livro; oferecer o acompanhamento que mede se o material chega à sala (diagnóstico, questões, formação), que o pacote fechado não mostra.
- **Como entrar** (caminhos da seção 6): 68% do dinheiro passa por pregão (dos quais 33% do total por ata de registro de preço ou adesão a ata de outro ente, como consórcio ou associação de municípios, inclusive de fora do estado) e 32% sem disputa. Sem disputa por tipo: formação 48%, material didático 39%, avaliação 14%, plataforma 13%. Caminhos: (1) rede pequena, proposta abaixo do teto da dispensa; (2) formação e acompanhamento por inexigibilidade, com atestados de resultado; (3) ata de registro de preço numa rede âncora ou num consórcio, que as outras aderem: é como os concorrentes se espalham.
- **Posicionamento**: com formação, material didático e banco de questões, o EduTrilha fica parecido com os pacotes no formato; a diferença está nos recursos que eles não têm: tutor para o professor, dados da própria rede (VAAR, ICMS, Ideb, finanças) no Observatório, e acompanhamento com resultado medido. Vender a parte medida separada do material evita o "pacote fechado" que a rede não consegue avaliar.
- **Preço**: os números da seção 6 são o que o mercado paga hoje, não o preço do EduTrilha. Decisão da equipe.

## Anexo: ficha curta de cada rede

VAAR: ✓ recebeu (ou, em 2027, habilitada), · sem, na ordem 2023 2024 2025 2026 2027.

| Rede | Matrículas | Compras 2023 | Compras 2024 | Compras 2025 | Compras 2026 | Principal fornecedor | VAAR 23–27 | VAAR perdido/ano (est.) | ICMS até a média/ano | Ideb anos iniciais | Faixa de preço/ano (mercado) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Aguiar | 1.137 | — | — | — | — | — | ✓·✓·✓ | R$ 200 mil | R$ 0,00 | 6,6 (2025) | R$ 125 mil a R$ 294 mil |
| Alagoa Grande | 4.011 | — | — | R$ 3,1 mi | R$ 1,2 mi | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ····✓ | R$ 1,5 mi | R$ 973 mil | 5,4 (2025) | R$ 440 mil a R$ 1,0 mi |
| Alagoa Nova | 3.448 | — | R$ 158 mil | R$ 274 mil | R$ 719 mil | SOMNUS CURSOS E CONSULTORIA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,9 (2025) | R$ 378 mil a R$ 891 mil |
| Alagoinha | 2.102 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 457 mil | 5,5 (2025) | R$ 230 mil a R$ 543 mil |
| Alcantil | 1.127 | — | R$ 1,2 mi | R$ 765 mil | R$ 578 mil | BRITANICA EDUCACIONAL BRASIL LTDA | ····✓ | R$ 413 mil | R$ 742 mil | 5,9 (2025) | R$ 124 mil a R$ 291 mil |
| Algodão de Jandaíra | 598 | — | — | R$ 86 mil | — | EXIMIA CONSULTORIA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 639 mil | 5,4 (2025) | R$ 66 mil a R$ 155 mil |
| Alhandra | 3.755 | — | R$ 865 mil | R$ 3,3 mi | R$ 275 mil | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 893 mil | 5,2 (2025) | R$ 412 mil a R$ 970 mil |
| Amparo | 420 | — | R$ 31 mil | R$ 90 mil | R$ 70 mil | EDITORA E DISTRIBUIDORA DIVERTOTECA LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,7 (2023) | R$ 46 mil a R$ 109 mil |
| Aparecida | 1.271 | — | R$ 75 mil | R$ 2,6 mi | R$ 2,9 mi | CIP SOLUCOES LTDA | ····· | R$ 748 mil | R$ 221 mil | 6,4 (2025) | R$ 139 mil a R$ 328 mil |
| Arara | 1.552 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 684 mil | 5,5 (2025) | R$ 170 mil a R$ 401 mil |
| Araruna | 3.103 | — | — | — | — | — | ✓···✓ | R$ 261 mil | R$ 806 mil | 5,5 (2025) | R$ 340 mil a R$ 802 mil |
| Araçagi | 2.895 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 182 mil | 5,0 (2025) | R$ 317 mil a R$ 748 mil |
| Areia | 3.527 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,2 (2025) | R$ 387 mil a R$ 911 mil |
| Areia de Baraúnas | 329 | — | — | — | — | — | ✓··✓✓ | R$ 9 mil | R$ 978 mil | 5,5 (2025) | R$ 36 mil a R$ 85 mil |
| Areial | 1.564 | R$ 25 mil | R$ 58 mil | — | — | — | ····✓ | R$ 573 mil | R$ 0,00 | 6,6 (2025) | R$ 171 mil a R$ 404 mil |
| Aroeiras | 3.189 | — | R$ 23 mil | — | R$ 4,5 mi | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,6 (2025) | R$ 350 mil a R$ 824 mil |
| Assunção | 947 | — | R$ 20 mil | R$ 24 mil | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,3 (2025) | R$ 104 mil a R$ 245 mil |
| Bananeiras | 3.551 | — | — | — | — | — | ✓✓··✓ | R$ 395 mil | R$ 470 mil | 6,1 (2025) | R$ 389 mil a R$ 918 mil |
| Baraúna | 991 | — | — | R$ 1,8 mi | R$ 613 mil | CIP SOLUCOES LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,5 (2025) | R$ 109 mil a R$ 256 mil |
| Barra de Santa Rosa | 2.252 | — | R$ 38 mil | — | — | — | ✓✓··✓ | R$ 139 mil | R$ 671 mil | 6,0 (2025) | R$ 247 mil a R$ 582 mil |
| Barra de Santana | 1.321 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 576 mil | 6,6 (2025) | R$ 145 mil a R$ 341 mil |
| Barra de São Miguel | 1.840 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,0 (2025) | R$ 202 mil a R$ 476 mil |
| Bayeux | 7.709 | — | — | — | R$ 2,1 mi | DELTA ELETROMOVEIS LTDA | ····✓ | R$ 2,8 mi | R$ 1,0 mi | 5,0 (2025) | R$ 845 mil a R$ 2,0 mi |
| Baía da Traição | 2.090 | — | — | R$ 2,0 mi | R$ 4,2 mi | CRIATIVAEDU LTDA | ····· | R$ 1,2 mi | R$ 897 mil | 5,5 (2025) | R$ 229 mil a R$ 540 mil |
| Belém | 1.890 | — | R$ 98 mil | R$ 75 mil | — | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 769 mil | 5,7 (2025) | R$ 207 mil a R$ 488 mil |
| Belém do Brejo do Cruz | 1.217 | — | — | — | — | — | ····✓ | R$ 446 mil | R$ 309 mil | 5,9 (2025) | R$ 133 mil a R$ 315 mil |
| Bernardino Batista | 1.292 | — | R$ 1,6 mi | R$ 2,5 mi | R$ 65 mil | CIP SOLUCOES LTDA | ✓✓··✓ | R$ 166 mil | R$ 0,00 | 7,2 (2025) | R$ 142 mil a R$ 334 mil |
| Boa Ventura | 729 | — | — | R$ 318 mil | R$ 51 mil | empresa individual | ✓·✓✓✓ | R$ 0,00 | R$ 650 mil | 4,9 (2025) | R$ 80 mil a R$ 188 mil |
| Boa Vista | 1.258 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,9 (2025) | R$ 138 mil a R$ 325 mil |
| Bom Jesus | 721 | — | — | R$ 60 mil | R$ 96 mil | empresa individual | ····✓ | R$ 264 mil | R$ 539 mil | 6,1 (2025) | R$ 79 mil a R$ 186 mil |
| Bom Sucesso | 670 | — | — | — | R$ 47 mil | — | ✓✓··✓ | R$ 138 mil | R$ 107 mil | 5,8 (2025) | R$ 73 mil a R$ 173 mil |
| Bonito de Santa Fé | 1.762 | — | — | R$ 2,2 mi | — | GEMINI SOLUCOES PEDAGOGICAS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 365 mil | 5,7 (2025) | R$ 193 mil a R$ 455 mil |
| Boqueirão | 2.386 | — | — | — | — | — | ✓✓··✓ | R$ 136 mil | R$ 974 mil | 6,0 (2025) | R$ 262 mil a R$ 617 mil |
| Borborema | 720 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 4,1 (2025) | R$ 79 mil a R$ 186 mil |
| Brejo do Cruz | 2.916 | — | R$ 1,1 mi | R$ 385 mil | R$ 296 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 255 mil | 6,4 (2025) | R$ 320 mil a R$ 754 mil |
| Brejo dos Santos | 830 | — | — | — | — | — | ✓✓·✓✓ | R$ 30 mil | R$ 297 mil | 5,2 (2025) | R$ 91 mil a R$ 214 mil |
| Caaporã | 3.989 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 1,0 mi | 4,6 (2025) | R$ 437 mil a R$ 1,0 mi |
| Cabaceiras | 1.281 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 8,5 (2025) | R$ 140 mil a R$ 331 mil |
| Cabedelo | 7.747 | — | R$ 987 mil | R$ 462 mil | R$ 79 mil | RAMOS BRASIL DISTRIBUIDORA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 422 mil | 6,6 (2025) | R$ 849 mil a R$ 2,0 mi |
| Cachoeira dos Índios | 1.426 | — | — | R$ 62 mil | R$ 295 mil | AIR88 COMERCIO E SERVICOS DE LIVROS E EDUCACAO LTDA | ✓✓··✓ | R$ 174 mil | R$ 678 mil | 5,5 (2025) | R$ 156 mil a R$ 369 mil |
| Cacimba de Areia | 555 | — | — | — | — | — | ·✓✓✓· | R$ 65 mil | R$ 0,00 | 5,8 (2025) | R$ 61 mil a R$ 143 mil |
| Cacimba de Dentro | 2.324 | — | — | R$ 96 mil | — | FUTURA CONSULTORIA E SERVIÇOS EIRELI - ME | ✓··✓✓ | R$ 39 mil | R$ 0,00 | 5,7 (2025) | R$ 255 mil a R$ 601 mil |
| Cacimbas | 1.749 | — | — | R$ 906 mil | — | EFATA SOLUCOES LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 835 mil | 5,3 (2025) | R$ 192 mil a R$ 452 mil |
| Caiçara | 1.178 | — | — | R$ 222 mil | — | ASSOCIACAO DE CUIDADOS MULTIPROFISSIONAIS DE SAUDE | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,2 (2025) | R$ 129 mil a R$ 304 mil |
| Cajazeiras | 8.238 | — | R$ 600 mil | R$ 10,1 mi | R$ 57 mil | BM COMERCIO E SERVICOS LTDA | ✓✓··✓ | R$ 1,3 mi | R$ 390 mil | 6,3 (2025) | R$ 903 mil a R$ 2,1 mi |
| Cajazeirinhas | 528 | — | — | — | — | — | ·✓··✓ | R$ 32 mil | R$ 0,00 | 6,6 (2025) | R$ 58 mil a R$ 136 mil |
| Caldas Brandão | 1.124 | — | — | R$ 354 mil | — | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI | ·✓✓✓✓ | R$ 0,00 | R$ 935 mil | 6,1 (2025) | R$ 123 mil a R$ 290 mil |
| Camalaú | 1.185 | — | R$ 55 mil | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 215 mil | 5,9 (2025) | R$ 130 mil a R$ 306 mil |
| Campina Grande | 36.050 | — | R$ 133 mil | R$ 274 mil | R$ 194 mil | ALEA COMERCIAL LTDA | ·✓··✓ | R$ 5,9 mi | R$ 634 mil | 6,0 (2025) | R$ 4,0 mi a R$ 9,3 mi |
| Capim | 1.321 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 97 mil | 6,3 (2025) | R$ 145 mil a R$ 341 mil |
| Caraúbas | 688 | — | — | R$ 129 mil | R$ 90 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,7 (2025) | R$ 75 mil a R$ 178 mil |
| Carrapateira | 677 | — | R$ 1,2 mi | — | — | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,1 (2025) | R$ 74 mil a R$ 175 mil |
| Casserengue | 1.229 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 124 mil | 6,4 (2025) | R$ 135 mil a R$ 318 mil |
| Catingueira | 819 | — | — | — | R$ 330 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,2 (2025) | R$ 90 mil a R$ 212 mil |
| Catolé do Rocha | 3.524 | — | R$ 5,5 mi | R$ 12,9 mi | R$ 7,0 mi | ATTIVA DISTRIBUIDORA DE LIVROS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 708 mil | 5,7 (2025) | R$ 386 mil a R$ 911 mil |
| Caturité | 1.037 | — | — | — | — | — | ✓✓··✓ | R$ 182 mil | R$ 0,00 | 6,7 (2025) | R$ 114 mil a R$ 268 mil |
| Conceição | 2.737 | R$ 876 mil | — | — | R$ 635 mil | FIXAR EDITORA LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,4 (2025) | R$ 300 mil a R$ 707 mil |
| Condado | 934 | — | R$ 24 mil | R$ 38 mil | — | FREIRE DE ANDRADE SERVICOS LTDA | ✓✓··✓ | R$ 152 mil | R$ 575 mil | 5,1 (2025) | R$ 102 mil a R$ 241 mil |
| Conde | 6.240 | — | R$ 102 mil | R$ 1,7 mi | R$ 490 mil | ARRECIFES INDUSTRIA E COMERCIO LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,4 (2025) | R$ 684 mil a R$ 1,6 mi |
| Congo | 898 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 94 mil | 7,7 (2025) | R$ 98 mil a R$ 232 mil |
| Coremas | 1.763 | — | — | — | R$ 246 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 496 mil | 5,6 (2025) | R$ 193 mil a R$ 456 mil |
| Coxixola | 274 | — | — | — | — | — | ····· | R$ 161 mil | R$ 0,00 | 7,6 (2025) | R$ 30 mil a R$ 71 mil |
| Cruz do Espírito Santo | 2.826 | — | — | — | — | — | ✓✓··✓ | R$ 351 mil | R$ 569 mil | 4,4 (2025) | R$ 310 mil a R$ 730 mil |
| Cubati | 1.698 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,4 (2025) | R$ 186 mil a R$ 439 mil |
| Cuitegi | 1.254 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 991 mil | 5,1 (2025) | R$ 137 mil a R$ 324 mil |
| Cuité | 2.739 | — | R$ 1,5 mi | R$ 3,6 mi | R$ 1,3 mi | CIP SOLUCOES LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 183 mil | 7,2 (2025) | R$ 300 mil a R$ 708 mil |
| Cuité de Mamanguape | 1.519 | — | — | — | — | — | ····✓ | R$ 557 mil | R$ 1,3 mi | 5,5 (2025) | R$ 166 mil a R$ 393 mil |
| Curral Velho | 487 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 464 mil | 6,7 (2025) | R$ 53 mil a R$ 126 mil |
| Curral de Cima | 1.152 | — | — | R$ 1,3 mi | — | ABC CULTURAL EDITORA LTDA | ··✓✓✓ | R$ 0,00 | R$ 298 mil | 5,5 (2025) | R$ 126 mil a R$ 298 mil |
| Damião | 1.008 | — | — | R$ 115 mil | R$ 119 mil | EDITORA LUNNA LTDA. | ··✓✓· | R$ 238 mil | R$ 457 mil | 6,0 (2025) | R$ 110 mil a R$ 260 mil |
| Desterro | 1.211 | — | — | — | — | — | ✓·✓✓✓ | R$ 0,00 | R$ 715 mil | 5,3 (2025) | R$ 133 mil a R$ 313 mil |
| Diamante | 787 | — | — | R$ 540 mil | — | EXIMIA CONSULTORIA LTDA | ✓·✓✓✓ | R$ 0,00 | R$ 676 mil | 5,3 (2025) | R$ 86 mil a R$ 203 mil |
| Dona Inês | 1.785 | R$ 64 mil | R$ 751 mil | R$ 963 mil | R$ 655 mil | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS LTDA | ✓✓··✓ | R$ 278 mil | R$ 0,00 | 6,7 (2025) | R$ 196 mil a R$ 461 mil |
| Duas Estradas | 606 | — | — | — | R$ 16 mil | CONSULTORIA FOCO E SOLUCOES EDUCACIONAIS LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 679 mil | 6,0 (2025) | R$ 66 mil a R$ 157 mil |
| Emas | 581 | — | — | — | R$ 134 mil | empresa individual | ·✓··✓ | R$ 33 mil | R$ 131 mil | 6,4 (2025) | R$ 64 mil a R$ 150 mil |
| Esperança | 5.614 | — | R$ 503 mil | R$ 1,9 mi | R$ 6,1 mi | PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | ✓✓··✓ | R$ 959 mil | R$ 2 mil | 6,4 (2025) | R$ 615 mil a R$ 1,5 mi |
| Fagundes | 1.592 | — | — | — | — | — | ····✓ | R$ 583 mil | R$ 732 mil | 5,4 (2025) | R$ 174 mil a R$ 411 mil |
| Frei Martinho | 441 | — | — | — | — | — | ✓✓··✓ | R$ 57 mil | R$ 372 mil | 6,0 (2025) | R$ 48 mil a R$ 114 mil |
| Gado Bravo | 1.970 | — | R$ 250 mil | — | R$ 1,1 mi | IMEDIATA LABEL LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,5 (2025) | R$ 216 mil a R$ 509 mil |
| Guarabira | 6.528 | — | R$ 662 mil | R$ 1,6 mi | R$ 139 mil | FUTURA CONSULTORIA E SERVICOS EIRELI | ✓✓✓✓✓ | R$ 0,00 | R$ 555 mil | 5,9 (2025) | R$ 716 mil a R$ 1,7 mi |
| Gurinhém | 3.127 | — | — | — | R$ 800 mil | FOCO PROJETOS EDUCACIONAIS E COMÉRCIO VAREJISTA DE MOVEIS LTDA | ··✓✓✓ | R$ 0,00 | R$ 909 mil | 4,5 (2025) | R$ 343 mil a R$ 808 mil |
| Gurjão | 681 | — | — | — | R$ 142 mil | EDITORA AVANTE COMERCIO DE LIVROS E SERVICOS EDITORIAIS LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,6 (2025) | R$ 75 mil a R$ 176 mil |
| Ibiara | 792 | — | — | — | — | — | ✓✓✓✓· | R$ 88 mil | R$ 399 mil | 5,7 (2025) | R$ 87 mil a R$ 205 mil |
| Igaracy | 817 | — | — | — | R$ 384 mil | MCLS COMERCIO DE LIVROS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,6 (2025) | R$ 90 mil a R$ 211 mil |
| Imaculada | 1.675 | — | R$ 396 mil | R$ 695 mil | — | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ✓✓·✓· | R$ 280 mil | R$ 265 mil | 4,9 (2025) | R$ 184 mil a R$ 433 mil |
| Ingá | 2.691 | — | R$ 2,0 mi | R$ 426 mil | — | FUNDACAO DE APOIO CIENTIFICO E TECNOLOGICO DO TOCANTINS | ·✓✓✓✓ | R$ 0,00 | R$ 626 mil | 5,4 (2025) | R$ 295 mil a R$ 695 mil |
| Itabaiana | 2.465 | — | R$ 40 mil | R$ 26 mil | — | empresa individual | ····✓ | R$ 903 mil | R$ 769 mil | 5,8 (2025) | R$ 270 mil a R$ 637 mil |
| Itaporanga | 2.062 | — | R$ 4,5 mi | R$ 2,9 mi | — | FFX SOLUÇÕES LTDA | ✓✓··✓ | R$ 322 mil | R$ 963 mil | 5,6 (2025) | R$ 226 mil a R$ 533 mil |
| Itapororoca | 3.611 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,0 (2025) | R$ 396 mil a R$ 933 mil |
| Itatuba | 1.702 | R$ 27 mil | R$ 16 mil | R$ 346 mil | R$ 1,8 mi | GOMES&SILVA ASSESSORIA E COMERCIO DE LIVROS LTDA | ✓✓✓·✓ | R$ 114 mil | R$ 1,0 mi | 5,3 (2025) | R$ 187 mil a R$ 440 mil |
| Jacaraú | 2.941 | R$ 107 mil | R$ 36 mil | — | — | — | ✓✓··· | R$ 743 mil | R$ 729 mil | 5,7 (2025) | R$ 322 mil a R$ 760 mil |
| Jericó | 1.292 | — | R$ 164 mil | R$ 1,7 mi | R$ 32 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 697 mil | 6,3 (2025) | R$ 142 mil a R$ 334 mil |
| Joca Claudino | 1.023 | — | — | R$ 60 mil | R$ 761 mil | EDITORA E GRAFICA NAESCOLA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,9 (2025) | R$ 112 mil a R$ 264 mil |
| João Pessoa | 76.947 | — | R$ 2,0 mi | R$ 10,6 mi | — | empresa individual | ✓✓··✓ | R$ 12,2 mi | R$ 463 mil | 5,7 (2025) | R$ 8,4 mi a R$ 19,9 mi |
| Juarez Távora | 1.327 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 784 mil | 6,0 (2025) | R$ 145 mil a R$ 343 mil |
| Juazeirinho | 3.130 | — | — | R$ 110 mil | R$ 26 mil | ABC CULTURAL EDITORA LTDA | ✓✓··✓ | R$ 464 mil | R$ 632 mil | 5,3 (2025) | R$ 343 mil a R$ 809 mil |
| Junco do Seridó | 1.055 | — | — | — | — | — | ✓✓✓✓· | R$ 245 mil | R$ 0,00 | 5,1 (2025) | R$ 116 mil a R$ 273 mil |
| Juripiranga | 1.918 | R$ 755 mil | R$ 1,2 mi | R$ 338 mil | — | CENTRO DE FORMAÇÃO E CAPACITAÇÃO DE PROFISSIONAIS EM EDUCAÇÃO LTDA | ✓✓··✓ | R$ 362 mil | R$ 593 mil | 5,9 (2025) | R$ 210 mil a R$ 496 mil |
| Juru | 1.503 | — | R$ 37 mil | R$ 393 mil | R$ 538 mil | FUTURA CONSULTORIA E SERVICOS EIRELI  - ME | ··✓✓✓ | R$ 0,00 | R$ 18 mil | 6,5 (2025) | R$ 165 mil a R$ 388 mil |
| Lagoa | 666 | — | — | — | R$ 37 mil | EDITORA E GRAFICA NAESCOLA LTDA | ··✓✓✓ | R$ 0,00 | R$ 532 mil | 5,7 (2025) | R$ 73 mil a R$ 172 mil |
| Lagoa Seca | 4.319 | — | — | R$ 136 mil | R$ 878 mil | CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | ··✓✓✓ | R$ 0,00 | R$ 344 mil | 6,0 (2025) | R$ 473 mil a R$ 1,1 mi |
| Lagoa de Dentro | 1.775 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 586 mil | 5,1 (2025) | R$ 195 mil a R$ 459 mil |
| Lastro | 592 | — | R$ 1,4 mi | R$ 267 mil | R$ 30 mil | CIP SOLUCOES LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,7 (2025) | R$ 65 mil a R$ 153 mil |
| Livramento | 1.291 | — | — | — | — | — | ····✓ | R$ 473 mil | R$ 105 mil | 6,0 (2025) | R$ 142 mil a R$ 334 mil |
| Logradouro | 815 | — | — | — | — | — | ····✓ | R$ 299 mil | R$ 0,00 | 5,6 (2025) | R$ 89 mil a R$ 211 mil |
| Lucena | 2.486 | — | — | — | — | — | ✓✓··✓ | R$ 387 mil | R$ 821 mil | 5,0 (2025) | R$ 272 mil a R$ 642 mil |
| Malta | 1.123 | — | R$ 341 mil | R$ 197 mil | — | MASTER BRINK BRINQUEDOS EDUCATIVOS LTDA | ····✓ | R$ 412 mil | R$ 227 mil | 5,9 (2025) | R$ 123 mil a R$ 290 mil |
| Mamanguape | 5.505 | — | R$ 2,0 mi | R$ 2,3 mi | — | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,0 (2025) | R$ 603 mil a R$ 1,4 mi |
| Manaíra | 1.643 | — | R$ 638 mil | — | R$ 180 mil | SOUZA & FANAIA COMERCIO DE LIVROS E SERVICOS EDITORIAIS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,3 (2025) | R$ 180 mil a R$ 425 mil |
| Marcação | 1.655 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 439 mil | 4,1 (2025) | R$ 181 mil a R$ 428 mil |
| Mari | 3.629 | — | R$ 3,6 mi | R$ 5,7 mi | — | GOMES&SILVA ASSESSORIA E COMERCIO DE LIVROS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 194 mil | 5,2 (2025) | R$ 398 mil a R$ 938 mil |
| Marizópolis | 1.406 | — | R$ 60 mil | R$ 58 mil | — | INSTITUTO TECNOLOGICO E PROFISSIONALIZANTE INTEGRIS LTDA | ✓✓✓✓· | R$ 319 mil | R$ 0,00 | 5,7 (2025) | R$ 154 mil a R$ 363 mil |
| Massaranduba | 2.000 | — | — | — | — | — | ✓✓··✓ | R$ 286 mil | R$ 733 mil | 5,2 (2025) | R$ 219 mil a R$ 517 mil |
| Mataraca | 2.266 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,4 (2025) | R$ 248 mil a R$ 586 mil |
| Matinhas | 918 | — | — | — | — | — | ✓··✓✓ | R$ 25 mil | R$ 0,00 | 6,1 (2025) | R$ 101 mil a R$ 237 mil |
| Mato Grosso | 805 | — | R$ 50 mil | R$ 319 mil | R$ 38 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 824 mil | 6,6 (2025) | R$ 88 mil a R$ 208 mil |
| Maturéia | 1.286 | — | — | — | R$ 355 mil | EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 164 mil | 6,7 (2025) | R$ 141 mil a R$ 332 mil |
| Mogeiro | 2.668 | — | — | R$ 689 mil | — | EDDAS BRASIL - EDITORA E DISTRIBUIDORA LTDA | ✓✓··✓ | R$ 382 mil | R$ 0,00 | 6,1 (2025) | R$ 292 mil a R$ 689 mil |
| Montadas | 1.255 | — | — | — | — | — | ··✓·✓ | R$ 179 mil | R$ 0,00 | 6,5 (2025) | R$ 138 mil a R$ 324 mil |
| Monte Horebe | 1.117 | R$ 34 mil | R$ 78 mil | — | R$ 162 mil | INNOVA EDUCACAO COMERCIO DE PRODUTOS EDUCACIONAIS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,3 (2025) | R$ 122 mil a R$ 289 mil |
| Monteiro | 5.087 | — | — | R$ 4,6 mi | — | CIP SOLUCOES LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,0 (2025) | R$ 558 mil a R$ 1,3 mi |
| Mulungu | 1.691 | — | — | — | R$ 911 mil | AL DISTRIBUIDORA E COMERCIO DE LIVROS LTDA | ··✓✓✓ | R$ 0,00 | R$ 459 mil | 5,7 (2025) | R$ 185 mil a R$ 437 mil |
| Mãe d'Água | 577 | — | — | R$ 373 mil | R$ 288 mil | GRAFICA E PAPELARIA NOSSA SENHORA DO CARMO LTDA | ··✓✓✓ | R$ 0,00 | R$ 761 mil | 6,4 (2025) | R$ 63 mil a R$ 149 mil |
| Natuba | 2.100 | R$ 49 mil | — | R$ 712 mil | — | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ····✓ | R$ 770 mil | R$ 634 mil | 5,3 (2025) | R$ 230 mil a R$ 543 mil |
| Nazarezinho | 1.068 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 515 mil | 6,2 (2025) | R$ 117 mil a R$ 276 mil |
| Nova Floresta | 1.552 | — | — | R$ 148 mil | R$ 1,5 mi | CAVALCANTE SOUTO ARTIGOS DE PAPELARIA | ·✓··✓ | R$ 87 mil | R$ 0,00 | 5,8 (2025) | R$ 170 mil a R$ 401 mil |
| Nova Olinda | 1.202 | — | R$ 55 mil | R$ 95 mil | R$ 427 mil | empresa individual | ····✓ | R$ 440 mil | R$ 983 mil | 6,0 (2025) | R$ 132 mil a R$ 311 mil |
| Nova Palmeira | 641 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,5 (2025) | R$ 70 mil a R$ 166 mil |
| Olho d'Água | 925 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,3 (2025) | R$ 101 mil a R$ 239 mil |
| Olivedos | 677 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 518 mil | 6,3 (2025) | R$ 74 mil a R$ 175 mil |
| Ouro Velho | 482 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,1 (2025) | R$ 53 mil a R$ 125 mil |
| Parari | 225 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 885 mil | 6,8 (2025) | R$ 25 mil a R$ 58 mil |
| Passagem | 442 | — | — | — | R$ 247 mil | empresa individual | ····✓ | R$ 162 mil | R$ 0,00 | 5,9 (2025) | R$ 48 mil a R$ 114 mil |
| Patos | 11.571 | — | R$ 40 mil | R$ 3,5 mi | R$ 6,8 mi | MICROTECNICA INFORMATICA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 85 mil | 6,8 (2025) | R$ 1,3 mi a R$ 3,0 mi |
| Paulista | 2.553 | — | — | R$ 3,0 mi | R$ 1,0 mi | CIP SOLUCOES LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 353 mil | 6,3 (2025) | R$ 280 mil a R$ 660 mil |
| Pedra Branca | 785 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,0 (2025) | R$ 86 mil a R$ 203 mil |
| Pedra Lavrada | 1.305 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,8 (2025) | R$ 143 mil a R$ 337 mil |
| Pedras de Fogo | 6.058 | — | — | — | — | — | ✓✓··✓ | R$ 929 mil | R$ 741 mil | 5,9 (2025) | R$ 664 mil a R$ 1,6 mi |
| Pedro Régis | 1.073 | — | — | R$ 85 mil | — | — | ·✓··✓ | R$ 59 mil | R$ 1,1 mi | 5,4 (2025) | R$ 118 mil a R$ 277 mil |
| Piancó | 1.318 | — | — | — | R$ 1,7 mi | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI | ·✓··✓ | R$ 76 mil | R$ 820 mil | 5,1 (2025) | R$ 144 mil a R$ 341 mil |
| Picuí | 3.266 | — | R$ 52 mil | R$ 812 mil | — | ANTARES COMERCIO E REPRESENTAÇOES LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 571 mil | 6,6 (2025) | R$ 358 mil a R$ 844 mil |
| Pilar | 2.177 | — | R$ 1,1 mi | — | R$ 1,6 mi | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI | ··✓✓✓ | R$ 0,00 | R$ 211 mil | 5,6 (2025) | R$ 239 mil a R$ 563 mil |
| Pilões | 1.527 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 299 mil | 5,9 (2025) | R$ 167 mil a R$ 395 mil |
| Pilõezinhos | 1.088 | — | — | — | R$ 66 mil | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 4,9 (2025) | R$ 119 mil a R$ 281 mil |
| Pirpirituba | 1.347 | — | — | — | — | — | ✓✓··✓ | R$ 95 mil | R$ 962 mil | 5,0 (2025) | R$ 148 mil a R$ 348 mil |
| Pitimbu | 3.326 | — | R$ 364 mil | — | — | EDITORA LUME LTDA | ✓✓··✓ | R$ 559 mil | R$ 85 mil | 5,6 (2025) | R$ 365 mil a R$ 860 mil |
| Pocinhos | 3.576 | — | R$ 322 mil | R$ 1,6 mi | R$ 1,1 mi | PROJECT PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS LTDA | ··✓✓✓ | R$ 0,00 | R$ 537 mil | 6,3 (2025) | R$ 392 mil a R$ 924 mil |
| Pombal | 4.577 | — | — | — | R$ 5,4 mi | empresa individual | ✓✓··✓ | R$ 764 mil | R$ 0,00 | 7,7 (2025) | R$ 502 mil a R$ 1,2 mi |
| Poço Dantas | 1.360 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,6 (2025) | R$ 149 mil a R$ 351 mil |
| Poço de José de Moura | 1.721 | — | R$ 253 mil | R$ 269 mil | R$ 77 mil | RENOVE LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,0 (2025) | R$ 189 mil a R$ 445 mil |
| Prata | 646 | — | — | — | R$ 253 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 37 mil | 5,9 (2025) | R$ 71 mil a R$ 167 mil |
| Princesa Isabel | 2.517 | — | R$ 411 mil | R$ 896 mil | R$ 189 mil | INGRID ROBERTA MEDEIROS COSTA OUREM LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 8,1 (2025) | R$ 276 mil a R$ 650 mil |
| Puxinanã | 3.455 | — | R$ 443 mil | R$ 776 mil | — | INSTITUTO ALPHA SOLUCOES LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,4 (2025) | R$ 379 mil a R$ 893 mil |
| Queimadas | 8.690 | — | R$ 9,2 mi | R$ 300 mil | R$ 6,1 mi | IMEDIATA LABEL LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 8,5 (2025) | R$ 953 mil a R$ 2,2 mi |
| Quixaba | 331 | — | — | — | — | — | ····✓ | R$ 121 mil | R$ 307 mil | 6,8 (2025) | R$ 36 mil a R$ 86 mil |
| Remígio | 2.875 | — | — | — | R$ 1,6 mi | EDITORA E DISTRIBUIDORA DIVERTOTECA LTDA | ·✓··✓ | R$ 389 mil | R$ 397 mil | 5,7 (2025) | R$ 315 mil a R$ 743 mil |
| Riacho de Santo Antônio | 469 | — | R$ 7 mil | R$ 24 mil | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 381 mil | 6,2 (2025) | R$ 51 mil a R$ 121 mil |
| Riacho dos Cavalos | 1.993 | — | — | — | — | — | ✓✓··✓ | R$ 185 mil | R$ 244 mil | 6,5 (2025) | R$ 218 mil a R$ 515 mil |
| Riachão | 595 | — | — | R$ 73 mil | R$ 106 mil | OTTO SOLUCOES E PLANEJAMENTOS LTDA | ···✓✓ | R$ 137 mil | R$ 0,00 | 6,9 (2025) | R$ 65 mil a R$ 154 mil |
| Riachão do Bacamarte | 1.322 | — | — | — | — | — | ✓✓··✓ | R$ 228 mil | R$ 645 mil | 5,0 (2025) | R$ 145 mil a R$ 342 mil |
| Riachão do Poço | 1.029 | — | — | — | — | — | ·✓··✓ | R$ 162 mil | R$ 170 mil | 5,0 (2025) | R$ 113 mil a R$ 266 mil |
| Rio Tinto | 3.287 | — | — | R$ 2,4 mi | R$ 2,3 mi | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,4 (2025) | R$ 360 mil a R$ 849 mil |
| Salgadinho | 528 | — | — | — | — | — | ····✓ | R$ 193 mil | R$ 0,00 | 6,8 (2025) | R$ 58 mil a R$ 136 mil |
| Salgado de São Félix | 1.924 | — | R$ 260 mil | R$ 269 mil | R$ 207 mil | EDUCARE EDITORA E ATACADISTA DE LIVROS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 237 mil | 5,4 (2025) | R$ 211 mil a R$ 497 mil |
| Santa Cecília | 1.378 | R$ 66 mil | R$ 374 mil | — | — | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS LTDA | ··✓✓✓ | R$ 0,00 | R$ 796 mil | 6,0 (2025) | R$ 151 mil a R$ 356 mil |
| Santa Cruz | 709 | — | — | — | — | — | ·✓✓✓· | R$ 172 mil | R$ 0,00 | 6,8 (2025) | R$ 78 mil a R$ 183 mil |
| Santa Helena | 899 | — | R$ 1,0 mi | R$ 762 mil | R$ 278 mil | EDUCARE EDITORA E DISTRIBUIDORA DE LIVROS EIRELI | ·✓··✓ | R$ 76 mil | R$ 0,00 | 5,8 (2025) | R$ 99 mil a R$ 232 mil |
| Santa Inês | 405 | — | — | — | R$ 130 mil | MECA REALIZACOES LTDA | ··✓✓· | R$ 89 mil | R$ 757 mil | 5,2 (2025) | R$ 44 mil a R$ 105 mil |
| Santa Luzia | 1.900 | — | — | R$ 3,0 mi | R$ 3,4 mi | CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 526 mil | 6,3 (2025) | R$ 208 mil a R$ 491 mil |
| Santa Rita | 13.452 | — | R$ 49 mil | R$ 2,7 mi | R$ 2,9 mi | RAMOS BRASIL DISTRIBUIDORA LTDA | ····✓ | R$ 4,9 mi | R$ 1,0 mi | 4,5 (2025) | R$ 1,5 mi a R$ 3,5 mi |
| Santa Teresinha | 605 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 228 mil | 6,1 (2023) | R$ 66 mil a R$ 156 mil |
| Santana de Mangueira | 774 | — | — | — | — | — | ✓··✓✓ | R$ 12 mil | R$ 0,00 | 6,3 (2025) | R$ 85 mil a R$ 200 mil |
| Santana dos Garrotes | 1.021 | — | — | R$ 114 mil | — | empresa individual | ✓✓··✓ | R$ 200 mil | R$ 940 mil | 5,2 (2025) | R$ 112 mil a R$ 264 mil |
| Santo André | 410 | — | — | — | — | — | ✓✓··✓ | R$ 28 mil | R$ 873 mil | 5,4 (2025) | R$ 45 mil a R$ 106 mil |
| Sapé | 6.518 | — | R$ 150 mil | R$ 2,8 mi | R$ 208 mil | FUNDACAO DE APOIO CIENTIFICO E TECNOLOGICO DO TOCANTINS | ····✓ | R$ 2,4 mi | R$ 962 mil | 5,0 (2025) | R$ 714 mil a R$ 1,7 mi |
| Serra Branca | 1.311 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 264 mil | 6,6 (2025) | R$ 144 mil a R$ 339 mil |
| Serra Grande | 578 | — | — | R$ 256 mil | — | AL DISTRIBUIDORA E COMERCIO DE LIVROS LTDA | ··✓✓· | R$ 146 mil | R$ 0,00 | 6,5 (2025) | R$ 63 mil a R$ 149 mil |
| Serra Redonda | 1.125 | — | — | — | R$ 2,6 mi | AIR88 COMERCIO E SERVICOS DE LIVROS E EDUCACAO LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 739 mil | 5,2 (2025) | R$ 123 mil a R$ 291 mil |
| Serra da Raiz | 678 | — | — | — | — | — | ·✓·✓✓ | R$ 20 mil | R$ 962 mil | 6,0 (2025) | R$ 74 mil a R$ 175 mil |
| Serraria | 838 | — | R$ 274 mil | R$ 232 mil | R$ 457 mil | MN COMERCIO VAREJISTA DE PRODUTOS LTDA | ···✓· | R$ 181 mil | R$ 0,00 | 5,5 (2025) | R$ 92 mil a R$ 217 mil |
| Sertãozinho | 1.197 | — | — | — | R$ 574 mil | EDITORA TRATO EIRELI | ··✓✓✓ | R$ 0,00 | R$ 3 mil | 5,6 (2025) | R$ 131 mil a R$ 309 mil |
| Sobrado | 1.697 | — | — | R$ 250 mil | — | empresa individual | ·✓··✓ | R$ 286 mil | R$ 580 mil | 6,4 (2025) | R$ 186 mil a R$ 439 mil |
| Soledade | 2.470 | R$ 54 mil | R$ 450 mil | R$ 368 mil | R$ 136 mil | empresa individual | ·✓·✓✓ | R$ 189 mil | R$ 747 mil | 5,9 (2025) | R$ 271 mil a R$ 638 mil |
| Solânea | 3.251 | — | — | R$ 568 mil | R$ 2,5 mi | EDUCATIO SOLUCOES E SERVICOS EM EDUCACAO LTDA | ✓✓··✓ | R$ 192 mil | R$ 97 mil | 5,5 (2025) | R$ 356 mil a R$ 840 mil |
| Sossêgo | 818 | — | — | R$ 734 mil | R$ 609 mil | CIP SOLUCOES LTDA | ····· | R$ 482 mil | R$ 235 mil | 6,2 (2025) | R$ 90 mil a R$ 211 mil |
| Sousa | 5.791 | — | R$ 2,5 mi | R$ 1,4 mi | R$ 148 mil | MAIS CONSULTORIA E DISTRIBUIDORA DE LIVROS LTDAma | ✓✓✓✓✓ | R$ 0,00 | R$ 4 mil | 6,8 (2025) | R$ 635 mil a R$ 1,5 mi |
| Sumé | 2.160 | — | R$ 140 mil | — | R$ 127 mil | SOUSA & APOLINARIO GRAFICA E EDITORA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 439 mil | 6,6 (2025) | R$ 237 mil a R$ 558 mil |
| São Bentinho | 690 | — | R$ 207 mil | R$ 149 mil | R$ 130 mil | SARTORI ASSESSORIA E CONSULTORIA LTDA | ···✓✓ | R$ 184 mil | R$ 0,00 | 6,5 (2025) | R$ 76 mil a R$ 178 mil |
| São Bento | 9.542 | — | R$ 4,7 mi | R$ 12,5 mi | R$ 3,2 mi | CIP SOLUCOES LTDA | ✓✓··✓ | R$ 1,5 mi | R$ 618 mil | 6,3 (2025) | R$ 1,0 mi a R$ 2,5 mi |
| São Domingos | 451 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,1 (2025) | R$ 49 mil a R$ 117 mil |
| São Domingos do Cariri | 473 | R$ 10 mil | R$ 145 mil | R$ 1,3 mi | R$ 73 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 8,0 (2025) | R$ 52 mil a R$ 122 mil |
| São Francisco | 626 | — | — | — | R$ 737 mil | MAIS CONSULTORIA E DISTRIBUIDORA DE LIVROS LTDA | ···✓✓ | R$ 157 mil | R$ 0,00 | 7,5 (2025) | R$ 69 mil a R$ 162 mil |
| São José da Lagoa Tapada | 1.165 | — | R$ 513 mil | R$ 3,5 mi | R$ 129 mil | CIP SOLUCOES LTDA | ✓✓✓✓· | R$ 140 mil | R$ 0,00 | 6,1 (2025) | R$ 128 mil a R$ 301 mil |
| São José de Caiana | 1.068 | — | R$ 149 mil | R$ 718 mil | R$ 180 mil | FFX SOLUÇÕES LTDA | ✓✓··✓ | R$ 64 mil | R$ 135 mil | 6,7 (2025) | R$ 117 mil a R$ 276 mil |
| São José de Espinharas | 548 | — | — | R$ 14 mil | — | PRONAI COMERCIO DE LIVROS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 541 mil | 6,2 (2025) | R$ 60 mil a R$ 142 mil |
| São José de Piranhas | 3.145 | — | — | R$ 10 mil | R$ 57 mil | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 589 mil | 6,0 (2025) | R$ 345 mil a R$ 813 mil |
| São José de Princesa | 405 | — | — | — | — | — | ····✓ | R$ 148 mil | R$ 0,00 | 4,2 (2011) | R$ 44 mil a R$ 105 mil |
| São José do Bonfim | 543 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 1,1 mi | 6,3 (2025) | R$ 60 mil a R$ 140 mil |
| São José do Brejo do Cruz | 562 | — | — | — | — | — | ····✓ | R$ 206 mil | R$ 821 mil | 4,7 (2025) | R$ 62 mil a R$ 145 mil |
| São José do Sabugi | 743 | — | — | — | R$ 65 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 707 mil | 6,7 (2025) | R$ 81 mil a R$ 192 mil |
| São José dos Cordeiros | 540 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,2 (2025) | R$ 59 mil a R$ 140 mil |
| São José dos Ramos | 1.549 | — | — | R$ 1,7 mi | — | — | ··✓✓✓ | R$ 0,00 | R$ 900 mil | 6,0 (2025) | R$ 170 mil a R$ 400 mil |
| São João do Cariri | 768 | — | R$ 44 mil | R$ 53 mil | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 402 mil | 5,5 (2025) | R$ 84 mil a R$ 198 mil |
| São João do Rio do Peixe | 3.633 | — | R$ 4,1 mi | R$ 11,9 mi | R$ 3,5 mi | CIP SOLUCOES LTDA | ··✓✓✓ | R$ 0,00 | R$ 101 mil | 6,3 (2025) | R$ 398 mil a R$ 939 mil |
| São João do Tigre | 782 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 491 mil | 4,5 (2025) | R$ 86 mil a R$ 202 mil |
| São Mamede | 1.040 | — | — | — | — | — | ····✓ | R$ 381 mil | R$ 729 mil | 6,5 (2025) | R$ 114 mil a R$ 269 mil |
| São Miguel de Taipu | 1.410 | — | — | R$ 244 mil | R$ 423 mil | ANTARES COMERCIO E REPRESENTAÇÕES LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,9 (2025) | R$ 155 mil a R$ 364 mil |
| São Sebastião de Lagoa de Roça | 1.461 | — | R$ 72 mil | R$ 157 mil | R$ 43 mil | SERVICO NACIONAL DE APRENDIZAGEM INDUSTRIAL SENAI | ····· | R$ 860 mil | R$ 414 mil | 5,9 (2025) | R$ 160 mil a R$ 378 mil |
| São Sebastião do Umbuzeiro | 646 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,2 (2025) | R$ 71 mil a R$ 167 mil |
| São Vicente do Seridó | 1.929 | — | — | R$ 170 mil | — | CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | ···✓· | R$ 881 mil | R$ 324 mil | 5,7 (2025) | R$ 211 mil a R$ 499 mil |
| Tacima | 1.364 | R$ 78 mil | R$ 36 mil | R$ 744 mil | — | EDITORA LUNNA LTDA | ···✓✓ | R$ 287 mil | R$ 47 mil | 5,6 (2025) | R$ 150 mil a R$ 352 mil |
| Taperoá | 2.302 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,8 (2025) | R$ 252 mil a R$ 595 mil |
| Tavares | 2.064 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,4 (2025) | R$ 226 mil a R$ 533 mil |
| Teixeira | 2.294 | — | R$ 195 mil | R$ 2,2 mi | R$ 1,2 mi | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,2 (2025) | R$ 251 mil a R$ 593 mil |
| Tenório | 618 | — | — | — | — | — | ✓·✓✓✓ | R$ 0,00 | R$ 215 mil | 5,4 (2025) | R$ 68 mil a R$ 160 mil |
| Triunfo | 2.700 | — | R$ 3,0 mi | R$ 56 mil | R$ 80 mil | CIP SOLUCOES LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 212 mil | 6,1 (2025) | R$ 296 mil a R$ 698 mil |
| Uiraúna | 2.731 | — | R$ 68 mil | R$ 3,6 mi | R$ 772 mil | CENTRO DE FORMACAO E CAPACITACAO DE PROFISSIONAIS EM EDUCACAO LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,7 (2025) | R$ 299 mil a R$ 706 mil |
| Umbuzeiro | 2.249 | R$ 47 mil | — | R$ 37 mil | R$ 17 mil | DISTRIBUIDORA DE LIVROS SIMOES LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,7 (2025) | R$ 247 mil a R$ 581 mil |
| Vieirópolis | 777 | — | — | R$ 81 mil | R$ 136 mil | INSTITUTO TECNOLOGICO E PROFISSIONALIZANTE INTEGRIS LTDA | ··✓✓· | R$ 198 mil | R$ 0,00 | 5,4 (2025) | R$ 85 mil a R$ 201 mil |
| Vista Serrana | 674 | — | — | — | R$ 128 mil | FOCO PROJETOS EDUCACIONAIS E COMERCIO VAREJISTA DE MOVEIS EIRELI | ···✓✓ | R$ 84 mil | R$ 467 mil | 3,3 (2009) | R$ 74 mil a R$ 174 mil |
| Várzea | 377 | — | — | — | R$ 628 mil | empresa individual | ✓✓✓✓· | R$ 98 mil | R$ 0,00 | 7,3 (2025) | R$ 41 mil a R$ 97 mil |
| Zabelê | 478 | — | — | — | — | — | ✓✓··✓ | R$ 82 mil | R$ 0,00 | 6,2 (2025) | R$ 52 mil a R$ 124 mil |
| Água Branca | 1.897 | — | — | R$ 622 mil | — | FIXAR EDITORA LTDA | ✓✓··✓ | R$ 187 mil | R$ 105 mil | 7,4 (2025) | R$ 208 mil a R$ 490 mil |
