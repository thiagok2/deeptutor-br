# Design: ficha do município revisada e dados novos

> Requisitos aprovados em 24/12 (com R6). Este design diz de onde vem cada dado, o que precisa ser carregado e como
> o `base_ampla.py` muda. Exemplos com números reais de Maceió e da Padre Brandão Lima (27227090).

## D1. Mapa dos dados: o que já existe e o que falta

| Requisito | Dado | Onde está | Cobertura | Carga nova? |
|---|---|---|---|---|
| R1.1 | Ideb por edição com composição e motivo ND | `observatorio.ideb_da_instituicao` | país | não |
| R1.6 | rendimento por ano | `rendimento_da_instituicao` | país | não |
| R1.6 | aprovação por série | `aprovacoes_da_instituicao` | país | não |
| R1.6 | matrículas, educação especial, transporte, equipe, conselho, grêmio, computadores, itens infantis | `censo_da_instituicao` (2025 país; 2011+ AL) | AL | não |
| R1.6 | alunos por turma, horas de aula, esforço docente, superior | `indicadores_de_contexto_da_instituicao` | país | não |
| R1.6 | formação adequada, permanência, distorção, Inse, complexidade de gestão | `indicadores_da_instituicao` | país | não |
| R3.1 | condições do VAAR e qual falhou | `vaar_da_rede` | país | não |
| R3.4, R6 | mínimos legais, Fundeb, gasto por área (merenda, transporte, etapas, administração), gasto por aluno | `contexto_municipio` (Siope) | AL | não |
| R3.4, R6 | repasses da União (PNAE, PNATE, salário-educação), despesa total com educação | `contexto_municipio` (FNDE, Siconfi) | país | não |
| R4.1 | distribuição por nível do Saeb, por rede | `saeb_do_municipio.niveis` | país, 2019 a 2025 | não |
| R4.1 | escolas com participação abaixo de 80% | `staging.inep_saeb_participacao_escola` (microdados) | AL, 2019/2021/2023 | **agregar** por município |
| R4.3 | professores por vínculo | `contexto_municipio` (`inep_vinculo.py`) | país, só 2024 | **rodar** para 2019–2023 e 2025 (Sinopse já baixada) |
| R4.4 | taxas de transição | Inep, planilha por município | — | **baixar e carregar** |
| R4.5 | forma de acesso do diretor e itens dos questionários | microdados do Saeb (`TS_DIRETOR`, `TS_PROFESSOR`), já baixados | AL (casamento por posição) | **carregar** agregado por município |

Conclusão: quase tudo já está no banco. Cargas novas: transição (download), questionários do Saeb (local), vínculo
de outros anos (local) e a agregação da participação (cálculo).

## D0. Caminho de todo dado novo (regra do Thiago, 24/12)
1. **staging**: a fonte bruta, inteira, como veio (por escola, por questão, por aba), para pesquisas futuras;
2. **observatorio**: o consolidado que as telas e a ficha usam (`contexto_municipio` + `dicionario`);
3. **Observatório web**: a tela mostra o dado;
4. **`.md`**: a ficha traz o dado e a análise para o modelo.

## D2. Cargas novas (no sis2tea-backend, `scripts/observatorio/contexto/`, banco local)

Cada carga grava primeiro a fonte bruta numa tabela `staging.*` e depois o consolidado em
`observatorio.contexto_municipio` (indicador, ano, valor, fonte) e no `dicionario`, como as cargas que já existem;
só criam ou trocam os próprios indicadores; rodam de novo sem duplicar.

1. **`saeb_participacao.py`** (novo): de `staging.inep_saeb_participacao_escola`, por município, série e edição:
   `saeb_publicas_<serie>_escolas_avaliadas`, `_escolas_abaixo_80` (e `_percentual`) e `_participacao_percentual`
   (presentes ÷ matriculados). Só Alagoas (onde há `codigo_ibge`). Nada por escola sai da staging.
   **O Saeb não separa rede municipal de estadual** (os microdados só têm `IN_PUBLICA`): os números somam as escolas
   públicas municipais e estaduais. Por decisão do Thiago (24/12), isso fica **bem destacado no painel e no .md**: o
   nome do indicador leva "publicas", o nome no dicionário diz "municipais e estaduais juntas" e o cuidado começa com
   "ATENÇÃO: o Saeb não separa rede municipal de estadual".
