# Tarefas: parceiros gestores de Alagoas e consulta ao Observatório

> Só começam depois da aprovação de `requirements.md` e `design.md`. Marcar `[x]` ao concluir, com a data.

## Feito
- [x] 20/12: só conta com perfil de gestor (escola ou secretaria) vê os parceiros; internet desligada por ora.
- [x] 20/12: arquivos organizados por diretório (`comum`, `maceio`, `murici`, `palmeira`, `alagoas`) com `bases.yaml`; referências de caminho atualizadas.

## Fase 0: decisões e verificações
- [ ] D1. Aprovar o número de bases (uma por recorte + comum, ou uma só).
- [x] D2a. Nome: "Parceiro do Gestor · Maceió" (e Murici, Palmeira dos Índios, Alagoas).
- [ ] D2b. Forma de tratamento ("você" ou "o senhor/a senhora").
- [ ] D3. Quem revisa a alma de gestão.
- [ ] T1. Verificar no código como a `BaseTool` obtém o parceiro chamador e como o roteamento por papel esconde estes parceiros do professor. Resultado em `design.md`.
- [ ] T1b. Descobrir onde está o vínculo do gestor com a rede (conta ou ficha do EduTrilha) e escrever o de/para perfil+rede → parceiro.
- [ ] T3. Confirmar em **produção** que nenhum parceiro (professor e gestor) tem `web_search`, `web_fetch`, `load_tools` com MCP ou ferramenta que alcance a internet; conferir também os parceiros criados só pela tela.
- [x] D4. Internet: **sem uso, por ora** (20/12/2026).
- [ ] D5. Decidir o que a conta sem vínculo vê.
- [ ] T2. Pedir ao responsável pelo banco o usuário só leitura, só `observatorio`, e testar a conexão do servidor do Tutor (sem registrar credencial no repositório).

## Fase 1: alma e parceiros (sem banco)
- [ ] A1. Fechar a alma: núcleo comum + parágrafo por parceiro (`alma-tutor-gestor.md`).
- [ ] A2. Montar as bases por recorte (script de publicação que achata nomes).
- [ ] A3. Criar os quatro parceiros por script (mesmas rotas da tela) e documentar o caminho manual.
- [ ] A4. Indicar o parceiro de destino em cada uma das 85 perguntas-teste e rodar no DeepTutor (rodada 1, só base).

## Fase 2: ferramenta `observatorio`
- [ ] F1. `escopo.py` e testes (falha fechada).
- [ ] F2. `consultas.py`: as sete consultas nomeadas, com limite de linhas e prazo.
- [ ] F3. `definicoes.py` e `avisos.py` a partir do dicionário e da síntese.
- [ ] F4. `ferramenta.py` + registro em `deeptutor/tools/builtin/__init__.py` + teste de sync.
- [ ] F5. Atualizar `specs/docs/como-estender-o-fork.md`.
- [ ] F6. Rastro de consultas (log estruturado).

## Fase 3: integração e teste
- [ ] I1. Ligar a ferramenta aos quatro parceiros (campo `builtin_tools`).
- [ ] I2b. Guardar as perguntas que o parceiro responder "não encontrei" (pergunta, parceiro, data) para melhorar a base.
- [ ] I2. Acrescentar a regra "base primeiro, banco depois" à alma.
- [ ] I3. Perguntas novas: fora da base (exercitam o banco) e de escopo errado (exercitam a recusa).
- [ ] I4. Rodada 2 das perguntas-teste e registrar erros por tipo (base, banco, alma).

## Fase 4: operação
- [ ] O1. Procedimento de atualização: quando a base é regenerada, republicar; quando o banco muda de indicador, atualizar `definicoes.py`.
- [ ] O2. Definir o que fazer com as consultas mais pedidas (virar achado na base?).
