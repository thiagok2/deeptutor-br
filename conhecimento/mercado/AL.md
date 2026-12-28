# Especialista em oportunidade: Alagoas (AL)

> **Base interna da equipe do EduTrilha.** Não é para o gestor da rede. Responde: quem compra o quê, quem vende para várias redes (concorrentes), o que se vende e por quanto, quem perdeu dinheiro com o VAAR e o ICMS educacional, e onde o EduTrilha cabe e a que preço. Gerado em 27/12/2026 por `specs/20261225-1800-mercado-pe-se-pb-rn/scripts/especialista_mercado.py --uf AL`. Regenerar quando chegar compra nova. Como ler e regras: [README.md](README.md).

**Fato** é número com fonte e ano. **Leitura** (marcada com 💡) é interpretação ou hipótese para conversar, não dado.

## 0. Cobertura e filtro

- **Compras**: PNCP, arquivo `compras_educacao_AL_v2.jsonl`, 921 linhas (compra × fornecedor), 81 redes municipais e a secretaria estadual. Por ano: 2023: 9, 2024: 218, 2025: 381, 2026: 312, 2027: 1. 2023 quase não aparece: o PNCP só virou obrigatório para os municípios em 2024. 2026 vai até a data da coleta (dezembro).
- **Valor** é o homologado ou contratado, não o pago.
- **Fora da coleta**: merenda, transporte escolar, obra, uniforme e limpeza (o coletor não guarda). Compra feita fora do PNCP (portal próprio, empenho sem processo) também não aparece.
- **VAAR**: FNDE, valor de 2023 a 2025, previsto de 2026, habilitação de 2027 com motivo. **ICMS**: portaria do estado (ver seção 5). **Ideb**: rede municipal, última edição. **Matrículas**: rede municipal, Censo Escolar.

Filtro do que é educação (o que ficou fora da soma, por camada):

| Camada | Linhas | Valor |
|---|---|---|
| ok | 402 | R$ 450,7 mi |
| valor fora do comum (mais de R$ 3.000 por aluno da rede): a conferir | 1 | R$ 377,0 mi |
| software de outra área (saúde, tributos, folha…) | 275 | R$ 35,8 mi |
| objeto não é solução educacional (show, hotel, buffet, aluguel, serviço jurídico) | 30 | R$ 3,3 mi |
| comprado por unidade de outra área (saúde, assistência, cultura…) | 30 | R$ 2,7 mi |
| serviço administrativo ou de outra área (contábil, licitação, RH, convênios, engenharia, energia) | 3 | R$ 1,9 mi |
| unidade genérica e objeto sem menção à educação | 3 | R$ 33 mil |
| sem valor homologado (aberta, sem resultado ou cancelada) | 177 | — |

**Entram nas contas: 402 linhas de 2023 a 2026, R$ 450,7 mi** (R$ 450,7 mi das prefeituras e R$ 0,00 da secretaria estadual).

Valores fora do comum (fora da soma; quase sempre erro de digitação, conferir no link):

| Rede | Ano | Valor publicado | Matrículas | Objeto | Link |
|---|---|---|---|---|---|
| Pilar | 2025 | R$ 377,0 mi | 9.380 | Contratação de Empresa para a Jornada Pedagógica do ano letivo de 2025. | https://pncp.gov.br/app/editais/12200150000128/2025/8 |

## 1. Resumo

**Fatos**

- Prefeituras de AL, compras de educação no PNCP: 2023: R$ 85 mil (2 redes); 2024: R$ 116,9 mi (26 redes); 2025: R$ 147,5 mi (41 redes); 2026: R$ 186,2 mi (41 redes).
- No que o EduTrilha oferece (formação, material didático, avaliação e questões, plataforma, programa pedagógico): 2023: R$ 0,00; 2024: R$ 88,7 mi; 2025: R$ 121,6 mi; 2026: R$ 145,4 mi.
- Sem disputa (dispensa ou inexigibilidade): 69% do valor nessas categorias.

- VAAR: em 2025, 22 de 102 redes ficaram sem; 18 perderam o VAAR que já recebiam em algum ano de 2024 a 2027; 3 não estão habilitadas para 2027.
- ICMS: 63 redes abaixo da média do estado no índice educacional, R$ 38,7 mi por ano em jogo.
- Preço que o mercado paga no que o EduTrilha oferece: mediana R$ 244,01 por aluno por ano; teto da dispensa R$ 64 mil.

**Leitura 💡**: Maceió, Arapiraca, Palmeira dos Índios, Marechal Deodoro, Teotônio Vilela, Batalha, Delmiro Gouveia, Paripueira são as redes com mais dinheiro em jogo (seção 6). Os fornecedores presentes em mais redes estão na seção 3.


## 2. Quem compra

### Por esfera e ano

| Esfera | 2023 | 2024 | 2025 | 2026 | Total |
|---|---|---|---|---|---|
| Prefeituras | R$ 85 mil | R$ 116,9 mi | R$ 147,5 mi | R$ 186,2 mi | R$ 450,7 mi |
| Secretaria estadual | R$ 0,00 | R$ 0,00 | R$ 0,00 | R$ 0,00 | R$ 0,00 |

### As 30 redes que mais compraram (2023–2026)

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 | Total | R$ por aluno/ano (média 2024–26) |
|---|---|---|---|---|---|---|---|
| Rio Largo | 17.811 | — | R$ 33,9 mi | R$ 36,8 mi | R$ 28,1 mi | R$ 98,9 mi | R$ 2 mil |
| Maceió | 59.315 | — | R$ 2,4 mi | R$ 2,7 mi | R$ 56,9 mi | R$ 62,0 mi | R$ 348,38 |
| São Miguel dos Campos | 9.178 | — | — | R$ 11,2 mi | R$ 15,7 mi | R$ 26,8 mi | R$ 974,72 |
| Coruripe | 13.111 | — | — | R$ 15,8 mi | R$ 6,0 mi | R$ 21,8 mi | R$ 553,80 |
| Arapiraca | 32.435 | — | R$ 17,0 mi | R$ 70 mil | R$ 2,1 mi | R$ 19,2 mi | R$ 197,50 |
| Pão de Açúcar | 4.616 | — | R$ 3,0 mi | R$ 8,1 mi | R$ 6,7 mi | R$ 17,8 mi | R$ 1 mil |
| Taquarana | 5.317 | — | R$ 3,5 mi | R$ 9,8 mi | R$ 3,8 mi | R$ 17,1 mi | R$ 1 mil |
| Teotônio Vilela | 13.971 | — | R$ 1,4 mi | R$ 6,5 mi | R$ 8,8 mi | R$ 16,7 mi | R$ 398,01 |
| Satuba | 4.403 | — | R$ 10,4 mi | R$ 2,5 mi | R$ 1,5 mi | R$ 14,3 mi | R$ 1 mil |
| Igreja Nova | 4.894 | — | — | R$ 294 mil | R$ 13,5 mi | R$ 13,8 mi | R$ 937,34 |
| Colônia Leopoldina | 3.806 | — | R$ 30 mil | R$ 10,5 mi | R$ 2,6 mi | R$ 13,2 mi | R$ 1 mil |
| São Sebastião | 6.735 | — | R$ 5,7 mi | R$ 1,1 mi | R$ 4,6 mi | R$ 11,4 mi | R$ 561,89 |
| Maragogi | 6.634 | — | R$ 10,4 mi | R$ 144 mil | R$ 406 mil | R$ 10,9 mi | R$ 549,04 |
| Canapi | 6.068 | — | R$ 3,0 mi | R$ 3,2 mi | R$ 4,7 mi | R$ 10,9 mi | R$ 599,48 |
| União dos Palmares | 12.274 | — | R$ 8,1 mi | — | — | R$ 8,1 mi | R$ 221,27 |
| Campo Alegre | 12.517 | — | R$ 1,2 mi | R$ 2,0 mi | R$ 4,8 mi | R$ 8,0 mi | R$ 213,08 |
| Girau do Ponciano | 10.432 | — | — | R$ 6,5 mi | R$ 894 mil | R$ 7,4 mi | R$ 236,32 |
| Feira Grande | 4.773 | — | R$ 1,8 mi | R$ 505 mil | R$ 4,6 mi | R$ 6,9 mi | R$ 479,17 |
| Delmiro Gouveia | 8.924 | R$ 48 mil | R$ 608 mil | R$ 4,4 mi | R$ 1,4 mi | R$ 6,5 mi | R$ 239,49 |
| Marechal Deodoro | 12.094 | R$ 38 mil | — | R$ 5,9 mi | R$ 81 mil | R$ 6,0 mi | R$ 164,01 |
| Pilar | 9.380 | — | R$ 3,3 mi | R$ 1,2 mi | R$ 1,4 mi | R$ 5,9 mi | R$ 210,17 |
| Barra de São Miguel | 1.970 | — | — | R$ 2,4 mi | R$ 2,3 mi | R$ 4,7 mi | R$ 789,57 |
| Piranhas | 4.638 | — | R$ 1,8 mi | R$ 2,8 mi | — | R$ 4,6 mi | R$ 333,58 |
| Craíbas | 7.375 | — | — | R$ 1,0 mi | R$ 3,3 mi | R$ 4,3 mi | R$ 196,02 |
| Porto Real do Colégio | 3.176 | — | R$ 1,2 mi | R$ 2,5 mi | R$ 169 mil | R$ 3,9 mi | R$ 413,68 |
| Viçosa | 4.147 | — | R$ 1,6 mi | R$ 2,1 mi | — | R$ 3,8 mi | R$ 302,71 |
| Olho d'Água das Flores | 4.306 | — | — | R$ 2,6 mi | R$ 992 mil | R$ 3,6 mi | R$ 276,97 |
| São José da Laje | 4.142 | — | R$ 3,3 mi | — | — | R$ 3,3 mi | R$ 268,56 |
| Limoeiro de Anadia | 7.637 | — | — | — | R$ 2,8 mi | R$ 2,8 mi | R$ 123,95 |
| Lagoa da Canoa | 5.139 | — | — | R$ 753 mil | R$ 1,8 mi | R$ 2,5 mi | R$ 162,67 |

45 de 102 redes não têm compra de educação no PNCP de 2023 a 2026 (anexo).

### Secretaria estadual: maiores compras

| Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto |
|---|---|---|---|---|---|

## 3. Quem vende para várias redes (concorrentes)

**Fato**: 213 fornecedores com CNPJ venderam; 61 venderam para 2 redes ou mais. Ordem: número de redes, depois valor. Empresa com nome de pessoa aparece como "empresa individual", sem CNPJ.

