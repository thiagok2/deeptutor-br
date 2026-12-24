# Tasks: fontes rastreáveis (piloto: parceiro de Maceió)

> Requisitos e design aprovados em 24/12/2026. Cada tarefa cita os requisitos (R) e as propriedades (P) que cobre.

## Base
- [x] 1. `links-oficiais.yaml`: lista curta de endereços oficiais (Ideb, Saeb, Censo Escolar, Fundeb/VAAR no FNDE,
      Siconfi, leis do Fundeb, PNE), cada um conferido com resposta 200; partir dos endereços que já estão na base (D6, R1.3)
- [x] 2. Conferir uma amostra dos links do Observatório (10 escolas, 3 municípios, 1 comparação) e registrar o
      resultado no fim deste arquivo (risco do design)
- [x] 3. `prompt-de-leitura.md`: o roteiro da leitura crítica, com o formato da anotação, o que esconder, quando
      linkar, a regra de economia de links e os alertas (R1, D7)

## Gerador
- [x] 4. `gerar_fontes.py`: esconder, regras fixas INEP/IBGE, `links_extra`, `fontes_oficiais`, "Como ler" separado,
      JSON por arquivo, `indice.json`, `alertas.md`, data pelo `git log` (R2.1–R2.3, R2.5, D5)
- [x] 5. `--situacao` e anotação velha pelo sha256, com aviso no JSON (R2.6, R5.1)
- [x] 6. Testes Python com dois `.md` de exemplo: P2, P3, P4, P5, P7, situação e anotação velha; e P1 sobre
      `publicar_bases.py` (nenhum `*.anotacao.yaml` na saída)

## Leitura crítica (IA)
- [x] 7. Primeiro lote: 3 arquivos variados (`2704302-maceio-escolas-municipais.md`, `AL-metodologia-fontes-e-limites.md`,
      `BR-vaar-regras.md`); gerar as páginas e **parar para o Thiago ver** antes de seguir
      — feito em 24/12; Thiago viu: a "meta do Inep" de 2025 é meta calculada pelo EduTrilha, corrigido nos .md
      de Maceió, no AL-metodologia e nos geradores `agregados_rede.py` e `escrever_escolas_maceio.py` (falta
      republicar as bases; outros municípios e `rankings_estado.py`/`escolas_estado.py` não foram mexidos)
- [x] 8. Restante de `maceio/` (21 arquivos) — 24/12
- [x] 9. `comum/`, `financiamento/` e a ficha de Maceió com os 3 `AL-municipios-*.md` (14 arquivos) — 24/12;
      37 páginas geradas sem aviso, 57 alertas em `alertas.md`
- [ ] 10. Revisar `alertas.md` com o Thiago (os números não são corrigidos nesta spec, R1.4)

## Tutor
- [x] 11. Rota `/fontes/[arquivo]`: título, origem, aviso de anotação velha, corpo com `MarkdownRenderer`, data,
      `noindex`, layout simples e impressão; testes Vitest (R2.2–R2.4, R4, D3, D4)
      — rota conferida à mão (login, 200, noindex, 404) e `tests/edutrilha-fontes-pagina.spec.tsx` (24/12)
- [x] 12. `fonteDaResposta` + `AssistantResponse`: nomes do índice viram link para `/fontes/<nome>` em nova aba, os
      outros ficam texto; testes Vitest (R3, P6) — `pedacosDaFonte`, testes em `edutrilha-fonte-da-resposta.spec.ts` (24/12)

## Fechamento
- [x] 13. README da pasta da spec: como reler um arquivo com a IA, rodar `--situacao` e regerar (R5.2)
- [ ] 14. Conferência local: pergunta real ao parceiro de Maceió, clicar na fonte, conferir a página e a impressão
- [ ] 15. Commit, push e deploy, só com ok

## Registro

**Tarefa 1 (24/12):** 21 endereços em `links-oficiais.yaml`, 20 com resposta 200. O guia do Fundeb 2026–2027 deu 429
(limite de pedidos do gov.br) e entrou porque já está na base. O Siope saiu do endereço antigo (404) para
`/fnde/pt-br/assuntos/sistemas/siope`.

**Tarefa 2 (24/12):** amostra do Observatório toda com resposta 200 e título certo: 10 escolas de Maceió (o título traz o
nome da escola), município (`/municipio/2704302`, `/demografia`, `/financiamento`), 3 comparações
(`/comparar/2704302/<outro>`) e `/uf/27/plano-municipal`. Código de escola inexistente responde 404 ("Escola não
encontrada"), então o 200 não é página genérica.
Achado para o gerador: em `maceio/` só `2704302-maceio-escolas-municipais.md` cita escolas com "(INEP nnnnnnnn)"
(171 vezes, sem link hoje); a ficha de Maceió já traz "[página da escola](...)" em cada escola e é mantida como está.
