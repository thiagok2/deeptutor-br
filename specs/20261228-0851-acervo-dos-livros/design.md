# Design: acervo para gerar os livros do professor (9º ano primeiro)

Status: aprovado em 28/12.

Requisitos: `requirements.md` desta pasta (aprovado em 28/12).

## Achados que guiam o design (código e banco local, 28/12)

- **A1. Arquivo anexado = documento de uma base.** Na criação do livro, "arquivo selecionado" é um documento dentro de uma base
  de conhecimento (`TopicSourceKind.FILE`), lido em até **4.000 caracteres** (`learning/topic_generation.py`). Então o
  esqueleto precisa morar numa base e caber em 4.000 caracteres.
- **A2. O caderno de questões pesa pouco.** O gerador lê do caderno só os primeiros 240 caracteres do enunciado e 80 do
  gabarito, **sem a resolução e sem as alternativas**, e só no planejamento do sumário (`book/inputs.py`,
  `_format_quiz_entry`). As páginas consultam as bases (`book/compiler.py`). Por isso as questões vão **também** para uma base
  em .md, que é por onde a resolução chega às páginas.
- **A3. Questões do 9º no `tutor.questoes` (sementes do EduTrilha, sem removidas):**

  | | Sementes | Descritores cobertos | Com figura SVG | Máx. por descritor |
  |---|---|---|---|---|
  | MT 9º | 231 | 23 dos 37 | 111 | 96 |
  | LP 9º | 240 | 21 dos 21 | 12 | 114 |

  Todas têm `nota_pedagogica`. Descritores com mais de 50 sementes estouram o limite de 50 por categoria do caderno.
- **A4. Figuras.** O bloco de figura do livro (`book/blocks/figure.py`) **desenha uma figura nova com a IA**; não copia uma
  pronta. Mas o livro aceita blocos já prontos gravados pelo `BookStorage`: figura com SVG próprio
  (`{"render_type": "svg", "code": {"language": "svg", "content": ...}}`), quiz (`{"questions": [...]}`) e destaque. O
  Thiago reforçou em 28/12: **o livro precisa ter as questões com figuras, mesmo que elas venham de outro lugar.**

## Decisões

### D1. Pasta `livros/` na raiz do fork

```
livros/
  catalogo.md                      # R1
  roteiro.md                       # R9
  modelos/
    esqueleto-serie.md             # R2
    esqueleto-questoes.md
    esqueleto-gestor.md
  9ano/
    mt-serie/       esqueleto.md  intencao.md
    mt-questoes/    esqueleto.md  intencao.md
    lp-serie/       esqueleto.md  intencao.md
    lp-questoes/    esqueleto.md  intencao.md
  scripts/
    questoes_para_livros.py        # D4 e D5
  gerado/                          # saída do script, refeita do zero a cada rodada
    caderno/   (relatório da carga no SQLite)
    questoes-mt-9ano/  D01.md ... D37.md
    questoes-lp-9ano/  D01.md ... D21.md
```

- O `intencao.md` é o texto para colar no campo "Intenção de aprendizado". Ele diz que o leitor é o professor e que a estrutura
  do esqueleto anexado é obrigatória.
- `catalogo.md` traz a tabela completa (agrupamento decidido: 1º; 2º; 3º–4º; 5º; 6º–8º; 9º; 1ª–2ª EM; 3ª EM; gestor) com
  tipo, componente, situação, bases e, quando gerado, estimativa e gasto.

### D2. Esqueletos

- Cada esqueleto tem **no máximo 3.500 caracteres** (folga sobre o limite de 4.000 do A1). Ele lista os capítulos em ordem,
  com uma linha de conteúdo cada, sem texto corrido.
- **Livro da série (MT 9º):** 1. Estações e a oficina; 2. Espaço e forma, D1–D6; 3. Espaço e forma, D7–D11; 4. Grandezas e
  medidas, D12–D15; 5. Números e operações, D16–D27; 6. Proporção, porcentagem e álgebra, D28–D35; 7. Tratamento da informação,
  D36–D37; 8. Neurodivergência na oficina de Matemática; 9. Fechamento: mini-simulado e erros por estação. Em cada atividade,
  uma linha de adaptação.
- **Livro da série (LP 9º):** mesma lógica, pelos tópicos da matriz de LP, com o capítulo de neurodivergência antes do
  fechamento. Os grupos de descritores saem da base `lingua-portuguesa-9ano`, conferidos na tarefa de escrita.