| Fornecedor | CNPJ | Redes | Valor | Compras | Anos | O que vende (valor) | Sem disputa | Ata ou adesão | Maiores clientes |
|---|---|---|---|---|---|---|---|---|---|
| LEARNING SET LTDA | 36223628000101 | 9 | R$ 47,9 mi | 16 | 2024–2026 | formação e acompanhamento R$ 46,1 mi; programa pedagógico (projetos, kits) R$ 1,8 mi | 100% | 1 | Rio Largo, Coruripe, Pão de Açúcar, Satuba |
| empresa individual | — | 8 | R$ 16,8 mi | 13 | 2024–2026 | material didático e sistema de ensino R$ 15,2 mi; avaliação, simulado e questões R$ 951 mil; plataforma e conteúdo digital R$ 656 mil | 87% | 2 | Rio Largo, Coruripe, Pão de Açúcar, Maceió |
| THEP - INOVACAO SUSTENTAVEL LTDA | 35428971000111 | 6 | R$ 14,6 mi | 11 | 2024–2026 | programa pedagógico (projetos, kits) R$ 10,4 mi; formação e acompanhamento R$ 4,2 mi | 100% | 0 | Teotônio Vilela, Canapi, São Sebastião, Campo Alegre |
| ESPIRAL EDITORA E DISTRIBUIDORA DE LIVROS UNIPESSOAL LTDA | 19717260000100 | 5 | R$ 19,0 mi | 7 | 2024–2026 | material didático e sistema de ensino R$ 19,0 mi | 64% | 2 | Colônia Leopoldina, São Sebastião, Olivença, Satuba |
| INNOV SOLUCOES EDUCATIVAS LTDA | 51364515000101 | 5 | R$ 14,5 mi | 5 | 2025–2026 | formação e acompanhamento R$ 11,9 mi; software de gestão escolar R$ 2,2 mi; robótica e equipamento R$ 301 mil | 83% | 2 | São Miguel dos Campos, Pão de Açúcar, Canapi, Piranhas |
| PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | 01146871000180 | 5 | R$ 11,7 mi | 7 | 2024–2025 | programa pedagógico (projetos, kits) R$ 10,0 mi; material didático e sistema de ensino R$ 1,7 mi | 17% | 4 | Rio Largo, Coruripe, Canapi, Jacaré dos Homens |
| ELLOELLA DISTRIBUIDORA LTDA | 53571459000101 | 5 | R$ 2,2 mi | 6 | 2025–2026 | material escolar (consumo) R$ 1,6 mi; material didático e sistema de ensino R$ 522 mil | 0% | 6 | Teotônio Vilela, Rio Largo, Delmiro Gouveia, Cacimbinhas |
| ROCHA E SANTOS CONSULTORIA E ASSESSORIA EM GESTAO PUBLICA LTDA | 51635105000158 | 5 | R$ 792 mil | 5 | 2025–2026 | formação e acompanhamento R$ 792 mil | 100% | 0 | Maceió, Maragogi, Canapi, Flexeiras |
| ASSOCIAÇÃO A2F SOCIAL E CONSULTORIA-INSTITUTO SUPERAR | 43435258000123 | 4 | R$ 32,0 mi | 8 | 2024–2026 | cursos para alunos (profissionalizante, preparatório) R$ 18,9 mi; formação e acompanhamento R$ 11,2 mi; programa pedagógico (projetos, kits) R$ 1,9 mi | 100% | 0 | Rio Largo, São Miguel dos Campos, Taquarana, Marechal Deodoro |
| ALFA E BETO | 08458084000113 | 4 | R$ 3,7 mi | 5 | 2024–2026 | material didático e sistema de ensino R$ 3,7 mi | 100% | 1 | Satuba, Pão de Açúcar, Coruripe, Jacaré dos Homens |
| TC DESENVOLVIMENTO DE SOFTWARE LTDA | 07141996000102 | 4 | R$ 181 mil | 4 | 2025–2026 | software de gestão escolar R$ 181 mil | 100% | 0 | Arapiraca, Teotônio Vilela, Pilar, Maragogi |
| COMERCIAL E CONVENIENCIA  BMF LTDA | 48371127000143 | 4 | R$ 24 mil | 4 | 2025–2026 | material didático e sistema de ensino R$ 17 mil; programa pedagógico (projetos, kits) R$ 7 mil | 29% | 2 | Rio Largo, Porto Real do Colégio, Cacimbinhas, Chã Preta |
| SEJA + EDITORA | 45805083000124 | 3 | R$ 19,4 mi | 8 | 2024–2025 | material didático e sistema de ensino R$ 7,8 mi; avaliação, simulado e questões R$ 6,0 mi; software de gestão escolar R$ 5,0 mi | 100% | 0 | Arapiraca, Feira Grande, Lagoa da Canoa |
| INSTITUTO DE DESENVOLVIMENTO SOCIOAMBIENTAL JOAO DE BARRO | 22831828000124 | 3 | R$ 10,7 mi | 5 | 2024–2026 | formação e acompanhamento R$ 10,2 mi; plataforma e conteúdo digital R$ 500 mil | 100% | 0 | Taquarana, Feira Grande, Porto Calvo |
| SISTEMA DE AVALIAÇÃO MONITORAMENTO E INTERVENÇÃO LTDA | 60579189000140 | 3 | R$ 7,6 mi | 3 | 2025–2026 | formação e acompanhamento R$ 5,8 mi; software de gestão escolar R$ 992 mil; programa pedagógico (projetos, kits) R$ 854 mil | 87% | 1 | Rio Largo, Olho d'Água das Flores, Barra de São Miguel |
| APRENDER MAIS DISTRIBUIDORA DE LIVROS LTDA | 28664584000119 | 3 | R$ 5,3 mi | 4 | 2024–2026 | material didático e sistema de ensino R$ 5,3 mi | 75% | 0 | Campo Alegre, Teotônio Vilela, Barra de São Miguel |
| INOVAR SOLUCOES EDUCACIONAIS LTDA | 34399712000147 | 3 | R$ 3,6 mi | 3 | 2025–2026 | material didático e sistema de ensino R$ 3,0 mi; software de gestão escolar R$ 595 mil | 100% | 0 | Lagoa da Canoa, Taquarana, Limoeiro de Anadia |
| empresa individual | — | 3 | R$ 1,4 mi | 4 | 2025–2026 | material didático e sistema de ensino R$ 1,4 mi | 100% | 0 | São Sebastião, Canapi, Igreja Nova |
| YANTEC SOLUCOES EDUCACIONAIS LTDA | 55691774000106 | 3 | R$ 1,4 mi | 3 | 2025–2026 | robótica e equipamento R$ 1,4 mi | 0% | 3 | Teotônio Vilela, Campo Alegre, Olho d'Água do Casado |
| empresa individual | — | 3 | R$ 1,3 mi | 5 | 2024–2026 | formação e acompanhamento R$ 1,2 mi; programa pedagógico (projetos, kits) R$ 40 mil | 100% | 0 | Porto Real do Colégio, Campo Alegre, Palmeira dos Índios |
| DIONAL DISTRIBUIDORA DE PRODUTOS LTDA | 40061199000182 | 3 | R$ 800 mil | 4 | 2024–2025 | material escolar (consumo) R$ 765 mil; material didático e sistema de ensino R$ 35 mil | 0% | 4 | Delmiro Gouveia, Campo Alegre, Passo de Camaragibe |
| BM COMERCIO E SERVICOS LTDA | 34044898000111 | 3 | R$ 608 mil | 5 | 2024–2025 | programa pedagógico (projetos, kits) R$ 305 mil; material didático e sistema de ensino R$ 302 mil | 100% | 0 | Palmeira dos Índios, Taquarana, Jacaré dos Homens |
| SERVICO DE APOIO AS M E P EMPRESAS DE ALAGOAS-SEBRAE-AL | 12517413000127 | 3 | R$ 320 mil | 3 | 2025–2025 | programa pedagógico (projetos, kits) R$ 240 mil; formação e acompanhamento R$ 80 mil | 100% | 0 | Delmiro Gouveia, Pão de Açúcar, Pariconha |
| A & T COMERCIAL LTDA | 59755150000158 | 3 | R$ 67 mil | 3 | 2025–2026 | programa pedagógico (projetos, kits) R$ 67 mil | 0% | 2 | Limoeiro de Anadia, Belo Monte, Campo Alegre |
| REJANE COMÉRCIO DE PRODUTOS PEDAGÓGICOS LTDA | 01763210000102 | 3 | R$ 11 mil | 3 | 2024–2025 | material didático e sistema de ensino R$ 11 mil | 0% | 3 | Cacimbinhas, Rio Largo, Passo de Camaragibe |
| SERVICO NACIONAL DE APRENDIZAGEM INDUSTRIAL | 03798361000113 | 2 | R$ 16,8 mi | 3 | 2025–2026 | cursos para alunos (profissionalizante, preparatório) R$ 15,0 mi; plataforma e conteúdo digital R$ 1,8 mi | 100% | 0 | Igreja Nova, Maceió |
| empresa individual | — | 2 | R$ 11,1 mi | 2 | 2024–2024 | material escolar (consumo) R$ 7,8 mi; programa pedagógico (projetos, kits) R$ 3,3 mi | 0% | 2 | Maragogi, Pilar |
| INSTITUTO LER MAIS ENSINO EM LEITURA LTDA | 46064123000197 | 2 | R$ 7,9 mi | 4 | 2024–2026 | material didático e sistema de ensino R$ 7,9 mi | 100% | 2 | Satuba, Arapiraca |
| empresa individual | — | 2 | R$ 6,7 mi | 2 | 2025–2026 | programa pedagógico (projetos, kits) R$ 4,9 mi; material didático e sistema de ensino R$ 1,8 mi | 100% | 0 | Rio Largo, Girau do Ponciano |
| EXPACER EDUCACAO EMPREENDEDORA LTDA | 43069037000189 | 2 | R$ 6,1 mi | 2 | 2025–2026 | programa pedagógico (projetos, kits) R$ 5,5 mi; material didático e sistema de ensino R$ 598 mil | 100% | 0 | São Miguel dos Campos, Taquarana |
| DSOP EDUCAÇÃO FINANCEIRA LTDA | 10233817000163 | 2 | R$ 5,0 mi | 2 | 2025–2025 | material didático e sistema de ensino R$ 5,0 mi | 100% | 0 | Rio Largo, Coruripe |
| FUTURA SOLUCOES EDUCACIONAIS LTDA | 25258056000171 | 2 | R$ 3,9 mi | 3 | 2025–2026 | programa pedagógico (projetos, kits) R$ 2,8 mi; material didático e sistema de ensino R$ 1,0 mi | 100% | 0 | Girau do Ponciano, Igreja Nova |
| DELTA CULTURAL SISTEMAS DIDATICOS LTDA | 02964540000110 | 2 | R$ 3,7 mi | 3 | 2024–2026 | material didático e sistema de ensino R$ 3,7 mi | 100% | 0 | São Miguel dos Campos, Taquarana |
| ECO COMERCIO E SERVICOS LTDA | 43277164000173 | 2 | R$ 3,6 mi | 3 | 2024–2026 | material didático e sistema de ensino R$ 3,6 mi | 0% | 3 | Canapi, Murici |
| IBRACEL – INSTITUTO BRASILEIRO DE ASSESSORIA E CONSULTORIA INTEGRADO  A EDUCAÇÃO E AOS MUNICÍPIOS | 27000273000192 | 2 | R$ 3,3 mi | 4 | 2025–2026 | formação e acompanhamento R$ 3,3 mi | 100% | 0 | Colônia Leopoldina, Feira Grande |
| PEDAGOGICA DISTRIBUIDORA DE LIVROS & SERVICOS EDUCACIONAIS LTDA | 13344238000186 | 2 | R$ 3,0 mi | 3 | 2025–2026 | material didático e sistema de ensino R$ 3,0 mi | 100% | 2 | Feira Grande, Satuba |
| DIDATICOS EDITORA LTDA | 17164399000149 | 2 | R$ 1,7 mi | 2 | 2024–2025 | material didático e sistema de ensino R$ 1,7 mi | 100% | 0 | São Sebastião, Taquarana |
| TECH PLAY EDU LTDA | 57424668000183 | 2 | R$ 1,2 mi | 2 | 2025–2026 | software de gestão escolar R$ 1,2 mi | 100% | 0 | Girau do Ponciano, Flexeiras |
| GRAFICA E EDITORA POSIGRAF LTDA | 75104422000882 | 2 | R$ 1,1 mi | 3 | 2024–2026 | plataforma e conteúdo digital R$ 613 mil; avaliação, simulado e questões R$ 350 mil; material didático e sistema de ensino R$ 182 mil | 100% | 0 | São Sebastião, Taquarana |
| DISTRIBUIDORA DE PRODUTOS AGRESTE MERIDIONAL LTDA - ME | 40876269000150 | 2 | R$ 1,1 mi | 2 | 2026–2026 | material escolar (consumo) R$ 1,0 mi; formação e acompanhamento R$ 119 mil | 0% | 2 | Teotônio Vilela, Campo Alegre |
| ECO PARQUES E PISOS LTDA | 58131328000127 | 2 | R$ 1,0 mi | 2 | 2025–2025 | programa pedagógico (projetos, kits) R$ 1,0 mi | 0% | 2 | Craíbas, Girau do Ponciano |
| FAPEC - FUNDACAO ALAGOANA DE PESQUISA, EDUCACAO E CULTURA | 01073457000199 | 2 | R$ 912 mil | 3 | 2026–2026 | avaliação, simulado e questões R$ 450 mil; formação e acompanhamento R$ 231 mil; programa pedagógico (projetos, kits) R$ 231 mil | 100% | 1 | Santa Luzia do Norte, Satuba |
| RESULTE SOLUCOES E TECNOLOGIA DE INFORMACAO LTDA | 45258364000104 | 2 | R$ 783 mil | 2 | 2024–2025 | software de gestão escolar R$ 783 mil | 0% | 1 | Viçosa, Craíbas |
| PRONAI COMERCIO DE LIVROS LTDA | 10748147000118 | 2 | R$ 583 mil | 3 | 2026–2026 | programa pedagógico (projetos, kits) R$ 534 mil; material didático e sistema de ensino R$ 49 mil | 8% | 2 | Rio Largo, Flexeiras |
| G8 ARMARINHOS LTDA | 14232132000153 | 2 | R$ 541 mil | 2 | 2024–2024 | material escolar (consumo) R$ 541 mil | 0% | 2 | Delmiro Gouveia, Campo Alegre |

### Os maiores por tipo de solução (concorrência direta do EduTrilha)

**formação e acompanhamento** (R$ 107,0 mi; os 3 maiores têm 65%): LEARNING SET LTDA R$ 46,1 mi (8 redes: Barra de São Miguel, Coruripe, Porto Real do Colégio…); INNOV SOLUCOES EDUCATIVAS LTDA R$ 11,9 mi (3 redes: Canapi, Pão de Açúcar, São Miguel dos Campos); ASSOCIAÇÃO A2F SOCIAL E CONSULTORIA-INSTITUTO SUPERAR R$ 11,2 mi (2 redes: Rio Largo, São Miguel dos Campos); INSTITUTO DE DESENVOLVIMENTO SOCIOAMBIENTAL JOAO DE BARRO R$ 10,2 mi (2 redes: Feira Grande, Taquarana); INSTITUTO DE DESENVOLVIMENTO EDUCACIONAL E SOCIAL DO NORDESTE R$ 7,5 mi (1 rede: Pão de Açúcar); SISTEMA DE AVALIAÇÃO MONITORAMENTO E INTERVENÇÃO LTDA R$ 5,8 mi (1 rede: Rio Largo); THEP - INOVACAO SUSTENTAVEL LTDA R$ 4,2 mi (3 redes: Canapi, Porto Real do Colégio, União dos Palmares); IBRACEL – INSTITUTO BRASILEIRO DE ASSESSORIA E CONSULTORIA INTEGRADO  A EDUCAÇÃO E AOS MUNICÍPIOS R$ 3,3 mi (2 redes: Colônia Leopoldina, Feira Grande).

