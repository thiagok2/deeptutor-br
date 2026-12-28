# Especialista em oportunidade: Sergipe (SE)

> **Base interna da equipe do EduTrilha.** Não é para o gestor da rede. Responde: quem compra o quê, quem vende para várias redes (concorrentes), o que se vende e por quanto, quem perdeu dinheiro com o VAAR e o ICMS educacional, e onde o EduTrilha cabe e a que preço. Gerado em 27/12/2026 por `specs/20261225-1800-mercado-pe-se-pb-rn/scripts/especialista_mercado.py --uf SE`. Regenerar quando chegar compra nova. Como ler e regras: [README.md](README.md).

**Fato** é número com fonte e ano. **Leitura** (marcada com 💡) é interpretação ou hipótese para conversar, não dado.

## 0. Cobertura e filtro

- **Compras**: PNCP, arquivo `compras_educacao_SE.jsonl`, 1938 linhas (compra × fornecedor), 73 redes municipais e a secretaria estadual. Por ano: 2023: 62, 2024: 353, 2025: 797, 2026: 725, 2027: 1. 2023 quase não aparece: o PNCP só virou obrigatório para os municípios em 2024. 2026 vai até a data da coleta (dezembro).
- **Valor** é o homologado ou contratado, não o pago.
- **Fora da coleta**: merenda, transporte escolar, obra, uniforme e limpeza (o coletor não guarda). Compra feita fora do PNCP (portal próprio, empenho sem processo) também não aparece.
- **VAAR**: FNDE, valor de 2023 a 2025, previsto de 2026, habilitação de 2027 com motivo. **ICMS**: portaria do estado (ver seção 5). **Ideb**: rede municipal, última edição. **Matrículas**: rede municipal, Censo Escolar.

Filtro do que é educação (o que ficou fora da soma, por camada):

| Camada | Linhas | Valor |
|---|---|---|
| ok | 615 | R$ 384,2 mi |
| software de outra área (saúde, tributos, folha…) | 437 | R$ 381,8 mi |
| comprado por unidade de outra área (saúde, assistência, cultura…) | 646 | R$ 95,2 mi |
| objeto não é solução educacional (show, hotel, buffet, aluguel, serviço jurídico) | 76 | R$ 20,5 mi |
| serviço administrativo ou de outra área (contábil, licitação, RH, convênios, engenharia, energia) | 27 | R$ 4,5 mi |
| unidade genérica e objeto sem menção à educação | 38 | R$ 3,4 mi |
| sem valor homologado (aberta, sem resultado ou cancelada) | 99 | — |

**Entram nas contas: 615 linhas de 2023 a 2026, R$ 384,2 mi** (R$ 202,0 mi das prefeituras e R$ 182,2 mi da secretaria estadual).

## 1. Resumo

**Fatos**

- Prefeituras de SE, compras de educação no PNCP: 2023: R$ 96 mil (1 redes); 2024: R$ 30,0 mi (33 redes); 2025: R$ 87,5 mi (39 redes); 2026: R$ 84,4 mi (43 redes).
- No que o EduTrilha oferece (formação, material didático, avaliação e questões, plataforma, programa pedagógico): 2023: R$ 96 mil; 2024: R$ 26,0 mi; 2025: R$ 71,5 mi; 2026: R$ 68,1 mi.
- Sem disputa (dispensa ou inexigibilidade): 54% do valor nessas categorias.

- VAAR: em 2025, 24 de 75 redes ficaram sem; 15 perderam o VAAR que já recebiam em algum ano de 2024 a 2027; 2 não estão habilitadas para 2027.
- ICMS: 42 redes abaixo da média do estado no índice educacional, R$ 44,1 mi por ano em jogo.
- Preço que o mercado paga no que o EduTrilha oferece: mediana R$ 150,82 por aluno por ano; teto da dispensa R$ 65 mil.

**Leitura 💡**: Nossa Senhora do Socorro, Aquidabã, Estância, Pedrinhas, Lagarto, Porto da Folha, Itabaianinha, Divina Pastora são as redes com mais dinheiro em jogo (seção 6). Os fornecedores presentes em mais redes estão na seção 3.


## 2. Quem compra

### Por esfera e ano

| Esfera | 2023 | 2024 | 2025 | 2026 | Total |
|---|---|---|---|---|---|
| Prefeituras | R$ 96 mil | R$ 30,0 mi | R$ 87,5 mi | R$ 84,4 mi | R$ 202,0 mi |
| Secretaria estadual | R$ 0,00 | R$ 49,0 mi | R$ 60,0 mi | R$ 73,2 mi | R$ 182,2 mi |

### As 30 redes que mais compraram (2023–2026)

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 | Total | R$ por aluno/ano (média 2024–26) |
|---|---|---|---|---|---|---|---|
| Aracaju | 33.933 | — | R$ 8,7 mi | R$ 18,6 mi | R$ 30,4 mi | R$ 57,7 mi | R$ 567,00 |
| Laranjeiras | 7.745 | R$ 96 mil | R$ 4,5 mi | R$ 19,7 mi | R$ 9,2 mi | R$ 33,4 mi | R$ 1 mil |
| Nossa Senhora da Glória | 6.270 | — | R$ 1,5 mi | R$ 7,7 mi | R$ 9,4 mi | R$ 18,6 mi | R$ 990,19 |
| Nossa Senhora do Socorro | 18.275 | — | R$ 3,3 mi | R$ 4,6 mi | R$ 10,2 mi | R$ 18,1 mi | R$ 329,72 |
| Capela | 5.393 | — | R$ 73 mil | R$ 9,0 mi | R$ 5,1 mi | R$ 14,1 mi | R$ 874,30 |
| Barra dos Coqueiros | 4.439 | — | R$ 28 mil | R$ 5,0 mi | R$ 2,4 mi | R$ 7,4 mi | R$ 557,76 |
| Lagarto | 12.822 | — | R$ 2,0 mi | R$ 2,2 mi | R$ 1,6 mi | R$ 5,8 mi | R$ 150,10 |
| Canindé de São Francisco | 6.942 | — | — | R$ 2,9 mi | R$ 2,1 mi | R$ 5,0 mi | R$ 239,69 |
| Malhador | 1.831 | — | — | R$ 3,5 mi | — | R$ 3,5 mi | R$ 640,30 |
| Itaporanga d'Ajuda | 5.529 | — | — | R$ 2,6 mi | R$ 746 mil | R$ 3,3 mi | R$ 198,95 |
| Nossa Senhora das Dores | 3.495 | — | R$ 1,3 mi | R$ 1,6 mi | — | R$ 2,8 mi | R$ 271,13 |
| Canhoba | 824 | — | — | R$ 136 mil | R$ 2,3 mi | R$ 2,4 mi | R$ 971,13 |
| Frei Paulo | 2.053 | — | R$ 943 mil | R$ 417 mil | R$ 990 mil | R$ 2,4 mi | R$ 381,56 |
| Arauá | 1.862 | — | R$ 262 mil | R$ 1,9 mi | — | R$ 2,1 mi | R$ 381,46 |
| Feira Nova | 793 | — | R$ 1,1 mi | — | R$ 506 mil | R$ 1,6 mi | R$ 659,76 |
| Japaratuba | 2.769 | — | — | R$ 770 mil | R$ 766 mil | R$ 1,5 mi | R$ 184,84 |
| São Cristóvão | 8.572 | — | R$ 816 mil | R$ 66 mil | R$ 605 mil | R$ 1,5 mi | R$ 57,82 |
| Muribeca | 1.132 | — | R$ 1,3 mi | R$ 19 mil | R$ 29 mil | R$ 1,4 mi | R$ 408,59 |
| Umbaúba | 4.375 | — | — | R$ 67 mil | R$ 1,3 mi | R$ 1,3 mi | R$ 100,55 |
| Carira | 3.614 | — | — | — | R$ 1,2 mi | R$ 1,2 mi | R$ 113,37 |
| Salgado | 2.313 | — | R$ 480 mil | R$ 705 mil | — | R$ 1,2 mi | R$ 170,82 |
| Ribeirópolis | 1.668 | — | — | R$ 977 mil | R$ 156 mil | R$ 1,1 mi | R$ 226,26 |
| Pinhão | 814 | — | R$ 353 mil | R$ 655 mil | — | R$ 1,0 mi | R$ 412,44 |
| Porto da Folha | 3.801 | — | — | R$ 339 mil | R$ 653 mil | R$ 992 mil | R$ 86,98 |
| Tobias Barreto | 6.499 | — | R$ 245 mil | R$ 741 mil | — | R$ 985 mil | R$ 50,54 |
| Poço Verde | 2.379 | — | R$ 737 mil | — | R$ 196 mil | R$ 933 mil | R$ 130,71 |
| Tomar do Geru | 2.267 | — | R$ 51 mil | R$ 17 mil | R$ 855 mil | R$ 924 mil | R$ 135,80 |
| Boquim | 3.102 | — | R$ 171 mil | R$ 420 mil | R$ 319 mil | R$ 910 mil | R$ 97,84 |
| Areia Branca | 3.316 | — | R$ 1 mil | R$ 792 mil | R$ 46 mil | R$ 839 mil | R$ 84,30 |
| Pedrinhas | 1.526 | — | R$ 314 mil | R$ 300 mil | R$ 216 mil | R$ 830 mil | R$ 181,19 |

17 de 75 redes não têm compra de educação no PNCP de 2023 a 2026 (anexo).

### Secretaria estadual: maiores compras

| Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto |
|---|---|---|---|---|---|
| 2025 | R$ 30,0 mi | software de gestão escolar | FUNDACAO GETULIO VARGAS | Inexigibilidade | CONTRATAÇÃO DE SISTEMA INTEGRADO PARA APOIAR OS GESTORES NA MELHORIA DO FLUXO ESCOLAR E NA APRENDIZAGEM DOS ESTUDANTES D… |
| 2024 | R$ 30,0 mi | avaliação, simulado e questões | UNIVERSIDADE FEDERAL DE JUIZ DE FORA UFJF | Dispensa | CONTRATAÇÃO DE INSTITUIÇÃO COM RECONHECIDA EXPERIÊNCIA EM AVALIAÇÃO DE LARGA ESCALA, COM QUADRO DE PESSOAL ESPECIALIZADO… |
| 2026 | R$ 23,8 mi | material didático e sistema de ensino | TEC SOLUCOES E INOVACOES LTDA | Pregão - Eletrônico | REGISTRO DE PREÇO PARA AQUISIÇÃO DE KITS DE LABORATÓRIOS MULTIDISCIPLINARES E AMBIENTES DIDÁTICOS DE EXPERIMENTAÇÕES AVA… |
| 2024 | R$ 16,6 mi | material didático e sistema de ensino | FUNDACAO GETULIO VARGAS | Dispensa | CONTRATAÇÃO DE INSTITUIÇÃO BRASILEIRA INCUMBIDA REGIMENTAL OU ESTATUTARIAMENTE DA PESQUISA, DO ENSINO OU DO DESENVOLVIME… |
| 2026 | R$ 14,0 mi | robótica e equipamento | TEC SOLUCOES E INOVACOES LTDA | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA AQUISIÇÃO DE KITS DE LABORATÓRIOS INTERDISCIPLINARES TECNOLÓGICOS, DESTINADOS À IMPLANTAÇÃO, MOD… |
| 2025 | R$ 13,2 mi | software de gestão escolar | RAMOS BRASIL DISTRIBUIDORA LTDA | Inexigibilidade | SOLICITAÇÃO DE AQUISIÇÃO DE LIVROS ESPANHOL DESTINADOS AO ENSINO MÉDIO |
| 2026 | R$ 12,8 mi | avaliação, simulado e questões | FUNDACAO GETULIO VARGAS | Dispensa | CONTRATAÇÃO DE SERVIÇOS TÉCNICOS ESPECIALIZADOS PARA FORMAÇÃO DE PROFISSIONAIS DA EDUCAÇÃO DOS ANOS INICIAIS DO ENSINO F… |
| 2025 | R$ 11,1 mi | avaliação, simulado e questões | FUNDACAO GETULIO VARGAS | Dispensa | CONTRATAÇÃO DE SERVIÇOS TÉCNICOS ESPECIALIZADOS PARA FORMAÇÃO DE PROFISSIONAIS DA EDUCAÇÃO DOS ANOS INICIAIS DO ENSINO F… |
| 2026 | R$ 8,4 mi | material didático e sistema de ensino | NOVARE SOLUCOES EM MOBILIARIO LTDA | Pregão - Eletrônico | REGISTRO DE PREÇO PARA AQUISIÇÃO DE KITS DE LABORATÓRIOS MULTIDISCIPLINARES E AMBIENTES DIDÁTICOS DE EXPERIMENTAÇÕES AVA… |
| 2026 | R$ 6,0 mi | software de gestão escolar | CONSTRUTORA SOL E EMPREENDIMENTOS LTDA | Concorrência - Eletrônica | REFORMA E AMPLIAÇÃO DO CENTRO DE EXCELÊNCIA DE EDUCAÇÃO EM TEMPO INTEGRAL PROFESSORA MARIA BERENICE BARRETO ALVES COM CO… |
| 2026 | R$ 4,7 mi | robótica e equipamento | NOVARE SOLUCOES EM MOBILIARIO LTDA | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA AQUISIÇÃO DE KITS DE LABORATÓRIOS INTERDISCIPLINARES TECNOLÓGICOS, DESTINADOS À IMPLANTAÇÃO, MOD… |
| 2024 | R$ 2,3 mi | cursos para alunos (profissionalizante, preparatório) | SERVICO NACIONAL DE APRENDIZAGEM COMERCIAL - SENAC | Dispensa | CONTRATAÇÃO DE CURSOS DE FORMAÇÃO INICIAL E CONTINUADA – FIC PARA ESTUDANTES DA REDE ESTADUAL DE ENSINO MÉDIO, POSSIBILI… |

