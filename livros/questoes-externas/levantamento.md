# Levantamento de itens públicos (spec 20261228-1400, tarefa 5)

Consulta feita em 28/12/2026, por pesquisa na web nesta sessão (sem custo de API). Foco nos descritores que mais faltam
(MT 9º: D3 D4 D5 D8 D11 D12 D17 D18 D19 D25 D26 D27 D34 D35; MT 5º: D15 D16 D19 D25).

Nenhum item foi copiado para o banco. A decisão de cada fonte é do Thiago (tarefa 6).

## Resumo das propostas

| # | Fonte | Itens | Licença | Proposta |
| --- | --- | --- | --- | --- |
| 1 | Itens da Prova Brasil/Saeb do site do INEP, MT 9º (compilação em PDF) | 36, com código `IT_` | CC BY-ND 3.0 (rodapé do portal do INEP; texto exato a confirmar) | **Usar com ressalva:** só os itens sem figura, copiados sem mudança, com crédito; os com figura, só referência |
| 2 | Documentos oficiais do INEP (matrizes, escalas, documentos de referência) | nenhum item | CC BY-ND 3.0 | **Só referência** (já usados nas bases) |
| 3 | Prova São Paulo 2019, MT 9º (SME-SP), com itens marcados "Item Saeb" | não conferido | não conferida | **Conferir antes** (pode repetir itens do INEP) |
| 4 | Caderno Prova Brasil 2013 (Secretaria da Educação da Bahia) | não conferido | não conferida | **Conferir antes** |
| 5 | Saveal (Alagoas) | nenhum item público achado | — | **Descartar por ora**; pedir à Seduc/AL se quiser |
| 6 | Simulados e apostilas de sites e secretarias (PEBSP, apostilas, material do Pará "adaptado do INEP") | vários | sem licença, não oficiais | **Descartar** |

## 1. Itens da Prova Brasil/Saeb do site do INEP, MT 9º

