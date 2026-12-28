# Requisitos: mercado em profundidade (os que mais vendem)

Status: aprovado pelo Thiago em 28/12/2026.

## Pedido (Thiago, 28/12/2026)

"Os parceiros já devem ter conteúdos sobre os que mais vendem, o que vendem de forma sumarizada em tabelas. Para as que
mais vendem, mais detalhes sobre seus produtos e contratações. Relação com nosso EduTrilha especialmente, e relação até
com líderes de outros estados."

## O que já existe (spec 20261226-2355)

Por estado: panorama (10 em mais redes, com % por categoria), rankings de 30 (mais redes, concorrentes diretos, maior
valor), quem domina cada tipo de solução e uma ficha por fornecedor relevante (clientes, contratos por rede, maiores
contratos). Falta: o **produto** (o que exatamente se vende, com nome de programa, coleção ou plataforma), a **relação com
o EduTrilha** (além do rótulo "concorrente direto") e a **visão entre estados** (mesma empresa em vários estados; líderes
de cada estado lado a lado).

## Glossário

- **Os que mais vendem**: os 15 maiores por valor de cada estado mais os 10 em mais redes (sem repetir).
- **Produto**: o que o contrato entrega, tirado do objeto e dos itens do PNCP: nome do programa, coleção, plataforma ou
  serviço (ex.: "formação continuada + material do aluno", "kit de robótica"), com unidade e preço unitário quando houver.
- **Oferta do EduTrilha**: formação/acompanhamento, material didático, avaliação e banco de questões, plataforma
  (Tutor e Observatório), programa pedagógico. Redes onde o EduTrilha está hoje: Rede Municipal de Maceió.
- **Líder**: fornecedor no top 10 do panorama de algum estado, ou o maior de um tipo de solução no estado.

## Requisitos

- **R1. Tabela-resumo por estado.** Uma tabela dos que mais vendem: fornecedor, redes, valor 2023–26, o que vende (tipo e
  produto principal em poucas palavras), como vende (inexigibilidade, dispensa, pregão, ata), preço por aluno mediano,
  relação com o EduTrilha (concorre / complementa / não se cruza). Cabe num trecho e se explica sozinha.
- **R2. Produtos dos que mais vendem.** Na ficha de cada um, uma seção "Produtos" com cada produto distinto: o que é, em
  quantas redes, valor, unidade e preço unitário (faixa), anos, e um trecho do objeto como prova. Sem inventar: o que
  o PNCP não diz fica "não informado".
- **R3. Contratações em detalhe.** Para os que mais vendem: todos os contratos (já existe) mais o amparo legal da compra
  sem disputa (fornecedor exclusivo, notória especialização/treinamento, valor baixo), se a compra teve mais de um
  vencedor, repetição (a mesma rede recontratou em outro ano?) e o caminho (ata de registro de preço). Vigência e número
  de propostas não vêm na coleta: ficam de fora.
- **R4. Relação com o EduTrilha.** Em cada ficha dos que mais vendem: onde se sobrepõe à oferta do EduTrilha, o que eles
  têm que o EduTrilha não tem e o contrário (leitura marcada como leitura), se vendem em Maceió ou em rede vizinha, e se
  são possível parceiro (complemento) em vez de concorrente. Uma página por estado "EduTrilha e os líderes" resume isso.
- **R5. Entre estados.** Um arquivo regional: (a) fornecedores presentes em 2 estados ou mais, com redes e valor por
  estado; (b) líderes de cada estado lado a lado (top 5 por estado e por tipo de solução); (c) para cada líder de um
  estado, se aparece nos outros e com quanto. Cada ficha ganha a linha "Em outros estados".
- **R6. Mesmas regras de antes.** Identidade por CNPJ + nome; nome do fornecedor e do estado em cada linha; pessoa física
  e empresa individual como hoje; só valor homologado/contratado; sem PNLD; limpeza de categorias da spec anterior.
- **R7. Conferência.** A conferência fixa ganha perguntas de produto, relação com o EduTrilha e entre estados (3 por
  estado + 5 regionais), conferidas contra os arquivos; passa no gpt-4.1-mini antes de anexar. Produção só com ok.
- **R8. Todos os estados da base.** Vale para PE, PB, AL, RN, SE agora e para BA, CE, MA, PI quando chegarem; o arquivo
  regional é refeito a cada estado novo.

## Fora

- Preço do EduTrilha (decisão da equipe).
- Informação de fora do PNCP e da base (site das empresas, notícias).
- Gestor ou professor vendo isso (continua só administrador).
