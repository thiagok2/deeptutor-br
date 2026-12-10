# Implementation Plan: ficha do professor

> Status em 10/12/2026: **rascunho para aprovação**. Nada foi alterado no código.
> **Progresso 10/12/2026:** consulta, cache, reserva e modelos prontos e testados, inclusive contra o banco de desenvolvimento (20 professores com turma, todos com escola e rede). Falta: máscara de dados pessoais, tela e uso pelas outras frentes. Para produção: aplicar `views_tutor_leitura.sql` e configurar `EDUTRILHA_DATABASE_URL` com o papel `tutor_app`.
> - Depende de uma resposta do lado do EduTrilha (Pergunta 1): a API existe ou será criada? Enquanto isso, tudo é feito com uma fonte falsa de teste.

## Overview

Primeiro o **formato e a trava de privacidade** (a parte arriscada), depois a
busca e a cópia, depois o uso pelas outras frentes. A trava vem antes de
qualquer dado real: nenhum dado do EduTrilha entra no Tutor sem a
classificação e o teste de vazamento prontos.

## Tasks

- [ ] 0. Preparação
  - [ ] 0.1 Branch `custom/ficha-do-professor`; testes de partida
  - [ ] 0.2 Achar o ponto onde o contexto do professor é montado para o modelo (a ligação única no upstream)
  - [x] 0.3 Ver os dados reais no banco do EduTrilha (somente leitura; estrutura e contagens) e ajustar o contrato — feito em 10/12/2026, ver design §3
    - O MCP `edutrilha-db` já existe no workspace (`mcp/edutrilha-db.sh`, `.mcp.json`), mas só carrega depois de reiniciar o Claude Code e aprovar o servidor do projeto
  - [ ] 0.3b Decidir com o EduTrilha: formação (campo novo ou `cargo`/`especialidade`/`tags`), ligação habilidade ↔ faixa, estações só da rodada atual ou histórico
  - [ ] 0.4 Enviar o contrato do design §3 à equipe do EduTrilha e anotar a resposta (Perguntas 2 a 4; a API será criada pelo EduTrilha)

- [ ] 1. Formato e privacidade
  - [ ] 1.1 `modelo.py`: classes da ficha com a classificação `ia` por campo (padrão `false`) e a versão do formato
  - [ ] 1.2 `para_ia.py`: contexto da ficha para o modelo; lê só o arquivo da ficha
  - [ ] 1.3 `mascara.py`: tabela de pseudônimos (variantes de nome, limite de palavra, mais longos primeiro, homônimos, CPF/e-mail/telefone), troca e volta
  - [ ] 1.4 Ponto único: achar o último passo antes da chamada ao modelo (camada de LLM) e ligar a máscara ali; registrar a ligação
  - [ ] 1.5 Verificação de saída: aborta o envio e registra (sem gravar o dado) se sobrar nome, CPF ou e-mail
  - [ ] 1.6 Testes de réplicas: acento, caixa, abreviação, `Ana`/`Mariana`, dois alunos `Maria`, nome em URL e em nome de arquivo, anexo, histórico antigo, resumo e título; campo novo entra como "não"; arquivo `alunos/` nunca é aberto por `para_ia`

- [ ] 2. Busca e cópia
  - [ ] 2.1 `fonte.py`: interface `FonteDaFicha` e `FonteApi` (HTTP, conta de serviço, tempo limite); fonte falsa para testes
  - [ ] 2.2 `guarda.py`: JSON por professor, escrita atômica, permissão privada, fresca por 7 dias, reutilizada mesmo mais velha, tolerância de 30 dias com falha
  - [ ] 2.3 Ligação no login sem esperar (`login.sign_in`); falha do EduTrilha não afeta a entrada
  - [ ] 2.4 Testes: cópia nova, cópia velha com busca em segundo plano, EduTrilha fora do ar, sem cópia, formato desconhecido

- [ ] 3. Uso
  - [ ] 3.1 `GET /api/edutrilha/ficha` (própria conta) e atualização forçada para o admin
  - [ ] 3.2 Cota: `escola_de(conta)` para o gestor escolar (libera a tarefa 5.3 da cota)
  - [ ] 3.3 Home guiada: trocar `obterEstacoes` pelos dados da API, mantendo o fallback genérico
  - [ ] 3.4 Tutor: bloco curto no contexto via `para_ia`, pela ligação única; registrar no `como-estender-o-fork.md`

- [ ] 4. Tela e privacidade
  - [ ] 4.1 "O que o Edu sabe sobre você" na página de perfil
  - [ ] 4.2 Troca do identificador pelo nome só na tela (Req. 3.7 e 3.9); aviso informativo e aviso de homônimo
  - [ ] 4.3 Apagar a ficha 30 dias depois de desativar a conta

- [ ] 5. Conferência e publicação
  - [ ] 5.1 Rodar tudo; ensaio com a API real do EduTrilha (ou a fonte falsa se ainda não existir)
  - [ ] 5.2 Publicar com confirmação do Thiago; conferir na nuvem com uma conta de professor

## Dependências

0 → 1 → 2 → 3 → 4 → 5. A cota **não espera** esta spec, exceto a visão do gestor escolar (3.2).
