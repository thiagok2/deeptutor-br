# Tarefas: parceiros gestores de Alagoas e consulta ao Observatório

> Só começam depois da aprovação de `requirements.md` e `design.md`. Marcar `[x]` ao concluir, com a data.

## Feito
- [x] 20/12: só conta com perfil de gestor (escola ou secretaria) vê os parceiros; internet desligada por ora.
- [x] 20/12: arquivos organizados por diretório (`comum`, `maceio`, `murici`, `palmeira`, `alagoas`) com `bases.yaml`; referências de caminho atualizadas.

## Fase 0: decisões e verificações
- [x] D1. Bases: uma por recorte + comum (recomendação aprovada, 20/12/2026; `bases.yaml`).
- [x] D2a. Nome: "Parceiro do Gestor · Maceió" (e Murici, Palmeira dos Índios, Alagoas).
- [x] D2b. Tratamento: "você", tom respeitoso e direto (20/12/2026).
- [ ] D3. Quem revisa a alma de gestão.
- [x] T1. A `BaseTool` obtém o parceiro por `get_partner_turn_context()` (20/12/2026). Resultado em `design.md` §2a.
- [x] T1b. Vínculo do gestor: `identidade.vinculos_escola` + `identidade.redes` (20/12/2026); a ficha atual não traz o `GESTOR_REDE`. Resultado em `design.md` §2a.
- [x] T1c. Consulta `gestor_redes` implementada por nós, direto nas tabelas (`deeptutor/edutrilha/gestor/`, 7 testes), 20/12/2026. Sem visões e sem pedido à equipe.
- [x] T1c2a. `dados_redes.sql` executado no banco **local** (20/12/2026): Maceió com código IBGE; redes de Murici e Palmeira criadas; segunda execução não altera nada. Com isso, os 4 tipos de gestor do banco local chegam ao parceiro certo.
- [ ] T1c2b. Executar `dados_redes.sql` em **produção** (só com confirmação do Thiago; conferir antes se as redes já existem lá).
- [ ] T1c3. Confirmar em produção que o papel de leitura do Tutor tem `SELECT` em `identidade` (pedido 16).
- [ ] T1d. Decidir: gestor com vínculos em mais de uma rede vê todos os parceiros indicados (proposta) ou um só.
- [ ] T1e. Decidir o que a conta de gestor de rede fora das quatro vê (mensagem de acesso não habilitado, proposta).
- [ ] T3. Confirmar em **produção** que nenhum parceiro (professor e gestor) tem `web_search`, `web_fetch`, `load_tools` com MCP ou ferramenta que alcance a internet; conferir também os parceiros criados só pela tela.
- [x] D4. Internet: **sem uso, por ora** (20/12/2026).
- [ ] D5. Decidir o que a conta sem vínculo vê.
- [ ] T2. Pedir ao responsável pelo banco o usuário só leitura, só `observatorio`, e testar a conexão do servidor do Tutor (sem registrar credencial no repositório).

## Fase 1: alma e parceiros (sem banco)
- [x] A1. Almas dos quatro parceiros montadas (núcleo + escopo) em `almas/` (20/12/2026). Falta a revisão (D3).
- [x] A2. `publicar_bases.py` monta `build/gestor/<parceiro>/` (pasta plana, índice por parceiro, extras do manifesto, erro se nome repetir com conteúdo diferente). Rodado em 20/12/2026: Maceió 15 arquivos, Murici 15, Palmeira 15, Alagoas 19.
- [x] A3. `criar_parceiros.py` (plano por padrão; `--executar` cria base, espera indexar e cria o parceiro; pula o que existe; sem internet; token só por variável de ambiente). Testado contra servidor simulado; falta rodar num servidor real. Caminho manual no cabeçalho do script.
- [ ] A3b. **Repetir em produção** (decisão de 20/12/2026): a criação dos parceiros no ambiente local não vale para o servidor de produção. Lá, rodar `criar_parceiros.py --executar --url <produção>` com o token do administrador de produção (só com confirmação explícita), depois T1c2b (códigos IBGE das redes), T1c3 (leitura de `identidade` pelo `tutor_app`) e T3 (conferir que nenhum parceiro tem internet).
- [ ] A4. Indicar o parceiro de destino em cada uma das 85 perguntas-teste e rodar no DeepTutor (rodada 1, só base).

## Fase 2: ferramenta `observatorio`
- [ ] F1. `escopo.py` e testes (falha fechada).
- [ ] F2. `consultas.py`: as sete consultas nomeadas, com limite de linhas e prazo.
- [ ] F3. `definicoes.py` e `avisos.py` a partir do dicionário e da síntese.
- [ ] F4. `ferramenta.py` + registro em `deeptutor/tools/builtin/__init__.py` + teste de sync.
- [ ] F5. Atualizar `specs/docs/como-estender-o-fork.md`.
- [ ] F6. Rastro de consultas (log estruturado).

## Fase 3: integração e teste
- [x] I0. Liberação dos parceiros no login (`conceder_parceiros_do_gestor`, junto do modelo, para o próximo login não apagar) e rota direta do gestor ao parceiro (equivalente a `ligacao.py` para `GESTOR_*`).
- [ ] I1. Ligar a ferramenta aos quatro parceiros (campo `builtin_tools`).
- [ ] I2b. Guardar as perguntas que o parceiro responder "não encontrei" (pergunta, parceiro, data) para melhorar a base.
- [ ] I2. Acrescentar a regra "base primeiro, banco depois" à alma.
- [ ] I3. Perguntas novas: fora da base (exercitam o banco) e de escopo errado (exercitam a recusa).
- [ ] I4. Rodada 2 das perguntas-teste e registrar erros por tipo (base, banco, alma).

## Fase 4: operação
- [ ] O1. Procedimento de atualização: quando a base é regenerada, republicar; quando o banco muda de indicador, atualizar `definicoes.py`.
- [ ] O2. Definir o que fazer com as consultas mais pedidas (virar achado na base?).