## 3. Quem vende para várias redes (concorrentes)

**Fato**: 364 fornecedores com CNPJ venderam; 80 venderam para 2 redes ou mais. Ordem: número de redes, depois valor. Empresa com nome de pessoa aparece como "empresa individual", sem CNPJ.

| Fornecedor | CNPJ | Redes | Valor | Compras | Anos | O que vende (valor) | Sem disputa | Ata ou adesão | Maiores clientes |
|---|---|---|---|---|---|---|---|---|---|
| ACS EMPREENDIMENTOS LTDA | 51600250000101 | 12 | R$ 594 mil | 15 | 2024–2026 | material didático e sistema de ensino R$ 446 mil; material escolar (consumo) R$ 100 mil; programa pedagógico (projetos, kits) R$ 48 mil | 14% | 10 | Feira Nova, Pinhão, Porto da Folha, Tomar do Geru |
| empresa individual | — | 8 | R$ 941 mil | 8 | 2024–2026 | material escolar (consumo) R$ 367 mil; programa pedagógico (projetos, kits) R$ 315 mil; material didático e sistema de ensino R$ 258 mil | 3% | 4 | Santana do São Francisco, Amparo do São Francisco, Pacatuba, Macambira |
| empresa individual | — | 7 | R$ 1,3 mi | 10 | 2024–2026 | material didático e sistema de ensino R$ 1,3 mi; material escolar (consumo) R$ 60 mil; programa pedagógico (projetos, kits) R$ 7 mil | 2% | 6 | Tomar do Geru, Pinhão, Feira Nova, Propriá |
| ELLOELLA DISTRIBUIDORA LTDA | 53571459000101 | 7 | R$ 190 mil | 8 | 2025–2026 | material didático e sistema de ensino R$ 84 mil; programa pedagógico (projetos, kits) R$ 55 mil; material escolar (consumo) R$ 40 mil | 0% | 6 | Laranjeiras, Aracaju, Pinhão, Ribeirópolis |
| GR DISTRIBUIDORA LTDA | 52902127000108 | 6 | R$ 509 mil | 6 | 2024–2026 | material didático e sistema de ensino R$ 289 mil; formação e acompanhamento R$ 131 mil; programa pedagógico (projetos, kits) R$ 84 mil | 0% | 5 | Laranjeiras, Poço Verde, Itaporanga d'Ajuda, Salgado |
| empresa individual | — | 6 | R$ 197 mil | 6 | 2024–2026 | programa pedagógico (projetos, kits) R$ 111 mil; material didático e sistema de ensino R$ 86 mil | 0% | 5 | Aracaju, Feira Nova, Pinhão, Neópolis |
| ARAUJO & FILHA LTDA | 01411301000170 | 6 | R$ 37 mil | 7 | 2024–2026 | material didático e sistema de ensino R$ 37 mil | 2% | 5 | Pinhão, Porto da Folha, Neópolis, Laranjeiras |
| DIONAL DISTRIBUIDORA DE PRODUTOS LTDA | 40061199000182 | 5 | R$ 429 mil | 5 | 2024–2024 | formação e acompanhamento R$ 203 mil; material escolar (consumo) R$ 188 mil; material didático e sistema de ensino R$ 26 mil | 0% | 4 | Poço Verde, Nossa Senhora da Glória, Feira Nova, Aracaju |
| MF COMERCIO EMPREENDIMENTOS E SERVIÇOS LTDA | 35628379000163 | 4 | R$ 7,7 mi | 5 | 2024–2025 | plataforma e conteúdo digital R$ 7,4 mi; programa pedagógico (projetos, kits) R$ 109 mil; material didático e sistema de ensino R$ 87 mil | 97% | 4 | Aracaju, Barra dos Coqueiros, Laranjeiras, Poço Verde |
| MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | 35067012000118 | 4 | R$ 1,2 mi | 5 | 2024–2025 | programa pedagógico (projetos, kits) R$ 634 mil; material didático e sistema de ensino R$ 597 mil | 0% | 3 | Tobias Barreto, Areia Branca, Pedrinhas, Simão Dias |
| ALFA COMERCIO E SERVICO LTDA | 41163430000101 | 4 | R$ 1,2 mi | 4 | 2024–2026 | material didático e sistema de ensino R$ 572 mil; programa pedagógico (projetos, kits) R$ 365 mil; material escolar (consumo) R$ 258 mil | 0% | 3 | Feira Nova, Pacatuba, Boquim, Nossa Senhora da Glória |
| DISTRIBUIDORA DE PRODUTOS AGRESTE MERIDIONAL LTDA | 40876269000150 | 4 | R$ 209 mil | 4 | 2026–2026 | material didático e sistema de ensino R$ 196 mil; robótica e equipamento R$ 14 mil | 0% | 3 | Feira Nova, Nossa Senhora da Glória, General Maynard, Porto da Folha |
| RAMOS BRASIL DISTRIBUIDORA LTDA | 40668817000157 | 3 | R$ 28,9 mi | 7 | 2024–2026 | material didático e sistema de ensino R$ 15,8 mi; software de gestão escolar R$ 13,2 mi | 100% | 1 | Secretaria estadual, Nossa Senhora do Socorro, Barra dos Coqueiros |
| COMERCIO E SERVICO GRAFICO SAO PEDRO LTDA | 38084187000121 | 3 | R$ 3,2 mi | 3 | 2024–2025 | material escolar (consumo) R$ 3,2 mi; material didático e sistema de ensino R$ 4 mil | 0% | 3 | Malhador, Ribeirópolis, Neópolis |
| MOVEPLAST INDUSTRIA DE MOVEIS LTDA | 30231212000140 | 3 | R$ 2,6 mi | 3 | 2024–2025 | material didático e sistema de ensino R$ 2,4 mi; formação e acompanhamento R$ 144 mil | 0% | 2 | Laranjeiras, Poço Verde, Salgado |
| empresa individual | — | 3 | R$ 613 mil | 3 | 2024–2025 | software de gestão escolar R$ 613 mil | 0% | 1 | Itabaianinha, Boquim, Estância |
| SA ESPORTES & FOR MEN LTDA | 15575309000187 | 3 | R$ 478 mil | 3 | 2025–2026 | material escolar (consumo) R$ 376 mil; material didático e sistema de ensino R$ 102 mil | 0% | 3 | Pinhão, Divina Pastora, Gracho Cardoso |
| MMC MOVEIS CORPORATIVO LTDA | 55807421000110 | 3 | R$ 433 mil | 3 | 2025–2026 | programa pedagógico (projetos, kits) R$ 297 mil; material didático e sistema de ensino R$ 135 mil | 1% | 2 | Barra dos Coqueiros, Laranjeiras, General Maynard |
| ARAGAO COMERCIO DE MOVEIS LTDA | 17023842000161 | 3 | R$ 412 mil | 3 | 2025–2025 | material didático e sistema de ensino R$ 294 mil; formação e acompanhamento R$ 103 mil; programa pedagógico (projetos, kits) R$ 15 mil | 0% | 2 | Laranjeiras, Malhador, Barra dos Coqueiros |
| SOLUCAO CONSULTORIA E TREINAMENTOS LTDA | 45301851000102 | 3 | R$ 230 mil | 3 | 2025–2026 | formação e acompanhamento R$ 163 mil; programa pedagógico (projetos, kits) R$ 67 mil | 100% | 0 | Tobias Barreto, Divina Pastora, Frei Paulo |
| G & Q GESTAO E QUALIDADE CONSULTORES LTDA | 02738286000132 | 3 | R$ 216 mil | 3 | 2025–2025 | formação e acompanhamento R$ 216 mil | 100% | 0 | Canindé de São Francisco, Propriá, Porto da Folha |
| CAVALCANTE SOUTO ARTIGOS DE PAPELARIA LTDA | 22526394000159 | 3 | R$ 198 mil | 3 | 2024–2026 | material escolar (consumo) R$ 198 mil | 0% | 1 | São Domingos, Nossa Senhora da Glória, Porto da Folha |
| SOUL DISTRIBUIDORA DE PRODUTOS E EQUIPAMENTOS INDUSTRIAIS LTDA | 51659136000149 | 3 | R$ 114 mil | 3 | 2025–2025 | formação e acompanhamento R$ 86 mil; material didático e sistema de ensino R$ 18 mil; programa pedagógico (projetos, kits) R$ 11 mil | 0% | 2 | Malhador, Laranjeiras, Barra dos Coqueiros |
| empresa individual | — | 3 | R$ 79 mil | 3 | 2024–2025 | software de gestão escolar R$ 79 mil | 100% | 0 | Poço Verde, Amparo do São Francisco, Estância |
| PAPELARIA LAPIS DE COR LTDA | 05875595000142 | 3 | R$ 36 mil | 3 | 2025–2026 | material didático e sistema de ensino R$ 24 mil; material escolar (consumo) R$ 12 mil | 23% | 1 | Tomar do Geru, Pedrinhas, Propriá |
| ESAFI - ESCOLA DE ADMINISTRACAO E TREINAMENTO LTDA | 35963479000146 | 3 | R$ 34 mil | 3 | 2025–2026 | formação e acompanhamento R$ 21 mil; plataforma e conteúdo digital R$ 13 mil | 100% | 0 | São Cristóvão, Secretaria estadual, Aracaju |
| UNIVERSIDADE FEDERAL DE JUIZ DE FORA UFJF | 21195755000169 | 2 | R$ 32,6 mi | 4 | 2024–2025 | avaliação, simulado e questões R$ 32,6 mi | 100% | 0 | Secretaria estadual, Aracaju |
| PAPER & CO DORES LTDA | 12381584000171 | 2 | R$ 5,9 mi | 5 | 2024–2025 | material escolar (consumo) R$ 3,3 mi; material didático e sistema de ensino R$ 1,8 mi; programa pedagógico (projetos, kits) R$ 720 mil | 0% | 5 | Capela, Nossa Senhora das Dores |
| empresa individual | — | 2 | R$ 5,5 mi | 8 | 2024–2026 | material didático e sistema de ensino R$ 5,5 mi | 100% | 0 | Nossa Senhora da Glória, Capela |
| SISTEMA DE AVALIACAO MONITORAMENTO E INTERVENCAO LTDA | 60579189000140 | 2 | R$ 5,4 mi | 3 | 2025–2026 | formação e acompanhamento R$ 3,8 mi; software de gestão escolar R$ 1,6 mi | 71% | 1 | Nossa Senhora da Glória, Capela |
| EDIÇÕES IPDH - GRAFICA, EDITORA E SERVIÇOS LTDA | 09596757000164 | 2 | R$ 4,9 mi | 3 | 2024–2026 | material didático e sistema de ensino R$ 4,7 mi; programa pedagógico (projetos, kits) R$ 245 mil | 100% | 0 | Aracaju, Tobias Barreto |
| VEREDAS DISTRIBUIDORA E REPRESENTACAO LTDA | 60730626000185 | 2 | R$ 4,8 mi | 2 | 2026–2026 | material didático e sistema de ensino R$ 4,8 mi | 100% | 0 | Nossa Senhora do Socorro, Barra dos Coqueiros |
| LEARNING SET LTDA | 36223628000101 | 2 | R$ 3,4 mi | 4 | 2025–2026 | formação e acompanhamento R$ 3,2 mi; programa pedagógico (projetos, kits) R$ 216 mil | 100% | 0 | Capela, Nossa Senhora da Glória |
| DLSJ-DISTRIBUIDORA DE LIVROS SAO JOSE LTDA | 49539670000170 | 2 | R$ 2,3 mi | 6 | 2026–2026 | material didático e sistema de ensino R$ 1,9 mi; software de gestão escolar R$ 399 mil | 82% | 0 | Nossa Senhora da Glória, Carira |
| INSTITUTO ALFA E BETO | 08458084000113 | 2 | R$ 1,5 mi | 2 | 2025–2026 | formação e acompanhamento R$ 1,4 mi; programa pedagógico (projetos, kits) R$ 179 mil | 100% | 0 | Nossa Senhora do Socorro, Itabaianinha |
| OLIVEIRA COMERCIO E SERVICOS LTDA | 19940951000179 | 2 | R$ 1,4 mi | 2 | 2024–2026 | material didático e sistema de ensino R$ 1,3 mi; programa pedagógico (projetos, kits) R$ 19 mil | 1% | 1 | Muribeca, Santa Rosa de Lima |
| empresa individual | — | 2 | R$ 1,1 mi | 3 | 2024–2026 | material didático e sistema de ensino R$ 1,0 mi; programa pedagógico (projetos, kits) R$ 80 mil | 0% | 3 | Ribeirópolis, Nossa Senhora Aparecida |
| empresa individual | — | 2 | R$ 1,1 mi | 3 | 2024–2026 | software de gestão escolar R$ 1,1 mi | 0% | 2 | São Cristóvão, São Domingos |
| CARMARCHE DISTRIBUIDORA LTDA | 37105062000178 | 2 | R$ 809 mil | 3 | 2024–2026 | material didático e sistema de ensino R$ 670 mil; material escolar (consumo) R$ 138 mil | 8% | 1 | Frei Paulo, Pedra Mole |
| SERUNICUUM CONSULTORIA E ASSESSORIA EM SAUDE, EDUCACAO, ARTE E CULTURA LTDA | 59528918000150 | 2 | R$ 548 mil | 2 | 2025–2026 | formação e acompanhamento R$ 540 mil; programa pedagógico (projetos, kits) R$ 8 mil | 100% | 0 | Laranjeiras, Nossa Senhora do Socorro |
| empresa individual | — | 2 | R$ 450 mil | 3 | 2024–2025 | formação e acompanhamento R$ 450 mil | 100% | 0 | Laranjeiras, Barra dos Coqueiros |
| empresa individual | — | 2 | R$ 360 mil | 3 | 2025–2026 | formação e acompanhamento R$ 300 mil; programa pedagógico (projetos, kits) R$ 60 mil | 100% | 0 | Umbaúba, Pedrinhas |
| GLOBALIZAR ASSESSORIA E CONSULTORIA EDUCACIONAL LTDA | 49920724000142 | 2 | R$ 356 mil | 2 | 2025–2026 | formação e acompanhamento R$ 336 mil; programa pedagógico (projetos, kits) R$ 20 mil | 100% | 0 | Carira, Laranjeiras |
| PEROLA MOVEIS FABRICACAO DE MOVEIS LTDA | 36580941000199 | 2 | R$ 327 mil | 2 | 2025–2025 | material didático e sistema de ensino R$ 230 mil; programa pedagógico (projetos, kits) R$ 97 mil | 0% | 2 | Laranjeiras, Barra dos Coqueiros |
| TECH MOVEIS E EQUIPAMENTOS PARA ESCRITORIO E ESCOLA EIRELI | 32300172000177 | 2 | R$ 288 mil | 2 | 2024–2025 | material didático e sistema de ensino R$ 240 mil; formação e acompanhamento R$ 48 mil | 0% | 1 | Laranjeiras, Salgado |

