# Design: parceiros leves no roteiro da tela, e Maceió como o melhor parceiro

Status: aprovado pelo Thiago em 25/12/2026, com a regra de parada dos testes (D6).

Recados do Thiago durante a escrita (25/12/2026), que entram aqui:
- "Gestor" é o gestor da secretaria, municipal ou estadual. O gestor escolar terá **outro perfil de parceiro** (a sua escola,
  comparações locais, legislação da localidade e normas federais), além do parceiro do professor que já existe. Fica fora desta spec.
- Maceió terá um **modelo de IA melhor** e uma **base melhor** que os leves.

## D1. A ficha no roteiro da tela (R1)

Só muda a ordem e os títulos em `base_ampla.py` (função `ficha`). As funções que calculam os números continuam as mesmas: o
caminho do dado não muda. Cada parte ganha, na primeira linha, o link para o lugar exato da tela (`/municipio/<código>/plano#<âncora>`).

| Parte da ficha (título igual ao da tela) | Âncora | O que entra (funções de hoje) |
|---|---|---|
| Início: a rede em poucas linhas | `/municipio/<c>` | `retrato`, telas, gasto com pessoas |
| 1. Como está o Ideb · 1.1 A rede ao longo do tempo | `#ideb` | `ano_a_ano`, `passado` (Ideb), posição entre as redes |
| 1.2 As escolas da rede | `#ideb` | `escolas_txt` (grupos por onde começar, ordem de nome) |
| 2. O que ajuda a explicar o Ideb · 2.1 Aprendizado | `#explica` | `deficiencias`, `saeb_rede_txt`, `aprender` |
| 2.2 Aprovação, fluxo e participação no Saeb | `#explica` | `transicao_txt`, participação |
| 2.3 Quem ensina e a estrutura | `#explica` | `vinculo_txt`, `questionarios_txt`, `outros_txt` (professores) |
| 3. O impacto no dinheiro · 3.1 Dinheiro que depende do resultado | `#dinheiro` | `ja_ganhou`, `vaar_ano` |
| 3.2 PDDE | `#dinheiro` | `pdde_escolas_txt` (repasse, sem saldo) |
| 3.3 Quanto entra | `#dinheiro` | `cobertura_txt`, `dinheiro_txt` (impostos só pelo link) |
| 3.4 Onde vai | `#dinheiro` | `dinheiro` (pessoas, merenda, transporte) |
| 3.5 As regras | `#dinheiro` | `vaar_condicoes` |
| 3.6 Quanto dá para ganhar | `#dinheiro` | `governanca_ficha.secao_rede`, `oportunidades`, `esforco` |
| 4. O que a prefeitura compra | `#agindo` | `compras_txt` |
| Para aprofundar | abas | linha do tempo, com quem aprender, com quem comparar, quem oferece, perguntas que o gestor faz, o que não se sabe |
| Cada escola da rede | `#todas-as-escolas` | `escolas_secao` |

Se uma função hoje mistura duas partes (por exemplo `dinheiro` com entra e vai), ela é dividida em duas sem mudar a conta.
Os testes de `test_base_ampla.py` ganham um que confere a ordem dos títulos. `numeros_da_rede.py` passa a recortar pelos
novos títulos (Início, 1.1, 3.1).

## D2. Parceiro leve é uma linha no manifesto (R2, R6)

Em `conhecimento/gestor/bases.yaml`, uma lista nova:

```yaml
leves:
  murici: {codigo: 2705507, nome: Murici}
  palmeira: {codigo: 2706307, nome: Palmeira dos Índios, id: parceiro-do-gestor-palmeira-dos-indios}
  arapiraca: {codigo: 2700300, nome: Arapiraca}
  # ...
```

Desta lista o script (`manifesto.py`) monta sozinho: o parceiro com as bases `[comum, <chave>]` (a base própria `<chave>` é a ficha + `AL-*.md`),
o `id` (`parceiro-do-gestor-<slug>`) e a entrada em `mapa_parceiros_gestor.json` (municipal e telas). Criar um lote novo é
acrescentar linhas e rodar `criar_parceiros.py --executar`. Os parceiros de hoje (Maceió e Alagoas) continuam escritos à mão.

## D3. Uma alma para todos os leves (R3)