**material didático e sistema de ensino** (R$ 171,2 mi; os 3 maiores têm 37%): IMEPH INST META DE EDUC PESQUISA E FORMACAO DE RECURSOS HUMANOS LTDA R$ 28,6 mi (1 rede: Maceió); ESPIRAL EDITORA E DISTRIBUIDORA DE LIVROS UNIPESSOAL LTDA R$ 19,0 mi (5 redes: Colônia Leopoldina, Olivença, Santa Luzia do Norte…); empresa individual R$ 15,2 mi (6 redes: Capela, Coruripe, Jequiá da Praia…); ELEVA CAPACITAÇÃO E REPRESENTAÇÃO EDUCACIONAL R$ 13,8 mi (1 rede: Rio Largo); ANDRI SOLUCOES COMERCIO DE SUPRIMENTOS LTDA R$ 11,4 mi (1 rede: Rio Largo); INSTITUTO LER MAIS ENSINO EM LEITURA LTDA R$ 7,9 mi (2 redes: Arapiraca, Satuba); SEJA + EDITORA R$ 7,8 mi (3 redes: Arapiraca, Feira Grande, Lagoa da Canoa); PLANOS EDITORA DE LIVROS LTDA R$ 5,8 mi (1 rede: Maceió).

**avaliação, simulado e questões** (R$ 9,2 mi; os 3 maiores têm 82%): SEJA + EDITORA R$ 6,0 mi (1 rede: Arapiraca); empresa individual R$ 951 mil (1 rede: Delmiro Gouveia); INTERDISCIPLINAR EDUCACIONAL LTDA R$ 593 mil (1 rede: Piranhas); IMPACT AN94 COMERCIO VAREJISTA DE LIVRO LTDA R$ 468 mil (1 rede: Taquarana); FAPEC - FUNDACAO ALAGOANA DE PESQUISA, EDUCACAO E CULTURA R$ 450 mil (1 rede: Satuba); GRAFICA E EDITORA POSIGRAF LTDA R$ 350 mil (1 rede: Taquarana); ACERTIZA LT LTDA R$ 283 mil (1 rede: Jacaré dos Homens); HERBY VISION BRASIL - TECNOLOGIA EM EDUCACAO LTDA R$ 48 mil (1 rede: Teotônio Vilela).

**plataforma e conteúdo digital** (R$ 4,7 mi; os 3 maiores têm 64%): SERVICO NACIONAL DE APRENDIZAGEM INDUSTRIAL R$ 1,8 mi (1 rede: Maceió); empresa individual R$ 656 mil (1 rede: Girau do Ponciano); GRAFICA E EDITORA POSIGRAF LTDA R$ 613 mil (1 rede: São Sebastião); SEJA + EDITORA R$ 593 mil (1 rede: Feira Grande); INSTITUTO DE DESENVOLVIMENTO SOCIOAMBIENTAL JOAO DE BARRO R$ 500 mil (1 rede: Porto Calvo); SYSTEMIC EDITORA E DISTRIBUIDORA DE LIVRIOS R$ 494 mil (1 rede: Pilar); CURSOS PREPARATORIOS PASSEI LTDA R$ 65 mil (1 rede: São Miguel dos Campos); HERBY VISION BRASIL - TECNOLOGIA EM EDUCACAO LTDA R$ 24 mil (1 rede: Teotônio Vilela).

**programa pedagógico (projetos, kits)** (R$ 63,5 mi; os 3 maiores têm 43%): THEP - INOVACAO SUSTENTAVEL LTDA R$ 10,4 mi (4 redes: Campo Alegre, Canapi, São Sebastião…); PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA R$ 10,0 mi (3 redes: Canapi, Jacaré dos Homens, Rio Largo); AC COMERCIO LTDA R$ 7,0 mi (1 rede: União dos Palmares); EXPACER EDUCACAO EMPREENDEDORA LTDA R$ 5,5 mi (1 rede: São Miguel dos Campos); empresa individual R$ 4,9 mi (1 rede: Rio Largo); empresa individual R$ 3,3 mi (1 rede: Pilar); FUTURA SOLUCOES EDUCACIONAIS LTDA R$ 2,8 mi (1 rede: Girau do Ponciano); INNOVA TECNOLOGIA EDUCACIONAL LTDA R$ 2,1 mi (1 rede: Viçosa).

## 4. O que se vende

### Por tipo de solução e ano (prefeituras)

| Tipo (em negrito: o EduTrilha oferece) | 2023 | 2024 | 2025 | 2026 | 2026 contra 2024 | Redes que compraram em 2025–26 | R$ por aluno em 2025 (mediana de quem comprou) | Sem disputa |
|---|---|---|---|---|---|---|---|---|
| **material didático e sistema de ensino** | R$ 0,00 | R$ 43,7 mi | R$ 48,9 mi | R$ 78,6 mi | +80% | 31 | R$ 158,49 | 57% |
| **formação e acompanhamento** | R$ 0,00 | R$ 21,1 mi | R$ 44,9 mi | R$ 41,0 mi | +94% | 26 | R$ 79,94 | 97% |
| **programa pedagógico (projetos, kits)** | R$ 0,00 | R$ 16,6 mi | R$ 24,5 mi | R$ 22,4 mi | +35% | 24 | R$ 88,65 | 49% |
| cursos para alunos (profissionalizante, preparatório) | R$ 0,00 | R$ 9,0 mi | R$ 12,8 mi | R$ 27,8 mi | +209% | 8 | R$ 110,34 | 69% |
| material escolar (consumo) | R$ 0,00 | R$ 9,5 mi | R$ 5,2 mi | R$ 6,4 mi | -33% | 6 | R$ 147,95 | 0% |
| software de gestão escolar | R$ 48 mil | R$ 5,9 mi | R$ 6,6 mi | R$ 5,3 mi | -9% | 25 | R$ 43,94 | 56% |
| **avaliação, simulado e questões** | R$ 0,00 | R$ 6,7 mi | R$ 2,1 mi | R$ 450 mil | -93% | 5 | R$ 97,33 | 83% |
| robótica e equipamento | R$ 38 mil | R$ 3,8 mi | R$ 1,2 mi | R$ 1,3 mi | -66% | 5 | R$ 44,29 | 13% |
| **plataforma e conteúdo digital** | R$ 0,00 | R$ 593 mil | R$ 1,1 mi | R$ 3,0 mi | +402% | 7 | R$ 57,76 | 100% |

### Os 20 maiores contratos (prefeituras e estado)

| Rede | Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|---|
| Maceió | 2026 | R$ 22,4 mi | material didático e sistema de ensino | IMEPH INST META DE EDUC PESQUISA E FORMACAO DE RECURSOS HUMANOS LTDA | Pregão - Eletrônico | Registro de Preços para futura e eventual aquisição de livros de literatura infanto-juvenil e livros didáticos, destinados à composição de m… | https://pncp.gov.br/app/editais/26981455000129/2026/69 |
| Maceió | 2026 | R$ 15,4 mi | cursos para alunos (profissionalizante, preparatório) | NASCIMENTO PRODUCOES E SERVICOS LTDA | Pregão - Eletrônico | Contratação de empresa especializada para prestação de serviço de Treinamento e Qualificação Profissional, com a inclusão de insumos, estrut… | https://pncp.gov.br/app/editais/26981455000129/2026/25 |
| Igreja Nova | 2026 | R$ 12,4 mi | cursos para alunos (profissionalizante, preparatório) | SERVIÇO NACIONAL DE APRENDIZAGEM INSDUTRIAL (SENAI) | Inexigibilidade | Contratação de empresa(s) especializadas (s) para realização de cursos profissionalizante para os alunos do ensino fundamental e EJA da rede… | https://pncp.gov.br/app/editais/12242350000143/2026/41 |
| Rio Largo | 2026 | R$ 9,2 mi | formação e acompanhamento | LEARNING SET SERVIÇOS DE PSICOLOGIA LTDA | Inexigibilidade | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA EM PRESTAÇÃO DE SERVIÇOS DE FORMAÇÃO CONTINUADA PARA PROFESSORES E DEMAIS SERVIDORES DA REDE DE ENSINO … | https://pncp.gov.br/app/editais/12200168000120/2026/30 |
| Rio Largo | 2024 | R$ 8,9 mi | cursos para alunos (profissionalizante, preparatório) | ASSOCIAÇÃO A2F SOCIAL E CONSULTORIA-INSTITUTO SUPERAR | Inexigibilidade | O presente instrumento tem por objeto a Contratação de empresa para ministrar Curso presencial para Treinamento e Aperfeiçoamento Profission… | https://pncp.gov.br/app/editais/12200168000120/2024/50 |
| Rio Largo | 2024 | R$ 8,3 mi | formação e acompanhamento | LEARNING SET SERVIÇOS DE PSICOLOGIA LTDA | Inexigibilidade | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA EM PRESTAÇÃO DE SERVIÇOS DE FORMAÇÃO CONTINUADA PARA PROFESSORES E DEMAIS REDES DE ENSINO DO MUNICÍPIO … | https://pncp.gov.br/app/editais/12200168000120/2024/357 |
| Maragogi | 2024 | R$ 7,8 mi | material escolar (consumo) | empresa individual | Pregão - Eletrônico | contratação de empresa especializada no fornecimento de kits escolares, para os alunos matriculados na rede pública de ensino da Prefeitura … | https://pncp.gov.br/app/editais/12248522000196/2024/26 |
| Rio Largo | 2026 | R$ 7,4 mi | material didático e sistema de ensino | ELEVA CAPACITAÇÃO E REPRESENTAÇÃO EDUCACIONAL | Inexigibilidade | AQUISIÇÃO DE LIVROS DIDÁTICOS, QUE ATENDERAM OS ALUNOS DA EDUCAÇÃO INFANTIL (05 ANOS); ANOS INICIAIS DO ENSINO FUNDAMENTAL (1º AO 5° ANO) E … | https://pncp.gov.br/app/editais/12200168000120/2026/140 |
| Coruripe | 2025 | R$ 7,3 mi | formação e acompanhamento | LEARNING SET SERVIÇOS DE PSICOLOGIA LTDA | Inexigibilidade | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA EM SERVIÇOS TÉCNICOS EDUCACIONAIS PARA ORGANIZAÇÃO E REALIZAÇÃO DO PROGRAMA DE FORMAÇÃO CONTINUADA NA R… | https://pncp.gov.br/app/editais/12264230000147/2025/4 |
| União dos Palmares | 2024 | R$ 7,0 mi | programa pedagógico (projetos, kits) | AC COMERCIO LTDA | Pregão - Eletrônico | Aquisição de material educativo e pedagógico | https://pncp.gov.br/app/editais/12332946000134/2024/41 |
| Rio Largo | 2026 | R$ 6,0 mi | material didático e sistema de ensino | ELEVA CAPACITAÇÃO E REPRESENTAÇÃO EDUCACIONAL | Inexigibilidade | AQUISIÇÃO DE LIVROS DIDÁTICOS PARA OS ALUNOS DO 1º ANO AO 9º ANO DO ENSINO FUNDAMENTAL. | https://pncp.gov.br/app/editais/12200168000120/2026/52 |
| Arapiraca | 2024 | R$ 6,0 mi | avaliação, simulado e questões | SEJA + EDUCACAO E CULTURA LTDA | Inexigibilidade | Contratação, por inexigibilidade, de empresa para Aquisição de Livros Didáticos complementar com apoio pedagógico da Coleção Saeb Brasil Plu… | https://pncp.gov.br/app/editais/12198693000158/2024/101 |
| Rio Largo | 2025 | R$ 5,9 mi | programa pedagógico (projetos, kits) | PAE EDITORA E DISTRIBUIDORA DE LIVROS LTDA | Pregão - Eletrônico | Registro de preço para aquisição de materiais lúdicos e pedagógicos | https://pncp.gov.br/app/editais/12200168000120/2025/253 |
| Satuba | 2024 | R$ 5,9 mi | material didático e sistema de ensino | INSTITUTO LER MAIS ENSINO EM LEITURA LTDA | Inexigibilidade | Aquisição de Livros Didáticos para crianças do segundo período da educação infantil, matriculados na rede de ensino do Município de Satuba/A… | https://pncp.gov.br/app/editais/12200333000143/2024/18 |
| Rio Largo | 2025 | R$ 5,8 mi | formação e acompanhamento | SISTEMA DE AVALIAÇÃO MONITORAMENTO E INTERVENÇÃO LTDA | Inexigibilidade | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA EM PRSTAÇÃO DE SERVIÇOS DE GESTÃO DA APRENDIZAGEM ATRÁVES DO SISTEMA DE AVALIAÇÃO E MONITORAMENTO EDUCA… | https://pncp.gov.br/app/editais/12200168000120/2025/301 |
| Rio Largo | 2024 | R$ 5,7 mi | material didático e sistema de ensino | ANDRI SOLUCOES COMERCIO DE SUPRIMENTOS LTDA | Pregão - Eletrônico | Aquisição de Kits Didáticos Pedagógicos | https://pncp.gov.br/app/editais/12200168000120/2024/257 |
| Rio Largo | 2024 | R$ 5,7 mi | material didático e sistema de ensino | ANDRI SOLUCOES COMERCIO DE SUPRIMENTOS EIRELI-EPP | Pregão - Eletrônico | AQUISIÇÃO DE KIT DIDÁTICOS PEDAGÓGICOS PARA ATENDER AS NECESSIDADES DO MUNICÍPIO | https://pncp.gov.br/app/editais/12200168000120/2024/305 |
| São Miguel dos Campos | 2025 | R$ 5,6 mi | formação e acompanhamento | INSTITUTO SUPERAR | Dispensa | CONTRATAÇÃO DE PESSOA JURÍDICA ESPECIALIZADA NA PRESTAÇÃO DE SERVIÇOS DE FORMAÇÃO PEDAGÓGICA (EJA PROFISSIONALIZANTE E PÓS GRADUAÇÃO), DIREC… | https://pncp.gov.br/app/editais/12264222000109/2025/107 |
| São Miguel dos Campos | 2025 | R$ 5,6 mi | formação e acompanhamento | INSTITUTO SUPERAR | Inexigibilidade | PRESTAÇÃO DE SERVIÇOS DE FORMAÇÃO PEDAGÓGICA (EJA PROFISSIONALIZANTE E PÓS GRADUAÇÃO), DIRECIONADOS PARA ALUNOS E PROFESSORES DA EJA E SERVI… | https://pncp.gov.br/app/editais/12264222000109/2025/114 |
| Rio Largo | 2025 | R$ 5,5 mi | formação e acompanhamento | LEARNING SET SERVIÇOS DE PSICOLOGIA LTDA | Inexigibilidade | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA EM CURSO DE FORMAÇÃO CONTINUADA VOLTADA PARA OS ESTUDANTES DO 7º E 9° ANOS DO ENSINO FUNDAMENTAL, COM F… | https://pncp.gov.br/app/editais/12200168000120/2025/185 |

