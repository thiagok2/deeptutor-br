# Varredura de fontes públicas: Maceió (24/12/2026)

> Pedido do Thiago: "faça uma varredura levando em conta apenas Maceió... portais da transparência e outras ferramentas
> públicas para coletarmos dados". Cada fonte foi testada de verdade (requisição feita, resposta lida), não só achada
> na busca.

## Resumo

| # | Fonte | O que tem de Maceió | Formato | Vale? |
|---|---|---|---|---|
| 1 | **Siconfi, Matriz de Saldos Contábeis (MSC)** | Receita e despesa **mês a mês**, por fonte de recurso (Fundeb, salário-educação, recursos livres, PNAE...), função, subfunção e elemento de despesa, desde 2019 | API aberta, JSON | **Sim, a melhor** |
| 2 | **Querido Diário** (Open Knowledge Brasil) | Diário Oficial de Maceió de 11/01/2013 a 23/12/2026, **3.891 edições com texto**, busca por palavra | API aberta, JSON e TXT | **Sim**, para a linha do tempo |
| 3 | **Portal da Transparência de Maceió** (antigo, JSF) | Despesa por órgão (Secretaria de Educação), elemento e credor; receitas por origem (União, **Estado**); servidores por mês e vínculo; contratos, convênios, obras; PPA, LDO e LOA; 2020 a 2026 | Páginas com botão "Exportar CSV" (exige simular o formulário) | **Sim**, com raspagem cuidadosa |
| 4 | **Dados abertos de Maceió** (CKAN, `kd.dadosabertos.maceio.al.gov.br`) | 3 pacotes: educação (recorte do Censo das escolas municipais, 2021 a 2024), servidores (2010 a 2025), patrimônio | API CKAN, CSV/JSON | Pouco: o Censo já temos; servidores tem só 100 linhas de amostra por ano, com nome e CPF |
| 5 | **FNDE, repasses** (já na staging) | Dinheiro direto na escola (PDDE) por caixa escolar: 2019 a 2026, R$ 2,5 a 5,5 mi por ano | Já carregado | Sim: falta ligar caixa escolar → escola (Inep) |
| 6 | **PNCP** (contratos públicos) | Quase nada: 2 contratos no 1º semestre de 2025, nenhuma unidade da educação cadastrada | API aberta | Não, por ora (a prefeitura publica no portal próprio de licitações) |
| 7 | **Portal novo da transparência** (Angular) | Mesmas seções do antigo (despesa, receita, transferências recebidas, emendas, obras paralisadas, terceirizados) | API interna, sem documentação | Talvez: ver depois se é mais fácil que o antigo |
| 8 | **Siconfi RREO** | Anexos 1 a 14, **sem o anexo 8** (MDE e Fundeb), que vem pelo Siope | API aberta | Já temos o equivalente pelo Siope |
| 9 | Portal de licitações, leismunicipais.com.br, ouvidoria, Power BI de emendas | Licitações, leis, relatórios de gestão | HTML e PDF | Pontual, para a linha do tempo |
| 10 | TCE-AL | Não achamos API de dados abertos; os municípios enviam XML ao Tribunal, que não publica em lote | PDF de pareceres | Não, por ora |

## O que já se vê (amostras)

**Despesa com educação de 2025 pela MSC** (saldo de dezembro, contas de despesa paga e a pagar, função 12):
- por tipo: pessoal R$ 449 mi (52%), custeio R$ 348 mi (40%), obras e equipamentos R$ 41 mi (5%), amortização e
  sentenças R$ 20 mi;
- maiores elementos: salários R$ 304 mi, **serviços de empresas R$ 174 mi**, encargos R$ 65 mi, **subvenções a
  entidades R$ 63 mi**, **mão de obra terceirizada R$ 59 mi**, **contratos temporários R$ 53 mi**, material R$ 29 mi;
- por fonte: recursos livres da prefeitura R$ 378 mi, Fundeb (fontes 1540 a 1546) cerca de R$ 415 mi, salário-educação R$ 27 mi,
  merenda (PNAE) R$ 8 mi.
- ~~A conciliar~~ **Conciliado (tarefa 2):** a despesa liquidada é a soma das contas 622130400 (liquidada e paga) e
  622130700 (liquidada e inscrita em restos a pagar), sem a modalidade 91 (intraorçamentária). Assim a MSC bate
  com o Tesouro em todos os anos de 2019 a 2025, diferença 0,00%. Os números acima eram de antes da regra.

**Diário Oficial (Querido Diário):**
- O PME de Maceió é a **Lei nº 6.493, de 23/11/2015** (citada em portarias da Semed de 2024). Isso responde o item 1
  do pedido à Semed (pedido 20), menos os relatórios de monitoramento.
- 357 edições citam "Plano Municipal de Educação" de 2015 a meados de 2016; 37 de 2024 em diante.

## Achados depois da varredura (tarefas 1 a 7)
- **Dinheiro do Estado para a educação:** a MSC mostra que Maceió não recebeu verba estadual carimbada para a educação
  de 2022 a 2025 (fontes 571 e 576 zeradas). O que vem do Estado é a cota-parte do ICMS, dinheiro livre. A aba
  "receitas do Estado" do portal devolveu zero linhas mesmo com várias tentativas; a MSC respondeu a pergunta.
- **Fonte de recurso só a partir de 2022:** antes disso Alagoas usava outra codificação de fontes, que não compara.
- **PDDE por escola:** o PDDE Info do FNDE (`fnde.gov.br/pddeinfo`) dá, por escola (Inep) e ano, a caixa escolar,
  o que cada programa devia e pagou (custeio e capital, com data), o saldo em conta e se o repasse está suspenso
  por prestação de contas. Resolve a ligação caixa escolar → escola sem adivinhar nome. Dado bancário é descartado.
- **Contratos da Secretaria de Educação:** 148 contratos assinados de 2019 a 2026 no portal (alguns assinados antes e
  ainda vigentes). O objeto só vem certo se for aberto logo depois da página da tabela em que o contrato está.
- **Deixados de lado, com motivo:** servidores agregados (CKAN só tem amostra de 100 linhas; o portal exige uma
  consulta por mês e vínculo, fica para depois); despesa paga por credor (8.903 registros em 2025, 5 por página e
  coluna de credor vazia); receitas do Estado no portal (zero linhas; a MSC responde).

## Cuidados
- **Dado pessoal:** o portal e o CKAN trazem nome, CPF e salário de servidor. Entra só **agregado** (contagem e soma
  por órgão, vínculo e cargo), nunca nome nem CPF, nem na staging. O arquivo de amostra baixado foi apagado.
- **Credor:** nome de empresa credora é dado público e pode entrar. Pessoa física credora (decisão do Thiago, 24/12):
  o dado é público e fica na staging como veio; no esquema `observatorio` só o resumo ("pessoa física", somado, com
  nome e CPF tirados do objeto); telas, ficha e IA nunca mostram o nome.
- **Raspagem educada:** uma requisição por vez, pausa entre elas, identificação genérica, sem horário de pico.
- **Fonte citada sempre**, com link, e o que for estimativa ou "a conciliar" dito como tal.
