# Fontes do especialista: inventário e proposta

> **Começamos pelo 9º ano.** O que está aqui vale para qualquer ano: o banco já tem escala, descritores e habilidades do 5º, 9º e 3ª série.
> Observação: a tabela `faixas_de_estacao` traz cada faixa **duas vezes** (provável carga repetida); o gerador usa `DISTINCT`. Vale avisar a equipe do EduTrilha.

> Rascunho de conversa (10/12/2026). Nada foi resumido nem enviado à plataforma. É a base para Thiago e Igor decidirem o que entra.

## A descoberta mais importante

**Boa parte do conteúdo já está estruturada no banco do EduTrilha** (esquema `trilhas`), lida por nós da mesma forma que a Ficha.
Isso é melhor do que indexar PDFs, porque já vem separado por componente, ano, nível e código.

| Tabela | O que tem | Linhas (10/12/2026) | Serve ao especialista |
|---|---|---|---|
| `niveis_da_escala` | cada nível da escala do Saeb, com o corte e o texto "os estudantes provavelmente são capazes de…" | 79 (LP/MT: 2º, 5º, 9º ano e 3ª série) | **o coração:** o que o aluno faz em cada nível |
| `faixas_de_estacao` | as quatro estações (insuficiente, básico, proficiente, avançado) e os níveis de cada uma | 32 | o vocabulário de estação |
| `descritores` | descritores da matriz do Saeb (5º ano: 15 de LP, 28 de MT) | 200 | o que se avalia |
| `habilidades` | habilidades da BNCC/ReCAL, com código (EF05MA03…) e objeto de conhecimento | 638 | o conteúdo a ensinar |
| `itens` | questões com descritor e nível (hoje só demonstração) | 364 | exemplos de questão por nível |
| `diretrizes_por_descritor` | o que fazer em cada descritor/nível | **0** | **vazia: é o que o especialista ajuda a produzir** |
| `atividades_por_descritor` | atividades por descritor/nível | **0** | **vazia: idem** |

Lacuna: a coluna `desdobramento` das habilidades (os Desdobramentos Didático-Pedagógicos, DESDP, do ReCAL) está **vazia** no banco. **O PDF do ReCAL (`drive/RecAL.pdf`, 738 páginas) é legível** e traz a tabela *objeto do conhecimento · habilidade · DESDP*. `scripts/extrair_recal.py` a lê: no 9º ano, Matemática 23 de 23 habilidades e Língua Portuguesa 96 de 105 (as 9 restantes estão listadas no arquivo). Falta ainda o texto introdutório de cada componente.

## Os documentos, um a um

Os PDFs estão em `drive/` (fora do git). A coluna "Proposta" é só um ponto de partida.

| Documento | O que é | Proposta |
|---|---|---|
| `A régua do Saeb proposta para o Igor.pdf` | a proposta (estações, regra do nível, fórmula do Ideb, o que vai à IA) | **entra resumida** (conceitos e vocabulário; a fórmula do Ideb fica de fora do especialista) |
| `Reunião … Anotações do Gemini` (2 arquivos) | anotações da reunião de 01/12 | **só leitura da equipe**; a spec 058 já a resume |
| `escalas_de_proficiencia_do_saeb.pdf` (2020) e as de 2024/2025 | os níveis do Saeb por ano e componente | **já no banco** (`niveis_da_escala`); o PDF serve para conferir |
| `matriz-de-referencia-de-lingua-portuguesa_2001.pdf` e `…matematica_2001.pdf` | descritores (D1…) por ano | **já no banco** (`descritores`); texto do PDF tem fontes quebradas |
| `matriz-de-referencia-de-linguagens_BNCC.pdf` e `…matematica_BNCC.pdf` | matriz Saeb com a BNCC | **recorte do 5º ano** (LP e MT) |
| `BNCC_EI_EF…pdf` (2 cópias) | a BNCC completa | **recorte**: LP e MT do 4º e 5º ano. Habilidades já no banco |
| `RecAL.pdf` (= `ensino fundamental_corrigido_abril_2020.pdf`) | o currículo de Alagoas, com os desdobramentos | **entra em recorte**: é a **única fonte dos desdobramentos** de LP e MT do 5º ano |
| `saeb_documentos_referencia_versao_preliminar.pdf` | documentos de referência do Saeb | **a avaliar**: ler antes de decidir |
| `matriz_de_referencia_de_ciencias_*` | Ciências do Saeb | **fora** (Ciências não entram agora) |
| `Cópia de Cópia de RESULTADO … SIMULADO….xlsx` | simulados de Murici | **fora, sempre**: trazem nomes reais de estudantes |