2. **`inep_vinculo.py`** (existente): rodar para 2019 a 2023 e 2025. Antes, conferir se as abas da Sinopse mudam de
   número entre os anos (em 2025 o vínculo está em 2.6, 2.14, 2.19, 2.25, 2.42; o script hoje usa 2.5, 2.11...). O
   script passa a achar a aba pelo título ("Situação Funcional, Regime de Contratação").
3. **`inep_transicao.py`** (novo; bruto em `staging.inep_taxas_transicao`, todas as redes e etapas): taxas de promoção, repetência, evasão e migração para a EJA das **escolas públicas (municipais e estaduais juntas: o arquivo por município só separa pública e privada; mesmo aviso do Saeb)**, por etapa, da planilha
   "Taxas de Transição" do Inep (download manual se o site exigir). Edição mais recente publicada; anos anteriores se
   vierem no mesmo arquivo.
4. **`saeb_questionarios.py`** (novo; bruto em `staging.inep_saeb_questionario`, **só os itens escolhidos**, uma linha
   por resposta, com os ids anonimizados do Inep, sem dado pessoal nem texto livre, sem tentar identificar escola): de
   `TS_DIRETOR` e `TS_PROFESSOR` (2019, 2021, 2023), escolas públicas de Alagoas (**municipais e estaduais juntas**: os
   microdados não separam as redes, e o aviso vai no indicador, no painel e no .md como na participação). Município pelo
   par `id_municipio` → `codigo_ibge` que `staging.inep_saeb_participacao_escola` já guarda (casamento por posição
   conferido, `fontes/saeb_microdados/LEIA-ME.md`). Diretor conta uma vez por escola (em 2023 a escola se repete por
   série); professor, uma vez pelo id anonimizado. Município com menos de 3 respostas no item não recebe valor; o campo
   `_respostas` vai ao lado do percentual.
   *Mudança de 24/12:* a staging guarda só os itens escolhidos, não o questionário inteiro: a busca de dados pessoais
   por palavra no dicionário pegava "idade" em "atividade" e não era segura. Item novo = uma linha a mais em `ITENS` e
   rodar de novo.
   Correspondência das questões (conferida no dicionário e na contagem das respostas de Alagoas):

   | Indicador `saeb_publicas_*` | 2019 | 2021 | 2023 | Conta como "sim" |
   |---|---|---|---|---|
   | `diretor_menos_2_anos_na_escola` | Q006 (anos) | Q012 (anos) | Q017 (anos) | 0 ou 1 ano |
   | `conselho_escolar` | Q118 = A (existe e está ativo) | Q095 ≠ B (B = não existe; o resto é nº de reuniões) | Q110 = B (sim) | há conselho |
   | `trafico_drogas` | Q071 | Q079 | Q094 | poucas ou várias vezes (B, C) |
   | `professor_formacao_20h` | Q054 | Q053 | Q022 | ao menos um curso de 20 a 180 h (≠ A) |
   | `professor_menos_3_anos_na_escola` | Q003 | Q006 | não perguntado | menos de 1 ano ou 1 a 2 anos (A, B) |

   Fora da lista, e por quê: **forma de acesso ao cargo de diretor** não está no questionário do Saeb dessas edições
   (fica para o Censo Escolar, se o dado do gestor estiver nos microdados do Censo); **interrupção do calendário por
   falta de merenda ou por violência** aparece em 2 a 10 escolas no estado inteiro, pouco para ler por município;
   **falta e rotatividade de professores** não têm pergunta comparável nas três edições.

## D3. Ficha: bloco da escola (`escolas_secao` e `perfil_escola` em `base_ampla.py`)

Novas consultas em `carregar()` (uma por tabela, filtradas pelas escolas da rede): Ideb 2019–2025 com composição e
motivo, rendimento por ano, aprovação por série 2023 e 2025, Censo 2019–2025, contexto 2025 e 2023.

