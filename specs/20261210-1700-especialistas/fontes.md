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