### Preço unitário por produto (itens das compras que entraram)

Produto lido na descrição de cada item (papelaria, buffet, equipamento e aluguel ficam fora). Quartis do preço unitário homologado: 25% pagaram até o primeiro número, metade até o do meio, 75% até o último. Só combinações com 5 itens ou mais.

| Produto | Unidade | Itens | Redes | Preço unitário (25% / mediana / 75%) | Exemplo perto da mediana |
|---|---|---|---|---|---|
| banco de questões, simulado e avaliação | kit | 47 | 4 | R$ 230,00 / R$ 413,00 / R$ 670,40 | KIT MATERIAL PEDAGÓGICO SEMIESTRUTURADO VIDA E LINGUAGEM PARA PROFESSO |
| banco de questões, simulado e avaliação | unidade | 16 | 3 | R$ 350,00 / R$ 350,00 / R$ 514,37 | Livro Didático conteúdo: língua portuguesa, definição: coleção discipl |
| formação de professores | unidade | 18 | 9 | R$ 392 mil / R$ 1,2 mi / R$ 5,5 mi | CONTRATAÇÃO DIRETA, POR INEXIGIBILIDADE DE LICITAÇÃO, PARA EXECUÇÃO DO |
| formação de professores | kit | 12 | 2 | R$ 270,00 / R$ 320,00 / R$ 329,28 | IDENTIDADE EM CONSTRUÇÃO 6º ANO - ALUNO. Especificação: Material do al |
| livro didático, apostila e sistema de ensino | unidade | 218 | 16 | R$ 157,00 / R$ 239,90 / R$ 569,12 | Livro do Aluno 6º Ano. Livro Didático Coleção dos Sonhos. Especificaçã |
| livro didático, apostila e sistema de ensino | kit | 26 | 4 | R$ 400,00 / R$ 424,95 / R$ 491,60 | Língua Portuguesa - 5º ano KIT PROFESSOR (Catálogo). Especificação: Lí |
| livro paradidático e literatura | unidade | 184 | 18 | R$ 70,40 / R$ 174,50 / R$ 373,46 | 2INFV2 - LIVRO TECNOLOGIA PARA CRIANÇAS VOL.02 - EDITORA KRIEDUC |
| livro paradidático e literatura | kit | 88 | 6 | R$ 246,96 / R$ 435,00 / R$ 556,13 | PROJETO DINÂMICO INFANTIL 2 ANOS: LIVRO PRIMEIROS PASSOS (2 ANOS) EDIÇ |
| plataforma e licença digital | unidade | 17 | 11 | R$ 411,16 / R$ 17 mil / R$ 58 mil | PARQUINHO COMPLETO - PLAYGROUND 2 TORRES, PARQUE INFANTIL COLORIDO COM |

### Compras de 2026 sem resultado publicado (possível janela)

**Fato**: 17 compras de 2026 nas categorias do EduTrilha estão no PNCP sem fornecedor nem valor homologado, R$ 39,4 mi estimados. Podem estar em andamento, desertas ou só sem atualização: conferir no link.

| Rede | Publicada | Estimado | Tipo | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|
| Boca da Mata | 2026-04-17 | R$ 10,6 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | A Secretaria Municipal de Educação de Boca da Mata identificou a necessidade de aquisição de mobiliário escolar, incluin… | https://pncp.gov.br/app/editais/06079282000140/2026/3 |
| Murici | 2026-07-31 | R$ 5,5 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | Registro de preços para eventual e futura contratação de empresa especializada no fornecimento de solução pedagógica est… | https://pncp.gov.br/app/editais/12332953000136/2026/32 |
| Porto Calvo | 2026-03-16 | R$ 4,9 mi | material didático e sistema de ensino | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA FUTURA E EVENTUAL CONTRATAÇÃO DE EMPRESA ESPECIALIZADA NO FORNECIMENTO DE MATERIAL DIDÁTICO-PEDA… | https://pncp.gov.br/app/editais/12366720000154/2026/8 |
| Campo Alegre | 2026-12-16 | R$ 4,8 mi | material didático e sistema de ensino | Pregão - Eletrônico | AQUISIÇÃO DE KITS DE LIVROS DIDÁTICOS | https://pncp.gov.br/app/editais/30499757000132/2026/21 |
| Ibateguara | 2026-04-01 | R$ 3,3 mi | avaliação, simulado e questões | Pregão - Eletrônico | Contratação de empresa especializada para fornecimento de material pedagógico sistematizado destinado ao acompanhamento … | https://pncp.gov.br/app/editais/12332961000182/2026/10 |
| Murici | 2026-03-02 | R$ 2,3 mi | material didático e sistema de ensino | Pregão - Eletrônico | Registro de preços para futura e eventual contratação de empresa especializada no fornecimento de material didático peda… | https://pncp.gov.br/app/editais/12332953000136/2026/6 |
| Marechal Deodoro | 2026-02-23 | R$ 1,9 mi | formação e acompanhamento | Pregão - Eletrônico | Contratação de empresa especializada para assessoria em gestão da aprendizagem no âmbito do Município de Marechal Deodor… | https://pncp.gov.br/app/editais/12200275000158/2026/23 |
| Porto Calvo | 2026-09-25 | R$ 1,4 mi | material didático e sistema de ensino | Pregão - Eletrônico | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA PARA O FORNECIMENTO DE SOLUÇÕES DIDÁTICO-PEDAGÓGICAS INTEGRADAS DESTINADAS AO FORNE… | https://pncp.gov.br/app/editais/12366720000154/2026/23 |
| Limoeiro de Anadia | 2026-03-11 | R$ 1,2 mi | programa pedagógico (projetos, kits) | Inexigibilidade | Contratação de Solução Educacional Integrada, para implantação do Programa de Ensino de Empreendedorismo na rede municip… | https://pncp.gov.br/app/editais/12207403000195/2026/34 |
| Canapi | 2026-03-18 | R$ 1,1 mi | material didático e sistema de ensino | Pregão - Eletrônico | Registro de Preços para aquisição de material didático-pedagógico sistematizado, destinado ao aprimoramento do processo … | https://pncp.gov.br/app/editais/12367892000142/2026/40 |
| São Brás | 2026-12-17 | R$ 823 mil | programa pedagógico (projetos, kits) | Pregão - Eletrônico | [LICITANET] - Registro de Preços para futura e eventual aquisição, sob demanda e de forma parcelada, de materiais de exp… | https://pncp.gov.br/app/editais/12207437000180/2026/11 |
| Porto Real do Colégio | 2026-02-20 | R$ 699 mil | formação e acompanhamento | Inexigibilidade | CONTRATAÇÃO DE INSTITUIÇÃO PARA PRESTAÇÃO DE SERVIÇOS DE CAPACITAÇÃO PARA OS PROFISSIONAIS DA REDE MUNICIPAL DE ENSINO D… | https://pncp.gov.br/app/editais/12207429000133/2026/13 |
| Ibateguara | 2026-06-05 | R$ 421 mil | programa pedagógico (projetos, kits) | Pregão - Eletrônico | Registro de Preços para futura e eventual aquisição de material permanente, especialmente equipamentos da linha branca e… | https://pncp.gov.br/app/editais/12332961000182/2026/18 |
| Porto Real do Colégio | 2026-12-15 | R$ 300 mil | programa pedagógico (projetos, kits) | Inexigibilidade | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA PARA REALIZAÇÃO DE AÇÃO FORMATIVA CONTINUADA, COM ACOMPANHAMENTO TÉCNICO-PEDAGÓGICO… | https://pncp.gov.br/app/editais/12207429000133/2026/131 |
| Porto Real do Colégio | 2026-12-09 | R$ 100 mil | programa pedagógico (projetos, kits) | Inexigibilidade | CONTRATAÇÃODE EMPRESA ESPECIALIZADA PARA CONSULTORIA TÉCNICO PEDAGÓGICA ESPECIAUZADA PARAA ESTRUTURAÇÃODO REFERENCIALCUR… | https://pncp.gov.br/app/editais/12207429000133/2026/129 |
| Maravilha | 2026-07-10 | R$ 10 mil | programa pedagógico (projetos, kits) | Dispensa | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA PARA AQUISIÇÃO DE 01 KIT SAÚDE (MATERIAL PEDAGÓGICO) DESTINADOS AS AÇÕES E CAMPANHA… | https://pncp.gov.br/app/editais/12251286000167/2026/15 |
| Maceió | 2026-10-02 | R$ 7 mil | programa pedagógico (projetos, kits) | Dispensa | AQUISIÇÃO DE MATERIAIS PEDAGÓGICOS ESPORTIVOS | https://pncp.gov.br/app/editais/19406627000175/2026/7 |

## 5. Quem perdeu dinheiro

### 5a. VAAR do Fundeb

O VAAR é a parte do Fundeb paga pela União a quem cumpre condições (I: diretor escolhido por mérito ou consulta; II: 80% dos alunos no Saeb; III: reduzir a desigualdade de aprendizagem; IV: regime de colaboração com o estado; V: currículo pela BNCC) e melhora aprendizagem e atendimento. Quem não se habilita fica sem nada no ano.

**Fatos** (FNDE):

| Ano | Redes que receberam | Valor | Redes sem VAAR | Condição que mais falhou | VAAR por matrícula de quem recebeu (mediana) |
|---|---|---|---|---|---|
| 2023 | 36 | R$ 30,0 mi | 66 | — | R$ 111,08 |
| 2024 | 59 | R$ 67,6 mi | 43 | — | R$ 132,31 |
| 2025 | 80 | R$ 170,3 mi | 22 | III (17) | R$ 495,71 |
| 2026 (previsto) | 83 | R$ 225,1 mi | 19 | III (17) | R$ 674,14 |
| 2027 (habilitação) | 100 | — | 2 | III (3) | R$ 674,14 |

**Quem perdeu o VAAR que já recebia** (recebeu num ano e ficou sem em ano seguinte). Perda estimada, conservadora: o último VAAR que a própria rede recebeu, repetido em cada ano sem (o VAAR do estado quase dobrou de 2024 para 2026, então a perda real tende a ser maior). Quem nunca recebeu: mediana do VAAR por matrícula de quem recebeu no ano × matrículas da rede. 💡 Estimativa, não dado.

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 (previsto) | 2027 | Por quê (último ano sem) | Perda estimada 2023–27 |
|---|---|---|---|---|---|---|---|---|
| Maceió | 59.315 | R$ 7,3 mi | R$ 13,3 mi | **sem** | **sem** | habilitado | falhou III | R$ 26,5 mi |
| Arapiraca | 32.435 | R$ 3,4 mi | R$ 6,5 mi | **sem** | **sem** | habilitado | falhou III | R$ 12,9 mi |
| Teotônio Vilela | 13.971 | **sem** | R$ 3,0 mi | R$ 6,3 mi | R$ 8,9 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 8,9 mi |
| Delmiro Gouveia | 8.924 | R$ 1,2 mi | **sem** | **sem** | **sem** | habilitado | falhou III | R$ 3,6 mi |
| Porto Real do Colégio | 3.176 | **sem** | R$ 726 mil | R$ 1,5 mi | R$ 2,3 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 2,3 mi |
| Olivença | 3.117 | **sem** | **sem** | R$ 1,8 mi | R$ 2,1 mi | não habilitado | Não cumpriu a condicionalidade III | R$ 2,1 mi |
| Campo Alegre | 12.517 | R$ 525 mil | R$ 946 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,9 mi |
| Paripueira | 2.899 | R$ 419 mil | R$ 753 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,5 mi |
| São José da Tapera | 6.715 | R$ 365 mil | R$ 656 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,3 mi |
| Junqueiro | 4.524 | R$ 273 mil | R$ 524 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,0 mi |
| Igreja Nova | 4.894 | **sem** | R$ 498 mil | **sem** | **sem** | habilitado | falhou III | R$ 996 mil |
| Matriz de Camaragibe | 4.866 | **sem** | R$ 492 mil | **sem** | **sem** | habilitado | falhou III | R$ 985 mil |
| Messias | 3.443 | **sem** | R$ 328 mil | **sem** | **sem** | habilitado | falhou III | R$ 655 mil |
| Anadia | 3.084 | **sem** | R$ 290 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 581 mil |
| Coité do Nóia | 2.433 | **sem** | R$ 241 mil | **sem** | **sem** | habilitado | falhou III | R$ 483 mil |
| Barra de Santo Antônio | 3.157 | R$ 413 mil | **sem** | R$ 1,7 mi | R$ 1,0 mi | habilitado | sem dado do motivo | R$ 413 mil |
| Minador do Negrão | 1.197 | R$ 68 mil | R$ 141 mil | **sem** | **sem** | habilitado | falhou III | R$ 282 mil |
| Belém | 1.582 | **sem** | R$ 183 mil | **sem** | R$ 569 mil | habilitado | não ganhou aprendizagem nem atendimento | R$ 183 mil |