### Os maiores por tipo de solução (concorrência direta do EduTrilha)

**formação e acompanhamento** (R$ 21,6 mi; os 3 maiores têm 46%): SISTEMA DE AVALIACAO MONITORAMENTO E INTERVENCAO LTDA R$ 3,8 mi (1 rede: Nossa Senhora da Glória); LEARNING SET LTDA R$ 3,2 mi (2 redes: Capela, Nossa Senhora da Glória); INGLES FACIL EXPRESS LTDA R$ 3,0 mi (1 rede: Laranjeiras); SERVICO NACIONAL DE APRENDIZAGEM COMERCIAL - SENAC R$ 2,0 mi (1 rede: Secretaria estadual); INSTITUTO ALFA E BETO R$ 1,4 mi (1 rede: Nossa Senhora do Socorro); FEDERACAO SERGIPANA DE DESPORTOS ESCOLARES R$ 958 mil (1 rede: Secretaria estadual); FAPEC - FUNDACAO ALAGOANA DE PESQUISA, EDUCACAO E CULTURA R$ 872 mil (1 rede: Nossa Senhora da Glória); SERUNICUUM CONSULTORIA E ASSESSORIA EM SAUDE, EDUCACAO, ARTE E CULTURA LTDA R$ 540 mil (1 rede: Laranjeiras).

**material didático e sistema de ensino** (R$ 141,9 mi; os 3 maiores têm 40%): TEC SOLUCOES E INOVACOES LTDA R$ 23,8 mi (1 rede: Secretaria estadual); FUNDACAO GETULIO VARGAS R$ 16,6 mi (1 rede: Secretaria estadual); RAMOS BRASIL DISTRIBUIDORA LTDA R$ 15,8 mi (2 redes: Barra dos Coqueiros, Nossa Senhora do Socorro); NOVARE SOLUCOES EM MOBILIARIO LTDA R$ 8,4 mi (1 rede: Secretaria estadual); empresa individual R$ 8,4 mi (1 rede: Laranjeiras); TK COMERCIO E SERVICOS LTDA - MATRIZ R$ 6,9 mi (1 rede: Laranjeiras); empresa individual R$ 5,5 mi (2 redes: Capela, Nossa Senhora da Glória); VEREDAS DISTRIBUIDORA E REPRESENTACAO LTDA R$ 4,8 mi (2 redes: Barra dos Coqueiros, Nossa Senhora do Socorro).

**avaliação, simulado e questões** (R$ 58,8 mi; os 3 maiores têm 98%): UNIVERSIDADE FEDERAL DE JUIZ DE FORA UFJF R$ 32,6 mi (2 redes: Aracaju, Secretaria estadual); FUNDACAO GETULIO VARGAS R$ 23,8 mi (1 rede: Secretaria estadual); TAVARES & TAVARES EMPREENDIMENTOS COMERCIAIS LTDA R$ 1,4 mi (1 rede: Aracaju); INOVE CONSULTORIA E COMERCIO LTDA R$ 803 mil (1 rede: Laranjeiras); PRIORITY - AUDITORIA, CONSULTORIA E TREINAMENTOS LTDA R$ 156 mil (1 rede: Porto da Folha); WLS SERVICOS E COMERCIO LTDA R$ 28 mil (1 rede: Tomar do Geru); empresa individual R$ 25 mil (1 rede: Lagarto).

**plataforma e conteúdo digital** (R$ 29,9 mi; os 3 maiores têm 97%): VOX TECNOLOGIA E SERVIÇOS LTDA R$ 21,0 mi (1 rede: Aracaju); MF COMERCIO EMPREENDIMENTOS E SERVIÇOS LTDA R$ 7,4 mi (1 rede: Aracaju); CAGEC - CAMARA DE ASSESSORIA, GESTAO, ENGENHARIA E CONSULTORIA LTDA R$ 491 mil (1 rede: Salgado); EMOS TECNOLOGIA CONSULTORIA E TREINAMENTOS LTDA R$ 280 mil (1 rede: Nossa Senhora da Glória); SANTA CLARA DESENVOLVIMENTO DE SOFTWARE LTDA R$ 187 mil (1 rede: Aracaju); LIVRARIA I AM  LTDA R$ 64 mil (1 rede: Secretaria estadual); JORGINA HONORATO ROSA R$ 61 mil (1 rede: Canhoba); PETRAPRIME SOLUCOES LTDA R$ 60 mil (1 rede: Aracaju).

**programa pedagógico (projetos, kits)** (R$ 23,3 mi; os 3 maiores têm 45%): POSITIVO INFORMATICA S.A. R$ 6,5 mi (1 rede: Aracaju); PRIMMA PLANEJAMENTO, MONITORAMENTO ESTRATEGICO E PROJETOS LTDA R$ 2,1 mi (1 rede: Lagarto); MV MOVEIS LTDA R$ 1,8 mi (1 rede: Barra dos Coqueiros); SUPERMERCADO SANTOS NASCIMENTO LTDA R$ 1,4 mi (1 rede: Japaratuba); FEDERACAO SERGIPANA DE DESPORTOS ESCOLARES R$ 1,0 mi (1 rede: Secretaria estadual); GRÁFICA REIS LTDA R$ 734 mil (1 rede: Laranjeiras); PAPER & CO DORES LTDA R$ 720 mil (1 rede: Nossa Senhora das Dores); MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA R$ 634 mil (3 redes: Areia Branca, Pedrinhas, Simão Dias).

## 4. O que se vende

### Por tipo de solução e ano (prefeituras)

| Tipo (em negrito: o EduTrilha oferece) | 2023 | 2024 | 2025 | 2026 | 2026 contra 2024 | Redes que compraram em 2025–26 | R$ por aluno em 2025 (mediana de quem comprou) | Sem disputa |
|---|---|---|---|---|---|---|---|---|
| **material didático e sistema de ensino** | R$ 0,00 | R$ 11,4 mi | R$ 44,9 mi | R$ 35,1 mi | +208% | 33 | R$ 275,02 | 56% |
| **plataforma e conteúdo digital** | R$ 0,00 | R$ 199 mil | R$ 8,1 mi | R$ 21,3 mi | +10628% | 6 | R$ 212,11 | 29% |
| **programa pedagógico (projetos, kits)** | R$ 0,00 | R$ 7,9 mi | R$ 10,6 mi | R$ 3,4 mi | -57% | 29 | R$ 56,00 | 49% |
| **formação e acompanhamento** | R$ 96 mil | R$ 5,1 mi | R$ 6,4 mi | R$ 6,8 mi | +33% | 27 | R$ 23,13 | 90% |
| software de gestão escolar | R$ 0,00 | R$ 3,3 mi | R$ 3,8 mi | R$ 9,5 mi | +190% | 21 | R$ 51,93 | 59% |
| material escolar (consumo) | R$ 0,00 | R$ 623 mil | R$ 12,2 mi | R$ 3,2 mi | +412% | 22 | R$ 153,59 | 1% |
| **avaliação, simulado e questões** | R$ 0,00 | R$ 1,4 mi | R$ 1,5 mi | R$ 1,6 mi | +9% | 5 | R$ 62,38 | 70% |
| robótica e equipamento | R$ 0,00 | R$ 53 mil | R$ 110 mil | R$ 3,6 mi | +6844% | 4 | R$ 7,67 | 5% |

### Os 20 maiores contratos (prefeituras e estado)