## Provas, itens e simulados públicos (11/12/2026)

Em `drive/Provas-e-simulados/` e `drive/Saveal/` (fora do git). **O Inep não publica os cadernos completos das provas do Saeb**; só exemplos de itens e documentos de referência. O Saveal publica matrizes e padrões, mas não cadernos de prova que tenhamos achado.

| Arquivo | O que é | Para que serve |
|---|---|---|
| `saeb-itens-ayrton-senna-MT-9ano.pdf` (20 pág.) | itens de Matemática do 9º ano da Prova Brasil/Saeb, com código do Inep (IT_…) e descritor | **melhor fonte de itens reais do Saeb**; mostra como o descritor vira questão |
| `saeb-documentos-referencia-inep.pdf` (211 pág.) | documentos de referência do Saeb, versão preliminar (2019) | contexto e conceitos; a ler antes de decidir o que entra |
| `pr-saep-2017-revista-professor-MT.pdf` e `…-LP.pdf` (92 e 86 pág.) | *Revista do Professor* do SAEP (Paraná, 2017), feita pelo CAEd | modelo do que o CAEd publica: **níveis de desempenho com exemplos de itens**. Procurar a equivalente de Alagoas |
| `sp-prova-sao-paulo-2019-MT-9ano.pdf` (312 pág.) | Prova São Paulo 2019, 9º ano, Matemática (vários cadernos) | muitos itens de múltipla escolha; **não é Saeb**, é avaliação da rede de São Paulo |
| `go-revisa-9ano-LP-MT-{3bim,4bim}-2025` e `{1bim,2bim}-2026` (44 a 48 pág.) | caderno do estudante Revisa Goiás, 9º ano, LP e MT | **não é prova**: são atividades de recomposição por bimestre. Úteis para comparar com as nossas folhas |

**O que o arquivo da Ayrton Senna mostra** (36 itens de Matemática do 9º ano, sem gabarito e sem o descritor de cada item; o descritor que aparece abaixo é leitura nossa do enunciado, não classificação do Inep):

- **Cobertura:** há itens de quase todos os descritores do 9º ano, entre eles **D10** (escada apoiada: Pitágoras), **D31** (custo C(x) = x² − x + 10 = 52), **D8** (soma dos ângulos internos e hexágono regular), **D34 e D35** (sistemas), **D28** (20% do total) e **D32** (padrão e expressão algébrica). Os temas das nossas sequências C e D estão no Saeb.
- **Como o item é montado:** enunciado curto com contexto do dia a dia, **uma única pergunta**, **quatro alternativas**. Os distratores são **erros típicos**: no hexágono, 108° é o pentágono (540÷5) e 135° é o octógono (1 080÷8); na torneira (125 mL × 24 = 3 L), os distratores 1,5; 15 e 30 erram a vírgula; em "2,206 litros" os distratores trocam décimos, centésimos e milésimos.
- **Uso para o nosso banco:** o distrator de cada item do `trilhas.itens` deve ser um **erro comum identificado**, e a folha do professor pode dizer qual erro cada alternativa errada revela.
- **Limite:** o arquivo é uma compilação de trabalho (há até uma nota "melhorar o desenho da alternativa C"), e os desenhos não saem na extração de texto.

**O que a Revista do Professor de Matemática do SAEP 2017 mostra** (92 pág.; CAEd; Paraná):

- **Níveis do 9º ano em Matemática, cada um com sentenças descritoras e um item exemplo:** abaixo do básico = nível 1 (até 225); básico = níveis 2 a 4 (225 a 300); adequado = níveis 5 e 6 (300 a 350); avançado = nível 7 em diante (acima de 350). **Idêntico às faixas de estação do nosso banco** para Matemática do 9º ano (insuficiente 0-1, básico 2-4, proficiente 5-6, avançado 7+). Em Língua Portuguesa do 9º ano os cortes do banco (200, 275, 325) também coincidem com o material genérico do CAEd.
- **Cada item vem com a "sentença descritora"** (a operação mental ligada ao objeto de conhecimento, por exemplo "determinar a área de figuras desenhadas em malhas quadriculadas por contagem") **e a frase "os estudantes que assinalaram a alternativa C, possivelmente, desenvolveram a capacidade avaliada pelo item"**. É um modelo do que `trilhas.itens` e as diretrizes por descritor podem trazer.
- **Orientação ao professor:** roteiro de leitura dos resultados, o que fazer e não fazer, e atividade pedagógica a partir dos resultados (resumidas em `ideb-para-professor.md`).
- **Exemplos de níveis do 9º ano (Matemática):** nível 1 inclui determinar a área por contagem em malha e reconhecer frações parte-todo com figuras; nível 6 inclui Pitágoras para a hipotenusa e semelhança de triângulos com apoio de figura; nível 7 inclui a soma dos ângulos internos do triângulo e dos polígonos regulares. Isso confirma que **Pitágoras e semelhança estão no Proficiente**, e ângulos e polígonos no **Avançado**, como nas nossas sequências C e D.