Ordem do bloco (linhas que não têm dado não aparecem):
```
### [Nome](página do Observatório) (Maceió, Inep n)
- Perfil (Censo 2025): etapas; urbana/rural; alunos (desde 2019: 160 → 729); turmas e alunos por turma por etapa;
  professores; tempo integral; horas de aula por dia; educação especial (119, 16%; rede 9,9%); Inse 4 de 8;
  complexidade de gestão 5 de 6.
- Ideb anos iniciais: 2019 4,0 · 2021 sem nota divulgada · 2023 6,0 · 2025 5,9.
  2025 = aprendizagem 6,0 (português 208,9; matemática 222,5) × aprovação 99%.
  Trajetória: subiu 1,9 desde 2019, puxado pela aprendizagem; estável no último ciclo.
- Ideb anos finais: 2019 a escola não tinha a etapa · 2021 idem · 2023 5,2 · 2025 4,3. (...)
  Trajetória: caiu 0,9 no último ciclo, pela aprendizagem; queda grande.
- Saeb 2025: 5º ano português 208,9 (adequado a partir de 200: já no adequado); matemática 222,5 (faltam 2,5 para
  225: perto de chegar). 9º ano: (...) muito atrás.
- Fluxo: abandono nos anos finais 1,6% (2023) → 3,8% (2025); 8º ano com aprovação de 86,4% (etapa 94,1%).
- Professores: formação adequada 80% e 71%; com superior 100%; permanência 2,6 de 5; esforço alto 81% (anos finais).
- Alunos com atraso de 2 anos ou mais: 14,9% e 30,5%.
- Escola (Censo 2025): falta biblioteca, quadra, internet para alunos; 1 computador para alunos; transporte escolar
  público para 612 alunos; equipe declarada: sem psicólogo, sem bibliotecário; conselho escolar sim, grêmio não.
  Salas: 78 declaradas para 22 turmas (a conferir).
```

Regras fixas:
- **Motivo de ano sem nota:** sem linha → "a escola não tinha a etapa"; `ND`/`ND*`/`ND**`/`ND***` → texto da legenda;
  linha sem valor e sem motivo → "sem nota divulgada".
- **Trajetória:** compara 2019 com 2025 e 2023 com 2025 (ou as duas últimas com nota); |Δ| < 0,3 estável; ≤ −0,7
  queda grande; o que puxou = a parte maior na divisão da mudança do Ideb em duas que somam o todo (nota × aprovação
  média; aprovação × nota média). Mudou na execução (24/12): a "variação relativa" dava "pela aprovação" para a Padre
  Brandão enquanto o cartão "O que puxou o Ideb" do Observatório dizia "aprendizado"; agora as duas telas usam a mesma conta.
- **"A conferir":** salas > 2 × turmas + 5; matrícula que dobra ou cai à metade de um ano para o outro sem mudar de
  etapa; valor financeiro redondo (múltiplo de R$ 500 mil) ou que varia mais de 3 vezes entre anos.
- **CMEI:** perfil diz "creche e pré-escola"; mostra itens infantis do Censo (parque, banheiro infantil, sala de
  repouso, material infantil) no lugar do Ideb; mantém "sem Ideb nem Saeb: não se aplica".
- Nomes: maiúsculas de siglas e romanos (CMEI, II, IV); sem mexer em acento.

## D4. Ficha: legenda e fontes (R2)
- Nova seção curta no começo de "cada escola da rede": como ler o Ideb e a composição; a legenda ND (texto do
  Inep); o corte do adequado (Todos pela Educação, 2006) e as faixas do EduTrilha (até 5 pontos: perto de chegar; 5 a
  25: no caminho; mais de 25: muito atrás); uma linha por indicador do Inep e do Censo, com o link oficial.
- `links-oficiais.yaml` (da spec 20261224-0154) passa a ser lido pelo `base_ampla.py`; um mapa `FONTE_LINK` liga cada
  rótulo de fonte ("Siope", "Inep, Ideb", "Censo Escolar"...) a uma chave da lista. Rótulo sem chave fica sem link.
  Chaves novas que faltarem (Saeb microdados, Sinopse, taxas de transição, Todos pela Educação) entram na lista com
  endereço conferido.

## D5. Ficha: seções da rede (R3 e R6)
- **"O VAAR ano a ano"** ganha as condições: "2025: não cumpriu a condição III (redução das desigualdades);
  aprendizagem caiu 0,36" e uma legenda única das cinco condições.