**Nunca recebeu de 2023 a 2026**: 6 redes. As 25 maiores pela perda estimada de 2025 a 2027:

| Rede | Matrículas | Por quê em 2025 | Por quê em 2026 | 2027 | Perda estimada 2025–27 |
|---|---|---|---|---|---|
| Marechal Deodoro | 12.094 | falhou III | falhou III | habilitado | R$ 14,1 mi |
| Palmeira dos Índios | 10.194 | falhou III | falhou III | habilitado | R$ 11,9 mi |
| Batalha | 3.761 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 4,4 mi |
| Quebrangulo | 3.026 | falhou III | falhou III | habilitado | R$ 3,5 mi |
| Carneiros | 2.350 | falhou III | falhou III | habilitado | R$ 2,7 mi |
| Jequiá da Praia | 2.198 | falhou III | falhou III | habilitado | R$ 2,6 mi |

**Não habilitadas para 2027** (3): Olivença (não cumpriu a condicionalidade iii); Porto Real do Colégio (não cumpriu a condicionalidade iii); Teotônio Vilela (não cumpriu a condicionalidade iii).

### 5b. ICMS educacional

**Regra (fato)**: Lei 5.981/1997, com a Lei 9.763/2025; Portaria Conjunta Seplag/Seduc 12/2025. Índice Índice Municipal de Qualidade Educacional de Alagoas (IQEAL), 18% da cota municipal do ICMS, ano 2026. Fonte: Sefaz-AL, Índices de Participação dos Municípios no ICMS (Anexo II). O bolo é fixo: o que uma rede ganha, outra perde. Um passo = a nota do IQEAL subir 0,01.

**Fatos**: 66 de 102 redes estão abaixo da média do estado no índice educacional. Se todas chegassem à média, entrariam R$ 38,7 mi por ano nessas redes (dinheiro que hoje vai para as acima da média).

**Nota em queda** (11 redes):

| Rede | De | Para | Nota antes | Nota depois |
|---|---|---|---|---|
| Roteiro | 2025 | 2027 | 0,5723 | 0,4186 |
| Campo Grande | 2025 | 2027 | 0,6035 | 0,4879 |
| Porto Real do Colégio | 2025 | 2027 | 0,7023 | 0,6022 |
| Craíbas | 2025 | 2027 | 0,5246 | 0,4300 |
| Paripueira | 2025 | 2027 | 0,4271 | 0,3783 |
| Inhapi | 2025 | 2027 | 0,6276 | 0,5867 |
| Olho d'Água Grande | 2025 | 2027 | 0,7194 | 0,6863 |
| Passo de Camaragibe | 2025 | 2027 | 0,4136 | 0,3886 |
| Lagoa da Canoa | 2025 | 2027 | 0,4355 | 0,4146 |
| Porto de Pedras | 2025 | 2027 | 0,3468 | 0,3366 |
| São Miguel dos Milagres | 2025 | 2027 | 0,3877 | 0,3815 |

As 30 redes que mais deixam de ganhar (distância até a média do estado, em R$ por ano):

| Rede | Matrículas | Posição no estado | Índice educacional | ICMS educacional estimado | Parte do ICMS da rede que vem da educação | Valor de um passo/ano | Deixa de ganhar até a média/ano |
|---|---|---|---|---|---|---|---|
| Porto de Pedras | 2.231 | 102º de 102 | 0,3366 | R$ 2,3 mi | 17,0% | R$ 70 mil | R$ 1,3 mi |
| Paulo Jacinto | 1.208 | 101º de 102 | 0,3672 | R$ 2,5 mi | 38,6% | R$ 70 mil | R$ 1,1 mi |
| Joaquim Gomes | 3.569 | 100º de 102 | 0,3692 | R$ 2,5 mi | 25,1% | R$ 70 mil | R$ 1,1 mi |
| Maceió | 59.315 | 99º de 102 | 0,3695 | R$ 2,4 mi | 0,7% | R$ 70 mil | R$ 1,0 mi |
| Barra de Santo Antônio | 3.157 | 98º de 102 | 0,3725 | R$ 2,5 mi | 38,9% | R$ 70 mil | R$ 1,0 mi |
| Olho d'Água do Casado | 2.016 | 97º de 102 | 0,3782 | R$ 2,5 mi | 36,0% | R$ 70 mil | R$ 988 mil |
| Paripueira | 2.899 | 96º de 102 | 0,3783 | R$ 2,7 mi | 27,8% | R$ 70 mil | R$ 988 mil |
| São Miguel dos Milagres | 2.176 | 95º de 102 | 0,3815 | R$ 2,8 mi | 38,8% | R$ 70 mil | R$ 965 mil |
| Tanque d'Arca | 1.259 | 94º de 102 | 0,3818 | R$ 2,7 mi | 38,1% | R$ 70 mil | R$ 963 mil |
| Delmiro Gouveia | 8.924 | 93º de 102 | 0,3819 | R$ 3,4 mi | 5,4% | R$ 70 mil | R$ 962 mil |
| São Luís do Quitunde | 5.286 | 92º de 102 | 0,3835 | R$ 2,5 mi | 12,8% | R$ 70 mil | R$ 951 mil |
| Estrela de Alagoas | 3.530 | 91º de 102 | 0,3856 | R$ 2,1 mi | 25,6% | R$ 70 mil | R$ 936 mil |
| Matriz de Camaragibe | 4.866 | 90º de 102 | 0,3857 | R$ 2,5 mi | 19,6% | R$ 70 mil | R$ 936 mil |
| Passo de Camaragibe | 3.140 | 89º de 102 | 0,3886 | R$ 2,8 mi | 32,0% | R$ 70 mil | R$ 915 mil |
| Rio Largo | 17.811 | 88º de 102 | 0,3932 | R$ 2,8 mi | 6,7% | R$ 70 mil | R$ 883 mil |
| Minador do Negrão | 1.197 | 87º de 102 | 0,3940 | R$ 2,7 mi | 36,5% | R$ 70 mil | R$ 877 mil |
| Maragogi | 6.634 | 86º de 102 | 0,3953 | R$ 2,8 mi | 13,3% | R$ 70 mil | R$ 868 mil |
| Coqueiro Seco | 1.160 | 85º de 102 | 0,3963 | R$ 2,8 mi | 39,9% | R$ 70 mil | R$ 861 mil |
| Feira Grande | 4.773 | 84º de 102 | 0,4054 | R$ 2,2 mi | 26,3% | R$ 70 mil | R$ 797 mil |
| Santana do Ipanema | 7.309 | 83º de 102 | 0,4079 | R$ 3,0 mi | 17,9% | R$ 70 mil | R$ 780 mil |
| Viçosa | 4.147 | 82º de 102 | 0,4081 | R$ 3,1 mi | 21,0% | R$ 70 mil | R$ 778 mil |
| Japaratinga | 2.035 | 81º de 102 | 0,4113 | R$ 2,7 mi | 44,5% | R$ 70 mil | R$ 756 mil |
| Palmeira dos Índios | 10.194 | 80º de 102 | 0,4122 | R$ 3,0 mi | 14,2% | R$ 70 mil | R$ 750 mil |
| Piranhas | 4.638 | 79º de 102 | 0,4140 | R$ 3,9 mi | 5,7% | R$ 70 mil | R$ 737 mil |
| Lagoa da Canoa | 5.139 | 78º de 102 | 0,4146 | R$ 2,3 mi | 31,2% | R$ 70 mil | R$ 733 mil |
| Pindoba | 489 | 77º de 102 | 0,4180 | R$ 2,8 mi | 40,9% | R$ 70 mil | R$ 709 mil |
| Roteiro | 1.751 | 76º de 102 | 0,4186 | R$ 2,7 mi | 24,8% | R$ 70 mil | R$ 705 mil |
| Messias | 3.443 | 75º de 102 | 0,4203 | R$ 3,1 mi | 33,1% | R$ 70 mil | R$ 693 mil |
| Olho d'Água das Flores | 4.306 | 74º de 102 | 0,4267 | R$ 3,2 mi | 28,5% | R$ 70 mil | R$ 648 mil |
| Craíbas | 7.375 | 73º de 102 | 0,4300 | R$ 2,4 mi | 8,4% | R$ 70 mil | R$ 625 mil |

## 6. Cruzamento: quem perde, o que compra, e o preço do EduTrilha

**Parâmetros de preço (fatos do próprio mercado)**

- Quanto uma rede de AL que compra gasta por aluno por ano no que o EduTrilha oferece (2024–26, média dos anos com compra): 25% até R$ 78,88, metade até R$ 244,01, 75% até R$ 520,18 (49 redes).
- Teto da dispensa por valor (Lei 14.133, art. 75, II), maior valor visto em AL em 2026: R$ 64 mil. Abaixo dele a rede compra direto, com três orçamentos, sem licitação.
- Preço unitário de referência por produto: seção 4 (livro, kit, licença, hora de formação, avaliação).

**Como as redes compram o que o EduTrilha oferece (fato)**:

| Caminho | Valor | Parte |
|---|---|---|
| inexigibilidade: notória especialização ou treinamento (art. 74, III) | R$ 120,9 mi | 34% |
| pregão por ata de registro de preço ou adesão | R$ 97,5 mi | 27% |
| inexigibilidade: fornecedor exclusivo (art. 74, I) | R$ 90,5 mi | 25% |
| inexigibilidade: outra | R$ 25,0 mi | 7% |
| pregão ou concorrência | R$ 12,9 mi | 4% |
| dispensa: instituição sem fins lucrativos, pesquisa ou ensino (art. 75, XV) | R$ 7,7 mi | 2% |
| dispensa por valor (art. 75, II) | R$ 1,2 mi | 0% |
| dispensa: outra | R$ 41 mil | 0% |

### Lista de oportunidade

Ordem: dinheiro em jogo por ano = VAAR estimado que a rede deixa de receber (média dos anos sem, 2025–27) + o que deixa de ganhar no ICMS até a média. Não é nota: cada coluna fica visível. Faixa de preço = matrículas × R$ por aluno do mercado (25% a mediana), só como parâmetro. R$ por aluno que cabe na dispensa = teto da dispensa ÷ matrículas (abaixo disso, compra direta). 💡 Retorno = dinheiro em jogo ÷ preço do meio da faixa.