`almas/modelo-leve.md`, com `{nome}`, `{codigo}` e os links da rede. Parte da alma de hoje (as regras que valem sempre), mais curta,
com o que muda:
- quem lê é a secretaria (municipal ou estadual), não a direção da escola;
- responder na ordem do roteiro da tela (Ideb → o que explica → dinheiro → compras) e mandar o link da parte;
- número sempre com ano e fonte; impostos um a um e séries longas, só o link;
- sem saldo do PDDE, sem nome de pessoa, sem ranking de escolas, resultado a conferir começa pelo aviso;
- sem plano municipal (PME) próprio: o leve não tem arquivo de metas, então diz que o placar do plano não está aqui.

O fim da alma continua com o bloco fixo de números (`numeros_da_rede.bloco`), recortado da ficha, já genérico por código.

## D4. Murici e Palmeira viram leves (R5)

Saem as bases `murici` e `palmeira` dos parceiros; as pastas ficam no Git. O parceiro do estado (Alagoas) continua levando as
sínteses integradas delas (fora do escopo). Os parceiros existentes são recriados no local: a base antiga é apagada e a nova
indexada; o `id` não muda, então a tela continua achando o parceiro.

## D5. Maceió, o melhor parceiro (R4 e recado do modelo)

- **Base própria refeita.** Dos 22 arquivos de `conhecimento/gestor/maceio`, ficam só os que trazem o que a ficha não tem:
  bairros e vagas, metas do PME, coortes e equidade, contratos do portal da prefeitura, infraestrutura e acessibilidade.
  Saem os que repetem a ficha ou estão vencidos (plano de ganho, receita por desempenho, rankings, Saeb níveis, repasses,
  gastos, financiamento). Cada arquivo que fica é regerado com o dado de hoje e conferido contra a tela; os que não dá para
  regerar com segurança saem. A lista final vai na tarefa, para o Thiago ver antes de apagar da busca.
- **Bases:** `[comum, maceio, ficha-maceio]` (as três vagas do DeepTutor).
- **Alma própria:** a do modelo leve mais o que é de Maceió (bairros, PME, contratos), e o bloco fixo maior.
- **Modelo de IA melhor.** O manifesto ganha `modelo` por parceiro; Maceió usa o **gpt-4.1** (o mais forte do perfil de hoje);
  os leves ficam no padrão. Custo estimado: cerca de US$ 0,03 por pergunta no gpt-4.1 (300 perguntas = US$ 9).

## D6. Testes (R7)

- Leves: 5 perguntas por parceiro, uma por parte do roteiro (Ideb, aprendizado, VAAR, PDDE/gasto, compras), escritas uma vez
  com `{nome}` e conferidas contra a tela de cada rede. 11 parceiros × 5 = 55 perguntas no gpt-4.1-mini.
- Maceió: 30 perguntas no gpt-4.1-mini (regra dos testes). **Proposta:** como Maceió vai rodar no gpt-4.1, repetir as mesmas
  30 no gpt-4.1 uma vez no fim (cerca de US$ 1), para medir o parceiro como ele será usado.
- **Em lotes, com parada** (Thiago, 25/12/2026): "testes em lotes; se falhar demais em 3 municípios do leve, já para e refatora;
  Maceió, se falhar nas 10 primeiras além da margem, já para".
  - Leve: um município falha quando erra 2 ou mais das 5 (número, ano ou link diferente da tela). No terceiro município que
    falha, o lote para, e o modelo leve (ficha, alma ou busca) é refeito antes de seguir.
  - Maceió: as 30 vão em três lotes de 10. Margem: até 2 erros em 10. Se o primeiro lote passar da margem, para e refaz.
- `rodar_perguntas.py` ganha um conjunto `leves` que lê a lista do manifesto, sem rede escrita no código.

## Ordem

1. Ficha no roteiro (D1) e regerar as 102; testes das fichas.
2. Manifesto, alma única e geração do mapa (D2, D3).
3. Murici e Palmeira leves, reindexar, 10 perguntas (D4).
4. Primeiro lote de 9, reindexar, 45 perguntas.
5. Maceió: auditoria da base, alma, modelo, 30 perguntas (D5).

## Em aberto

1. Maceió no **gpt-4.1** e as 30 repetidas nele uma vez no fim (cerca de US$ 1): decidir na etapa 5.