| Rede | Ano | Valor | Tipo | Fornecedor | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|---|
| Secretaria estadual | 2025 | R$ 30,0 mi | software de gestão escolar | FUNDACAO GETULIO VARGAS | Inexigibilidade | CONTRATAÇÃO DE SISTEMA INTEGRADO PARA APOIAR OS GESTORES NA MELHORIA DO FLUXO ESCOLAR E NA APRENDIZAGEM DOS ESTUDANTES DO EM. | https://pncp.gov.br/app/editais/34841195000114/2025/37 |
| Secretaria estadual | 2024 | R$ 30,0 mi | avaliação, simulado e questões | UNIVERSIDADE FEDERAL DE JUIZ DE FORA UFJF | Dispensa | CONTRATAÇÃO DE INSTITUIÇÃO COM RECONHECIDA EXPERIÊNCIA EM AVALIAÇÃO DE LARGA ESCALA, COM QUADRO DE PESSOAL ESPECIALIZADO E COM EXPERIÊNCIAS … | https://pncp.gov.br/app/editais/34841195000114/2024/38 |
| Secretaria estadual | 2026 | R$ 23,8 mi | material didático e sistema de ensino | TEC SOLUCOES E INOVACOES LTDA | Pregão - Eletrônico | REGISTRO DE PREÇO PARA AQUISIÇÃO DE KITS DE LABORATÓRIOS MULTIDISCIPLINARES E AMBIENTES DIDÁTICOS DE EXPERIMENTAÇÕES AVANÇADAS, VISANDO ATEN… | https://pncp.gov.br/app/editais/34841195000114/2026/54 |
| Aracaju | 2026 | R$ 21,0 mi | plataforma e conteúdo digital | VOX TECNOLOGIA E SERVIÇOS LTDA | Pregão - Eletrônico | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA EM APLICAÇÃO E ACOMPANHAMENTO PEDAGÓGICO ATRAVÉS DE ARTICULADORES TECNOLÓGICOS COM FORNECIMENTO, IMPLAN… | https://pncp.gov.br/app/editais/13128780004431/2026/93 |
| Secretaria estadual | 2024 | R$ 16,6 mi | material didático e sistema de ensino | FUNDACAO GETULIO VARGAS | Dispensa | CONTRATAÇÃO DE INSTITUIÇÃO BRASILEIRA INCUMBIDA REGIMENTAL OU ESTATUTARIAMENTE DA PESQUISA, DO ENSINO OU DO DESENVOLVIMENTO INSTITUCIONAL, P… | https://pncp.gov.br/app/editais/34841195000114/2024/35 |
| Secretaria estadual | 2026 | R$ 14,0 mi | robótica e equipamento | TEC SOLUCOES E INOVACOES LTDA | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA AQUISIÇÃO DE KITS DE LABORATÓRIOS INTERDISCIPLINARES TECNOLÓGICOS, DESTINADOS À IMPLANTAÇÃO, MODERNIZAÇÃO E RECOMPOS… | https://pncp.gov.br/app/editais/34841195000114/2026/55 |
| Secretaria estadual | 2025 | R$ 13,2 mi | software de gestão escolar | RAMOS BRASIL DISTRIBUIDORA LTDA | Inexigibilidade | SOLICITAÇÃO DE AQUISIÇÃO DE LIVROS ESPANHOL DESTINADOS AO ENSINO MÉDIO | https://pncp.gov.br/app/editais/34841195000114/2025/70 |
| Secretaria estadual | 2026 | R$ 12,8 mi | avaliação, simulado e questões | FUNDACAO GETULIO VARGAS | Dispensa | CONTRATAÇÃO DE SERVIÇOS TÉCNICOS ESPECIALIZADOS PARA FORMAÇÃO DE PROFISSIONAIS DA EDUCAÇÃO DOS ANOS INICIAIS DO ENSINO FUNDAMENTAL - COMPROM… | https://pncp.gov.br/app/editais/34841195000114/2026/77 |
| Secretaria estadual | 2025 | R$ 11,1 mi | avaliação, simulado e questões | FUNDACAO GETULIO VARGAS | Dispensa | CONTRATAÇÃO DE SERVIÇOS TÉCNICOS ESPECIALIZADOS PARA FORMAÇÃO DE PROFISSIONAIS DA EDUCAÇÃO DOS ANOS INICIAIS DO ENSINO FUNDAMENTAL - COMPROM… | https://pncp.gov.br/app/editais/34841195000114/2025/38 |
| Secretaria estadual | 2026 | R$ 8,4 mi | material didático e sistema de ensino | NOVARE SOLUCOES EM MOBILIARIO LTDA | Pregão - Eletrônico | REGISTRO DE PREÇO PARA AQUISIÇÃO DE KITS DE LABORATÓRIOS MULTIDISCIPLINARES E AMBIENTES DIDÁTICOS DE EXPERIMENTAÇÕES AVANÇADAS, VISANDO ATEN… | https://pncp.gov.br/app/editais/34841195000114/2026/54 |
| Laranjeiras | 2025 | R$ 8,4 mi | material didático e sistema de ensino | empresa individual | Pregão - Eletrônico | Sistema de Registro de Preços para futuro e eventual fornecimento de material de expediente e didático, visando atender as demandas da Prefe… | https://pncp.gov.br/app/editais/13120613000104/2025/35 |
| Aracaju | 2025 | R$ 7,4 mi | plataforma e conteúdo digital | MF COMERCIO EMPREENDIMENTOS E SERVIÇOS LTDA | Dispensa | CONTRATAÇÃO DIRETA, POR MEIO DE DISPENSA ELETRÔNICA EMERGENCIAL, COM FULCRO NO ART. 75, VIII, DA LEI 14.133/2021, DE EMPRESA ESPECIALIZADA E… | https://pncp.gov.br/app/editais/13128780003389/2025/4 |
| Aracaju | 2026 | R$ 7,3 mi | software de gestão escolar | NEXON TECNOLOGIA LTDA | Dispensa | CONTRATAÇÃO EMERGENCIAL, POR DISPENSA DE LICITAÇÃO COM FUNDAMENTO NO ART. 75, INCISO VIII, DA LEI Nº 14.133/2021, DE SOLUÇÃO DE REGISTRO AUT… | https://pncp.gov.br/app/editais/13128780003389/2026/17 |
| Laranjeiras | 2026 | R$ 6,9 mi | material didático e sistema de ensino | TK COMERCIO E SERVICOS LTDA - MATRIZ | Pregão - Eletrônico | Sistema de Registro de Preços para futuro e eventual fornecimento de material de expediente, didático e correlatos, visando atender as deman… | https://pncp.gov.br/app/editais/13120613000104/2026/26 |
| Aracaju | 2024 | R$ 6,5 mi | programa pedagógico (projetos, kits) | POSITIVO INFORMATICA S.A. | Inexigibilidade | AQUISIÇÃO DE LICENÇA DE SUÍTE PEDAGÓGICA, QUE CONTEMPLA UM ACERVO DE APLICAÇÕES DIGITAIS DE FORMA INTEGRADA E PERSONALIZADA, COM FORMAÇÃO DE… | https://pncp.gov.br/app/editais/13128780003389/2024/36 |
| Nossa Senhora do Socorro | 2026 | R$ 6,0 mi | material didático e sistema de ensino | RAMOS BRASIL DISTRIBUIDORA LTDA | Inexigibilidade | Aquisição de sistema de ensino composto por material didático e recursos pedagógicos destinados à Educação Infantil e aos Anos Iniciais do E… | https://pncp.gov.br/app/editais/13128814001049/2026/12 |
| Secretaria estadual | 2026 | R$ 6,0 mi | software de gestão escolar | CONSTRUTORA SOL E EMPREENDIMENTOS LTDA | Concorrência - Eletrônica | REFORMA E AMPLIAÇÃO DO CENTRO DE EXCELÊNCIA DE EDUCAÇÃO EM TEMPO INTEGRAL PROFESSORA MARIA BERENICE BARRETO ALVES COM CONSTRUÇÃO DE QUADRA D… | https://pncp.gov.br/app/editais/34841195000114/2026/30 |
| Secretaria estadual | 2026 | R$ 4,7 mi | robótica e equipamento | NOVARE SOLUCOES EM MOBILIARIO LTDA | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA AQUISIÇÃO DE KITS DE LABORATÓRIOS INTERDISCIPLINARES TECNOLÓGICOS, DESTINADOS À IMPLANTAÇÃO, MODERNIZAÇÃO E RECOMPOS… | https://pncp.gov.br/app/editais/34841195000114/2026/55 |
| Nossa Senhora do Socorro | 2026 | R$ 4,1 mi | material didático e sistema de ensino | VEREDAS DISTRIBUIDORA E REPRESENTACAO LTDA | Inexigibilidade | Aquisição da Coleção Aprendendo Mais e Mais, destinada aos estudantes e professores dos Anos Iniciais do Ensino Fundamental (1º ao 5º ano) d… | https://pncp.gov.br/app/editais/13128814001049/2026/26 |
| Aracaju | 2025 | R$ 4,0 mi | material didático e sistema de ensino | EDIÇÕES IPDH - GRAFICA, EDITORA E SERVIÇOS LTDA | Inexigibilidade | FORNECIMENTO DE MATERIAL PARADIDÁTICO INTITULADO “COLEÇÃO DESCOBRIR E APRENDER: INTERAÇÕES E BRINCADEIRAS”, DESTINADO À EDUCAÇÃO INFANTIL. | https://pncp.gov.br/app/editais/13128780003389/2025/44 |

### Preço unitário por produto (itens das compras que entraram)

Produto lido na descrição de cada item (papelaria, buffet, equipamento e aluguel ficam fora). Quartis do preço unitário homologado: 25% pagaram até o primeiro número, metade até o do meio, 75% até o último. Só combinações com 5 itens ou mais.

| Produto | Unidade | Itens | Redes | Preço unitário (25% / mediana / 75%) | Exemplo perto da mediana |
|---|---|---|---|---|---|
| banco de questões, simulado e avaliação | kit | 17 | 1 | R$ 153,98 / R$ 281,12 / R$ 284,50 | KIT MATERIAL DIDÁTICO PARA OS ALUNOS DO 9.º ANO, COM FOCO NAS HABILIDA |
| formação de professores | unidade | 8 | 4 | R$ 857,77 / R$ 5 mil / R$ 1,5 mi | CONTRATAÇÃO DE EMPRESA/PROFISSIONAL PARA MINISTRAR PALESTRA NO EVENTO  |
| kit pedagógico do aluno | unidade | 23 | 3 | R$ 72,00 / R$ 373,00 / R$ 581,00 | KIT PEDAGÓGICO DO ALUNO DA COLEÇÃO DESCOBRIR E APRENDER INTERAÇÕES E B |
| kit pedagógico do aluno | kit | 19 | 5 | R$ 49,72 / R$ 134 mil / R$ 155 mil | KIT PEDAGOGICO - KIT LABORATÓRIO DE INSTALAÇÕES ELÉTRICAS,BANCADA PRIN |
| livro didático, apostila e sistema de ensino | unidade | 55 | 5 | R$ 120,00 / R$ 165,00 / R$ 260,00 | Coleção Fazendo e Aprendendo MUNDO DAS COISAS - 2 ANOS. Especificação: |
| livro didático, apostila e sistema de ensino | kit | 24 | 3 | R$ 480,00 / R$ 480,00 / R$ 520,00 | Acerta Brasil  2ª Edição- 6º ANO. Especificação: Coleção Didática: A c |
| livro paradidático e literatura | unidade | 227 | 19 | R$ 51,00 / R$ 209,00 / R$ 495,72 | COLEÇÃO MAIS SABER LIVROS DO 1ºANO: LÍNGUA PORTUGUESA e MATEMÁTICA. Es |
| livro paradidático e literatura | kit | 37 | 5 | R$ 319,86 / R$ 477,00 / R$ 552,00 | BRINCANDO E APRENDENDO 2 - (CRECHE 3 ANOS) Organizadora Ana Cristina M |
| plataforma e licença digital | unidade | 20 | 7 | R$ 71,55 / R$ 446,50 / R$ 822,17 | Livro do Professor - Volume 2 - Coleção: Meu Mundo Extraordinário. Esp |
| plataforma e licença digital | mês | 8 | 7 | R$ 910,00 / R$ 10 mil / R$ 15 mil | ASSESSORIA A SECRETARIA MUNICIPAL DE EDUCAÇÃO. Especificação: ASSESSOR |

### Compras de 2026 sem resultado publicado (possível janela)

**Fato**: 22 compras de 2026 nas categorias do EduTrilha estão no PNCP sem fornecedor nem valor homologado, R$ 11,4 mi estimados. Podem estar em andamento, desertas ou só sem atualização: conferir no link.

| Rede | Publicada | Estimado | Tipo | Modalidade | Objeto | Link |
|---|---|---|---|---|---|---|
| Umbaúba | 2026-11-13 | R$ 3,5 mi | material didático e sistema de ensino | Pregão - Eletrônico | REGISTRO DE PREÇOS, para eventual aquisição de soluções integradas, compreendendo acervo didático e literário voltado à … | https://pncp.gov.br/app/editais/13099395000173/2026/117 |
| Itaporanga d'Ajuda | 2026-11-16 | R$ 2,4 mi | formação e acompanhamento | Pregão - Eletrônico | O presente Termo de Referência tem por objeto a contratação de empresa especializada para o fornecimento parcelado de ma… | https://pncp.gov.br/app/editais/13128889000139/2026/115 |
| Lagarto | 2026-10-22 | R$ 1,7 mi | programa pedagógico (projetos, kits) | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA FUTURA E EVENTUAL AQUISIÇÃO DE MATERIAIS DE EXPEDIENTE E PAPELARIA, DESTINADOS AO ATENDIMENTO DA… | https://pncp.gov.br/app/editais/13124052000111/2026/123 |
| Canindé de São Francisco | 2026-10-16 | R$ 1,6 mi | material didático e sistema de ensino | Pregão - Eletrônico | REGISTRO DE PREÇOS PARA FUTURA CONTRATAÇÃO DE EMPRESA ESPECIALIZADA PARA FORNECIMENTO PARCELADO DE MATERIAL DE EXPEDIENT… | https://pncp.gov.br/app/editais/13120225000123/2026/163 |
| Tomar do Geru | 2026-09-03 | R$ 1,4 mi | material didático e sistema de ensino | Pregão - Eletrônico | SISTEMA DE REGISTRO DE PREÇOS para eventual aquisição de material de expediente, didático e esportivo, visando atender a… | https://pncp.gov.br/app/editais/13099205000118/2026/31 |
| Aracaju | 2026-12-21 | R$ 250 mil | material didático e sistema de ensino | Inexigibilidade | COLEÇÃO A CAMINHO DO CONHECIMENTO – CONHECER E APRENDER – ALFABETIZAÇÃO INICIAL | https://pncp.gov.br/app/editais/13128780003389/2026/23 |
| Umbaúba | 2026-09-15 | R$ 144 mil | formação e acompanhamento | Pregão - Eletrônico | Registro de Preços para contratação de empresa para fornecimento parcelado de água mineral natural, sem gás, acondiciona… | https://pncp.gov.br/app/editais/13099395000173/2026/107 |
| Umbaúba | 2026-06-01 | R$ 96 mil | formação e acompanhamento | Inexigibilidade | Contratação de empresa especializada para prestação de serviços técnicos de consultoria em gestão estratégica, com foco … | https://pncp.gov.br/app/editais/13099395000173/2026/69 |
| Aracaju | 2026-11-19 | R$ 63 mil | programa pedagógico (projetos, kits) | Dispensa | AQUISIÇÃO DE 1.800 SACOLAS/ECOBAGS (BOLSA ECOBAGS), ESTRUTURADA: TECIDO EM LONA PESADA DE ALGODÃO (100% FIBRA NATURAL), … | https://pncp.gov.br/app/editais/13128780003389/2026/20 |
| São Cristóvão | 2026-08-14 | R$ 62 mil | material didático e sistema de ensino | Dispensa | AQUISIÇÃO DE TECIDOS E AVIAMENTOS, DESTINADOS À REALIZAÇÃO DE ATIVIDADES PEDAGÓGICAS E EDUCACIONAIS DESENVOLVIDAS NO ÂMB… | https://pncp.gov.br/app/editais/12151993000181/2026/10 |
| Secretaria estadual | 2026-11-26 | R$ 45 mil | plataforma e conteúdo digital | Dispensa | AQUISIÇÃO DE RÁDIO BIDIRECIONAL DIGITAL PORTÁTIL | https://pncp.gov.br/app/editais/34841195000114/2026/78 |
| Aracaju | 2026-11-17 | R$ 40 mil | material didático e sistema de ensino | Dispensa | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA PARA PRESTAÇÃO DE SERVIÇOS DE CAPACITAÇÃO PROFISSIONAL, MEDIANTE PLANEJAMENTO, ORGA… | https://pncp.gov.br/app/editais/13128780009662/2026/14 |
| Umbaúba | 2026-08-18 | R$ 36 mil | avaliação, simulado e questões | Dispensa | Contratação de empresa especializada na prestação de serviços gráficos para impressão das avaliações continuadas do Comp… | https://pncp.gov.br/app/editais/13099395000173/2026/100 |
| Aquidabã | 2026-03-18 | R$ 32 mil | material didático e sistema de ensino | Dispensa | Contratação de empresa especializada no fornecimento de Kit Pedagógico "Brincar e Incluir", composto por materiais didát… | https://pncp.gov.br/app/editais/30814829000199/2026/4 |
| São Cristóvão | 2026-08-25 | R$ 21 mil | programa pedagógico (projetos, kits) | Dispensa | AQUISIÇÃO DE BANDEIRAS OFICIAIS DA REPÚBLICA FEDERATIVA DO BRASIL, DO ESTADO DE SERGIPE E DOS 75 (SETENTA E CINCO) MUNIC… | https://pncp.gov.br/app/editais/12151993000181/2026/12 |
| Capela | 2026-08-13 | R$ 19 mil | plataforma e conteúdo digital | Dispensa | AQUISIÇÃO DE BALANÇA DIGITAL COMERCIAL, PARA ATENDER AS NECESSIDADES DA SECRETARIA MUNICIPAL DE EDUCAÇÃO DA PREFEITURA M… | https://pncp.gov.br/app/editais/13119961000161/2026/74 |
| São Cristóvão | 2026-08-13 | R$ 17 mil | programa pedagógico (projetos, kits) | Dispensa | AQUISIÇÃO DE PEÇAS DE REPOSIÇÃO, ACESSÓRIOS E EQUIPAMENTOS DESTINADOS À MANUTENÇÃO DOS INSTRUMENTOS MUSICAIS UTILIZADOS … | https://pncp.gov.br/app/editais/12151993000181/2026/8 |
| Aquidabã | 2026-03-18 | R$ 14 mil | programa pedagógico (projetos, kits) | Dispensa | Contratação de empresa especializada no fornecimento de materiais esportivos e jogos pedagógicos, destinados às unidades… | https://pncp.gov.br/app/editais/30814829000199/2026/3 |
| São Cristóvão | 2026-07-17 | R$ 14 mil | material didático e sistema de ensino | Dispensa | AQUISIÇÃO DE 1 (UM) ESPELHO EM VIDRO 04 MM, LAPIDADO, MEDINDO APROXIMADAMENTE 9,90 M (NOVE METROS E NOVENTA CENTÍMETROS)… | https://pncp.gov.br/app/editais/08029275000160/2026/52 |
| São Cristóvão | 2026-08-13 | R$ 5 mil | programa pedagógico (projetos, kits) | Dispensa | CONTRATAÇÃO DE EMPRESA ESPECIALIZADA PARA DESENVOLVER, OPERACIONALIZAR, ADMINISTRAR E ACOMPANHAR PROGRAMAS DE ESTÁGIO, C… | https://pncp.gov.br/app/editais/12151993000181/2026/9 |

