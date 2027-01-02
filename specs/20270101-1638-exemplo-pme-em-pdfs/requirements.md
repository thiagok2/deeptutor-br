# Requisitos: coleção do exemplo do PME de Maceió em PDFs oficiais

Status: aprovado pelo Thiago em 01/01/2027, com as três propostas ("aprovado com as propostas").

## Problema

Pedido do Thiago (01/01), depois de conferir o exemplo da spec 20270101-0050:

> "achei os arquivos muitos sobre .md e a realidade nao vai ser sobre eles e sim sobre arquivos... a nao ser se
> forem pedidos resumos, mas no normal vao ser pdfs. ate mesmo exemplos de outros municipios ou dados"

Hoje a coleção "Novo PME de Maceió: fundamentação" tem 13 materiais. Doze são `.md` das nossas bases e só um é PDF
(a Lei 15.388/2026 no DOU). O gestor real vai subir PDFs: leis, o plano atual, guias do MEC, planos de outros
municípios e documentos de dados. O exemplo precisa mostrar o uso com esse tipo de arquivo.

## Glossário

Vale o da spec 20270101-0050 (gestor da rede, coleção, minuta, conversa de exemplo, cenário). Acrescenta:

- **PDF oficial:** documento publicado por órgão público ou por entidade reconhecida (MEC, Inep, FNDE, prefeitura,
  Diário Oficial, Todos pela Educação), baixado da fonte ou de cópia fiel quando a fonte sumiu.
- **Resumo do Tutor:** `.md` gerado pelas nossas bases, marcado como resumo; só entra se mostrar o uso "me resume
  isso".

## Levantamento dos PDFs (feito em 01/01)

Baixados e conferidos (abrem, têm texto extraível página a página):

| # | Documento | Páginas | Origem |
|---|---|---|---|
| 1 | Lei 15.388/2026 (PNE) no DOU, com o Anexo I | já no pacote | DOU |
| 2 | PME de Maceió 2015–2025 (SEMED, agosto de 2015) | 137 | maceio.al.gov.br; o link original dá 404, a cópia veio do Internet Archive |
| 3 | Guia metodológico para elaboração dos planos estaduais e municipais de educação (SASE/MEC, Fundaj, Anpae, 2025) | 52 | cópia hospedada pelo sindicato Apase; também no TCM-GO; não achei link no gov.br |
| 4 | Panorama educacional de Maceió (Todos pela Educação, dez/2025) | 2 | todospelaeducacao.org.br |
| 5 | PME de Fortaleza 2015–2025 (Lei 10.371/2015, Diário Oficial do Município) | 80 | transparência da prefeitura de Fortaleza |
| 6 | Minuta do texto-base do PME 2026–2036 de São José dos Campos (SP) | 54 | sjc.sp.gov.br |

Bloqueados para download automático hoje (gov.br respondeu 429, "acesso temporariamente interrompido"):

| # | Documento | Endereço |
|---|---|---|
| 7 | Criança Alfabetizada: Alagoas, indicador 2024 (MEC) | gov.br/mec/.../monitoramento-e-avaliacao/al_ica2024.pdf |
| 8 | Panorama da rede pública 2024: Alagoas, com previsão do VAAR (MEC) | gov.br/mec/.../panorama-rede-publica-eb-2024/documentos/al.pdf |
| 9 | Cartilha do Fundeb (FNDE, agosto de 2025) | gov.br/fnde/.../Cartilha_v_final_01_08_2025.pdf |

Descartados:

- PME de Aracaju (Lei de 2015): PDF escaneado, 70 de 71 páginas sem texto. O Companheiro não lê.
- Relatório do 5º ciclo de monitoramento do PNE (Inep): 620 páginas, grande demais para o exemplo.
- Caderno de orientações do PME (MEC): é do ciclo 2014–2024 e o site exige navegador.

## Requisitos

### R1. Coleção feita de PDFs

1. THE coleção SHALL ter de 8 a 10 materiais, quase todos PDF oficiais da lista acima: a lei do PNE, o PME atual de
   Maceió, o guia do MEC, dados de Maceió e de Alagoas, e planos de outros municípios (uma capital do Nordeste e uma
   minuta do novo ciclo).
2. THE coleção SHALL ter no máximo um resumo do Tutor em `.md`, com "Resumo" no título. Sai o `.md` com o texto da lei
   (o PDF do DOU já cobre).
3. THE cada PDF SHALL ter texto extraível. PDF escaneado fica de fora.
4. THE `cenario.yaml` SHALL guardar, para cada PDF, o endereço de origem e a data do download. Quando a cópia não vier
   do órgão que publicou, isso fica anotado.
5. THE materiais SHALL seguir as regras de sempre: nenhum dado de aluno, nenhum saldo do PDDE. Nomes de autoridades
   que já aparecem nos documentos oficiais (prefeito, comissão) ficam como estão no PDF; as nossas conversas e a
   minuta não os repetem.

### R2. Conversas de exemplo sobre os PDFs

1. THE conversas da coleção SHALL ser refeitas sobre os novos arquivos, com Claude (Sonnet), e mostrar usos reais:
   achar um artigo ou prazo na lei, comparar o PME atual com o PNE, ver como Fortaleza ou São José dos Campos
   escreveram uma meta, tirar números do panorama de Maceió, seguir um passo do guia do MEC.
2. THE respostas SHALL indicar o documento (e a página, quando o Companheiro der), sem nomes de arquivo internos.
3. THE custo das conversas SHALL ficar até US$ 1,00 registrado; a medição de uma conversa vem antes das outras.

### R3. Minuta e "Comece aqui"

1. THE minuta SHALL continuar a mesma, trocando as referências às bases pelos títulos dos PDFs quando o dado vier
   deles.
2. THE "Comece aqui" SHALL dizer que a coleção é feita de documentos oficiais, como o gestor faria, e convidar a subir
   os PDFs da própria secretaria.
3. THE conversas presas a trechos da minuta SHALL ser refeitas só se citarem materiais que saíram.

### R4. Troca da coleção nas contas

1. THE semeador SHALL trocar a coleção antiga pela nova nas contas que já receberam o exemplo (versão 2 do cenário):
   apaga a coleção, os materiais e as conversas do exemplo antigo, e cria os novos.
2. THE troca SHALL mexer só no que o semeador criou (pelo registro da conta). Coleções, páginas e conversas criadas
   pelo gestor ficam intactas, inclusive conversas novas que ele tenha aberto na coleção do exemplo (essas ficam
   soltas, sem apagar).
3. THE semeador SHALL continuar sem duplicar ao rodar de novo.

### R5. Produção

1. THE troca SHALL ir para a mesma conta de gestor da rede de Maceió em produção, com ok do Thiago, depois de um
   deploy só, no fim das tarefas.

## Perguntas para o Thiago

1. **Cópias fora do órgão:** o PME de Maceió veio do Internet Archive, porque o link da prefeitura dá 404. O guia do
   MEC veio do site de um sindicato, porque não achei no gov.br. Posso usar assim, anotando a origem? Proposta: sim.
2. **Os 3 do gov.br:** baixo de novo mais tarde (o bloqueio parece temporário), ou você baixa pelo navegador e põe
   numa pasta? Proposta: eu tento de novo amanhã; se falhar, você baixa.
3. **Resumo do Tutor:** fica um (a síntese integrada de Maceió, como "Resumo: ...") ou nenhum? Proposta: fica um.