- **Livro de questões:** 1. Como usar este livro (leitor é o professor; como ler o erro de cada alternativa); depois um
  capítulo por tema da matriz, descritor por descritor, só com os descritores que têm sementes; por fim, "Descritores sem
  questões no banco" (MT: 14), com o que o professor deve observar mesmo sem item.
- **Livro do gestor:** fica só o modelo nesta rodada.

### D3. Bases de conhecimento

| Base | Conteúdo | Usada por |
|---|---|---|
| `matematica-9ano`, `lingua-portuguesa-9ano` | já existem | livros do componente |
| `comum` | já existe + **`neurodivergencia-na-sala.md`** (R6) | todos os livros |
| **`livros-esqueletos`** (nova) | os esqueletos dos livros | todos os livros (anexado como arquivo, A1) |
| **`livros-questoes-mt-9ano`**, **`livros-questoes-lp-9ano`** (novas) | um .md por descritor (D5) | livro de questões do componente |

- As bases novas e o arquivo de neurodivergência são criados **pela tela**, como nas outras bases (criar a base, subir os .md,
  esperar a indexação). O script só gera os .md; não publica nada.
- `neurodivergencia-na-sala.md` fica em `especialistas/base/comum/` e vale também para os parceiros, quando a base comum deles
  for reindexada. Conteúdo: TEA, TDAH, dislexia e discalculia, cada um com como apresentar, como adaptar a atividade e como
  avaliar, mais um bloco de LP e um de MT. Só pedagogia, sem diagnóstico nem dado de saúde. Escrito pelo Claude a partir do
  cardápio DUA e de referências públicas citadas no próprio arquivo, para a revisão do Igor.

### D4. Caderno do SQLite: retirado (28/12)

Avaliado a pedido do Thiago: não serve em nenhum momento.
- O livro de questões é montado (D5a) e não lê o caderno.
- As páginas dos livros da série consultam as bases, não o caderno (A2).
- O sumário já é guiado pelo esqueleto.

Mesmo afrouxando os limites do gerador (enunciado inteiro, com a resolução), o caderno só pesaria no sumário. Por isso o R7 cai,
e as questões chegam ao livro pelo .md da base (D5) e pela montagem (D5a).

### D5. Questões em .md por descritor (R8)

- `questoes_para_livros.py base --ano "9º ano" --componente MT` gera `livros/gerado/questoes-mt-9ano/D10.md`:
  cabeçalho com descritor e texto do descritor (da base do componente); depois cada semente com `[id]`, texto-base, enunciado,
  alternativas, gabarito, nota pedagógica e figura (A4).
- Arquivo por descritor, para a busca da página achar o descritor certo. Ordem: nível e Bloom, do mais simples ao mais difícil.
- A seleção de questões segue o D5b, valendo para o .md e para o livro montado.

### D5b. As melhores questões, venham de onde vierem (decisão de 28/12)

A origem não decide sozinha. Para cada descritor, o script escolhe até **8 questões**:
1. **Candidatas:**
   - sementes do EduTrilha;
   - variantes e questões novas do Tutor que passaram no portão (`portao` aprovado, resolução cega concordante);
   - questões de fora, em `livros/questoes-externas/` (com fonte e licença anotadas).
2. **Ordem de escolha:**
   - cobrir os níveis da escala, do mais simples ao mais difícil;
   - quando o descritor pede figura, preferir questão com figura;
   - nunca pôr duas quase iguais (similaridade acima de 0,8, o limite do portão). A variante que passou no portão pode
     entrar junto com a semente dela (decisão de 28/12, spec `20261228-1400-cobertura-de-questoes`); em empate, preferir
     questões de famílias diferentes;
   - em empate, semente antes de variante.
3. **Rastro:** o livro e o catálogo mostram a origem de cada questão (EduTrilha, Tutor, externa) e o id.

O número 8 e os critérios ficam em `livros/selecao.json`, para ajustar sem mexer no script.

### D5a. Livro de questões é MONTADO, não gerado (decisão de 28/12, por causa do A4)

- `questoes_para_livros.py livro --ano "9º ano" --componente MT` cria o livro no espaço do admin pelo `BookStorage` do
  upstream (sem mudar código do upstream): um capítulo por tema da matriz, uma página por descritor.
- Cada questão vira, em ordem: **figura** com o SVG original (quando houver), **quiz** com enunciado, alternativas e gabarito
  exatos do banco (id no início), **destaque** com a resolução (nota pedagógica).
