# Design: mercado em profundidade

Base: `specs/20261226-2355-parceiro-de-mercado/concorrencia.py` (gera trechos e fichas por estado) e `local.py`
(alma + panorama fixo). Nada no código do DeepTutor; só geradores, alma e conferência.

## D1. Quem são "os que mais vendem" (R1–R4)

Em `concorrencia.py`, depois do agrupamento por CNPJ + nome: `top = 15 maiores por valor ∪ 10 em mais redes` (sem
repetir, ordem por valor). Marca `f["top"] = True`. As fichas continuam as mesmas (ranking, direto em 2+ redes,
≥ R$ 500 mil); as seções novas (D3–D5) entram só nas fichas do `top`, para não inchar a base.

## D2. Tabela-resumo por estado (R1)

Trechos `trechos/<UF>-00b-os-que-mais-vendem-1.md`, `-2`, `-3` (8 linhas cada, cabeçalho repetido, para caber num trecho
de 512 tokens sem perder o cabeçalho). Colunas: Fornecedor (com estado) | Redes | Valor 2023–26 | O que vende (tipo +
produto principal, até 8 palavras) | Como vende (modalidade dominante e %) | R$/aluno (mediana) | Relação com o
EduTrilha. Legenda no fim de cada trecho (fonte, período, o que significa cada relação).

## D3. Produtos (R2)

Função `produtos(f)`: junta os itens (`itens[].descricao`, ou o objeto quando o contrato tem 1 item genérico) de todos os
contratos do fornecedor; normaliza (minúsculas, sem acento, sem números de lote, primeiras 12 palavras significativas)
e agrupa por semelhança de palavras (Jaccard ≥ 0,5). Para cada grupo: rótulo = a descrição mais frequente cortada em
~100 caracteres; redes; valor; unidade mais comum; faixa do valor unitário (mín–máx); anos. Até 8 produtos por ficha,
por valor. "Produto principal" (D2) = rótulo do 1º grupo, encurtado. Nada gerado por modelo: só texto do PNCP.

## D4. Contratações em detalhe (R3)

Na ficha do `top`, seção "Como entra nas redes":
- amparo das compras sem disputa, traduzido: Art. 74 I = fornecedor exclusivo; 74 II = artista (não deve ocorrer);
  74 III = notória especialização (alínea c = assessoria/consultoria, f = treinamento e aperfeiçoamento); 75 I/II =
  dispensa por valor; 28 I = pregão; com % do valor;
- recompra: redes que contrataram em 2 anos ou mais (lista);
- ata de registro de preço: quantos contratos;
- disputa com mais de um vencedor (mesmo `controle` com outro CNPJ): quantas compras.

## D5. Relação com o EduTrilha (R4)

Constantes em `concorrencia.py`:
- `OFERTA_EDUTRILHA` = `em.CONCORRE` (formação, material didático, avaliação/questões, plataforma, programa pedagógico);
- `SO_EDUTRILHA` = "tutor de IA para o professor", "dados da própria rede no Observatório (Ideb, VAAR, ICMS, finanças)",
  "banco de questões ligado à matriz do Saeb", "acompanhamento com resultado medido";
- `REDES_EDUTRILHA` = lidas do banco local (`identidade.redes` ativas: hoje Maceió) e `RM_MACEIO` (municípios da região
  metropolitana) para "rede vizinha".

Relação: **concorre** se ≥ 50% do valor na oferta do EduTrilha; **complementa** se a maior parte é robótica, software de
gestão, equipamento ou cursos para alunos e há alguma venda pedagógica; **não se cruza** no resto. Na ficha do `top`,
seção "Relação com o EduTrilha (leitura)": sobreposição (tipos e valor); o que eles vendem fora da oferta do EduTrilha;
o que o EduTrilha tem que o produto deles não mostra (itens de `SO_EDUTRILHA` cujo tipo eles não vendem); presença em
Maceió / região metropolitana; possível parceiro (se complementa). Trecho por estado `trechos/<UF>-17-edutrilha-e-os-lideres.md`
com uma linha por fornecedor do `top`.

## D6. Entre estados (R5)

`concorrencia.py` grava também `trechos/.dados/<UF>.json` (fora da base: pasta oculta, não vai para o kb) com cada
fornecedor: nome, cnpjs (raízes), nome normalizado, valor, redes, grupos, posição no panorama e nos tipos.
Novo `regional.py`: lê todos os `.json`, une por raiz de CNPJ + nome normalizado (mesma regra; empresa individual não
cruza estado), e escreve:
- `trechos/NE-00-panorama.md` (fixo na alma, junto dos estados): presentes em mais estados (top 10) e o líder de cada
  tipo em cada estado, em linhas curtas;
- `trechos/NE-01..` trechos: fornecedores em 2+ estados (valor e redes por estado), líderes de cada estado lado a lado
  (top 5 e por tipo), e para cada líder onde mais aparece;
- linha "**Em outros estados**: PE R$ x em n redes; SE ..." (ou "só em <UF> na base") acrescentada em cada ficha
  `trechos/<UF>-fNNN.md` (substitui a linha se já existir; `regional.py` roda depois de todos os `concorrencia.py`).

## D7. Alma (R2–R5)

Regras novas em `alma.md`: produto vem da seção "Produtos" da ficha, com o trecho do objeto; relação com o EduTrilha é
leitura e diz isso; pergunta "em quais estados" e "líderes de outros estados" vem do panorama regional (fixo) e dos
trechos NE; nunca juntar dois fornecedores de estados diferentes só pelo nome parecido.
`local.py alma_completa` já junta `*-00-panorama.md`: o `NE-00-panorama.md` entra sozinho.

## D8. Conferência (R7)

`conferencia.py` ganha 3 tipos por estado — produto principal de um líder (confere palavra do rótulo e valor), relação
com o EduTrilha (confere "concorre"/"complementa"), em quais outros estados está (confere siglas) — e 5 regionais
(top de mais estados, líder de formação em cada estado). Esperado recalculado dos `.json`. Rodar no gpt-4.1-mini.

## D9. Fluxo por estado (R8)

`local.py anexar UF` passa a rodar `concorrencia.py --uf UF` e depois `regional.py`; como `regional.py` muda fichas de
outros estados e o panorama NE, `anexar` vira `refazer` quando há mais de um estado (reindexação completa, ~poucos min
local). Produção: `publicar.py` (já refaz quando algo mudou), só com ok.