**O que a Revista do Professor de Língua Portuguesa do SAEP 2017 mostra** (86 pág.): mesma estrutura, com **10 níveis** no 9º ano.

| Padrão (CAEd) | Níveis CAEd | Pontos | Estação do banco (Saeb) |
|---|---|---|---|
| Abaixo do básico | 1 e 2 | até 200 | Insuficiente: nível 0 |
| Básico | 3 a 5 | 200 a 275 | Básico: níveis 1 a 3 |
| Adequado | 6 e 7 | 275 a 325 | Proficiente: níveis 4 e 5 |
| Avançado | 8 a 10 | acima de 325 | Avançado: nível 6 em diante |

- **Os pontos coincidem; a numeração dos níveis, não.** O CAEd divide o que está abaixo de 200 em dois níveis (até 175 e 175 a 200), enquanto a escala do Saeb do banco tem um só (nível 0). Em Matemática a numeração coincide. **Ao comparar com materiais do CAEd, comparar sempre por pontos**, e não pelo número do nível.
- **Onde caem os temas das nossas sequências de LP:** *fato e opinião* aparece já no nível 4 (Básico, em reportagens) e volta no nível 8 (Avançado, em artigos); *ideia defendida em artigo de opinião* e *argumento*, nos níveis 8 e 9 (Avançado), o que confirma a sequência C (tese e argumentos); *ironia, humor e efeito da pontuação* já aparecem no nível 6 (Adequado), em tirinhas, anedotas e contos, e voltam no nível 8 com figuras de linguagem, variantes e recursos gráficos (Avançado). **Observação para o Igor:** a sequência D (ironia no cordel) está no Avançado, coerente com o nível 8 (os cordéis aparecem aí), mas há uma ironia mais simples já no Adequado.
- **Cobertura:** os níveis falam muito de **gêneros** (fábula, crônica, reportagem, tirinha, artigo de opinião) e do que o aluno faz com cada um, o que combina com a abordagem do ReCAL.

**Não consegui baixar:** o documento orientador do simulado Saeb 2025 (retorno 409), a Prova Brasil 2013 da Bahia e a avaliação formativa 01 da Bahia (404). Os links circulam em buscas, mas os arquivos saíram do ar.

**Uso:** referência para o banco `trilhas.itens` e para calibrar dificuldade por estação. **Não** copiar itens de terceiros para o nosso banco: ele é de itens autorais (os de provas de outros sistemas têm direitos próprios).

Há duas cópias da BNCC e do ReCAL (uma em `drive/` e outra em `drive/reuniao-inicial/`). Convém manter só uma.

## Proposta de forma (a discutir)

1. **Núcleo curado em `.md` versionado**, gerado a partir do banco e dos recortes dos PDFs: uma página por componente e estação, com os níveis, os descritores, as habilidades e os desdobramentos do 5º ano. Pequena, conferível pelo Igor.
2. **O banco de verdade fica no EduTrilha.** O Tutor lê o que precisar (como na Ficha), em vez de duplicar tudo.
3. **Aos poucos:** primeiro Matemática do 5º ano. O formato que der certo vira modelo para Português e para os outros anos.

## Perguntas para o Igor

1. Os recortes por estação (um `.md` por componente e estação) refletem como ele pensa o trabalho com a turma?
2. As atividades em sequência: quantos encontros, e que duração, ele considera o normal?
3. Dos desdobramentos do ReCAL, quais ele realmente usa na hora de planejar?

## Atualização (10/12/2026)

As fontes foram **unificadas** em um documento por componente e ano (ver `requirements.md`, seção "Estrutura dos arquivos"). Não há mais arquivos separados de banco e de ReCAL.