- **Nova seção "Dinheiro da educação: quanto entra e onde vai"** (substitui a atual "dinheiro da educação"), 2021 a
  2025, tabela curta por ano:
  - entra: Fundeb do município, complementação da União (VAAR à parte), salário-educação, PNAE, PNATE, precatório;
  - vai: fundamental, pré-escola, creche, EJA, administração, merenda, transporte; parte do Fundeb em salários; gasto
    por aluno;
  - merenda e transporte: "União mandou X; a rede declarou Y; a rede pagou Y − X com recurso próprio (Z%)". Maceió
    2025: transporte, União R$ 35 mil, rede R$ 95,4 mi; merenda, União R$ 8,8 mi, rede R$ 27,4 mi.
  - valores redondos e saltos marcados "a conferir" (ex.: Maceió, creche R$ 7.500.000,00 em 2024; EJA R$ 10.000.000,00
    em 2025).
  - Fora de Alagoas (sem Siope por área), a seção mostra só o que é nacional e diz o que falta.
- **Saeb da rede:** distribuição por nível (2019 a 2025) e, em Alagoas, escolas com participação abaixo de 80%
  (2019 a 2023). A participação vem com o aviso em destaque, antes do número: "O Saeb não separa rede municipal de
  estadual: estes números somam as escolas públicas das duas redes no município." Conferir se `saeb_do_municipio`
  (níveis) é da rede municipal ou de todas as públicas, e dizer qual é.
- **Professores por vínculo** (2019 a 2025) e **taxas de transição**; **diretor e questionários** em Alagoas.
- B1 a B8: VAAR perdido com uma regra só (segue a decisão do plano de ganho); "uma escola pode estar em mais de um
  grupo"; "com quem aprender" diz quando não há rede de porte parecido; mostra quantas redes perderam VAAR em vez da
  mediana R$ 0; rendas com o nome da medida; sem instrução ao modelo; "estimativa, não promessa" uma vez por seção;
  "recurso do EduTrilha" sai das linhas e vai para uma frase no fim da seção de oportunidades.

## D5b. Observatório web (sis2tea-frontend e backend `app/observatorio/`)
Os dados novos de rede entram nas telas que já existem, sem tela nova:
- aba **Financiamento** do município: bloco "Quanto entra e onde vai" (D5), com merenda e transporte "União × rede";
- aba **Rede**: professores por vínculo, taxas de transição, participação no Saeb e distribuição por nível;
  diretor e questionários (Alagoas). A participação no Saeb abre com um aviso em destaque (caixa de atenção, não
  nota de rodapé): "O Saeb não separa rede municipal de estadual";
- **Plano de ganho**: condições do VAAR por ano e qual falhou;
- **página da escola**: composição do Ideb e trajetória (se ainda não mostra), fluxo por ano e "a conferir".
Detalhe de componentes e rotas fica nas tarefas, seguindo o padrão das telas atuais (rota GET só leitura).

## D6. Ordem de geração e conferência
1. Cargas D2 no banco local (staging → observatorio); conferir contagens e uma amostra contra a fonte.
2. Telas do Observatório (D5b) rodando local.
3. Gerar só Maceió (`base_ampla.py --municipio 2704302`); conferir com o Thiago.
4. Murici e Palmeira dos Índios; depois as 102.
5. Refazer as anotações das fontes rastreáveis que mudarem (sha256 acusa) e regerar as páginas.
6. Produção (tabelas novas, deploy do sis2tea) e republicação das bases: só com ok.

## Propriedades de corretude (testes em `test_base_ampla.py`)
- P1. Toda etapa com Ideb mostra as quatro edições; nenhuma edição some.
- P2. Ideb mostrado = aprendizagem × aprovação, arredondado como o Inep (tolerância 0,1).
- P3. Nenhum número do bloco sai sem rótulo; nenhum índice do EduTrilha sai sem a palavra "EduTrilha" na legenda.
- P4. Nenhum valor por escola dos microdados do Saeb aparece na ficha.
- P5. Gerar duas vezes dá os mesmos bytes.
- P6. "Fonte:" com rótulo mapeado sempre tem link da lista oficial.

## Riscos
- Número da aba da Sinopse e número da questão do Saeb mudam por ano: achar por título/texto, não por posição.
- Ficha maior: a de Maceió deve passar de 223 KB para algo perto de 400 KB; cada escola segue num bloco próprio.
- Taxas de transição podem ter defasagem de dois anos; a ficha diz o ano.
