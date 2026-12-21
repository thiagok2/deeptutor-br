# TODO da base do gestor (Alagoas)

Atualizado em 21/12/2026. Reúne o que falta na base de conhecimento do gestor e nos quatro parceiros (Maceió, Murici, Palmeira dos Índios e Estado).

**Ficam em outros lugares:**
- **Finanças públicas:** `TODO_FINANCAS.md`, nesta pasta, para ser delegado (itens F1 a F25).
- **Passo a passo de produção e ferramenta do Observatório:** `specs/20261220-1500-parceiros-gestor/tasks.md`.
- **Outras frentes do EduTrilha** (login, cota de uso, ficha do professor, telas do Observatório): no `tasks.md` de cada spec. Esta lista não as cobre.

**Prioridade:** receita ligada a desempenho vem primeiro. É um MVP só com dados públicos.

## 1. Decisões e leitura do Thiago

- [ ] Ler os textos que formam o argumento de venda: `financiamento/AL-guia-geral-do-dinheiro-da-educacao.md` e, de cada rede, `financiamento-retrospectiva-perspectivas`, `receita-por-desempenho` e `participacao-saeb-vaar`.
- [ ] Ler as quatro sínteses integradas (sobretudo a de Maceió), os `repasses-fnde` e os `infraestrutura-acessibilidade`.
- [ ] Decidir como apresentar a **queda provável do VAAR de Murici** (4,7 milhões em 2026 para 2,0 a 2,6 em 2027).
- [ ] Confirmar as 7 correspondências de bairro em `maceio/2704302-maceio-censo-bairros-vagas.md` (ex.: "Tabuleiro" → Tabuleiro do Martins).
- [ ] Aprovar ou pedir mudanças em `design.md`. Sem isso não se cria a tabela de achados (item 2).
- [ ] Decidir se o repositório `deeptutor-br` continua público.
- [ ] Decidir onde versionar `observatorio/` e `mcp/`, hoje fora do Git. Sugestão: um repositório privado.
- [ ] Decidir quem revisa a alma dos parceiros e o que vê cada conta: gestor com mais de uma rede, gestor de fora das quatro e conta sem vínculo (D3, D5, T1d e T1e).
- [ ] Dizer o que era "superset" (ponto em aberto desde o início).

## 2. Técnicas

**Próximos passos do Claude, nesta ordem:**

1. [x] Siope de 2019 a 2025, Fundeb da rede estadual, precatórios do Fundef e primeira resposta para "a vaga se paga?" (21/12/2026): arquivos `…-gastos-educacao.md`.
2. [x] Geradores de finanças para qualquer município de Alagoas (21/12/2026): `scripts/gerar_financas.py`, testado nos 102. Para outros Estados, ver "O que muda em outro Estado" em `TODO_FINANCAS.md`.
3. [ ] Levar as cargas de finanças para o banco de produção, se o aplicativo ou os parceiros forem consultá-lo. Hoje estão só no banco local.
   - Finanças no Observatório, para conferir os dados na tela: aprovado em 21/12/2026; andamento em `specs/20261221-1508-observatorio-financas/tasks.md`.

**Demais:**

- [ ] **Em janeiro de 2027:** tirar da base os avisos de prazo vencido (contestação do ICMS em 30/12 e saldo da merenda em 31/12/2026).
- [ ] Uma vez por semestre, ou antes de uma apresentação: conferir normas novas e refazer as simulações (F4 a F10 do TODO de finanças).
- [ ] Ferramenta de consulta ao banco do Observatório para os parceiros (F1 a F6 e I1 a I4 do `tasks.md` dos parceiros; não confundir com os F do TODO de finanças).
- [ ] Guardar as perguntas que o parceiro não souber responder, para melhorar a base (I2b).
- [ ] Tabela `observatorio.achado_destaque`, `regras.py` e `calcular.py`, depois de aprovado o `design.md`.
- [ ] Indicadores novos no dicionário e no catálogo do Observatório, se o aplicativo for mostrá-los.
- [ ] Revisar uma amostra maior dos blocos de escola, municipais e estaduais.
- [ ] Testar o roteiro "Novo desenvolvedor" (`README_DEV_BR.md`) em um computador limpo.

## 3. Perguntas de negócio sobre educação

Só a Secretaria ou o Inep respondem. Decisão de 21/12/2026: hoje não há contato próximo, então **nada aqui é urgente nem trava o MVP**. A base trata estes pontos como "em confirmação".

