# Tarefas: os municípios do estado como ponto de partida

Status (26/12/2026): malha em produção e commits feitos; faltam push e deploy.

1. [x] Backend: `municipios_do_estado.py` e rota `GET /ufs/{sigla}/municipios`, com a média do Brasil por etapa e edição.
2. [x] Carga: `contexto/ibge_malha.py` (staging + observatorio) rodada no banco local; no `rodar_tudo.sh`.
3. [x] Backend: `malha.py` e rota `GET /ufs/{sigla}/malha`.
4. [x] Backend: `test_observatorio_municipios_do_estado.py` (AL, SP, 404, régua do Brasil, malha): 4 passam.
5. [x] Frontend: tipos, chaves, fontes, rota da página; `MunicipiosDoEstado.tsx`, `MapaDosMunicipios.tsx`, `contasDosMunicipios.ts`.
6. [x] Frontend: no Início da UF, só a chamada; na página, o mapa do estado acima do mapa de calor.
7. [x] Testes: `MunicipiosDoEstado.test.tsx` (contas, página, mapa, chamada, axe) e caso da UF em `InicioDoLugar.test.tsx`.
8. [x] Verificação: lint sem aviso nos arquivos novos, build ok, invariantes passam. No Observatório, 1 falha que não é desta
   spec: `ComprasPedagogicas.test.tsx` (arquivo novo de outro trabalho) importa `../testes/largura`.
9. [ ] Conferir à mão: /observatorio/uf/AL e /observatorio/uf/AL/municipios, MG e SP, em 360px e no desktop.
10. [x] Produção (26/12, com ok): só `observatorio.malha_do_municipio` (a staging não vai), copiada do local numa transação
    (`fontes/envio_producao_20261226/malha_do_municipio.sql.gz`), SELECT para `tutor_app`; 5.570 linhas e hash iguais ao local.
11. [x] Commits: a página, as cores e a chamada entraram nos commits de outra sessão (backend 4c44233, frontend c7ac9db); o
    mapa do estado e a legenda única em backend 4ddc26d e frontend ac7c589, só com as linhas desta spec.
12. [ ] Push da branch `feat/entrada-pelo-tutor` (leva também os commits da outra sessão) e deploy do sis2tea.