| Rede | Matrículas | VAAR perdido/ano (est.) | ICMS até a média/ano | Sem VAAR em 2027 | Ideb anos iniciais | O que comprou 2024–26 (maiores) | Principal fornecedor no que o EduTrilha oferece | Faixa de preço/ano | R$ por aluno/ano que cabe na dispensa | 💡 Retorno |
|---|---|---|---|---|---|---|---|---|---|---|
| Maceió | 59.315 | R$ 8,8 mi | R$ 1,0 mi | — | 5,6 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 39,4 mi; cursos para alunos (profissionalizante, preparatório) R$ 18,1 mi; formação e acompanhamento R$ 2,7 mi | IMEPH INST META DE EDUC PESQUISA E FORMACAO DE RECURSOS HUMANOS LTDA | R$ 4,7 mi a R$ 14,5 mi | R$ 1,07 | 0,7× |
| Arapiraca | 32.435 | R$ 4,3 mi | R$ 576 mil | — | 6,3 (2025, acima do Brasil) | material didático e sistema de ensino R$ 7,8 mi; avaliação, simulado e questões R$ 6,0 mi; software de gestão escolar R$ 5,0 mi | SEJA + EDUCACAO E CULTURA LTDA | R$ 2,6 mi a R$ 7,9 mi | R$ 1,96 | 0,6× |
| Palmeira dos Índios | 10.194 | R$ 4,0 mi | R$ 750 mil | — | 6,1 (2025, na média do Brasil) | material didático e sistema de ensino R$ 255 mil; programa pedagógico (projetos, kits) R$ 171 mil | BM COMERCIO E SERVIÇOS LTDA | R$ 804 mil a R$ 2,5 mi | R$ 6,24 | 1,9× |
| Marechal Deodoro | 12.094 | R$ 4,7 mi | R$ 0,00 | — | 6,5 (2025, acima do Brasil) | material didático e sistema de ensino R$ 2,7 mi; cursos para alunos (profissionalizante, preparatório) R$ 2,1 mi; programa pedagógico (projetos, kits) R$ 999 mil | EDIÇÕES IPDH – GRAFICA, EDITORA E SERVIÇOS | R$ 954 mil a R$ 3,0 mi | R$ 5,26 | 1,6× |
| Teotônio Vilela | 13.971 | R$ 3,0 mi | R$ 0,00 | sim | 8,7 (2025, acima do Brasil) | material didático e sistema de ensino R$ 5,9 mi; programa pedagógico (projetos, kits) R$ 5,6 mi; material escolar (consumo) R$ 3,5 mi | THEP - INOVACAO SUSTENTAVEL LTDA | R$ 1,1 mi a R$ 3,4 mi | R$ 4,55 | 0,9× |
| Batalha | 3.761 | R$ 1,5 mi | R$ 360 mil | — | 6,3 (2025, acima do Brasil) | software de gestão escolar R$ 956 mil | — | R$ 297 mil a R$ 918 mil | R$ 16,91 | 2,0× |
| Delmiro Gouveia | 8.924 | R$ 806 mil | R$ 962 mil | — | 5,3 (2025, abaixo do Brasil) | material escolar (consumo) R$ 4,2 mi; avaliação, simulado e questões R$ 951 mil; software de gestão escolar R$ 795 mil | empresa individual | R$ 704 mil a R$ 2,2 mi | R$ 7,13 | 0,8× |
| Paripueira | 2.899 | R$ 502 mil | R$ 988 mil | — | 5,1 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 229 mil a R$ 707 mil | R$ 21,94 | 2,1× |
| Quebrangulo | 3.026 | R$ 1,2 mi | R$ 294 mil | — | 6,8 (2025, acima do Brasil) | formação e acompanhamento R$ 84 mil; software de gestão escolar R$ 62 mil | : ROCHA E SANTOS CONSULTORIA E ASSESSORIA EM GESTÃO PÚBLICA LTDA | R$ 239 mil a R$ 738 mil | R$ 21,02 | 2,0× |
| Carneiros | 2.350 | R$ 916 mil | R$ 368 mil | — | 5,7 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 185 mil a R$ 573 mil | R$ 27,06 | 2,2× |
| Porto de Pedras | 2.231 | R$ 0,00 | R$ 1,3 mi | — | 5,9 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 176 mil a R$ 544 mil | R$ 28,51 | 2,4× |
| Matriz de Camaragibe | 4.866 | R$ 328 mil | R$ 936 mil | — | 5,4 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 384 mil a R$ 1,2 mi | R$ 13,07 | 1,1× |
| Inhapi | 4.770 | R$ 1,1 mi | R$ 0,00 | — | 6,6 (2025, acima do Brasil) | nada no PNCP | — | R$ 376 mil a R$ 1,2 mi | R$ 13,33 | 0,9× |
| Paulo Jacinto | 1.208 | R$ 0,00 | R$ 1,1 mi | — | 6,2 (2025, acima do Brasil) | nada no PNCP | — | R$ 95 mil a R$ 295 mil | R$ 52,65 | 3,6× |
| Joaquim Gomes | 3.569 | R$ 0,00 | R$ 1,1 mi | — | 5,3 (2025, abaixo do Brasil) | material escolar (consumo) R$ 209 mil | — | R$ 282 mil a R$ 871 mil | R$ 17,82 | 1,2× |
| Barra de Santo Antônio | 3.157 | R$ 0,00 | R$ 1,0 mi | — | 5,2 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 249 mil a R$ 770 mil | R$ 20,15 | 1,3× |
| Olho d'Água do Casado | 2.016 | R$ 0,00 | R$ 988 mil | — | 5,0 (2025, abaixo do Brasil) | robótica e equipamento R$ 480 mil | — | R$ 159 mil a R$ 492 mil | R$ 31,55 | 2,0× |
| Minador do Negrão | 1.197 | R$ 94 mil | R$ 877 mil | — | 5,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 94 mil a R$ 292 mil | R$ 53,13 | 3,3× |
| São Miguel dos Milagres | 2.176 | R$ 0,00 | R$ 965 mil | — | 5,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 172 mil a R$ 531 mil | R$ 29,23 | 1,8× |
| Tanque d'Arca | 1.259 | R$ 0,00 | R$ 963 mil | — | 6,3 (2025, acima do Brasil) | nada no PNCP | — | R$ 99 mil a R$ 307 mil | R$ 50,52 | 3,1× |
| São Luís do Quitunde | 5.286 | R$ 0,00 | R$ 951 mil | — | 5,9 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 65 mil | BUARQUE TREINAMENTOS E COMERCIO LTDA | R$ 417 mil a R$ 1,3 mi | R$ 12,03 | 0,7× |
| Estrela de Alagoas | 3.530 | R$ 0,00 | R$ 936 mil | — | 5,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 278 mil a R$ 861 mil | R$ 18,02 | 1,1× |
| Passo de Camaragibe | 3.140 | R$ 0,00 | R$ 915 mil | — | 5,6 (2025, abaixo do Brasil) | software de gestão escolar R$ 153 mil; material didático e sistema de ensino R$ 84 mil | DIONAL DISTRIBUIDORA DE PRODUTOS LTDA | R$ 248 mil a R$ 766 mil | R$ 20,25 | 1,2× |
| Messias | 3.443 | R$ 218 mil | R$ 693 mil | — | 5,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 272 mil a R$ 840 mil | R$ 18,47 | 1,1× |
| Rio Largo | 17.811 | R$ 0,00 | R$ 883 mil | — | 5,7 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 37,7 mi; formação e acompanhamento R$ 30,8 mi; programa pedagógico (projetos, kits) R$ 16,6 mi | LEARNING SET SERVIÇOS DE PSICOLOGIA LTDA | R$ 1,4 mi a R$ 4,3 mi | R$ 3,57 | 0,2× |
| Maragogi | 6.634 | R$ 0,00 | R$ 868 mil | — | 5,8 (2025, abaixo do Brasil) | material escolar (consumo) R$ 7,8 mi; programa pedagógico (projetos, kits) R$ 1,6 mi; material didático e sistema de ensino R$ 1,0 mi | EDUCARE EDITORA E DISTRIBUIDORA DE MATERIAIS DIDÁTICOS EIRELI | R$ 523 mil a R$ 1,6 mi | R$ 9,59 | 0,5× |
| Coqueiro Seco | 1.160 | R$ 0,00 | R$ 861 mil | — | 6,7 (2025, acima do Brasil) | nada no PNCP | — | R$ 91 mil a R$ 283 mil | R$ 54,83 | 3,0× |
| Jequiá da Praia | 2.198 | R$ 857 mil | R$ 0,00 | — | 9,1 (2025, acima do Brasil) | software de gestão escolar R$ 29 mil; material didático e sistema de ensino R$ 10 mil | empresa individual | R$ 173 mil a R$ 536 mil | R$ 28,94 | 1,6× |
| Igreja Nova | 4.894 | R$ 332 mil | R$ 508 mil | — | 5,3 (2025, abaixo do Brasil) | cursos para alunos (profissionalizante, preparatório) R$ 12,4 mi; material didático e sistema de ensino R$ 1,3 mi; formação e acompanhamento R$ 28 mil | FUTURA SOLUÇÕES EDUCACIONAIS LTDA | R$ 386 mil a R$ 1,2 mi | R$ 13,00 | 0,7× |
| Feira Grande | 4.773 | R$ 0,00 | R$ 797 mil | — | 5,7 (2025, abaixo do Brasil) | formação e acompanhamento R$ 3,5 mi; material didático e sistema de ensino R$ 2,8 mi; plataforma e conteúdo digital R$ 593 mil | INSTITUTO DE DESENVOLVIMENTO SOCIOAMBIENTAL JOAO DE BARRO | R$ 376 mil a R$ 1,2 mi | R$ 13,32 | 0,7× |
| Santana do Ipanema | 7.309 | R$ 0,00 | R$ 780 mil | — | 5,4 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 103 mil; material didático e sistema de ensino R$ 8 mil | DC NEGÓCIOS EMPRESARIAIS LTDA | R$ 577 mil a R$ 1,8 mi | R$ 8,70 | 0,4× |
| Viçosa | 4.147 | R$ 0,00 | R$ 778 mil | — | 6,0 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 3,1 mi; software de gestão escolar R$ 712 mil | INNOVA TECNOLOGIA EDUCACIONAL LTDA | R$ 327 mil a R$ 1,0 mi | R$ 15,34 | 0,8× |
| Pindoba | 489 | R$ 55 mil | R$ 709 mil | — | 6,4 (2025, acima do Brasil) | nada no PNCP | — | R$ 39 mil a R$ 119 mil | R$ 130,06 | 6,4× |
| Porto Real do Colégio | 3.176 | R$ 759 mil | R$ 0,00 | sim | 7,1 (2025, acima do Brasil) | formação e acompanhamento R$ 2,5 mi; software de gestão escolar R$ 1,4 mi; programa pedagógico (projetos, kits) R$ 44 mil | RODRIGUES E LUZ LTDA | R$ 251 mil a R$ 775 mil | R$ 20,03 | 1,0× |
| Japaratinga | 2.035 | R$ 0,00 | R$ 756 mil | — | 5,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 161 mil a R$ 497 mil | R$ 31,25 | 1,5× |
| Piranhas | 4.638 | R$ 0,00 | R$ 737 mil | — | 5,9 (2025, abaixo do Brasil) | software de gestão escolar R$ 2,2 mi; material didático e sistema de ensino R$ 1,2 mi; avaliação, simulado e questões R$ 593 mil | MACHADO ARMARINHOS LTDA | R$ 366 mil a R$ 1,1 mi | R$ 13,71 | 0,7× |
| Lagoa da Canoa | 5.139 | R$ 0,00 | R$ 733 mil | — | 6,7 (2025, acima do Brasil) | material didático e sistema de ensino R$ 2,5 mi | INOVAR SOLUCOES EDUCACIONAIS LTDA | R$ 405 mil a R$ 1,3 mi | R$ 12,38 | 0,6× |
| São José da Tapera | 6.715 | R$ 437 mil | R$ 291 mil | — | 5,9 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 530 mil a R$ 1,6 mi | R$ 9,47 | 0,4× |
| Olivença | 3.117 | R$ 716 mil | R$ 0,00 | sim | 6,3 (2025, acima do Brasil) | material didático e sistema de ensino R$ 2,1 mi | ESPIRAL EDITORA E DISTRIBUIDORA DE LIVROS LTDA EPP | R$ 246 mil a R$ 761 mil | R$ 20,40 | 0,9× |
| Roteiro | 1.751 | R$ 0,00 | R$ 705 mil | — | 5,7 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 138 mil a R$ 427 mil | R$ 36,32 | 1,6× |
| Olho d'Água das Flores | 4.306 | R$ 0,00 | R$ 648 mil | — | 6,2 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 1,8 mi; software de gestão escolar R$ 992 mil; material escolar (consumo) R$ 736 mil | EDITORA PLANETA DO BRASIL LTDA. | R$ 340 mil a R$ 1,1 mi | R$ 14,77 | 0,6× |
| Campo Alegre | 12.517 | R$ 630 mil | R$ 0,00 | — | 9,2 (2025, acima do Brasil) | material didático e sistema de ensino R$ 4,1 mi; programa pedagógico (projetos, kits) R$ 2,1 mi; material escolar (consumo) R$ 1,5 mi | UNIAO EDUCAR DISTRIBUIDORA LTDA | R$ 987 mil a R$ 3,1 mi | R$ 5,08 | 0,2× |
| Craíbas | 7.375 | R$ 0,00 | R$ 625 mil | — | 5,9 (2025, abaixo do Brasil) | material escolar (consumo) R$ 3,3 mi; programa pedagógico (projetos, kits) R$ 698 mil; software de gestão escolar R$ 334 mil | ECO PARQUES E PISOS LTDA | R$ 582 mil a R$ 1,8 mi | R$ 8,62 | 0,3× |
| Barra de São Miguel | 1.970 | R$ 0,00 | R$ 608 mil | — | 6,2 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 1,9 mi; material didático e sistema de ensino R$ 1,6 mi; formação e acompanhamento R$ 1,2 mi | LEARNING SET LTDA | R$ 155 mil a R$ 481 mil | R$ 32,28 | 1,3× |
| Cajueiro | 4.186 | R$ 0,00 | R$ 597 mil | — | 5,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 330 mil a R$ 1,0 mi | R$ 15,19 | 0,6× |
| Poço das Trincheiras | 2.921 | R$ 0,00 | R$ 585 mil | — | 5,4 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 230 mil a R$ 713 mil | R$ 21,77 | 0,8× |
| Taquarana | 5.317 | R$ 0,00 | R$ 560 mil | — | 6,0 (2025, abaixo do Brasil) | formação e acompanhamento R$ 7,2 mi; material didático e sistema de ensino R$ 5,9 mi; cursos para alunos (profissionalizante, preparatório) R$ 2,9 mi | INSTITUTO DE DESENVOLVIMENTO SOCIOAMBIENTAL JOAO DE BARRO | R$ 419 mil a R$ 1,3 mi | R$ 11,96 | 0,4× |
| Santa Luzia do Norte | 1.495 | R$ 0,00 | R$ 550 mil | — | 5,2 (2025, abaixo do Brasil) | formação e acompanhamento R$ 231 mil; programa pedagógico (projetos, kits) R$ 231 mil; material didático e sistema de ensino R$ 88 mil | FUNDAÇÃO ALAGOANA DE PESQUISA, EDUCAÇÃO E CULTURA - FAPEC | R$ 118 mil a R$ 365 mil | R$ 42,54 | 1,5× |
| Dois Riachos | 3.421 | R$ 0,00 | R$ 547 mil | — | 7,2 (2025, acima do Brasil) | nada no PNCP | — | R$ 270 mil a R$ 835 mil | R$ 18,59 | 0,7× |
| Flexeiras | 2.503 | R$ 0,00 | R$ 527 mil | — | 6,4 (2025, acima do Brasil) | programa pedagógico (projetos, kits) R$ 698 mil; software de gestão escolar R$ 301 mil; formação e acompanhamento R$ 120 mil | MASTER CONSULTORIO EIRELI | R$ 197 mil a R$ 611 mil | R$ 25,41 | 0,9× |
| Belém | 1.582 | R$ 61 mil | R$ 430 mil | — | 7,6 (2025, acima do Brasil) | nada no PNCP | — | R$ 125 mil a R$ 386 mil | R$ 40,20 | 1,3× |
| Pariconha | 1.809 | R$ 0,00 | R$ 457 mil | — | 5,7 (2025, abaixo do Brasil) | software de gestão escolar R$ 38 mil; formação e acompanhamento R$ 30 mil | SERVICO DE APOIO AS M E P EMPRESAS DE ALAGOAS-SEBRAE-AL | R$ 143 mil a R$ 441 mil | R$ 35,16 | 1,0× |
| Jundiá | 1.555 | R$ 0,00 | R$ 451 mil | — | 6,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 123 mil a R$ 379 mil | R$ 40,90 | 1,2× |
| Água Branca | 4.767 | R$ 0,00 | R$ 435 mil | — | 6,2 (2025, acima do Brasil) | nada no PNCP | — | R$ 376 mil a R$ 1,2 mi | R$ 13,34 | 0,4× |
| Palestina | 1.147 | R$ 0,00 | R$ 425 mil | — | 6,9 (2025, acima do Brasil) | nada no PNCP | — | R$ 90 mil a R$ 280 mil | R$ 55,45 | 1,5× |
| Girau do Ponciano | 10.432 | R$ 0,00 | R$ 424 mil | — | 5,8 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 4,0 mi; material didático e sistema de ensino R$ 1,8 mi; software de gestão escolar R$ 852 mil | FUTURA SOLUCOES EDUCACIONAIS LTDA | R$ 823 mil a R$ 2,5 mi | R$ 6,10 | 0,2× |
| Capela | 3.810 | R$ 0,00 | R$ 422 mil | — | 5,8 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 946 mil | empresa individual | R$ 301 mil a R$ 930 mil | R$ 16,69 | 0,5× |
| Novo Lino | 3.674 | R$ 0,00 | R$ 406 mil | — | 5,9 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 290 mil a R$ 896 mil | R$ 17,31 | 0,5× |
| Chã Preta | 1.376 | R$ 0,00 | R$ 402 mil | — | 6,8 (2025, acima do Brasil) | avaliação, simulado e questões R$ 53 mil; programa pedagógico (projetos, kits) R$ 38 mil | PROSPER PRODUTOS E SERVICOS LTDA | R$ 109 mil a R$ 336 mil | R$ 46,22 | 1,2× |
| Traipu | 7.650 | R$ 0,00 | R$ 395 mil | — | 6,5 (2025, acima do Brasil) | material didático e sistema de ensino R$ 301 mil | GLOBAL COMERCIO DE VARIEDADES EIRELI | R$ 603 mil a R$ 1,9 mi | R$ 8,31 | 0,2× |

