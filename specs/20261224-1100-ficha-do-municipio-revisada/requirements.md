# Requisitos: ficha do município revisada e dados novos

> 24/12/2026. Pedido do Thiago depois da leitura crítica (`leitura-critica.md`): "algumas escolas não têm nota do
> Ideb, isso é fundamental, e já mostrar a composição da nota; também falar da trajetória dessa escola"; "eu teria
> atenção a indicadores do EduTrilha sem explicação"; "as fontes eu colocaria links"; "é importante aquela análise se
> é uma escola que já está próxima de atingir, se está muito atrás"; "transporte e merenda... buscar fontes que
> mostram onde está esse gasto"; sobre os dados novos: "comece pelos dois do Saeb... mas desejo todos".
> O leitor principal da ficha é o modelo do parceiro do gestor: mais dado ajuda, desde que cada número diga o que é.

## Como está hoje
- `municipios-al/<ibge>-<nome>-ficha.md` (102 fichas) é gerada por `specs/20261219-1100-base-de-achados/scripts/
  base_ampla.py` a partir do banco `observatorio`. A de Maceió tem 158 blocos de escola e 223 KB.
- Problemas (detalhe em `leitura-critica.md`, seções A, B, F): Ideb sem composição nem trajetória; anos sem nota
  somem sem motivo; índice de infraestrutura nosso solto como se fosse oficial; "adequado" atribuído ao Saeb;
  indicadores do Inep sem definição; repetição; fontes sem link; condição do VAAR que falhou não aparece.

## O que a pesquisa de fontes mostrou (24/12)
- **Saeb por escola não é aberto.** O Inep não publica participação nem distribuição por nível por escola em planilha
  aberta; nos microdados (2019, 2021, 2023, já baixados) o código da escola é anonimizado e muda a cada edição. O código
  de município casa por posição em Alagoas (conferido). Microdados de 2025 ainda não publicados.
- **A legenda ND está confirmada** no rodapé das planilhas do Ideb 2025: ND = participantes insuficientes; ND* =
  pedido de não divulgação (Portarias Inep 410/2011 e 304/2013); ND** = situação adversa na aplicação; ND*** = 20% ou
  mais do material extraviado.
- **"Adequado" vem do Todos pela Educação (2006)**: 200 e 225 no 5º ano, 275 e 300 no 9º (português e matemática).
- **Sinopse do Censo 2019 a 2025 (já baixada)** traz por município os professores da rede pública por situação
  funcional (efetivo, temporário, terceirizado, CLT).
- **Transporte e merenda:** o banco já tem o repasse da União (PNATE e PNAE) por município. Em Maceió, 2025: merenda
  R$ 8,8 mi, transporte R$ 35 mil, enquanto o Censo registra centenas de alunos transportados numa só escola.

## Decisões do Thiago (24/12)
0. Requisitos aprovados ("ok"), com o acréscimo de R6.
1. Ideb de 2019 em diante, **sempre as quatro edições**; ano sem nota diz o motivo.
2. A análise "perto de chegar / muito atrás" **fica**, com a regra escrita.
3. Entram também esforço docente, equipe declarada, professores com superior, conselho e grêmio, e **transporte**.
4. Todos os dados novos listados em `leitura-critica.md` F3 são desejados; começar pelos do Saeb.

## Requisitos

### R1. Bloco de cada escola
1. Para cada etapa com Ideb, o bloco SHALL mostrar as edições 2019, 2021, 2023 e 2025; cada edição com nota SHALL
   trazer a composição (aprendizagem, médias de português e matemática, aprovação); cada edição sem nota SHALL dizer o
   motivo pela legenda do Inep, ou "a escola não tinha a etapa" (sem linha no Inep), ou "sem nota divulgada" quando o
   Inep não informa motivo.
2. Para cada etapa com Ideb, o bloco SHALL ter uma frase de trajetória por regra fixa: subiu, estável (diferença
   menor que 0,3) ou caiu, de 2019 a 2025 e no último ciclo; o que puxou a mudança (aprendizagem ou aprovação); queda de
   0,7 ou mais num ciclo marcada como queda grande.
