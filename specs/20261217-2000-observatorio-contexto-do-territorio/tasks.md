# Tasks

Requisitos v2 aprovados em 18/12/2026. Design e tasks seguem o combinado.

- [x] 1. **Configuração das seções** (`app/observatorio/contexto_abas.py`: seções por aba com padrões de nome, avisos do R8 e destaque do gasto por aluno) e teste contra o dicionário: todo indicador cai em alguma seção. _R1, R7, R8._
- [x] 2. **API de contexto** para município e UF por aba: `GET /api/observatorio/v1/contexto/municipios/{ibge}?aba=&etapa=&rede=` e `/contexto/ufs/{sigla}`. Série por ano, estado, Brasil, descrição do dicionário e `sem_dado`. Respostas do Maceió: financiamento 15 KB, demografia 78 KB, rede 15 KB, resultados 13 KB. Testes em `tests/test_observatorio_contexto.py` (8, rodam com `OBSERVATORIO_TESTE_URL`). _R2, R3, R4._
- [ ] 3. **Navegação por abas** em `Explorar` (a atual vira Resultados), com endereço por aba e atalhos de seção. _R1, R6._
- [ ] 4. **Aba Financiamento**, com o componente de gasto por aluno. _R1 a R6, R8, R9._
- [ ] 5. **Aba Demografia.** _R1 a R6, R8._
- [ ] 6. **Aba Rede e profissionais**, com seletor de etapa e rede e tempo integral. _R1 a R6, R8._
- [ ] 7. **Conferir no celular com dados de produção**, depois publicar (deploy do sis2tea). Só com confirmação. _R6._
- [ ] 8. **2ª entrega:** alfabetização e distorção idade-série dentro de Resultados. _R1._
- [ ] 9. **Ajustes depois de ver as telas** e então o gerador do `.md` a partir da mesma configuração. _R7._

## Situação em 19/12/2026 (conferida no código)
As tarefas 3 a 6 já estão no código do frontend (rotas `rede`, `demografia` e `financiamento` do município e da UF, página `Contexto.tsx`, commits 30bc974 a 539bbec) e as caixas acima não tinham sido marcadas. Falta o usuário conferir nas telas (tarefa 7) e o que sobrou das tarefas 8 e 9.
- [x] 10. **Salário e vínculos (RAIS)** na aba Rede e profissionais, seção `salarios` (aviso curto, texto completo no (i), unidade "R$ por mês" fora do gráfico em índice). A despesa em saúde saiu do Financiamento e ficou só na base (decisão de 18/12). Testes do backend e do frontend passam; falta publicar (dicionário em produção com a unidade nova e deploy do sis2tea).

## Achados da API
- **Gasto por aluno do Brasil e das UFs:** resolvido na spec 1700 (18/12). Na página do município, a referência do estado e do Brasil é `gasto_aluno_municipios_*` (municípios somados, nunca média); a linha `gasto_aluno_tesouro_*` do estado é a rede estadual e só aparece na página do estado.
- **Valor corrigido:** cada indicador em dinheiro traz `corrigido` (R$ de 2025) na resposta; a tela alterna.
- **Vínculo dos docentes** só existe para a rede municipal; o seletor de rede trata isso.