- **Arquivo:** `SAEB_matrizes_matematica_9ano.pdf`, hospedado pelo Instituto Ayrton Senna
  (https://institutoayrtonsenna.org.br/app/uploads/2023/09/SAEB_matrizes_matematica_9ano.pdf), 20 páginas, modificado em
  25/09/2023. Cabeçalho de cada página: "SITE_INEP_PROVA BRASIL - SAEB_MT_9ºANO". No fim, a matriz de referência da
  8ª série (D1 a D37).
- **O que é:** compilação de 36 itens divulgados pelo INEP, cada um com o código oficial (`IT_005267` a `IT_044170`).
  **Sem gabarito e sem descritor por item.** Há uma nota de quem montou ("Melhorar o desenho da alternativa C"), ou seja,
  é uma cópia feita por terceiros, não a publicação original.
- **Licença:** o portal do INEP declara no rodapé: "Todo o conteúdo deste site está publicado sob a licença Creative
  Commons Atribuição-SemDerivações 3.0 Não Adaptada" (https://creativecommons.org/licenses/by-nd/3.0/deed.pt_BR). Lido por
  um resumo da página; **confirmar o texto exato** no site antes de publicar.
  - CC BY-ND permite copiar e distribuir com crédito, **sem modificar**. O item pode ir para o livro como está, com
    "Fonte: INEP, Prova Brasil/Saeb, item IT_xxxxxx". Nossa resolução (nota pedagógica) fica separada, como comentário.
  - Redesenhar a figura em SVG é modificar (obra derivada) e pode errar a figura. Por isso a proposta exclui os itens com
    figura, que ficam só como referência de estilo.
- **Não está no banco:** nenhum dos itens conferidos aparece entre as sementes do EduTrilha.
- **Antes de usar:** achar a publicação original no site do INEP (para citar a URL oficial em vez da cópia), e cada item
  passa pela resolução cega e pelo juiz, que também definem o gabarito e confirmam o descritor.

### Itens que caem nos descritores vazios de MT 9º

| Descritor | Item | Assunto | Figura | Proposta |
| --- | --- | --- | --- | --- |
| D3 | IT_029654 | terceiro ângulo de um triângulo retângulo com ângulo de 68° | não precisa | usar |
| D11 | IT_029667 | mesa redonda de 1 m de raio e prato de 30 cm de diâmetro | não precisa | usar |
| D18 | IT_023548 | valor de (−3)² − 3² | não | usar |
| D19 | IT_036299 | parcelas iguais de uma compra (naturais) | não | usar |
| D25 | IT_025570 | 0,74 + 0,5 − 1,5 | não | usar |
| D26 | IT_043535 | altura máxima do 2º andar (7,80 − 3,88) | não | usar |
| D26 | IT_042450 | sementes por área (1 kg a cada 16 m²) | não | usar (conferir a alternativa A, mal extraída) |
| D27 | IT_037263 | fio com medida dada por expressão com radicais | não | usar (conferir a expressão, mal extraída) |
| D34 | IT_023008 | sistema que traduz a conta de João e Pedro | não | usar (conferir os sistemas, mal extraídos) |
| D5 | IT_022500 | ampliar um triângulo 3 vezes: lados e ângulos | sim | só referência |
| D5 | IT_043469 | árvore de Natal com dimensões duas vezes menores | sim | só referência |
| D8 | IT_006826 | ângulo interno do hexágono regular | sim | só referência |
| D12 | IT_005444 | perímetro de etiqueta de lados iguais | sim | só referência |
| D17 | IT_021334 | 11/4 na reta numérica | sim | só referência |
| D35 | IT_028248 | duas retas no plano e o sistema | sim | só referência |

D4 não tem item na compilação. Os 9 itens marcados "usar" dão 1 a 2 questões nos descritores vazios; o resto continua sendo
escrito por nós.

### Os outros 21 itens (descritores que já têm questão)

D1: IT_022151 · D2: IT_044170 · D6: IT_023980 · D9 ou D1: IT_021182 · D10: IT_026669 · D13: IT_033358 ·
D14: IT_023100 · D15: IT_016808 · D16: IT_005267 · D20: IT_026707 · D22: IT_005286, IT_025279 · D23: IT_005361 ·
D24: IT_043744 · D28: IT_007823 · D30: IT_025521 · D31: IT_028301 · D32: IT_021185 · D33: IT_033779 ·
D36: IT_006875 · D37: IT_029707. A classificação é minha; o juiz confirma se forem usados.

## 2. Documentos oficiais do INEP

- Matriz de referência de Matemática do Saeb (página do INEP:
  https://www.gov.br/inep/pt-br/centrais-de-conteudo/acervo-linha-editorial/publicacoes-institucionais/avaliacoes-e-exames-da-educacao-basica/matriz-de-referencia-de-matematica-saeb;
  PDF: https://download.inep.gov.br/educacao_basica/saeb/matriz-de-referencia-de-matematica_2001.pdf).
- Saeb, documentos de referência, versão preliminar
  (https://download.inep.gov.br/publicacoes/institucionais/avaliacoes_e_exames_da_educacao_basica/saeb_documentos_referencia_versao_preliminar.pdf).
- Escala de proficiência Saeb 2025 (https://download.inep.gov.br/saeb/escala_de_proficiencias_saeb_2025.pdf).
- Não trazem itens de prova. Servem de referência (as bases já usam as matrizes e as escalas).
- O livreto "PDE/Prova Brasil 2008: matrizes de referência, tópicos e descritores", com itens comentados, é citado em
  trabalhos acadêmicos, mas não achei o PDF oficial nesta rodada.

## 3. Prova São Paulo 2019, MT 9º

- https://educacao.sme.prefeitura.sp.gov.br/wp-content/uploads/2025/08/2019_MT_9ano.pdf (Secretaria Municipal de
  Educação de São Paulo). Segundo a busca, tem questões marcadas "Item Saeb". Não abri o arquivo nem vi a licença.
- Proposta: conferir só se a fonte 1 não bastar; os itens marcados "Item Saeb" podem ser os mesmos do INEP.

## 4. Caderno Prova Brasil 2013 (Bahia)

- https://www.educacao.ba.gov.br/sites/default/files/private/midiateca/documentos/2016/cadernoprovabrasil2013.pdf.
  Não aberto. Pode ter itens comentados do 5º ano, úteis para MT 5º (D15, D16, D19, D25). Licença não conferida.

## 5. Saveal (Alagoas)

- Não achei revista pedagógica, boletim com itens nem banco de itens público do Saveal. Os resultados foram trabalhos
  acadêmicos sobre o sistema (RECIMA21 2025; tese na UFRGS, 2021; Colóquio Alagoano de Educação Matemática sobre o
  Saveal 2024) e notícias da edição de 2026.
- Proposta: descartar por ora. Se houver interesse, pedir à Seduc/AL os cadernos ou as revistas com itens divulgados, com
  a autorização de uso.

## 6. Simulados e apostilas

- PEBSP (simulados do 5º e 9º ano por descritor), apostilas de sites, material da Seduc/PA com questão "adaptada do
  simulado do INEP". Sem licença clara e sem origem oficial confirmada. Proposta: descartar.

## Decisões pedidas (tarefa 6)

1. Fonte 1: usar os 9 itens sem figura (copiados sem mudança, com crédito ao INEP) e deixar os 6 com figura só como
   referência?
2. Fontes 3 e 4: conferir agora ou só se faltar?
3. Saveal: descartar por ora?

## Decisões (Thiago, 28/12/2026: "siga suas propostas")

1. Fonte 1: usar os 9 itens sem figura, copiados sem mudança, com crédito ao INEP. Os 6 com figura ficam só como referência.
2. Fontes 3 e 4: conferir só se faltar.
3. Saveal: descartado por ora.