## 7. Leituras para a conversa 💡

Hipóteses a partir dos fatos acima, para discutir; não são dado.

- **Argumento por tipo de rede**:
  - *Perdeu VAAR pela condição III (desigualdade)*: o problema é aprendizagem medida no Saeb, com recorte por raça e nível socioeconômico. Oferta: diagnóstico com o banco de questões na plataforma + trilha para os alunos que ficaram para trás + formação do professor em cima do resultado.
  - *Perdeu pela condição II (participação no Saeb)*: problema de mobilização e de rotina de prova; simulado periódico na plataforma ajuda a criar a rotina. Condição I (diretor) e V (BNCC) são de gestão e lei: o EduTrilha não resolve sozinho.
  - *Abaixo da média no ICMS*: o índice educacional do estado puxa o resultado de aprendizagem; cada passo tem valor em reais por ano (seção 5b). O argumento é "a solução se paga com um passo".
  - *Já compra material ou sistema de ensino de um concorrente*: não disputar o livro; oferecer o acompanhamento que mede se o material chega à sala (diagnóstico, questões, formação), que o pacote fechado não mostra.
- **Como entrar** (caminhos da seção 6): 31% do dinheiro passa por pregão (dos quais 27% do total por ata de registro de preço ou adesão a ata de outro ente, como consórcio ou associação de municípios, inclusive de fora do estado) e 69% sem disputa. Sem disputa por tipo: formação 97%, material didático 57%, avaliação 83%, plataforma 100%. Caminhos: (1) rede pequena, proposta abaixo do teto da dispensa; (2) formação e acompanhamento por inexigibilidade, com atestados de resultado; (3) ata de registro de preço numa rede âncora ou num consórcio, que as outras aderem: é como os concorrentes se espalham.
- **Posicionamento**: com formação, material didático e banco de questões, o EduTrilha fica parecido com os pacotes no formato; a diferença está nos recursos que eles não têm: tutor para o professor, dados da própria rede (VAAR, ICMS, Ideb, finanças) no Observatório, e acompanhamento com resultado medido. Vender a parte medida separada do material evita o "pacote fechado" que a rede não consegue avaliar.
- **Preço**: os números da seção 6 são o que o mercado paga hoje, não o preço do EduTrilha. Decisão da equipe.

## Anexo: ficha curta de cada rede

VAAR: ✓ recebeu (ou, em 2027, habilitada), · sem, na ordem 2023 2024 2025 2026 2027.

