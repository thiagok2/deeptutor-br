# PME de Maceió 2015–2025 na base do gestor: design

> Status: escrito em 02/01/2027; o Thiago pediu para seguir até o fim sem parar nos portões.
> Requisitos: [requirements.md](requirements.md).

## 1. Fonte

- PDF do texto completo (137 p., SEMED, criado em 28/08/2015). O arquivo "PME-MACEIO-2015-2025-FINAL.pdf" do site da
  prefeitura (espelho prefeitura.maceio.cloud) tem **o mesmo texto**, página por página (conferido em 02/01/2027): é o
  texto que a prefeitura publica como final.
- `pme-fontes/PMEMACEIO2015202504.09.15ap.pdf` **não** é o texto: é a apresentação de 42 slides (04/09/2015).
- **Lei (D2):** Lei municipal nº 6.493, de 23 de novembro de 2015, confirmada por dois atos no Diário Oficial do
  Município: Decreto 9.732 (DOM de 19/03/2026, criação de CMEI) e Portaria SEMED 0217/2026 (DOM de 09/09/2026, comitê da
  política de alfabetização). O texto da lei não foi achado: não sabemos se a Câmara mudou metas do texto de agosto.
  Os mesmos atos citam a Lei 7.113/2021 (estrutura do COMED), a Resolução COMED 003/2014 e a Portaria SEMED 0263/2021
  (Programa Alfabetiza Maceió).

## 2. Arquivo novo

`conhecimento/gestor/maceio/2704302-maceio-pme-2015-2025-texto.md`, escrito à mão a partir do PDF, com a página de cada
número ("p. 36"). Seções curtas, cada uma com linha "Contexto: Maceió, PME 2015–2025 (texto), …" (a busca fatia por
seção). Ordem: como ler; o plano em números (resumo); diagnóstico por capítulo; metas e estratégias (texto da meta na
íntegra, estratégias em uma linha, números em negrito); leis e normas citadas; regiões de ensino; o que o texto não diz.
Sem nomes de pessoas. Anotação `.anotacao.yaml` no padrão da spec 20261224-0154.

## 3. Entrar na busca

- `conhecimento/gestor/bases.yaml`: o arquivo novo na lista `so` da base `maceio`.
- Normas: `conhecimento/normas/maceio/2704302-normas-maceio.md` ganha as leis citadas (a base de normas lê a pasta
  inteira).
- Reindexar local (`publicar_bases.py` + `rodar_perguntas.py atualizar` no local) e testar o parceiro de Maceió no
  gpt-4.1-mini com 6 perguntas sobre o plano.

## 4. Outros .md (mudança curta, fonte "PME 2015–2025, texto de agosto de 2015, p. N")

| Arquivo | Na busca? | Mudança |
|---|---|---|
| metas-pme | sim | lei confirmada; ponteiro para o texto; linhas de base de 2014 |
| gestao-desigualdade | sim | lei confirmada; conselhos escolares, eleição de diretor, Uex, COMED |
| infraestrutura-acessibilidade | sim | base de 2015 (CMEIs, salas, laboratórios) |
| censo-bairros-vagas | sim | as 8 regiões já eram as da SEMED em 2015 (tabela 22); déficit de 2013 por região, com ressalva |
| contexto-demografia-financas | sim | analfabetismo de 2010 e receitas de 2004–2011 do plano, como retrato histórico |
| profissionais-educacao | não (Git) | carreira (Lei 4.731/1998), progressões, 72% com superior em 2015 |
| sintese-integrada | vai no parceiro de Alagoas | uma linha no "onde está o detalhe" |
| respostas-diretas | não (Git) | três perguntas sobre o plano |

## 5. Regiões (D3)

Na spec 20270102-0013: nota nos requisitos (R4) e na tarefa 18 de que o PME de 2015 já usava as 8 regiões ("Regiões
Administrativas de Ensino", tabela 22, p. 51) e traz escolas com EJA por região (p. 51) e déficit de educação infantil por
região em 2013 (p. 29–32); o mapa da p. 8 mostra uma divisão mais antiga, em 7 regiões.

## 6. Produção

Publicar as bases em produção (`rodar_perguntas.py atualizar` no servidor) só com ok do Thiago. Sem código: sem deploy.
