# Fale com a equipe: design

**Status: aprovado em 02/01/2027.** Requisitos: [requirements.md](requirements.md).

## A tabela `tutor.mensagens`
Uma linha por mensagem, com a resposta junto (uma resposta por mensagem, D2).

| Coluna | Conteúdo |
|---|---|
| `id` | número |
| `conta`, `nome`, `perfil` | quem escreveu, como estava no envio |
| `rede_id`, `rede_nome`, `escola_nome` | de onde é, como estava no envio |
| `tipo` | `ERRO`, `SUGESTAO`, `ELOGIO`, `OUTRO` |
| `texto` | até 2.000 letras |
| `tela`, `versao` | caminho da tela, sem o que vem depois de "?" e versão do EduTrilha |
| `criada_em` | data e hora |
| `resposta`, `respondida_em`, `respondida_por` | a resposta do administrador |
| `resposta_lida_em` | quando a pessoa viu a resposta; corrigir a resposta volta a avisar |
| `arquivada_em` | preenchida quando arquivada |

- **A situação não é gravada**, para não se contradizer: arquivada se houver `arquivada_em`; respondida se houver
  `resposta`; senão, nova. Desarquivar volta sozinho à situação certa.
- Nome, rede e escola ficam copiados: se a pessoa mudar de escola, a mensagem antiga continua correta.
- O Tutor (`tutor_app`) pode ler, incluir e alterar; não pode apagar.

## Servidor: `deeptutor/edutrilha/mensagens/`
`repositorio.py` (SQL), `api.py` (rotas) e o prefixo `/api/edutrilha/mensagens` em `server.json`.

| Rota | Quem | Faz |
|---|---|---|
| `POST /` | professor e gestor | grava; recusa texto vazio, longo demais ou a 11ª mensagem do dia |
| `GET /minhas` | a própria pessoa | mensagens e respostas, e quantas respostas não foram lidas |
| `GET /aviso` | todos | só o número do botão (para o administrador, quantas esperam resposta) |
| `POST /minhas/lidas` | a própria pessoa | marca as respostas como lidas |
| `GET /` | administrador | lista, da mais nova para a mais antiga, com filtros, 30 por vez |
| `PUT /{id}/resposta` | administrador | responde ou corrige |
| `PUT /{id}/arquivo` | administrador | arquiva ou desarquiva |

- Pessoa, perfil, rede e escola vêm do servidor, nunca do navegador.
- Aluno recebe recusa. Administrador em "ver como" também não envia nem marca como lida.
- Banco fora: a rota responde "indisponível" e a tela mantém o texto. Nada do texto vai para o log.

## Telas: `web/features/edutrilha/mensagens/`
- **Botão flutuante** logo acima do de novidades, na borda direita; no celular, ao lado dele, na barra do alto. Mostra o
  número de respostas não lidas. Para o administrador, o botão leva à lista e mostra quantas esperam resposta.
- **Modal** com as abas "Escrever" e "Minhas mensagens". Havendo resposta nova, abre direto na segunda.
- **Lista do administrador** em `/mensagens`: no computador, lista à esquerda e a mensagem à direita; no celular, uma de
  cada vez. Protegida como as outras telas dele.
- **Painel do administrador:** quadro "Mensagens" com quantas esperam resposta, que abre a lista.
- O aviso é lido ao abrir o Tutor, ao trocar de tela (no máximo uma vez por minuto) e ao voltar para a janela.

## Arquivos do DeepTutor que mudam
`AppShell.tsx` (uma linha) e `server.json` (o prefixo). Os dois entram na tabela de `como-estender-o-fork.md`.

## Como será conferido
- **Servidor:** cada um só vê as suas; só o administrador lista, responde e arquiva; aluno e "ver como" não enviam;
  limites de tamanho e por dia; ordem; situação calculada; corrigir a resposta volta a avisar; banco fora.
- **Telas:** enviar, falhar sem perder o texto, aviso que aparece e some, responder, arquivar e filtrar.
- **Ponta a ponta** no banco local, com a conta de teste, no computador e no celular.