## 5. Quem perdeu dinheiro

### 5a. VAAR do Fundeb

O VAAR é a parte do Fundeb paga pela União a quem cumpre condições (I: diretor escolhido por mérito ou consulta; II: 80% dos alunos no Saeb; III: reduzir a desigualdade de aprendizagem; IV: regime de colaboração com o estado; V: currículo pela BNCC) e melhora aprendizagem e atendimento. Quem não se habilita fica sem nada no ano.

**Fatos** (FNDE):

| Ano | Redes que receberam | Valor | Redes sem VAAR | Condição que mais falhou | VAAR por matrícula de quem recebeu (mediana) |
|---|---|---|---|---|---|
| 2023 | 21 | R$ 11,5 mi | 54 | — | R$ 72,75 |
| 2024 | 33 | R$ 26,2 mi | 42 | — | R$ 128,20 |
| 2025 | 51 | R$ 65,7 mi | 24 | III (17) | R$ 415,07 |
| 2026 (previsto) | 53 | R$ 112,3 mi | 22 | III (17) | R$ 657,65 |
| 2027 (habilitação) | 74 | — | 1 | I (1), III (1), V (1) | R$ 657,65 |

**Quem perdeu o VAAR que já recebia** (recebeu num ano e ficou sem em ano seguinte). Perda estimada, conservadora: o último VAAR que a própria rede recebeu, repetido em cada ano sem (o VAAR do estado quase dobrou de 2024 para 2026, então a perda real tende a ser maior). Quem nunca recebeu: mediana do VAAR por matrícula de quem recebeu no ano × matrículas da rede. 💡 Estimativa, não dado.

| Rede | Matrículas | 2023 | 2024 | 2025 | 2026 (previsto) | 2027 | Por quê (último ano sem) | Perda estimada 2023–27 |
|---|---|---|---|---|---|---|---|---|
| Nossa Senhora do Socorro | 18.275 | R$ 2,5 mi | R$ 4,8 mi | **sem** | **sem** | habilitado | falhou III | R$ 9,6 mi |
| Lagarto | 12.822 | R$ 1,7 mi | R$ 3,1 mi | **sem** | **sem** | habilitado | falhou III | R$ 6,2 mi |
| Estância | 8.674 | **sem** | R$ 2,0 mi | **sem** | **sem** | habilitado | falhou III | R$ 4,0 mi |
| Itabaiana | 10.237 | R$ 745 mil | R$ 1,3 mi | **sem** | **sem** | habilitado | falhou III | R$ 2,6 mi |
| Areia Branca | 3.316 | **sem** | R$ 757 mil | **sem** | **sem** | habilitado | falhou III | R$ 1,5 mi |
| Poço Redondo | 5.395 | R$ 249 mil | R$ 428 mil | **sem** | **sem** | habilitado | falhou III | R$ 855 mil |
| Canindé de São Francisco | 6.942 | R$ 728 mil | **sem** | R$ 2,8 mi | R$ 4,6 mi | habilitado | sem dado do motivo | R$ 728 mil |
| Riachuelo | 1.713 | R$ 220 mil | R$ 341 mil | **sem** | **sem** | habilitado | falhou III | R$ 682 mil |
| Japaratuba | 2.769 | **sem** | R$ 250 mil | **sem** | **sem** | habilitado | falhou III | R$ 500 mil |
| Brejo Grande | 1.457 | **sem** | R$ 347 mil | R$ 614 mil | R$ 412 mil | não habilitado | Não cumpriu a condicionalidade V | R$ 412 mil |
| Siriri | 1.294 | **sem** | R$ 321 mil | R$ 326 mil | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 326 mil |
| Ribeirópolis | 1.668 | R$ 78 mil | R$ 146 mil | **sem** | **sem** | habilitado | falhou III | R$ 292 mil |
| Gararu | 1.624 | **sem** | R$ 131 mil | **sem** | **sem** | habilitado | não ganhou aprendizagem nem atendimento | R$ 261 mil |
| Campo do Brito | 1.805 | R$ 94 mil | **sem** | R$ 874 mil | R$ 1,3 mi | habilitado | sem dado do motivo | R$ 94 mil |
| Monte Alegre de Sergipe | 2.087 | R$ 91 mil | **sem** | R$ 857 mil | R$ 1,4 mi | habilitado | sem dado do motivo | R$ 91 mil |

**Nunca recebeu de 2023 a 2026**: 11 redes. As 25 maiores pela perda estimada de 2025 a 2027:

| Rede | Matrículas | Por quê em 2025 | Por quê em 2026 | 2027 | Perda estimada 2025–27 |
|---|---|---|---|---|---|
| Itabaianinha | 7.186 | falhou III | falhou III | habilitado | R$ 7,7 mi |
| Maruim | 2.283 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 2,4 mi |
| Tomar do Geru | 2.267 | falhou III | falhou III | habilitado | R$ 2,4 mi |
| São Domingos | 1.587 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,7 mi |
| Moita Bonita | 1.573 | falhou III | falhou III | habilitado | R$ 1,7 mi |
| Pirambu | 1.555 | falhou III | falhou III | habilitado | R$ 1,7 mi |
| Pedrinhas | 1.526 | não ganhou aprendizagem nem atendimento | não ganhou aprendizagem nem atendimento | habilitado | R$ 1,6 mi |
| Gracho Cardoso | 1.072 | falhou III | falhou III | habilitado | R$ 1,1 mi |
| Amparo do São Francisco | 594 | falhou III | falhou III | não habilitado | R$ 1,0 mi |
| Macambira | 938 | falhou III | falhou III | habilitado | R$ 1,0 mi |
| Telha | 496 | falhou III | falhou III | habilitado | R$ 532 mil |

**Não habilitadas para 2027** (2): Amparo do São Francisco (não cumpriu as condicionalidades i e iii); Brejo Grande (não cumpriu a condicionalidade v).

### 5b. ICMS educacional

**Regra (fato)**: Lei 8.628/2019 (ICMS-Social), Leis 9.090/2022 e 9.509/2024; Decreto 40.540/2020. Índice Índice Municipal de Qualidade da Educação (IQE), 18% da cota municipal do ICMS, ano 2026. Fonte: Sefaz-SE, Portaria 356/2025 e planilha do ICMS Social 2026. O bolo é fixo: o que uma rede ganha, outra perde. Um passo = participação no IQE subir 0,1 ponto.

**Fatos**: 42 de 75 redes estão abaixo da média do estado no índice educacional. Se todas chegassem à média, entrariam R$ 44,1 mi por ano nessas redes (dinheiro que hoje vai para as acima da média).

Só há o ano 2026 no banco: não dá para medir queda da nota ainda.

As 30 redes que mais deixam de ganhar (distância até a média do estado, em R$ por ano):

| Rede | Matrículas | Posição no estado | Índice educacional | ICMS educacional estimado | Parte do ICMS da rede que vem da educação | Valor de um passo/ano | Deixa de ganhar até a média/ano |
|---|---|---|---|---|---|---|---|
| Divina Pastora | 1.053 | 75º de 75 | 0,0037 | R$ 958 mil | 12,0% | R$ 262 mil | R$ 2,5 mi |
| Pedrinhas | 1.526 | 74º de 75 | 0,0046 | R$ 1,2 mi | 29,4% | R$ 262 mil | R$ 2,3 mi |
| Santa Rosa de Lima | 851 | 73º de 75 | 0,0047 | R$ 1,2 mi | 29,9% | R$ 262 mil | R$ 2,3 mi |
| Aquidabã | 3.476 | 72º de 75 | 0,0051 | R$ 1,3 mi | 26,8% | R$ 262 mil | R$ 2,2 mi |
| Ilha das Flores | 2.271 | 71º de 75 | 0,0060 | R$ 1,6 mi | 36,4% | R$ 262 mil | R$ 1,9 mi |
| Feira Nova | 793 | 70º de 75 | 0,0061 | R$ 1,6 mi | 31,5% | R$ 262 mil | R$ 1,9 mi |
| Porto da Folha | 3.801 | 69º de 75 | 0,0062 | R$ 1,6 mi | 21,2% | R$ 262 mil | R$ 1,9 mi |
| Itabi | 648 | 68º de 75 | 0,0064 | R$ 1,7 mi | 45,1% | R$ 262 mil | R$ 1,8 mi |
| Brejo Grande | 1.457 | 67º de 75 | 0,0066 | R$ 1,7 mi | 41,7% | R$ 262 mil | R$ 1,8 mi |
| Macambira | 938 | 66º de 75 | 0,0072 | R$ 1,9 mi | 36,3% | R$ 262 mil | R$ 1,6 mi |
| Nossa Senhora das Dores | 3.495 | 65º de 75 | 0,0074 | R$ 1,9 mi | 22,0% | R$ 262 mil | R$ 1,6 mi |
| Estância | 8.674 | 64º de 75 | 0,0075 | R$ 2,0 mi | 2,7% | R$ 262 mil | R$ 1,5 mi |
| Poço Redondo | 5.395 | 63º de 75 | 0,0079 | R$ 2,1 mi | 20,1% | R$ 262 mil | R$ 1,4 mi |
| Santo Amaro das Brotas | 1.429 | 62º de 75 | 0,0079 | R$ 2,1 mi | 30,4% | R$ 262 mil | R$ 1,4 mi |
| General Maynard | 557 | 61º de 75 | 0,0082 | R$ 2,1 mi | 57,1% | R$ 262 mil | R$ 1,3 mi |
| Santana do São Francisco | 1.360 | 60º de 75 | 0,0084 | R$ 2,2 mi | 55,1% | R$ 262 mil | R$ 1,3 mi |
| Carmópolis | 2.075 | 59º de 75 | 0,0086 | R$ 2,3 mi | 19,5% | R$ 262 mil | R$ 1,2 mi |
| Gracho Cardoso | 1.072 | 58º de 75 | 0,0090 | R$ 2,4 mi | 53,0% | R$ 262 mil | R$ 1,1 mi |
| Monte Alegre de Sergipe | 2.087 | 57º de 75 | 0,0092 | R$ 2,4 mi | 35,2% | R$ 262 mil | R$ 1,1 mi |
| Cristinápolis | 3.446 | 56º de 75 | 0,0092 | R$ 2,4 mi | 15,9% | R$ 262 mil | R$ 1,1 mi |
| Riachão do Dantas | 3.177 | 55º de 75 | 0,0094 | R$ 2,5 mi | 48,7% | R$ 262 mil | R$ 1,0 mi |
| Santa Luzia do Itanhy | 3.490 | 54º de 75 | 0,0098 | R$ 2,6 mi | 52,3% | R$ 262 mil | R$ 915 mil |
| Simão Dias | 4.672 | 53º de 75 | 0,0098 | R$ 2,6 mi | 13,8% | R$ 262 mil | R$ 912 mil |
| Laranjeiras | 7.745 | 52º de 75 | 0,0099 | R$ 2,6 mi | 4,2% | R$ 262 mil | R$ 895 mil |
| Maruim | 2.283 | 51º de 75 | 0,0099 | R$ 2,6 mi | 32,1% | R$ 262 mil | R$ 887 mil |
| Capela | 5.393 | 50º de 75 | 0,0100 | R$ 2,6 mi | 17,6% | R$ 262 mil | R$ 861 mil |
| Propriá | 1.700 | 49º de 75 | 0,0104 | R$ 2,7 mi | 18,5% | R$ 262 mil | R$ 771 mil |
| Lagarto | 12.822 | 48º de 75 | 0,0106 | R$ 2,8 mi | 6,5% | R$ 262 mil | R$ 706 mil |
| Siriri | 1.294 | 47º de 75 | 0,0107 | R$ 2,8 mi | 42,2% | R$ 262 mil | R$ 699 mil |
| Boquim | 3.102 | 46º de 75 | 0,0108 | R$ 2,8 mi | 33,0% | R$ 262 mil | R$ 673 mil |