3. Etapa oferecida sem Ideb recente SHALL dizer desde quando não há Ideb e por quê.
4. O Saeb SHALL vir em uma linha por etapa, com a média, o corte do adequado e a faixa ("perto de chegar", "no
   caminho", "muito atrás", "já no adequado"), sem frase pronta repetida.
5. A infraestrutura SHALL ser a lista de itens do Censo (tem / falta), sem nota de 0 a 10.
6. SHALL entrar, quando houver dado: aprovação, reprovação e abandono por ano; aprovação por série quando destoar 10
   pontos ou mais da etapa; matrículas desde 2019; educação especial; alunos por turma por etapa; horas de aula; tempo
   integral; esforço docente; professores com superior; formação adequada; permanência dos professores; distorção
   idade-série; equipe declarada; conselho e grêmio; computadores e internet para alunos; transporte escolar;
   complexidade de gestão; itens próprios da educação infantil nos CMEIs.
7. Número fora do razoável (ex.: salas acima do dobro das turmas) SHALL aparecer marcado "a conferir" ou não aparecer.
8. "Recurso do EduTrilha que ajuda" SHALL sair do bloco da escola.

### R2. Explicações e fontes
1. A seção das escolas SHALL abrir com uma legenda única: Ideb e composição, legenda ND, corte do adequado (Todos pela
   Educação) e as faixas do EduTrilha, e cada indicador do Inep e do Censo usado, com link oficial.
2. Todo indicador calculado pelo EduTrilha SHALL dizer que é do EduTrilha e como se calcula (uma vez).
3. Cada "Fonte:" da ficha SHALL ter link oficial quando a fonte estiver em `links-oficiais.yaml`; fonte fora da lista
   fica sem link.

### R3. Seções da rede
1. A ficha SHALL dizer, por ano do VAAR, quais condições a rede cumpriu e qual falhou, com o que cada condição exige.
2. A ressalva "estimativa, não promessa" SHALL aparecer uma vez por seção; as alavancas em reais SHALL ter "como
   calculamos".
3. Os achados B1 a B8 de `leitura-critica.md` SHALL ser corrigidos (VAAR perdido, grupos que somam mais que o total,
   "com quem aprender" sem par próximo, mediana R$ 0, rendas, instrução ao modelo no texto).
4. SHALL entrar, por rede: cumprimento legal (Fundeb 70%, 25% em educação, sobra do Fundeb), gasto por aluno e despesa
   com professores por aluno, frequência acompanhada do Bolsa Família, repasses de merenda e transporte.

### R4. Dados novos (carga no banco local)
1. **Saeb, rede:** distribuição dos alunos por nível do Saeb por município e edição, e parcela de escolas da rede com
   participação abaixo de 80%, a partir dos microdados agregados por município (sem identificar escola).
2. **Saeb, escola:** a ficha SHALL usar o que é aberto por escola (médias e motivo ND). O casamento de escola dos
   microdados com o código do Inep **não SHALL ser feito**: o Inep anonimiza de propósito (ver Riscos).
3. **Professores por vínculo:** já carregado para 2024 no país todo (`inep_vinculo.py`); SHALL completar 2019 a 2025
   com a Sinopse já baixada.
4. **Taxas de transição** (promoção, repetência, evasão) por município, do Inep, na edição mais recente publicada.
5. **Escolha do diretor e questionários do Saeb:** agregados por município (Alagoas, casamento por posição já
   conferido) de uma lista curta de itens do questionário do diretor e do professor, escolhida no design a partir da
   literatura; inclui a forma de acesso ao cargo de diretor (condição I do VAAR).
6. **Merenda e transporte, gasto próprio:** já está no banco o que a rede declara ao Siope por área (merenda e
   transporte, 2021 a 2025, Alagoas). Ex.: Maceió 2025, transporte R$ 95,4 mi declarados contra R$ 35 mil de PNATE;
   merenda R$ 27,4 mi contra R$ 8,8 mi de PNAE. Não precisa de carga nova em Alagoas.
7. Toda carga SHALL ir só para o banco local, com fonte, edição e data de carga, e entrar no `dicionario` (ver R7).

### R6. O dinheiro da educação da rede: quanto entra e onde é gasto
> Pedido do Thiago (24/12): "é de interesse da nossa plataforma saber o total de recursos que entram na educação e
> como ele é gasto. O que não alcançarmos nacionalmente vale o esforço para os municípios de Alagoas, em especial
> Maceió e os do exemplo, mas sobretudo Maceió, que é onde estamos próximos de realizar a venda."

1. A ficha SHALL ter uma seção "dinheiro da educação" por ano (2021 a 2025) com **o que entra**: Fundeb (parte do
   município e complementação da União, com o VAAR separado quando houver), impostos próprios aplicados em educação,
   salário-educação, merenda (PNAE) e transporte (PNATE) da União, precatório do Fundef; e **onde é gasto**: por etapa
   (creche, pré-escola, fundamental, EJA), administração, merenda, transporte, salários (parte do Fundeb), gasto por
   aluno.
2. Para merenda e transporte a ficha SHALL mostrar quanto a União mandou, quanto a rede declarou gastar e a parte que
   a rede pagou com recurso próprio.
3. Valor declarado suspeito (redondo, como R$ 10.000.000,00, ou que muda muito de um ano para o outro) SHALL ser
   marcado "a conferir".
4. **Alcance:** Alagoas inteira já tem os dados (Siope, Siconfi, FNDE). Onde houver dado nacional (FNDE, despesa total
   com educação, vínculo), a regra SHALL valer para qualquer município. Ampliar o Siope por área para o país fica como
   tarefa separada, depois de Alagoas.
5. **Prioridade de conferência:** Maceió primeiro (venda próxima), depois Murici e Palmeira dos Índios (municípios de
   exemplo), depois o resto de Alagoas.

### R5. Geração e publicação
1. A ficha de Maceió SHALL ser gerada primeiro e conferida antes das outras 101.
2. As anotações das fontes rastreáveis (spec 20261224-0154) que mudarem SHALL ser refeitas.
3. Levar tabelas novas para o banco de produção e republicar as bases do parceiro SHALL acontecer só com ok explícito.

### R7. Caminho do dado (regra do Thiago, 24/12)
> "Nosso caminho sempre é carregar dados no staging para facilitar novas pesquisas posteriores, consolidar dados no
> schema observatorio, exibir esses dados no Observatório web e colocar esses dados e análise no markdown."
1. Toda carga nova SHALL gravar a fonte bruta em `staging`, o consolidado em `observatorio`, aparecer numa tela do
   Observatório web e entrar na ficha.

## Fora do escopo
- `2704302-maceio-escolas-municipais.md` (outro gerador): fica para depois, com as mesmas regras.
- Microdados do Saeb 2025 (não publicados).

## Riscos
- **Reidentificar escola nos microdados do Saeb** daria participação e níveis por escola, mas contraria a anonimização
  do Inep e ligaria registros de alunos a escolas nomeadas. Fica fora; se o Thiago quiser, é decisão dele e precisa de
  uma conversa à parte.
- O casamento de município por posição só foi conferido em Alagoas.
- A ficha cresce: cada escola continua num bloco próprio, com o nome no título, para a busca achar o trecho.