### Semed de Maceió
- [ ] As 6 escolas "a conferir" têm mesmo as salas declaradas no Censo? Decide se cabem no plano de tempo integral.
- [ ] Lista das unidades do Gigantinhos, para medir o efeito na creche.
- [ ] Mapa de escola por setor ou regional. Por ora usamos a Região Administrativa do IBGE.
- [ ] Participação no Saeb de 2025 por série e escola (tela do Simec).
- [ ] Mensagens já redigidas, a completar e enviar quando houver contato: `mensagens-semed-maceio.md` e `pedido-de-dados-semed-maceio.md`.

### Secretaria de Murici
- [ ] O que mudou entre 2023 e 2025 no Ideb, na alfabetização, na distorção, na educação profissional e na participação no Saeb? Perguntas prontas em `murici/2705507-murici-sintese-integrada.md`.
- [ ] As 4 escolas "a conferir" têm mesmo as salas declaradas?
- [ ] Como os diretores são escolhidos hoje? Em 2021 o município declarou indicação; conta no VAAR e no ICMS.

### Secretaria de Palmeira dos Índios
- [ ] Por que o tempo integral dos anos iniciais caiu de 32,8% (2023) para 4,5% (2024)?
- [ ] Conferir o Ideb 8,3 da Escola Municipal Professora Vera Lúcia Gama Moura (a segunda maior nota é 6,7).
- [ ] Como os diretores são escolhidos hoje? Também declarou indicação em 2021.

### Seduc de Alagoas
- [ ] O que são as 19 unidades sem matrícula no Censo de 2025?
- [ ] O que explica a alta da educação profissional, de 5.552 para 41.507 matrículas?
- [ ] Por que as matrículas dos anos finais caíram 30%? Foram para os municípios?
- [ ] As 4 escolas "a conferir" têm mesmo as salas declaradas?

## 4. Buscar na internet

- [ ] Resultado do Saveal por município.
- [ ] Demanda por creche: lista de espera ou levantamento publicado pelas redes.
- [ ] Projeções do Inep por município e corte oficial de "adequado" do PNE. Não encontrados em 21/12/2026; buscar de novo em fevereiro de 2027.
- [ ] Lei do PME de Maceió: a prefeitura declarou ao IBGE a **Lei 6.493/2015**; falta conferir no Diário Oficial e obter o texto completo.
- [ ] Tabela de Ideb da meta 7 do PEE de Alagoas (anexo da Lei 7.795/2016).
- [ ] Novo PEE de Alagoas: ver se já há projeto na Assembleia.
- [ ] Lista do Gigantinhos, se houver publicação da prefeitura.
- [ ] Planos municipais de outras capitais, para ampliar `comum/pme-repertorio-de-metas.md` (opcional).

## 5. Testes no DeepTutor rodando

O Claude roda no ambiente local a cada mudança da base (`specs/20261220-1500-parceiros-gestor/rodar_perguntas.py`).

- [ ] Erro conhecido: ao listar receita nova de Palmeira em 2027, o parceiro inclui vagas abertas em 2027, que só rendem em 2028.
- [x] Corrigidos e testados em 21/12/2026: 100 vagas de creche, crianças fora da creche em Murici, Ideb de Palmeira e ações que rendem em mais de uma receita.
- [ ] Depois de cada mudança na base, repetir as perguntas do assunto alterado.
- [ ] **No final do desenvolvimento:** Thiago conversa com os quatro parceiros e confere as respostas, uma vez, antes da produção.

## 6. Produção

Nada foi feito lá. Cada passo só com o ok do Thiago; ordem e comandos na seção "Checklist de produção" do `tasks.md` dos parceiros.

- [ ] Publicar código e `.md`, indexar as cinco bases e criar os quatro parceiros (P1 a P5).
- [ ] Definir o modelo gpt-4.1-mini nos parceiros: essa configuração não vai pelo Git.
- [ ] Códigos IBGE das redes e permissões de leitura no banco (P6, T1c2b, T1c3 e T2).
- [ ] Confirmar que nenhum parceiro alcança a internet (T3).
- [ ] Rodar uma amostra das perguntas-teste (P7).

## Feito (resumo)

- Receita realizada de 2019 a 2025, receita por desempenho, repasses do FNDE, participação no Saeb e VAAR oficial.
- Retrospectiva e perspectivas de financiamento por rede; base separada de regras de financiamento, com `BR-` e `AL-` no nome.
- Gestão, IPTU e desigualdade; PNE 2026–2036; cobertura de creche e pré-escola pela idade.
- Infraestrutura, acessibilidade e espaço para tempo integral.
- Como a rede gasta (Siope), Fundeb do Estado e precatórios, com base estruturada no banco.
- 82 perguntas-teste e quatro parceiros no ambiente local, com gpt-4.1-mini.