- Abre a página do descritor um texto curto ("o que o descritor pede, o que cada erro revela, outras formas de explicar"). Ele
  vem da base do componente; a escrita pela IA é opcional, uma chamada por descritor, com ok de custo.
- **Figura corrigida não se refaz.** O script só copia o SVG que está no banco ou em `livros/figuras/`; nunca pede figura nova
  à IA. Questão nova com figura só entra no livro depois de passar no portão, com a figura conferida contra o enunciado e o
  gabarito (resolução cega).
- **Figuras de outras fontes:** a pasta `livros/figuras/<componente>-<ano>/<id ou descritor>.svg|png` permite trocar ou
  acrescentar figura a qualquer questão, e trazer questões de fora do banco (por exemplo, para os 14 descritores de MT sem
  semente), sempre com a fonte anotada. Imagem PNG vai em SVG com a imagem embutida, se o validador do livro aceitar;
  conferido na primeira tarefa.
- Refazer do zero: o script apaga e recria o livro de questões dele (marcado nos metadados do livro), sem tocar nos outros.
- Nesse tipo, os passos 2 a 11 do roteiro não se aplicam, e o caderno do SQLite (D4) perde a função. **Proposta: manter o D4
  só se o Thiago quiser o caderno para os livros da série.**

### D6. Onde gerar

- **Gerar no ambiente local.** Os recursos (bases novas, caderno) são criados no local, e assim os testes não pesam na
  produção. Levar o livro pronto para produção é tarefa da spec `20261228-0008-livros-publicados` (copiar a pasta do livro do
  admin e conferir).
- Modelo: trocado em Configurações → Modelos só durante a geração. O primeiro livro (MT série) registra a estimativa nos dois
  candidatos (`gpt-4.1` e `claude-sonnet-5-5`) antes de escolher, e a escolha fica no catálogo.

### D7. Roteiro (R9)

`livros/roteiro.md`: passo a passo com cliques, na ordem
1. trocar o modelo;
2. criar o livro;
3. marcar as bases (componente, `comum`, questões quando for o caso);
4. anexar o esqueleto da base `livros-esqueletos`;
5. marcar as categorias `Livro · …` (só no livro de questões);
6. colar o `intencao.md`;
7. profundidade padrão, tipo teoria ou conceito;
8. conferir o sumário contra o esqueleto antes de confirmar;
9. anotar estimativa;
10. geração completa;
11. anotar o gasto;
12. voltar o modelo.

### D8. Limites do gerador: não mexer agora (28/12)

Avaliado a pedido do Thiago:

| Limite | Mexer resolve? | Decisão |
|---|---|---|
| Arquivo anexado lido até 4.000 caracteres | O esqueleto cabe em 3.500 | Não mexer |
| Caderno cortado (240/80, sem resolução, só no sumário) | Só melhoraria o sumário | Não mexer (D4 retirado) |
| Bloco de figura sempre desenha figura nova | Montagem resolve no livro de questões | Não mexer (D5a) |
| Gerador resume a intenção e foge da estrutura | Sim, é o que mais pesa | Esqueleto anexado + conferir o sumário; se não bastar, nova spec |

Dá para customizar com segurança pela regra do fork (`specs/docs/como-estender-o-fork.md`): a lógica no módulo do fork, uma
chamada no arquivo do upstream, um teste que falha se um sync a apagar. Só vale a pena quando um livro real mostrar o limite
pesando. A qualidade das páginas vem das bases e do modelo, e é nelas que esta spec investe.

## O que não muda

- Nenhum arquivo do upstream (o D5a usa o `BookStorage` como biblioteca, não o altera).
- `tutor.questoes` (só leitura).
- Bases e almas dos parceiros. O `neurodivergencia-na-sala.md` só entra na base comum dos parceiros quando o Thiago decidir
  reindexá-la.

## Riscos

- **O gerador pode ignorar o esqueleto de novo.** Mitigação: esqueleto curto e anexado, intenção dizendo "obrigatório" e
  conferência do sumário antes de confirmar. Se ainda falhar, o sumário é editado na tela antes de confirmar.
- **MT sem questões em 14 descritores.** O livro de questões declara a lacuna, e os descritores entram como pedido de itens ao
  EduTrilha.
- **Figuras.** Com o D5a, as figuras são as originais. Risco restante: o validador de figura do livro recusar algum SVG do
  banco; a primeira tarefa testa com as 111 figuras de MT.
- **Custo.** Quatro livros com modelo melhor. A estimativa do primeiro guia os outros três; se passar do razoável, paramos e
  conversamos.
