# PME de Maceió 2015–2025 na base do gestor: requisitos

> Status: aprovado em 02/01/2027 ("ok, só .md, procura a lei e leva as regiões e tenta seguir ao final"): D1 só .md;
> D2 procurar a lei; D3 levar as regiões à spec 20270102-0013.

## Pedido do Thiago (02/01/2027)

"eu acho q cabe um .md so com os dados desse plano e suas informacoes devem tb provalmente ser uteis para atualizar o
gestor de maceio e outros .md relativos a maceio" (anexo: PME Maceió 2015–2025, SEMED, 137 páginas, texto de agosto de
2015, mesmo conteúdo de `pme-fontes/PMEMACEIO2015202504.09.15ap.pdf`).

## O que existe hoje

- `conhecimento/gestor/maceio/2704302-maceio-metas-pme.md`: placar das 19 metas (prometido × dado de 2025) e subsídios
  para o novo PME. Cita o plano, mas **não guarda o plano**: faltam o diagnóstico de 2014, o texto das metas, os números
  das estratégias e as leis citadas. Diz "não afirmar o número da lei"; o arquivo de gestão traz a Lei 6.493/2015
  (declarada ao IBGE). A anotação já aponta essa contradição.
- `conhecimento/normas/maceio/2704302-normas-maceio.md` lista como **não encontrados**: lei de criação do COMED e do
  Sistema Municipal, estatuto e plano de carreira do magistério. O PDF cita os três.
- A coleção do exemplo do PME (spec 20270101-1638) já tem o PDF para a Leitura imersiva. O parceiro gestor de Maceió
  só busca nos .md.

## R1. Um .md só com o plano

Arquivo novo `conhecimento/gestor/maceio/2704302-maceio-pme-2015-2025-texto.md` (nome a confirmar), no padrão dos
outros (seções com "Contexto:", fonte e avisos), com o que o plano **diz**, sem comparar com dado novo:

1. **Identificação e avisos:** texto preliminar de agosto de 2015 (SEMED e COMED), etapas de consulta (julho de 2015),
   plano anterior (PME 2012–2022, Lei 6.109/2012), lei de aprovação declarada (6.493/2015, a conferir). Avisar os erros
   de numeração do próprio texto (duas estratégias "1.1", duas "7.6", uma "19.23" dentro da meta 16).
2. **Diagnóstico com os números da época**, por capítulo: população e território; receita 2004–2011; pobreza e renda;
   educação infantil (matrículas 2012–2014 por rede, população 0–5, 24,7% atendidas, 55 CMEIs dos quais 32 adequados,
   313 salas, déficit por região em 2013); fundamental (39.412 de 6 a 14 anos fora da escola, rendimento 2012–2013 por
   ano, oferta por rede); médio (dados de Alagoas); EJA (82.998 analfabetos, tabelas por cor, sexo, idade, matrículas
   2010–2014, rendimento, Brasil Alfabetizado, escolas por região); educação especial (salas, AEE, matrículas 2010–2014);
   campo; direitos humanos e violência; relações étnico-raciais; ambiental; superior; profissionais (72% com superior,
   carreira, progressões 2008–2014, 134 escolas, 78 laboratórios); gestão e financiamento (conselhos escolares,
   COMED, CAE, Uex, vinculação).
3. **As 19 metas na íntegra** e, por meta, as estratégias resumidas em uma linha, com **todo alvo numérico ou prazo**
   destacado (ex.: 14.818 vagas de pré-escola, 25.405 de creche, 124 + 421 unidades, 741 + 2.541 professores e 2.541
   auxiliares, tempo integral 7 ou 8 horas, prazos de 1, 2 e 3 anos).
4. **Leis e normas citadas** pelo plano, numa tabela (norma, assunto, página do plano).
5. **Regiões administrativas de ensino da SEMED** (8 regiões e seus bairros, tabela 22 do plano).
6. **Sem nomes de pessoas** (prefeito, secretária, comissões): só cargos e órgãos.

## R2. Atualizar os outros .md de Maceió

Cada mudança curta, com "PME 2015–2025, texto de agosto de 2015" como fonte, e ponteiro para o arquivo do R1:

1. `2704302-maceio-metas-pme.md`: apontar para o R1 para o texto; alinhar o aviso da lei com o arquivo de gestão
   ("declarada 6.493/2015, a conferir"); usar as linhas de base de 2014 do plano onde hoje falta.
2. `normas/maceio/2704302-normas-maceio.md`: mover para "existem, texto não conferido" o que o plano cita (COMED,
   Lei 4.401/1994; Estatuto do Magistério, Lei 4.167/1993; Plano de Carreira do Magistério, Lei 4.731/1998; eleição de
   diretores, Leis 5.313/2003 e 5.630/2007; Uex, Decreto 5.664/1997; CAE, Lei 1979-19/2000 como escrita; Polo UAB,
   Lei 5.907/2010; Lei Delegada 01/2014; Resolução COMED 01/2004; Portaria 09/2010 do NUDISE; PME 2012–2022,
   Lei 6.109/2012).
3. `2704302-maceio-profissionais-educacao.md`: carreira (níveis A–E e 1–6, 6% por nível), progressões 2008–2014,
   72% com superior em 2015, metas 11 a 15.
4. `2704302-maceio-gestao-desigualdade.md`: composição dos conselhos escolares (12 e 16 membros), 94 conselhos no
   fundamental, eleição de diretores, Uex.
5. `2704302-maceio-infraestrutura-acessibilidade.md` e `2704302-maceio-censo-bairros-vagas.md`: base de 2014–2015
   (CMEIs adequados, salas, laboratórios, déficit de educação infantil por região em 2013).
6. `2704302-maceio-sintese-integrada.md` e `2704302-maceio-respostas-diretas.md`: uma linha e duas ou três perguntas
   diretas ("o que o PME de 2015 prometia para creche?").
7. Alma do parceiro de Maceió: só se precisar citar o arquivo novo (a busca já acha).

## R3. Conferência e publicação

1. Cada número do R1 conferido contra a página do PDF (página anotada no próprio .md, ex.: "p. 36").
2. Anotação `.anotacao.yaml` do arquivo novo, como os outros.
3. Publicar as bases em produção só no fim, com ok (deploy único, se houver código; se for só base, publicação das bases).

## Decisões para o Thiago

- **D1. Caminho do dado.** Os números do plano são de um documento de 2015, não de uma fonte que se atualiza. Proposta:
  **só .md** (sem staging, observatorio nem tela). Se quiser, o Observatório pode ganhar depois uma lista "o que o PME
  de 2015 prometia" na página do plano.
- **D2. Lei 6.493/2015.** Procuro no Diário Oficial de Maceió para confirmar o número e se a versão aprovada mudou metas
  em relação ao texto preliminar? (Se mudou, o R1 tem de avisar.)
- **D3. Regiões.** A tabela 22 (8 regiões da SEMED e bairros) serve à spec 20270102-0013 (regiões das escolas).
  Levo para lá também?

## Fora

- Refazer o placar das metas (já existe em `metas-pme.md`).
- Outros municípios.
- Mexer na coleção de PDFs do exemplo do PME.