| Rede | Matrículas | Compras 2023 | Compras 2024 | Compras 2025 | Compras 2026 | Principal fornecedor | VAAR 23–27 | VAAR perdido/ano (est.) | ICMS até a média/ano | Ideb anos iniciais | Faixa de preço/ano (mercado) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Anadia | 3.084 | — | — | — | — | — | ·✓··✓ | R$ 194 mil | R$ 0,00 | 7,2 (2025) | R$ 243 mil a R$ 753 mil |
| Arapiraca | 32.435 | — | R$ 17,0 mi | R$ 70 mil | R$ 2,1 mi | SEJA + EDUCACAO E CULTURA LTDA | ✓✓··✓ | R$ 4,3 mi | R$ 576 mil | 6,3 (2025) | R$ 2,6 mi a R$ 7,9 mi |
| Atalaia | 8.531 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,6 (2025) | R$ 673 mil a R$ 2,1 mi |
| Barra de Santo Antônio | 3.157 | — | — | — | — | — | ✓·✓✓✓ | R$ 0,00 | R$ 1,0 mi | 5,2 (2025) | R$ 249 mil a R$ 770 mil |
| Barra de São Miguel | 1.970 | — | — | R$ 2,4 mi | R$ 2,3 mi | LEARNING SET LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 608 mil | 6,2 (2025) | R$ 155 mil a R$ 481 mil |
| Batalha | 3.761 | — | — | — | R$ 956 mil | — | ····✓ | R$ 1,5 mi | R$ 360 mil | 6,3 (2025) | R$ 297 mil a R$ 918 mil |
| Belo Monte | 1.900 | — | — | R$ 36 mil | — | A & T COMERCIAL LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,9 (2025) | R$ 150 mil a R$ 464 mil |
| Belém | 1.582 | — | — | — | — | — | ·✓·✓✓ | R$ 61 mil | R$ 430 mil | 7,6 (2025) | R$ 125 mil a R$ 386 mil |
| Boca da Mata | 5.088 | — | — | R$ 186 mil | R$ 36 mil | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,2 (2025) | R$ 401 mil a R$ 1,2 mi |
| Branquinha | 3.592 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 9,7 (2025) | R$ 283 mil a R$ 876 mil |
| Cacimbinhas | 2.543 | — | — | R$ 61 mil | — | ELLOELLA DISTRIBUIDORA LTDA | ··✓✓✓ | R$ 0,00 | R$ 244 mil | 6,4 (2025) | R$ 201 mil a R$ 621 mil |
| Cajueiro | 4.186 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 597 mil | 5,6 (2025) | R$ 330 mil a R$ 1,0 mi |
| Campestre | 1.783 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,4 (2025) | R$ 141 mil a R$ 435 mil |
| Campo Alegre | 12.517 | — | R$ 1,2 mi | R$ 2,0 mi | R$ 4,8 mi | UNIAO EDUCAR DISTRIBUIDORA LTDA | ✓✓··✓ | R$ 630 mil | R$ 0,00 | 9,2 (2025) | R$ 987 mil a R$ 3,1 mi |
| Campo Grande | 2.640 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | — | 6,4 (2025) | R$ 208 mil a R$ 644 mil |
| Canapi | 6.068 | — | R$ 3,0 mi | R$ 3,2 mi | R$ 4,7 mi | INNOV SOLUCOES EDUCATIVAS LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,6 (2025) | R$ 479 mil a R$ 1,5 mi |
| Capela | 3.810 | — | R$ 514 mil | R$ 432 mil | — | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 422 mil | 5,8 (2025) | R$ 301 mil a R$ 930 mil |
| Carneiros | 2.350 | — | — | — | — | — | ····✓ | R$ 916 mil | R$ 368 mil | 5,7 (2025) | R$ 185 mil a R$ 573 mil |
| Chã Preta | 1.376 | — | — | R$ 54 mil | R$ 37 mil | PROSPER PRODUTOS E SERVICOS LTDA | ··✓✓✓ | R$ 0,00 | R$ 402 mil | 6,8 (2025) | R$ 109 mil a R$ 336 mil |
| Coité do Nóia | 2.433 | — | — | — | — | — | ·✓··✓ | R$ 161 mil | R$ 0,00 | 8,7 (2025) | R$ 192 mil a R$ 594 mil |
| Colônia Leopoldina | 3.806 | — | R$ 30 mil | R$ 10,5 mi | R$ 2,6 mi | ESPIRAL EDITORA E DISTRIBUIDORA DE LIVROS LTDA-EPP | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 9,4 (2025) | R$ 300 mil a R$ 929 mil |
| Coqueiro Seco | 1.160 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 861 mil | 6,7 (2025) | R$ 91 mil a R$ 283 mil |
| Coruripe | 13.111 | — | — | R$ 15,8 mi | R$ 6,0 mi | LEARNING SET SERVIÇOS DE PSICOLOGIA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 10,0 (2025) | R$ 1,0 mi a R$ 3,2 mi |
| Craíbas | 7.375 | — | — | R$ 1,0 mi | R$ 3,3 mi | ECO PARQUES E PISOS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 625 mil | 5,9 (2025) | R$ 582 mil a R$ 1,8 mi |
| Delmiro Gouveia | 8.924 | R$ 48 mil | R$ 608 mil | R$ 4,4 mi | R$ 1,4 mi | empresa individual | ✓···✓ | R$ 806 mil | R$ 962 mil | 5,3 (2025) | R$ 704 mil a R$ 2,2 mi |
| Dois Riachos | 3.421 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 547 mil | 7,2 (2025) | R$ 270 mil a R$ 835 mil |
| Estrela de Alagoas | 3.530 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 936 mil | 5,6 (2025) | R$ 278 mil a R$ 861 mil |
| Feira Grande | 4.773 | — | R$ 1,8 mi | R$ 505 mil | R$ 4,6 mi | INSTITUTO DE DESENVOLVIMENTO SOCIOAMBIENTAL JOAO DE BARRO | ··✓✓✓ | R$ 0,00 | R$ 797 mil | 5,7 (2025) | R$ 376 mil a R$ 1,2 mi |
| Feliz Deserto | 965 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,1 (2025) | R$ 76 mil a R$ 235 mil |
| Flexeiras | 2.503 | — | — | R$ 1,1 mi | R$ 49 mil | MASTER CONSULTORIO EIRELI | ··✓✓✓ | R$ 0,00 | R$ 527 mil | 6,4 (2025) | R$ 197 mil a R$ 611 mil |
| Girau do Ponciano | 10.432 | — | — | R$ 6,5 mi | R$ 894 mil | FUTURA SOLUCOES EDUCACIONAIS LTDA | ··✓✓✓ | R$ 0,00 | R$ 424 mil | 5,8 (2025) | R$ 823 mil a R$ 2,5 mi |
| Ibateguara | 3.254 | — | — | — | R$ 1,4 mi | PAPERMAT LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 9,8 (2025) | R$ 257 mil a R$ 794 mil |
| Igaci | 4.458 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 141 mil | 5,9 (2025) | R$ 352 mil a R$ 1,1 mi |
| Igreja Nova | 4.894 | — | — | R$ 294 mil | R$ 13,5 mi | FUTURA SOLUÇÕES EDUCACIONAIS LTDA | ·✓··✓ | R$ 332 mil | R$ 508 mil | 5,3 (2025) | R$ 386 mil a R$ 1,2 mi |
| Inhapi | 4.770 | — | — | — | — | — | ···✓✓ | R$ 1,1 mi | R$ 0,00 | 6,6 (2025) | R$ 376 mil a R$ 1,2 mi |
| Jacaré dos Homens | 1.814 | — | R$ 695 mil | — | — | ACERTIZA LT LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,7 (2025) | R$ 143 mil a R$ 443 mil |
| Jacuípe | 1.431 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,9 (2025) | R$ 113 mil a R$ 349 mil |
| Japaratinga | 2.035 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 756 mil | 5,0 (2025) | R$ 161 mil a R$ 497 mil |
| Jaramataia | 1.319 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 343 mil | 6,1 (2025) | R$ 104 mil a R$ 322 mil |
| Jequiá da Praia | 2.198 | — | — | — | R$ 39 mil | empresa individual | ····✓ | R$ 857 mil | R$ 0,00 | 9,1 (2025) | R$ 173 mil a R$ 536 mil |
| Joaquim Gomes | 3.569 | — | — | — | R$ 209 mil | — | ··✓✓✓ | R$ 0,00 | R$ 1,1 mi | 5,3 (2025) | R$ 282 mil a R$ 871 mil |
| Jundiá | 1.555 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 451 mil | 6,0 (2025) | R$ 123 mil a R$ 379 mil |
| Junqueiro | 4.524 | — | — | — | — | — | ✓✓··✓ | R$ 349 mil | R$ 0,00 | 8,5 (2025) | R$ 357 mil a R$ 1,1 mi |
| Lagoa da Canoa | 5.139 | — | — | R$ 753 mil | R$ 1,8 mi | INOVAR SOLUCOES EDUCACIONAIS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 733 mil | 6,7 (2025) | R$ 405 mil a R$ 1,3 mi |
| Limoeiro de Anadia | 7.637 | — | — | — | R$ 2,8 mi | SOLPAPER COMERCIAL E DISTRIBUIDORA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 154 mil | 5,4 (2025) | R$ 602 mil a R$ 1,9 mi |
| Maceió | 59.315 | — | R$ 2,4 mi | R$ 2,7 mi | R$ 56,9 mi | IMEPH INST META DE EDUC PESQUISA E FORMACAO DE RECURSOS HUMANOS LTDA | ✓✓··✓ | R$ 8,8 mi | R$ 1,0 mi | 5,6 (2025) | R$ 4,7 mi a R$ 14,5 mi |
| Major Isidoro | 3.904 | — | — | R$ 977 mil | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 346 mil | 6,4 (2025) | R$ 308 mil a R$ 953 mil |
| Mar Vermelho | 658 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 257 mil | 5,9 (2025) | R$ 52 mil a R$ 161 mil |
| Maragogi | 6.634 | — | R$ 10,4 mi | R$ 144 mil | R$ 406 mil | EDUCARE EDITORA E DISTRIBUIDORA DE MATERIAIS DIDÁTICOS EIRELI | ·✓✓✓✓ | R$ 0,00 | R$ 868 mil | 5,8 (2025) | R$ 523 mil a R$ 1,6 mi |
| Maravilha | 3.127 | — | — | R$ 256 mil | — | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,4 (2025) | R$ 247 mil a R$ 763 mil |
| Marechal Deodoro | 12.094 | R$ 38 mil | — | R$ 5,9 mi | R$ 81 mil | EDIÇÕES IPDH – GRAFICA, EDITORA E SERVIÇOS | ····✓ | R$ 4,7 mi | R$ 0,00 | 6,5 (2025) | R$ 954 mil a R$ 3,0 mi |
| Maribondo | 2.067 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,7 (2025) | R$ 163 mil a R$ 504 mil |
| Mata Grande | 5.064 | — | — | R$ 214 mil | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 4,9 (2025) | R$ 399 mil a R$ 1,2 mi |
| Matriz de Camaragibe | 4.866 | — | — | — | — | — | ·✓··✓ | R$ 328 mil | R$ 936 mil | 5,4 (2025) | R$ 384 mil a R$ 1,2 mi |
| Messias | 3.443 | — | — | — | — | — | ·✓··✓ | R$ 218 mil | R$ 693 mil | 5,6 (2025) | R$ 272 mil a R$ 840 mil |
| Minador do Negrão | 1.197 | — | — | — | — | — | ✓✓··✓ | R$ 94 mil | R$ 877 mil | 5,6 (2025) | R$ 94 mil a R$ 292 mil |
| Monteirópolis | 2.321 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,7 (2025) | R$ 183 mil a R$ 566 mil |
| Murici | 6.443 | — | R$ 1,3 mi | — | — | ECO COMERCIO E SERVICOS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 9,2 (2025) | R$ 508 mil a R$ 1,6 mi |
| Novo Lino | 3.674 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 406 mil | 5,9 (2025) | R$ 290 mil a R$ 896 mil |
| Olho d'Água Grande | 1.444 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,5 (2025) | R$ 114 mil a R$ 352 mil |
| Olho d'Água das Flores | 4.306 | — | — | R$ 2,6 mi | R$ 992 mil | EDITORA PLANETA DO BRASIL LTDA. | ✓✓✓✓✓ | R$ 0,00 | R$ 648 mil | 6,2 (2025) | R$ 340 mil a R$ 1,1 mi |
| Olho d'Água do Casado | 2.016 | — | — | — | R$ 480 mil | — | ··✓✓✓ | R$ 0,00 | R$ 988 mil | 5,0 (2025) | R$ 159 mil a R$ 492 mil |
| Olivença | 3.117 | — | — | — | R$ 2,1 mi | ESPIRAL EDITORA E DISTRIBUIDORA DE LIVROS LTDA EPP | ··✓✓· | R$ 716 mil | R$ 0,00 | 6,3 (2025) | R$ 246 mil a R$ 761 mil |
| Ouro Branco | 3.052 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 6,4 (2025) | R$ 241 mil a R$ 745 mil |
| Palestina | 1.147 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 425 mil | 6,9 (2025) | R$ 90 mil a R$ 280 mil |
| Palmeira dos Índios | 10.194 | — | — | R$ 411 mil | R$ 15 mil | BM COMERCIO E SERVIÇOS LTDA | ····✓ | R$ 4,0 mi | R$ 750 mil | 6,1 (2025) | R$ 804 mil a R$ 2,5 mi |
| Pariconha | 1.809 | — | — | R$ 30 mil | R$ 38 mil | SERVICO DE APOIO AS M E P EMPRESAS DE ALAGOAS-SEBRAE-AL | ··✓✓✓ | R$ 0,00 | R$ 457 mil | 5,7 (2025) | R$ 143 mil a R$ 441 mil |
| Paripueira | 2.899 | — | — | — | — | — | ✓✓··✓ | R$ 502 mil | R$ 988 mil | 5,1 (2025) | R$ 229 mil a R$ 707 mil |
| Passo de Camaragibe | 3.140 | — | R$ 237 mil | — | — | DIONAL DISTRIBUIDORA DE PRODUTOS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 915 mil | 5,6 (2025) | R$ 248 mil a R$ 766 mil |
| Paulo Jacinto | 1.208 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 1,1 mi | 6,2 (2025) | R$ 95 mil a R$ 295 mil |
| Penedo | 10.450 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 70 mil | 6,2 (2025) | R$ 824 mil a R$ 2,5 mi |
| Piaçabuçu | 3.377 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,6 (2025) | R$ 266 mil a R$ 824 mil |
| Pilar | 9.380 | — | R$ 3,3 mi | R$ 1,2 mi | R$ 1,4 mi | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,3 (2025) | R$ 740 mil a R$ 2,3 mi |
| Pindoba | 489 | — | — | — | — | — | ···✓✓ | R$ 55 mil | R$ 709 mil | 6,4 (2025) | R$ 39 mil a R$ 119 mil |
| Piranhas | 4.638 | — | R$ 1,8 mi | R$ 2,8 mi | — | MACHADO ARMARINHOS LTDA | ··✓✓✓ | R$ 0,00 | R$ 737 mil | 5,9 (2025) | R$ 366 mil a R$ 1,1 mi |
| Porto Calvo | 6.586 | — | — | — | R$ 500 mil | INSTITUTO JOÃO BARROS | ··✓✓✓ | R$ 0,00 | — | 5,9 (2025) | R$ 519 mil a R$ 1,6 mi |
| Porto Real do Colégio | 3.176 | — | R$ 1,2 mi | R$ 2,5 mi | R$ 169 mil | RODRIGUES E LUZ LTDA | ·✓✓✓· | R$ 759 mil | R$ 0,00 | 7,1 (2025) | R$ 251 mil a R$ 775 mil |
| Porto de Pedras | 2.231 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 1,3 mi | 5,9 (2025) | R$ 176 mil a R$ 544 mil |
| Poço das Trincheiras | 2.921 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 585 mil | 5,4 (2025) | R$ 230 mil a R$ 713 mil |
| Pão de Açúcar | 4.616 | — | R$ 3,0 mi | R$ 8,1 mi | R$ 6,7 mi | INSTITUTO DE DESENVOLVIMENTO EDUCACIONAL E SOCIAL DO NORDESTE | ✓✓✓✓✓ | R$ 0,00 | R$ 42 mil | 6,2 (2025) | R$ 364 mil a R$ 1,1 mi |
| Quebrangulo | 3.026 | — | — | R$ 84 mil | R$ 62 mil | : ROCHA E SANTOS CONSULTORIA E ASSESSORIA EM GESTÃO PÚBLICA LTDA | ····✓ | R$ 1,2 mi | R$ 294 mil | 6,8 (2025) | R$ 239 mil a R$ 738 mil |
| Rio Largo | 17.811 | — | R$ 33,9 mi | R$ 36,8 mi | R$ 28,1 mi | LEARNING SET SERVIÇOS DE PSICOLOGIA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 883 mil | 5,7 (2025) | R$ 1,4 mi a R$ 4,3 mi |
| Roteiro | 1.751 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 705 mil | 5,7 (2025) | R$ 138 mil a R$ 427 mil |
| Santa Luzia do Norte | 1.495 | — | — | — | R$ 550 mil | FUNDAÇÃO ALAGOANA DE PESQUISA, EDUCAÇÃO E CULTURA - FAPEC | ·✓✓✓✓ | R$ 0,00 | R$ 550 mil | 5,2 (2025) | R$ 118 mil a R$ 365 mil |
| Santana do Ipanema | 7.309 | — | R$ 103 mil | R$ 8 mil | — | DC NEGÓCIOS EMPRESARIAIS LTDA | ··✓✓✓ | R$ 0,00 | R$ 780 mil | 5,4 (2025) | R$ 577 mil a R$ 1,8 mi |
| Santana do Mundaú | 3.847 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 10,0 (2025) | R$ 303 mil a R$ 939 mil |
| Satuba | 4.403 | — | R$ 10,4 mi | R$ 2,5 mi | R$ 1,5 mi | INSTITUTO LER MAIS ENSINO EM LEITURA LTDA | ✓✓✓✓✓ | R$ 0,00 | — | 6,7 (2025) | R$ 347 mil a R$ 1,1 mi |
| Senador Rui Palmeira | 2.984 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 26 mil | 6,5 (2025) | R$ 235 mil a R$ 728 mil |
| São Brás | 1.311 | — | — | R$ 58 mil | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,0 (2025) | R$ 103 mil a R$ 320 mil |
| São José da Laje | 4.142 | — | R$ 3,3 mi | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 9,7 (2025) | R$ 327 mil a R$ 1,0 mi |
| São José da Tapera | 6.715 | — | — | — | — | — | ✓✓··✓ | R$ 437 mil | R$ 291 mil | 5,9 (2025) | R$ 530 mil a R$ 1,6 mi |
| São Luís do Quitunde | 5.286 | — | — | — | R$ 65 mil | BUARQUE TREINAMENTOS E COMERCIO LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 951 mil | 5,9 (2025) | R$ 417 mil a R$ 1,3 mi |
| São Miguel dos Campos | 9.178 | — | — | R$ 11,2 mi | R$ 15,7 mi | INSTITUTO SUPERAR | ✓✓✓✓✓ | R$ 0,00 | R$ 161 mil | 6,3 (2025) | R$ 724 mil a R$ 2,2 mi |
| São Miguel dos Milagres | 2.176 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 965 mil | 5,0 (2025) | R$ 172 mil a R$ 531 mil |
| São Sebastião | 6.735 | — | R$ 5,7 mi | R$ 1,1 mi | R$ 4,6 mi | ESPIRAL EDITORA E DISTRIBUIDORA DE LIVROS UNIPESSOAL LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 6,6 (2025) | R$ 531 mil a R$ 1,6 mi |
| Tanque d'Arca | 1.259 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 963 mil | 6,3 (2025) | R$ 99 mil a R$ 307 mil |
| Taquarana | 5.317 | — | R$ 3,5 mi | R$ 9,8 mi | R$ 3,8 mi | INSTITUTO DE DESENVOLVIMENTO SOCIOAMBIENTAL JOAO DE BARRO | ··✓✓✓ | R$ 0,00 | R$ 560 mil | 6,0 (2025) | R$ 419 mil a R$ 1,3 mi |
| Teotônio Vilela | 13.971 | — | R$ 1,4 mi | R$ 6,5 mi | R$ 8,8 mi | THEP - INOVACAO SUSTENTAVEL LTDA | ·✓✓✓· | R$ 3,0 mi | R$ 0,00 | 8,7 (2025) | R$ 1,1 mi a R$ 3,4 mi |
| Traipu | 7.650 | — | R$ 301 mil | — | — | GLOBAL COMERCIO DE VARIEDADES EIRELI | ✓✓✓✓✓ | R$ 0,00 | R$ 395 mil | 6,5 (2025) | R$ 603 mil a R$ 1,9 mi |
| União dos Palmares | 12.274 | — | R$ 8,1 mi | — | — | AC COMERCIO LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 10,0 (2025) | R$ 968 mil a R$ 3,0 mi |
| Viçosa | 4.147 | — | R$ 1,6 mi | R$ 2,1 mi | — | INNOVA TECNOLOGIA EDUCACIONAL LTDA | ··✓✓✓ | R$ 0,00 | R$ 778 mil | 6,0 (2025) | R$ 327 mil a R$ 1,0 mi |
| Água Branca | 4.767 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 435 mil | 6,2 (2025) | R$ 376 mil a R$ 1,2 mi |
