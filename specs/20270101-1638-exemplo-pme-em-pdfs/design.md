# Design: coleção do exemplo do PME de Maceió em PDFs oficiais

Status: aprovado pelo Thiago em 01/01/2027 com as duas propostas (11 materiais; origem da apresentação "SEMED Maceió, 2015, arquivo recebido da secretaria"). Requisitos aprovados em 01/01 com as três propostas ("aprovado
com as propostas"): cópias de fora do órgão com a origem anotada, os PDFs do gov.br baixados depois, um resumo do
Tutor.

## Achados (01/01)

1. **A pasta do Thiago.** `pme-fontes/`, na raiz do workspace, tem 5 PDFs. Todos abrem e têm texto:

   | Arquivo | O que é | Páginas | Tamanho |
   |---|---|---|---|
   | `Cartilha_v_final_01_08_2025.pdf` | Cartilha do Fundeb (FNDE, 2025) | 66 | 23,2 MB |
   | `PMEMACEIO2015202504.09.15ap.pdf` | Apresentação do PME de Maceió 2015–2025 (slides, 04/09/2015). Cita o PME anterior, Lei 6.109/2012 | 42 | 0,8 MB |
   | `al_ica2025.pdf` | Indicador Criança Alfabetizada de Alagoas (MEC, junho de 2026). Maceió está entre os 7 municípios de AL com ICA 2025 até 50% | 15 | 1,4 MB |
   | `alagoas.pdf` | "Estado comprometido com a alfabetização: Alagoas" (MEC/Inep): resultado do estado e metas de 2024 a 2030 | 3 | 35,9 MB |
   | `panorama-educacional-maceio-al.pdf` | Panorama educacional de Maceió (Todos pela Educação, dez/2025). É igual ao que eu baixei | 2 | 1,0 MB |

   Com os três do gov.br entregues por essa pasta, não falta nada para baixar. Ficou de fora só o "Panorama da rede
   pública 2024: Alagoas" do MEC, e a cartilha e o ICA já cobrem o VAAR e a alfabetização.
2. **Peso.** `alagoas.pdf` e a cartilha são grandes demais para o git e para a imagem. Recomprimir as imagens com o
   PyMuPDF (já instalado) reduz `alagoas.pdf` de 35,9 para 2,0 MB e a cartilha de 23,2 para 4,4 MB. O texto continua
   extraível e as páginas continuam legíveis (conferi olhando as páginas).
3. **Teto de material.** A ingestão da leitura aceita até `DocumentValidator.MAX_FILE_SIZE`. Os arquivos depois da
   compressão ficam bem abaixo disso.
4. **A minuta cita os materiais velhos.** As 10 páginas terminam com "Fontes:" e citam títulos que saem da coleção
   (por exemplo "Maceió: aprendizagem pelos níveis do Saeb"). A página 5 manda ver a lista de escolas no material do
   plano de ganho. O "Comece aqui" diz qual é a primeira aba.
5. **Conversas.** São 12: 8 na coleção e 4 presas a trechos da minuta. As 4 da minuta foram respondidas pelas bases
   do Tutor, não pela coleção. O texto delas já foi gravado com os títulos das bases e continua verdadeiro.
6. **Apagar uma coleção.** `catalog.begin_workspace_deletion(ws)` apaga a coleção e devolve as conversas ligadas a
   ela. `finish_session_deletion` fecha cada uma. `detach_session` solta uma conversa sem apagar. `delete_material`
   apaga o material do catálogo.

## Decisões

### D1. A coleção nova: 11 materiais

A ordem é a das abas.

| # | Chave | Título na aba | Arquivo | Origem anotada |
|---|---|---|---|---|
| 1 | `lei-pne-dou` | Lei 15.388/2026 (PNE) no Diário Oficial, com as metas | `lei-15388-2026-dou-anexo-i.pdf` (já existe) | DOU |
| 2 | `guia-mec-2025` | Guia metodológico do MEC para elaborar os planos de educação (2025) | `guia-metodologico-sase-mec-2025.pdf` | cópia do sindicato Apase; também no TCM-GO |
| 3 | `pme-maceio-2015` | PME de Maceió 2015–2025 (SEMED) | `pme-maceio-2015-2025.pdf` | maceio.al.gov.br; o link dá 404 e a cópia é do Internet Archive |
| 4 | `pme-maceio-apresentacao` | PME de Maceió 2015–2025: apresentação (2015) | `pme-maceio-2015-2025-apresentacao.pdf` | pasta do Thiago; origem a confirmar |
| 5 | `panorama-maceio` | Panorama educacional de Maceió (Todos pela Educação, 2025) | `panorama-educacional-maceio-tpe-2025.pdf` | todospelaeducacao.org.br |
| 6 | `ica-alagoas-2025` | Criança Alfabetizada: Alagoas e municípios, 2025 (MEC) | `ica-alagoas-2025.pdf` | gov.br/mec, pela pasta do Thiago |
| 7 | `alfabetizacao-alagoas` | Alagoas: compromisso com a alfabetização e metas até 2030 (MEC/Inep) | `alfabetizacao-alagoas-metas.pdf` (comprimido) | gov.br/mec, pela pasta do Thiago |
| 8 | `cartilha-fundeb` | Cartilha do Fundeb (FNDE, 2025) | `cartilha-fundeb-fnde-2025.pdf` (comprimido) | gov.br/fnde, pela pasta do Thiago |
| 9 | `pme-fortaleza` | PME de Fortaleza 2015–2025 (Lei 10.371/2015) | `pme-fortaleza-2015-2025.pdf` | Diário Oficial de Fortaleza |
| 10 | `minuta-sjc` | Minuta do PME 2026–2036 de São José dos Campos (SP) | `minuta-pme-sao-jose-dos-campos-2026.pdf` | sjc.sp.gov.br |
| 11 | `resumo-sintese` | Resumo do Tutor: Maceió, síntese integrada da rede | `resumo-sintese-integrada.md` (gerado pelo montador) | base do gestor de Maceió |

- O requisito R1.1 dizia de 8 a 10. Ficam 11 porque entram todos os arquivos da pasta do Thiago, mais o resumo. Se
  preferir 10, sai a apresentação de 2015, que repete o PME completo.
- Saem os 10 `.md` das bases e o `.md` com o texto da lei.
- O pacote fica com cerca de 20 MB de PDF. Na tarefa de preparação, comprimo também os PMEs de Maceió e de Fortaleza
  se isso os reduzir sem perder leitura, com meta de no máximo 15 MB no total.
- Os PDFs entram com `git add -f`, porque o `.gitignore` ignora `*.pdf`.

### D2. Pacote e preparação dos PDFs

- `pacote.Material` ganha três campos: `fonte` (endereço de origem), `baixado_em` (data) e `nota` (por exemplo "cópia
  do Internet Archive").
- `origem` (caminho em `conhecimento/`) fica só para o resumo do Tutor.
- O montador ganha `preparar_pdf(origem, destino)`. Ele comprime as imagens quando o arquivo passa de 3 MB e depois
  confere duas coisas; se uma falhar, não grava:
  - pelo menos 80% das páginas com texto;
  - no máximo 5 MB.
- Os originais ficam fora do repositório: na pasta `pme-fontes/` e no scratchpad. O montador recebe a pasta de origem
  por argumento e nunca roda em produção.
- Os filtros de segurança do montador (CPF, saldo do PDDE, dado de aluno) também passam pelo texto dos PDFs.
  - Nomes de autoridades que estão nos documentos oficiais não barram. O filtro de nomes vale só para o que nós
    escrevemos: o resumo, a minuta e as conversas.
  - Se o filtro de CPF achar algo num PDF, o montador para e eu olho antes de seguir.

### D3. Conversas da coleção: 8 novas, sobre os PDFs

> **Revisto em 01/01, com o Thiago:** ficaram 4 (lei, PME de 2015, ICA, Fortaleza), pelo custo. Na Leitura imersiva
> com PDF aberto, o documento responde em vez do parceiro (que não vê o PDF), com teto de rodadas; chave
> `leitura_pelo_documento` / `leitura_max_rodadas` no `cota.json` do sistema. Detalhes na tarefa 6.

Cada conversa abre no Companheiro com o material da pergunta na aba ativa. É o mesmo roteiro do ensaio anterior
(`rodada.cjs`), com Claude Sonnet local ativo só durante as rodadas.

| Chave | Material aberto | Pergunta |
|---|---|---|
| `prazo` | Lei do PNE | Qual é o prazo para o município aprovar o novo PME, e o que a lei pede que o plano tenha? |
| `etapas-guia` | Guia do MEC | Pelo guia do MEC, quais são as etapas para elaborar o PME e quem deve participar da comissão? |
| `metas-alfabetizacao-2015` | PME de Maceió 2015–2025 | Quais metas do PME de 2015 tratavam de alfabetização e de aprendizagem, e com que prazos? |
| `o-que-mudou-2012` | Apresentação de 2015 | O que a revisão de 2015 mudou em relação ao PME de 2012? |
| `ica-maceio` | Criança Alfabetizada 2025 | Como Maceió aparece no indicador de 2025, comparada a Alagoas e à meta do estado? |
| `vaar-condicionalidades` | Cartilha do Fundeb | Quais condicionalidades do VAAR o novo PME precisa considerar? |
| `meta-fortaleza` | PME de Fortaleza | Como Fortaleza escreveu a meta de alfabetização? O que dá para aproveitar em Maceió? |
| `minuta-sjc` | Minuta de São José dos Campos | Como São José dos Campos organizou a minuta do novo ciclo? Que partes servem de modelo? |

- Medição antes: roda só a `prazo` e anota os tokens. Se passar de 15 mil tokens de entrada, paro e te mostro o
  custo estimado das outras 7.
- Teto do R2.3: US$ 1,00 registrado no total.
- Na revisão, confiro que cada resposta cita o documento (e a página, quando vier) e não traz nome de arquivo
  interno. Resposta fraca é refeita, como na spec anterior.
- As 4 conversas da minuta continuam como estão (achado 5).

### D4. Minuta: fontes separadas em "bases do Tutor" e "na coleção"

- A linha "Fontes:" de cada página vira duas linhas:
  - "Bases do Tutor: …", com os dados que vieram das bases do gestor (Saeb por níveis, escolas, financiamento);
  - "Na coleção: …", com os PDFs que sustentam o texto (lei, PME de 2015, guia, ICA, cartilha).
- Na página 5, a lista de escolas passa a apontar para "as bases do Tutor (pergunte ao Chat do gestor)".
- No "Comece aqui":
  - o passo 1 diz que a coleção é feita de documentos oficiais e de planos de outros municípios, e que a primeira aba
    é a lei do PNE;
  - um passo novo convida a subir os PDFs da própria secretaria na coleção.
- As mudanças vão nos `.md` e no `minuta-blocos.json`. Os ids dos blocos onde as 4 conversas da minuta estão presas
  não mudam.

### D5. Semeador: versão 2 troca o exemplo antigo

O `cenario.yaml` passa para `versao: 2`. Quando o registro de uma conta estiver numa versão menor, o semeador:

1. **Coleção:** se a coleção registrada existe, chama `begin_workspace_deletion`. Das conversas devolvidas:
   - as que estão no registro (as do exemplo) são apagadas do armazém de sessões e fechadas com
     `finish_session_deletion`;
   - as que o gestor abriu são fechadas na pendência com `finish_session_deletion`, sem apagar a sessão, e continuam
     na barra lateral como conversas comuns.
2. **Materiais:** apaga com `delete_material` só os materiais do registro. Material que o gestor subiu na coleção
   antiga fica na Biblioteca de materiais.
3. **Páginas:** troca as 10 páginas do exemplo só se nenhuma foi editada depois da semeadura (`updated_at` da página
   menor ou igual ao `atualizado_em` do registro, com 1 minuto de folga).
   - Se alguma foi editada, a minuta fica como está e o resultado avisa "minuta editada pela pessoa: mantida".
   - As 4 conversas da minuta saem junto com as páginas (threads e sessões) e entram de novo nas páginas novas.
   - Páginas que o gestor criou dentro da minuta sobem para a raiz antes da troca, para não serem apagadas junto.
4. **Registro:** limpa coleção, materiais, páginas trocadas e conversas correspondentes. Depois segue o caminho normal
   de criação, que já não duplica.
5. **Plano (sem `--aplicar`):** mostra "trocar versão 1 → 2" com as contagens do que sai e do que fica. Nada é
   apagado sem `--aplicar`.

### D6. Testes

- Os testes de `test_edutrilha_exemplos_semear.py` ganham:
  - troca de versão com coleção, materiais, páginas e conversas do exemplo;
  - conversa criada pelo gestor na coleção, que fica;
  - material subido pelo gestor, que fica;
  - página editada, que mantém a minuta;
  - segunda rodada, que não duplica.
- `test_edutrilha_exemplos_montar.py` ganha os testes de `preparar_pdf` (PDF pequeno gerado no teste: com texto
  passa; sem texto falha; grande é comprimido) e dos campos novos do `cenario.yaml`.
- Nada de teste pesado: os PDFs reais não entram nos testes.

### D7. Ensaio, deploy e produção

- **Ensaio local:** rodar a versão 2 na conta de demonstração, que está na versão 1, e conferir na tela e por
  script:
  - 11 abas, a primeira é a lei;
  - 8 conversas da coleção e 4 da minuta;
  - "Fontes:" em duas linhas;
  - uma conversa criada à mão antes da troca, que continua na barra lateral.
- **Fechamento:** um commit com os arquivos da spec e um deploy só, no fim, com as mesmas etiqueta de rollback e cópia
  do volume de sempre.
- **Produção:** com o seu ok, rodo sem `--aplicar` para ver o plano e depois com `--aplicar`, na mesma conta.

## Fora do escopo

- Murici e outras redes.
- Resposta com número de página garantido: depende de o Companheiro indicar a página. Se ele não indicar, fica como
  está.
- Leitura de PDF escaneado (OCR).

## Perguntas

1. **Onze materiais:** ficam os 11 ou sai a apresentação de 2015? Proposta: ficam os 11.
2. **A apresentação de 2015:** de onde veio, para eu anotar a origem? Se você não lembrar, fica "SEMED Maceió, 2015,
   arquivo recebido da secretaria".
