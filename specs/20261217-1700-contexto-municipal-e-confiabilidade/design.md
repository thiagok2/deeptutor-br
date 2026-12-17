# Desenho: confiabilidade do Ideb e contexto do município

## Caminho do dado
```
fonte pública -> arquivo baixado (fora do git) -> staging.<fonte>_* (amplo) -> observatorio.* (escolhido, com ano e fonte)
```
Só a segunda seta carrega; a terceira é uma consulta SQL, que pode ser refeita sem baixar de novo.

## Scripts
Em `sis2tea-backend/scripts/observatorio/contexto/`, um por fonte, todos com `DESTINO=<url>` como os atuais.

| Arquivo | Faz |
|---|---|
| `comum.py` | baixar (com cópia local e conferência de tamanho), ler zip/xlsx/csv, gravar lote |
| `fontes.py` | endereço, ano e data de cada arquivo, num lugar só |
| `inep_escola.py` | rendimento, HAD, IED, ATU, DSU |
| `inep_municipio.py` | Sinopse (vínculo), níveis do Saeb, questionário do secretário |
| `fnde.py` | Portaria do VAAR e SIOPE |
| `tesouro.py` | Siconfi |
| `mds.py` | Bolsa Família, CadÚnico, BPC |
| `ibge.py` | Censo 2022 e PIB |
| `publicar.sql` | monta o `observatorio` a partir do `staging` |

## Como gravar no staging
- Cada carga apaga e regrava **só o próprio recorte** (fonte + ano), numa transação: rodar de novo não duplica.
- Colunas fixas em toda tabela: `fonte`, `tabela_origem`, `ano_referencia`, `carregado_em`.
- Tabela larga (nomes originais) quando a fonte é um arquivo de colunas estáveis (Inep, MDS).
- Tabela longa (`codigo`, `variavel`, `recorte`, `valor`, `situacao`) quando são muitos recortes (IBGE, Siconfi, SIOPE).
- `situacao`: `ok`, `suprimido`, `sem_dado`. Valor só existe quando `ok`; nunca zero no lugar de vazio.
- Nada de `staging` já existente é alterado. Os scripts só criam e gravam tabelas com os cinco prefixos.

## Tabelas no observatorio
Uma tabela por fonte, para cada uma poder ser recarregada sozinha e cada linha dizer de onde veio.

| Tabela | Chave | Conteúdo |
|---|---|---|
| `rendimento_da_instituicao` | código Inep, ano | aprovação, reprovação e abandono por etapa (Brasil no ano mais recente, AL nos anteriores) |
| `indicadores_de_contexto_da_instituicao` | código Inep, ano | HAD, IED, ATU, DSU |
| `contexto_municipio` | código IBGE, ano, indicador | gasto, programas sociais, IBGE, vínculo, VAAR |
| `saeb_do_municipio` | código IBGE, ano, rede, série, componente | média e percentual de alunos por nível (2021 e 2025) |
| `rede_municipio` | código IBGE, ano, pergunta | respostas do secretário |
| `dicionario` | indicador | nome simples, unidade, fonte, como se calcula, cuidado de leitura |

As tabelas de escola são gravadas pelo próprio script da fonte; o `staging` guarda o detalhe (todas as séries) de AL.

O dicionário sai também como `conhecimento/dicionario.md`.

## Volume (estimativa, a medir a cada carga; banco inteiro abaixo de 10 GB)
| Fonte | O que se guarda | Estimativa |
|---|---|---|
| Indicadores do Inep por escola | `staging` só AL; `observatorio` Brasil, uma linha por escola e ano | 100 MB |
| Siconfi | só educação (com subfunções), saúde, assistência e total | 150 MB |
| IBGE | cerca de 200 variáveis escolhidas, não as tabelas inteiras | 150 MB |
| MDS | dezembro de cada ano, colunas escolhidas | 20 MB |
| Saeb (níveis), SIOPE, VAAR, secretário | tudo o que foi escolhido | 80 MB |

Cada carga informa o tamanho das tabelas. As estimativas não são teto: o recorte é revisto se o banco chegar perto de 10 GB.

## Contas próprias
- **Gasto por aluno**, em três campos: SIOPE (fundamental, como publicado) e Siconfi DCA anexo I-E, função 12, sem
  intraorçamentárias, liquidada e empenhada, ÷ matrículas da rede municipal no Censo do mesmo ano. Sem matrícula ou sem
  declaração: vazio.
- **Sinal de valor estranho:** gasto por aluno abaixo da metade ou acima do dobro da mediana da UF. Sinaliza, não apaga.
- **Programas sociais:** foto de dezembro de cada ano (ou o último mês), em número e em % da população. Média de meses
  fica fora, para não misturar mudança de regra do programa.

## Fontes que pedem cuidado
- **VAAR:** PDF de 138 páginas; lido com `pypdf`. A carga falha se não vierem 5.569 municípios e 27 UFs.
  A Portaria não cita a edição do Saeb. O ciclo 2027 usa o Saeb 2025, conferido pelos dados: entre os 155 municípios que
  não atingiram os 80%, 13% ficaram sem Ideb municipal dos anos iniciais em 2025, contra 0,08% dos demais.
- **Siconfi:** uma chamada por município e ano (cerca de 39 mil para 2019 a 2025). Roda em segundo plano, com pausa de
  1 s (umas 15 horas), guardando o recorte de cada resposta para continuar de onde parou. A demora é o número de
  chamadas, não o volume. Antes do Brasil, testar o arquivo anual consolidado do Tesouro (FINBRA).
- **SIOPE:** filtro por município não funciona; baixar a UF inteira.
- **QEdu:** recusa acesso automático; não é usado.

## Ordem e ambiente
Alagoas primeiro, para conferir; depois o Brasil. Tudo no banco local. Produção só com confirmação.
Dependências novas (`openpyxl`, `pypdf`) ficam num `requirements.txt` da pasta; Dockerfile e deploy não mudam.

## Testes
Só das contas e das leituras que podem errar em silêncio: parser do VAAR, supressão vira vazio, gasto por aluno,
repetir a carga sem duplicar.
