# Desenho: histórico da escola pelo Censo

- `app/observatorio/historico.py`: pesos (único lugar), cálculo por ano e índice. Sem informação em algum item, o ano fica sem índice; banda larga de escola sem internet conta como "não tem".
- `GET /instituicoes/{inep}` ganha `historico` (`primeiro_ano_do_indice`, `pesos`, `anos`); nulo com um só Censo.
- Frontend: `paginas/HistoricoDaEscola.tsx` (linhas de alunos, professores, turmas e equipe; bolhas do índice; grade item × ano), antes da ficha do Censo.
- Índice começa em 2012. Equipe não docente só de 2019 em diante.
- `app/observatorio/referencias.py`: município e média dos municípios do estado. Ideb e aprovação: número oficial do município e média simples deles. Censo: média das escolas do município e média dessas médias. Resposta em `referencias`.
- Sem referência ainda: perfil dos estudantes, matrículas por série e aparelhos da ficha.