## 6. Cruzamento: quem perde, o que compra, e o preço do EduTrilha

**Parâmetros de preço (fatos do próprio mercado)**

- Quanto uma rede de SE que compra gasta por aluno por ano no que o EduTrilha oferece (2024–26, média dos anos com compra): 25% até R$ 51,51, metade até R$ 150,82, 75% até R$ 366,39 (53 redes).
- Teto da dispensa por valor (Lei 14.133, art. 75, II), maior valor visto em SE em 2026: R$ 65 mil. Abaixo dele a rede compra direto, com três orçamentos, sem licitação.
- Preço unitário de referência por produto: seção 4 (livro, kit, licença, hora de formação, avaliação).

**Como as redes compram o que o EduTrilha oferece (fato)**:

| Caminho | Valor | Parte |
|---|---|---|
| pregão por ata de registro de preço ou adesão | R$ 71,6 mi | 43% |
| inexigibilidade: fornecedor exclusivo (art. 74, I) | R$ 55,4 mi | 33% |
| inexigibilidade: notória especialização ou treinamento (art. 74, III) | R$ 15,4 mi | 9% |
| dispensa: outra | R$ 10,2 mi | 6% |
| inexigibilidade: outra | R$ 8,0 mi | 5% |
| pregão ou concorrência | R$ 3,8 mi | 2% |
| dispensa por valor (art. 75, II) | R$ 1,1 mi | 1% |
| dispensa: instituição sem fins lucrativos, pesquisa ou ensino (art. 75, XV) | R$ 215 mil | 0% |

### Lista de oportunidade

Ordem: dinheiro em jogo por ano = VAAR estimado que a rede deixa de receber (média dos anos sem, 2025–27) + o que deixa de ganhar no ICMS até a média. Não é nota: cada coluna fica visível. Faixa de preço = matrículas × R$ por aluno do mercado (25% a mediana), só como parâmetro. R$ por aluno que cabe na dispensa = teto da dispensa ÷ matrículas (abaixo disso, compra direta). 💡 Retorno = dinheiro em jogo ÷ preço do meio da faixa.

| Rede | Matrículas | VAAR perdido/ano (est.) | ICMS até a média/ano | Sem VAAR em 2027 | Ideb anos iniciais | O que comprou 2024–26 (maiores) | Principal fornecedor no que o EduTrilha oferece | Faixa de preço/ano | R$ por aluno/ano que cabe na dispensa | 💡 Retorno |
|---|---|---|---|---|---|---|---|---|---|---|
| Nossa Senhora do Socorro | 18.275 | R$ 3,2 mi | R$ 244 mil | — | 5,3 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 16,7 mi; formação e acompanhamento R$ 1,4 mi; programa pedagógico (projetos, kits) R$ 23 mil | RAMOS BRASIL DISTRIBUIDORA LTDA | R$ 941 mil a R$ 2,8 mi | R$ 3,56 | 1,2× |
| Aquidabã | 3.476 | R$ 755 mil | R$ 2,2 mi | — | 4,2 (2025, abaixo do Brasil) | formação e acompanhamento R$ 64 mil | JOHN DENIS - AUDITORIA, CONSULTORIA, CONTROLES INTERNOS E TREINAMENTOS LTDA | R$ 179 mil a R$ 524 mil | R$ 18,70 | 5,6× |
| Estância | 8.674 | R$ 1,3 mi | R$ 1,5 mi | — | 4,8 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 98 mil; software de gestão escolar R$ 62 mil; robótica e equipamento R$ 51 mil | EDITORA E DISTRIBUIDORA DIVERTOTECA LTDA | R$ 447 mil a R$ 1,3 mi | R$ 7,49 | 2,2× |
| Pedrinhas | 1.526 | R$ 546 mil | R$ 2,3 mi | — | 4,1 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 304 mil; programa pedagógico (projetos, kits) R$ 214 mil; formação e acompanhamento R$ 208 mil | LIVRARIA E DISTRIBUIDORA RIO NILO LTDA | R$ 79 mil a R$ 230 mil | R$ 42,60 | 12,3× |
| Lagarto | 12.822 | R$ 2,1 mi | R$ 706 mil | — | 4,9 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 2,2 mi; software de gestão escolar R$ 2,0 mi; material escolar (consumo) R$ 1,5 mi | PRIMMA PLANEJAMENTO, MONITORAMENTO ESTRATEGICO E PROJETOS LTDA | R$ 660 mil a R$ 1,9 mi | R$ 5,07 | 1,4× |
| Porto da Folha | 3.801 | R$ 850 mil | R$ 1,9 mi | — | 4,2 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 518 mil; material escolar (consumo) R$ 221 mil; avaliação, simulado e questões R$ 156 mil | VARIEDADES SAO LUCAS LTDA | R$ 196 mil a R$ 573 mil | R$ 17,10 | 4,8× |
| Itabaianinha | 7.186 | R$ 2,6 mi | R$ 0,00 | — | 6,2 (2025, acima do Brasil) | software de gestão escolar R$ 380 mil; programa pedagógico (projetos, kits) R$ 217 mil; material didático e sistema de ensino R$ 12 mil | INSTITUTO ALFA E BETO | R$ 370 mil a R$ 1,1 mi | R$ 9,05 | 2,4× |
| Divina Pastora | 1.053 | R$ 0,00 | R$ 2,5 mi | — | 4,8 (2025, abaixo do Brasil) | material escolar (consumo) R$ 184 mil; formação e acompanhamento R$ 75 mil; material didático e sistema de ensino R$ 64 mil | RM CONFECCOES LTDA | R$ 54 mil a R$ 159 mil | R$ 61,73 | 15,9× |
| Santa Rosa de Lima | 851 | R$ 0,00 | R$ 2,3 mi | — | 4,2 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 368 mil | empresa individual | R$ 44 mil a R$ 128 mil | R$ 76,38 | 17,7× |
| Macambira | 938 | R$ 335 mil | R$ 1,6 mi | — | 4,6 (2025, abaixo do Brasil) | material escolar (consumo) R$ 86 mil | — | R$ 48 mil a R$ 141 mil | R$ 69,30 | 13,8× |
| Ilha das Flores | 2.271 | R$ 0,00 | R$ 1,9 mi | — | 4,8 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 117 mil a R$ 343 mil | R$ 28,62 | 5,6× |
| Brejo Grande | 1.457 | R$ 137 mil | R$ 1,8 mi | sim | 4,2 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 75 mil a R$ 220 mil | R$ 44,61 | 8,7× |
| Feira Nova | 793 | R$ 0,00 | R$ 1,9 mi | — | 5,2 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 1,6 mi | ALFA COMERCIO E SERVICO LTDA | R$ 41 mil a R$ 120 mil | R$ 81,97 | 15,8× |
| Itabi | 648 | R$ 0,00 | R$ 1,8 mi | — | 5,2 (2025, abaixo do Brasil) | formação e acompanhamento R$ 14 mil | empresa individual | R$ 33 mil a R$ 98 mil | R$ 100,31 | 18,5× |
| Poço Redondo | 5.395 | R$ 285 mil | R$ 1,4 mi | — | 4,0 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 477 mil; material escolar (consumo) R$ 127 mil | DIDATICOS EDITORA LTDA | R$ 278 mil a R$ 814 mil | R$ 12,05 | 2,1× |
| Maruim | 2.283 | R$ 816 mil | R$ 887 mil | — | 4,5 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 118 mil a R$ 344 mil | R$ 28,47 | 4,9× |
| Nossa Senhora das Dores | 3.495 | R$ 0,00 | R$ 1,6 mi | — | 4,9 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 2,0 mi; programa pedagógico (projetos, kits) R$ 720 mil; formação e acompanhamento R$ 59 mil | PAPER & CO DORES LTDA | R$ 180 mil a R$ 527 mil | R$ 18,60 | 2,9× |
| Gracho Cardoso | 1.072 | R$ 383 mil | R$ 1,1 mi | — | 5,6 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 102 mil | SA ESPORTES & FOR MEN LTDA | R$ 55 mil a R$ 162 mil | R$ 60,63 | 9,3× |
| Santo Amaro das Brotas | 1.429 | R$ 0,00 | R$ 1,4 mi | — | 4,7 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 74 mil a R$ 216 mil | R$ 45,49 | 6,6× |
| General Maynard | 557 | R$ 0,00 | R$ 1,3 mi | — | 4,7 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 51 mil; programa pedagógico (projetos, kits) R$ 4 mil | empresa individual | R$ 29 mil a R$ 84 mil | R$ 116,70 | 16,0× |
| Santana do São Francisco | 1.360 | R$ 0,00 | R$ 1,3 mi | — | 4,9 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 408 mil; material escolar (consumo) R$ 277 mil | empresa individual | R$ 70 mil a R$ 205 mil | R$ 47,79 | 6,2× |
| Carmópolis | 2.075 | R$ 0,00 | R$ 1,2 mi | — | 4,9 (2025, abaixo do Brasil) | formação e acompanhamento R$ 72 mil | INSERTE CONSULT LTDA | R$ 107 mil a R$ 313 mil | R$ 31,33 | 3,9× |
| Propriá | 1.700 | R$ 396 mil | R$ 771 mil | — | 5,2 (2025, abaixo do Brasil) | material escolar (consumo) R$ 97 mil; formação e acompanhamento R$ 90 mil; material didático e sistema de ensino R$ 26 mil | G & Q GESTAO E QUALIDADE CONSULTORES LTDA | R$ 88 mil a R$ 256 mil | R$ 38,24 | 4,6× |
| Monte Alegre de Sergipe | 2.087 | R$ 0,00 | R$ 1,1 mi | — | 4,7 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 107 mil a R$ 315 mil | R$ 31,15 | 3,5× |
| Cristinápolis | 3.446 | R$ 0,00 | R$ 1,1 mi | — | 5,0 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 177 mil a R$ 520 mil | R$ 18,86 | 2,1× |
| Riachão do Dantas | 3.177 | R$ 0,00 | R$ 1,0 mi | — | 5,3 (2025, abaixo do Brasil) | formação e acompanhamento R$ 266 mil; software de gestão escolar R$ 94 mil; material didático e sistema de ensino R$ 25 mil | empresa individual | R$ 164 mil a R$ 479 mil | R$ 20,46 | 2,1× |
| Santa Luzia do Itanhy | 3.490 | R$ 0,00 | R$ 915 mil | — | 4,4 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 180 mil a R$ 526 mil | R$ 18,62 | 1,7× |
| Simão Dias | 4.672 | R$ 0,00 | R$ 912 mil | — | 5,0 (2025, abaixo do Brasil) | software de gestão escolar R$ 315 mil; programa pedagógico (projetos, kits) R$ 159 mil; formação e acompanhamento R$ 9 mil | MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | R$ 241 mil a R$ 705 mil | R$ 13,91 | 1,3× |
| Laranjeiras | 7.745 | R$ 0,00 | R$ 895 mil | — | 4,4 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 26,7 mi; formação e acompanhamento R$ 4,2 mi; programa pedagógico (projetos, kits) R$ 1,5 mi | empresa individual | R$ 399 mil a R$ 1,2 mi | R$ 8,39 | 0,8× |
| Itabaiana | 10.237 | R$ 875 mil | R$ 0,00 | — | 5,0 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 191 mil | CLOUD SOLUCOES LTDA | R$ 527 mil a R$ 1,5 mi | R$ 6,35 | 0,6× |
| Capela | 5.393 | R$ 0,00 | R$ 861 mil | — | 5,2 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 3,4 mi; material escolar (consumo) R$ 3,3 mi; robótica e equipamento R$ 3,2 mi | empresa individual | R$ 278 mil a R$ 813 mil | R$ 12,05 | 1,1× |
| Tomar do Geru | 2.267 | R$ 811 mil | R$ 0,00 | — | 5,7 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 848 mil; material escolar (consumo) R$ 30 mil; avaliação, simulado e questões R$ 28 mil | empresa individual | R$ 117 mil a R$ 342 mil | R$ 28,67 | 2,4× |
| Siriri | 1.294 | R$ 109 mil | R$ 699 mil | — | 5,3 (2025, abaixo do Brasil) | software de gestão escolar R$ 13 mil | — | R$ 67 mil a R$ 195 mil | R$ 50,23 | 4,1× |
| Boquim | 3.102 | R$ 0,00 | R$ 673 mil | — | 4,5 (2025, abaixo do Brasil) | software de gestão escolar R$ 445 mil; material escolar (consumo) R$ 211 mil; formação e acompanhamento R$ 193 mil | empresa individual | R$ 160 mil a R$ 468 mil | R$ 20,95 | 1,4× |
| Malhador | 1.831 | R$ 0,00 | R$ 599 mil | — | 4,3 (2025, abaixo do Brasil) | material escolar (consumo) R$ 3,2 mi; formação e acompanhamento R$ 355 mil | ARAGAO COMERCIO DE MOVEIS LTDA | R$ 94 mil a R$ 276 mil | R$ 35,50 | 2,2× |
| Neópolis | 2.178 | R$ 0,00 | R$ 575 mil | — | 5,2 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 223 mil | FLOR COMERCIO E SERVICOS LTDA | R$ 112 mil a R$ 328 mil | R$ 29,84 | 1,8× |
| São Domingos | 1.587 | R$ 567 mil | R$ 0,00 | — | 5,5 (2025, abaixo do Brasil) | software de gestão escolar R$ 443 mil; material escolar (consumo) R$ 117 mil | — | R$ 82 mil a R$ 239 mil | R$ 40,96 | 2,4× |
| Moita Bonita | 1.573 | R$ 562 mil | R$ 0,00 | — | 5,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 81 mil a R$ 237 mil | R$ 41,32 | 2,4× |
| Pirambu | 1.555 | R$ 556 mil | R$ 0,00 | — | 4,9 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 80 mil a R$ 235 mil | R$ 41,80 | 2,4× |
| Areia Branca | 3.316 | R$ 504 mil | R$ 0,00 | — | 5,0 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 374 mil; programa pedagógico (projetos, kits) R$ 372 mil; formação e acompanhamento R$ 93 mil | MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | R$ 171 mil a R$ 500 mil | R$ 19,60 | 1,0× |
| Amparo do São Francisco | 594 | R$ 343 mil | R$ 0,00 | sim | 5,3 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 251 mil; software de gestão escolar R$ 30 mil | empresa individual | R$ 31 mil a R$ 90 mil | R$ 109,43 | 3,8× |
| Canindé de São Francisco | 6.942 | R$ 0,00 | R$ 282 mil | — | 4,5 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 4,8 mi; formação e acompanhamento R$ 151 mil | EDITORA PETER ROHL LTDA | R$ 358 mil a R$ 1,0 mi | R$ 9,36 | 0,3× |
| Riachuelo | 1.713 | R$ 227 mil | R$ 0,00 | — | 4,0 (2025, abaixo do Brasil) | material escolar (consumo) R$ 150 mil; programa pedagógico (projetos, kits) R$ 17 mil; software de gestão escolar R$ 4 mil | B&L SOLUCOES E SERVICOS LTDA | R$ 88 mil a R$ 258 mil | R$ 37,95 | 0,9× |
| Itaporanga d'Ajuda | 5.529 | R$ 0,00 | R$ 185 mil | — | 4,9 (2025, abaixo do Brasil) | material escolar (consumo) R$ 1,6 mi; programa pedagógico (projetos, kits) R$ 1,1 mi; software de gestão escolar R$ 600 mil | EBSE - EMPRESA BRASILEIRA DE SOLUCOES EDUCACIONAIS LTDA | R$ 285 mil a R$ 834 mil | R$ 11,76 | 0,2× |
| Telha | 496 | R$ 177 mil | R$ 0,00 | — | 5,4 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 26 mil a R$ 75 mil | R$ 131,05 | 2,4× |
| Japaratuba | 2.769 | R$ 167 mil | R$ 0,00 | — | 5,3 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 1,4 mi; formação e acompanhamento R$ 130 mil; software de gestão escolar R$ 16 mil | SUPERMERCADO SANTOS NASCIMENTO LTDA | R$ 143 mil a R$ 418 mil | R$ 23,47 | 0,4× |
| Pacatuba | 2.608 | R$ 0,00 | R$ 132 mil | — | 4,7 (2025, abaixo do Brasil) | programa pedagógico (projetos, kits) R$ 365 mil; material escolar (consumo) R$ 198 mil | ALFA COMERCIO E SERVICO LTDA | R$ 134 mil a R$ 393 mil | R$ 24,92 | 0,3× |
| Cedro de São João | 666 | R$ 0,00 | R$ 131 mil | — | 5,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 34 mil a R$ 100 mil | R$ 97,60 | 1,3× |
| Rosário do Catete | 1.702 | R$ 0,00 | R$ 119 mil | — | 5,4 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 88 mil a R$ 257 mil | R$ 38,19 | 0,5× |
| Japoatã | 2.542 | R$ 0,00 | R$ 101 mil | — | 4,6 (2025, abaixo do Brasil) | material escolar (consumo) R$ 41 mil | — | R$ 131 mil a R$ 383 mil | R$ 25,57 | 0,3× |
| Ribeirópolis | 1.668 | R$ 97 mil | R$ 0,00 | — | 5,0 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 1,1 mi; material escolar (consumo) R$ 75 mil | empresa individual | R$ 86 mil a R$ 252 mil | R$ 38,97 | 0,4× |
| Umbaúba | 4.375 | R$ 0,00 | R$ 93 mil | — | 5,3 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 1,0 mi; formação e acompanhamento R$ 300 mil | VIA EDUCACAO LTDA | R$ 225 mil a R$ 660 mil | R$ 14,86 | 0,1× |
| Gararu | 1.624 | R$ 87 mil | R$ 0,00 | — | 4,8 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 84 mil a R$ 245 mil | R$ 40,02 | 0,4× |
| Campo do Brito | 1.805 | R$ 0,00 | R$ 78 mil | — | 5,4 (2025, abaixo do Brasil) | material didático e sistema de ensino R$ 59 mil | empresa individual | R$ 93 mil a R$ 272 mil | R$ 36,01 | 0,3× |
| Malhada dos Bois | 902 | R$ 0,00 | R$ 12 mil | — | 5,6 (2025, abaixo do Brasil) | nada no PNCP | — | R$ 46 mil a R$ 136 mil | R$ 72,06 | 0,1× |

## 7. Leituras para a conversa 💡

Hipóteses a partir dos fatos acima, para discutir; não são dado.

- **Argumento por tipo de rede**:
  - *Perdeu VAAR pela condição III (desigualdade)*: o problema é aprendizagem medida no Saeb, com recorte por raça e nível socioeconômico. Oferta: diagnóstico com o banco de questões na plataforma + trilha para os alunos que ficaram para trás + formação do professor em cima do resultado.
  - *Perdeu pela condição II (participação no Saeb)*: problema de mobilização e de rotina de prova; simulado periódico na plataforma ajuda a criar a rotina. Condição I (diretor) e V (BNCC) são de gestão e lei: o EduTrilha não resolve sozinho.
  - *Abaixo da média no ICMS*: o índice educacional do estado puxa o resultado de aprendizagem; cada passo tem valor em reais por ano (seção 5b). O argumento é "a solução se paga com um passo".
  - *Já compra material ou sistema de ensino de um concorrente*: não disputar o livro; oferecer o acompanhamento que mede se o material chega à sala (diagnóstico, questões, formação), que o pacote fechado não mostra.
- **Como entrar** (caminhos da seção 6): 46% do dinheiro passa por pregão (dos quais 43% do total por ata de registro de preço ou adesão a ata de outro ente, como consórcio ou associação de municípios, inclusive de fora do estado) e 54% sem disputa. Sem disputa por tipo: formação 90%, material didático 56%, avaliação 70%, plataforma 29%. Caminhos: (1) rede pequena, proposta abaixo do teto da dispensa; (2) formação e acompanhamento por inexigibilidade, com atestados de resultado; (3) ata de registro de preço numa rede âncora ou num consórcio, que as outras aderem: é como os concorrentes se espalham.
- **Posicionamento**: com formação, material didático e banco de questões, o EduTrilha fica parecido com os pacotes no formato; a diferença está nos recursos que eles não têm: tutor para o professor, dados da própria rede (VAAR, ICMS, Ideb, finanças) no Observatório, e acompanhamento com resultado medido. Vender a parte medida separada do material evita o "pacote fechado" que a rede não consegue avaliar.
- **Preço**: os números da seção 6 são o que o mercado paga hoje, não o preço do EduTrilha. Decisão da equipe.

## Anexo: ficha curta de cada rede

VAAR: ✓ recebeu (ou, em 2027, habilitada), · sem, na ordem 2023 2024 2025 2026 2027.

| Rede | Matrículas | Compras 2023 | Compras 2024 | Compras 2025 | Compras 2026 | Principal fornecedor | VAAR 23–27 | VAAR perdido/ano (est.) | ICMS até a média/ano | Ideb anos iniciais | Faixa de preço/ano (mercado) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Amparo do São Francisco | 594 | — | — | R$ 281 mil | — | empresa individual | ····· | R$ 343 mil | R$ 0,00 | 5,3 (2025) | R$ 31 mil a R$ 90 mil |
| Aquidabã | 3.476 | — | R$ 64 mil | — | — | JOHN DENIS - AUDITORIA, CONSULTORIA, CONTROLES INTERNOS E TREINAMENTOS LTDA | ···✓✓ | R$ 755 mil | R$ 2,2 mi | 4,2 (2025) | R$ 179 mil a R$ 524 mil |
| Aracaju | 33.933 | — | R$ 8,7 mi | R$ 18,6 mi | R$ 30,4 mi | VOX TECNOLOGIA E SERVIÇOS LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,8 (2025) | R$ 1,7 mi a R$ 5,1 mi |
| Arauá | 1.862 | — | R$ 262 mil | R$ 1,9 mi | — | EDITORA EUREKA LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,5 (2025) | R$ 96 mil a R$ 281 mil |
| Areia Branca | 3.316 | — | R$ 1 mil | R$ 792 mil | R$ 46 mil | MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | ·✓··✓ | R$ 504 mil | R$ 0,00 | 5,0 (2025) | R$ 171 mil a R$ 500 mil |
| Barra dos Coqueiros | 4.439 | — | R$ 28 mil | R$ 5,0 mi | R$ 2,4 mi | RAMOS BRASIL DISTRIBUIDORA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,4 (2025) | R$ 229 mil a R$ 669 mil |
| Boquim | 3.102 | — | R$ 171 mil | R$ 420 mil | R$ 319 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 673 mil | 4,5 (2025) | R$ 160 mil a R$ 468 mil |
| Brejo Grande | 1.457 | — | — | — | — | — | ·✓✓✓· | R$ 137 mil | R$ 1,8 mi | 4,2 (2025) | R$ 75 mil a R$ 220 mil |
| Campo do Brito | 1.805 | — | — | — | R$ 59 mil | empresa individual | ✓·✓✓✓ | R$ 0,00 | R$ 78 mil | 5,4 (2025) | R$ 93 mil a R$ 272 mil |
| Canhoba | 824 | — | — | R$ 136 mil | R$ 2,3 mi | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,2 (2025) | R$ 42 mil a R$ 124 mil |
| Canindé de São Francisco | 6.942 | — | — | R$ 2,9 mi | R$ 2,1 mi | EDITORA PETER ROHL LTDA | ✓·✓✓✓ | R$ 0,00 | R$ 282 mil | 4,5 (2025) | R$ 358 mil a R$ 1,0 mi |
| Capela | 5.393 | — | R$ 73 mil | R$ 9,0 mi | R$ 5,1 mi | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 861 mil | 5,2 (2025) | R$ 278 mil a R$ 813 mil |
| Carira | 3.614 | — | — | — | R$ 1,2 mi | DLSJ-DISTRIBUIDORA DE LIVROS SAO JOSE LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,5 (2025) | R$ 186 mil a R$ 545 mil |
| Carmópolis | 2.075 | — | — | — | R$ 72 mil | INSERTE CONSULT LTDA | ··✓✓✓ | R$ 0,00 | R$ 1,2 mi | 4,9 (2025) | R$ 107 mil a R$ 313 mil |
| Cedro de São João | 666 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 131 mil | 5,6 (2025) | R$ 34 mil a R$ 100 mil |
| Cristinápolis | 3.446 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 1,1 mi | 5,0 (2025) | R$ 177 mil a R$ 520 mil |
| Cumbe | 414 | — | — | — | R$ 47 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,0 (2025) | R$ 21 mil a R$ 62 mil |
| Divina Pastora | 1.053 | — | R$ 3 mil | R$ 39 mil | R$ 323 mil | RM CONFECCOES LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 2,5 mi | 4,8 (2025) | R$ 54 mil a R$ 159 mil |
| Estância | 8.674 | — | R$ 187 mil | R$ 63 mil | R$ 36 mil | EDITORA E DISTRIBUIDORA DIVERTOTECA LTDA | ·✓··✓ | R$ 1,3 mi | R$ 1,5 mi | 4,8 (2025) | R$ 447 mil a R$ 1,3 mi |
| Feira Nova | 793 | — | R$ 1,1 mi | — | R$ 506 mil | ALFA COMERCIO E SERVICO LTDA | ··✓✓✓ | R$ 0,00 | R$ 1,9 mi | 5,2 (2025) | R$ 41 mil a R$ 120 mil |
| Frei Paulo | 2.053 | — | R$ 943 mil | R$ 417 mil | R$ 990 mil | SUPERMERCADO F ANDRADE LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,2 (2025) | R$ 106 mil a R$ 310 mil |
| Gararu | 1.624 | — | — | — | — | — | ·✓··✓ | R$ 87 mil | R$ 0,00 | 4,8 (2025) | R$ 84 mil a R$ 245 mil |
| General Maynard | 557 | — | — | — | R$ 54 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 1,3 mi | 4,7 (2025) | R$ 29 mil a R$ 84 mil |
| Gracho Cardoso | 1.072 | — | — | R$ 102 mil | — | SA ESPORTES & FOR MEN LTDA | ····✓ | R$ 383 mil | R$ 1,1 mi | 5,6 (2025) | R$ 55 mil a R$ 162 mil |
| Ilha das Flores | 2.271 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 1,9 mi | 4,8 (2025) | R$ 117 mil a R$ 343 mil |
| Indiaroba | 4.145 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 4,2 (2025) | R$ 213 mil a R$ 625 mil |
| Itabaiana | 10.237 | — | — | — | R$ 191 mil | CLOUD SOLUCOES LTDA | ✓✓··✓ | R$ 875 mil | R$ 0,00 | 5,0 (2025) | R$ 527 mil a R$ 1,5 mi |
| Itabaianinha | 7.186 | — | R$ 54 mil | R$ 353 mil | R$ 209 mil | INSTITUTO ALFA E BETO | ····✓ | R$ 2,6 mi | R$ 0,00 | 6,2 (2025) | R$ 370 mil a R$ 1,1 mi |
| Itabi | 648 | — | R$ 14 mil | — | — | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 1,8 mi | 5,2 (2025) | R$ 33 mil a R$ 98 mil |
| Itaporanga d'Ajuda | 5.529 | — | — | R$ 2,6 mi | R$ 746 mil | EBSE - EMPRESA BRASILEIRA DE SOLUCOES EDUCACIONAIS LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 185 mil | 4,9 (2025) | R$ 285 mil a R$ 834 mil |
| Japaratuba | 2.769 | — | — | R$ 770 mil | R$ 766 mil | SUPERMERCADO SANTOS NASCIMENTO LTDA | ·✓··✓ | R$ 167 mil | R$ 0,00 | 5,3 (2025) | R$ 143 mil a R$ 418 mil |
| Japoatã | 2.542 | — | R$ 41 mil | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 101 mil | 4,6 (2025) | R$ 131 mil a R$ 383 mil |
| Lagarto | 12.822 | — | R$ 2,0 mi | R$ 2,2 mi | R$ 1,6 mi | PRIMMA PLANEJAMENTO, MONITORAMENTO ESTRATEGICO E PROJETOS LTDA | ✓✓··✓ | R$ 2,1 mi | R$ 706 mil | 4,9 (2025) | R$ 660 mil a R$ 1,9 mi |
| Laranjeiras | 7.745 | R$ 96 mil | R$ 4,5 mi | R$ 19,7 mi | R$ 9,2 mi | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 895 mil | 4,4 (2025) | R$ 399 mil a R$ 1,2 mi |
| Macambira | 938 | — | — | R$ 86 mil | — | — | ····✓ | R$ 335 mil | R$ 1,6 mi | 4,6 (2025) | R$ 48 mil a R$ 141 mil |
| Malhada dos Bois | 902 | — | — | — | — | — | ·✓✓✓✓ | R$ 0,00 | R$ 12 mil | 5,6 (2025) | R$ 46 mil a R$ 136 mil |
| Malhador | 1.831 | — | — | R$ 3,5 mi | — | ARAGAO COMERCIO DE MOVEIS LTDA | ··✓✓✓ | R$ 0,00 | R$ 599 mil | 4,3 (2025) | R$ 94 mil a R$ 276 mil |
| Maruim | 2.283 | — | — | — | — | — | ····✓ | R$ 816 mil | R$ 887 mil | 4,5 (2025) | R$ 118 mil a R$ 344 mil |
| Moita Bonita | 1.573 | — | — | — | — | — | ····✓ | R$ 562 mil | R$ 0,00 | 5,6 (2025) | R$ 81 mil a R$ 237 mil |
| Monte Alegre de Sergipe | 2.087 | — | — | — | — | — | ✓·✓✓✓ | R$ 0,00 | R$ 1,1 mi | 4,7 (2025) | R$ 107 mil a R$ 315 mil |
| Muribeca | 1.132 | — | R$ 1,3 mi | R$ 19 mil | R$ 29 mil | OLIVEIRA COMERCIO E SERVICOS LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,0 (2025) | R$ 58 mil a R$ 171 mil |
| Neópolis | 2.178 | — | R$ 223 mil | — | — | FLOR COMERCIO E SERVICOS LTDA | ··✓✓✓ | R$ 0,00 | R$ 575 mil | 5,2 (2025) | R$ 112 mil a R$ 328 mil |
| Nossa Senhora Aparecida | 1.067 | — | R$ 80 mil | — | — | empresa individual | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 4,6 (2025) | R$ 55 mil a R$ 161 mil |
| Nossa Senhora da Glória | 6.270 | — | R$ 1,5 mi | R$ 7,7 mi | R$ 9,4 mi | SISTEMA DE AVALIACAO MONITORAMENTO E INTERVENCAO LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,5 (2025) | R$ 323 mil a R$ 946 mil |
| Nossa Senhora das Dores | 3.495 | — | R$ 1,3 mi | R$ 1,6 mi | — | PAPER & CO DORES LTDA | ··✓✓✓ | R$ 0,00 | R$ 1,6 mi | 4,9 (2025) | R$ 180 mil a R$ 527 mil |
| Nossa Senhora de Lourdes | 951 | — | — | — | R$ 250 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 4,8 (2025) | R$ 49 mil a R$ 143 mil |
| Nossa Senhora do Socorro | 18.275 | — | R$ 3,3 mi | R$ 4,6 mi | R$ 10,2 mi | RAMOS BRASIL DISTRIBUIDORA LTDA | ✓✓··✓ | R$ 3,2 mi | R$ 244 mil | 5,3 (2025) | R$ 941 mil a R$ 2,8 mi |
| Pacatuba | 2.608 | — | R$ 365 mil | — | R$ 198 mil | ALFA COMERCIO E SERVICO LTDA | ··✓✓✓ | R$ 0,00 | R$ 132 mil | 4,7 (2025) | R$ 134 mil a R$ 393 mil |
| Pedra Mole | 572 | — | — | R$ 73 mil | R$ 65 mil | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,4 (2025) | R$ 29 mil a R$ 86 mil |
| Pedrinhas | 1.526 | — | R$ 314 mil | R$ 300 mil | R$ 216 mil | LIVRARIA E DISTRIBUIDORA RIO NILO LTDA | ····✓ | R$ 546 mil | R$ 2,3 mi | 4,1 (2025) | R$ 79 mil a R$ 230 mil |
| Pinhão | 814 | — | R$ 353 mil | R$ 655 mil | — | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,5 (2025) | R$ 42 mil a R$ 123 mil |
| Pirambu | 1.555 | — | — | — | — | — | ····✓ | R$ 556 mil | R$ 0,00 | 4,9 (2025) | R$ 80 mil a R$ 235 mil |
| Porto da Folha | 3.801 | — | — | R$ 339 mil | R$ 653 mil | VARIEDADES SAO LUCAS LTDA | ···✓✓ | R$ 850 mil | R$ 1,9 mi | 4,2 (2025) | R$ 196 mil a R$ 573 mil |
| Poço Redondo | 5.395 | — | R$ 477 mil | — | R$ 127 mil | DIDATICOS EDITORA LTDA | ✓✓··✓ | R$ 285 mil | R$ 1,4 mi | 4,0 (2025) | R$ 278 mil a R$ 814 mil |
| Poço Verde | 2.379 | — | R$ 737 mil | — | R$ 196 mil | DIONAL DISTRIBUIDORA DE PRODUTOS LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,3 (2025) | R$ 123 mil a R$ 359 mil |
| Propriá | 1.700 | — | — | R$ 169 mil | R$ 55 mil | G & Q GESTAO E QUALIDADE CONSULTORES LTDA | ···✓✓ | R$ 396 mil | R$ 771 mil | 5,2 (2025) | R$ 88 mil a R$ 256 mil |
| Riachuelo | 1.713 | — | R$ 150 mil | — | R$ 21 mil | B&L SOLUCOES E SERVICOS LTDA | ✓✓··✓ | R$ 227 mil | R$ 0,00 | 4,0 (2025) | R$ 88 mil a R$ 258 mil |
| Riachão do Dantas | 3.177 | — | — | R$ 140 mil | R$ 246 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 1,0 mi | 5,3 (2025) | R$ 164 mil a R$ 479 mil |
| Ribeirópolis | 1.668 | — | — | R$ 977 mil | R$ 156 mil | empresa individual | ✓✓··✓ | R$ 97 mil | R$ 0,00 | 5,0 (2025) | R$ 86 mil a R$ 252 mil |
| Rosário do Catete | 1.702 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 119 mil | 5,4 (2025) | R$ 88 mil a R$ 257 mil |
| Salgado | 2.313 | — | R$ 480 mil | R$ 705 mil | — | CAGEC - CAMARA DE ASSESSORIA, GESTAO, ENGENHARIA E CONSULTORIA LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,2 (2025) | R$ 119 mil a R$ 349 mil |
| Santa Luzia do Itanhy | 3.490 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 915 mil | 4,4 (2025) | R$ 180 mil a R$ 526 mil |
| Santa Rosa de Lima | 851 | — | — | — | R$ 368 mil | empresa individual | ··✓✓✓ | R$ 0,00 | R$ 2,3 mi | 4,2 (2025) | R$ 44 mil a R$ 128 mil |
| Santana do São Francisco | 1.360 | — | — | — | R$ 686 mil | empresa individual | ·✓✓✓✓ | R$ 0,00 | R$ 1,3 mi | 4,9 (2025) | R$ 70 mil a R$ 205 mil |
| Santo Amaro das Brotas | 1.429 | — | — | — | — | — | ··✓✓✓ | R$ 0,00 | R$ 1,4 mi | 4,7 (2025) | R$ 74 mil a R$ 216 mil |
| Simão Dias | 4.672 | — | R$ 79 mil | R$ 391 mil | R$ 13 mil | MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | ·✓✓✓✓ | R$ 0,00 | R$ 912 mil | 5,0 (2025) | R$ 241 mil a R$ 705 mil |
| Siriri | 1.294 | — | — | R$ 13 mil | — | — | ·✓✓·✓ | R$ 109 mil | R$ 699 mil | 5,3 (2025) | R$ 67 mil a R$ 195 mil |
| São Cristóvão | 8.572 | — | R$ 816 mil | R$ 66 mil | R$ 605 mil | MUNDARE COMERCIAL IMPORTADORA E EXPORTADORA LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 7,0 (2025) | R$ 442 mil a R$ 1,3 mi |
| São Domingos | 1.587 | — | — | R$ 273 mil | R$ 287 mil | — | ····✓ | R$ 567 mil | R$ 0,00 | 5,5 (2025) | R$ 82 mil a R$ 239 mil |
| São Francisco | 579 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 5,3 (2025) | R$ 30 mil a R$ 87 mil |
| São Miguel do Aleixo | 501 | — | — | — | — | — | ✓✓✓✓✓ | R$ 0,00 | R$ 0,00 | 4,3 (2025) | R$ 26 mil a R$ 76 mil |
| Telha | 496 | — | — | — | — | — | ····✓ | R$ 177 mil | R$ 0,00 | 5,4 (2025) | R$ 26 mil a R$ 75 mil |
| Tobias Barreto | 6.499 | — | R$ 245 mil | R$ 741 mil | — | MAX SOLUCOES EDUCACIONAIS INTEGRADAS LTDA | ··✓✓✓ | R$ 0,00 | R$ 0,00 | 5,6 (2025) | R$ 335 mil a R$ 980 mil |
| Tomar do Geru | 2.267 | — | R$ 51 mil | R$ 17 mil | R$ 855 mil | empresa individual | ····✓ | R$ 811 mil | R$ 0,00 | 5,7 (2025) | R$ 117 mil a R$ 342 mil |
| Umbaúba | 4.375 | — | — | R$ 67 mil | R$ 1,3 mi | VIA EDUCACAO LTDA | ✓✓✓✓✓ | R$ 0,00 | R$ 93 mil | 5,3 (2025) | R$ 225 mil a R$ 660 mil |
