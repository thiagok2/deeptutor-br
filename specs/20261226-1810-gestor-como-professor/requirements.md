# Requisitos: gestores usam o modo professor com as turmas que alcançam

Status: aprovado pelo Thiago em 26/12/2026, com as quatro respostas abaixo.

Continua [acesso por perfil](../20261223-0859-acesso-por-perfil/requirements.md) (D1–D3) e
[ver como pessoa](../20261223-1021-ver-como-pessoa/requirements.md).

## Pedido (Thiago, 26/12/2026)

"Quero consolidar como está e estender: na prática, um gestor de rede poderia também testar o perfil professor e,
no caso dele, acessar qualquer turma, usando a nossa lógica (selecionar turma, selecionar estação), com um reset
para voltar à raiz." Depois: "o gestor da rede, que está no topo… até mesmo um gestor de escola também deveria
acessar os parceiros do professor, selecionando turmas da sua escola."

## Como está hoje (avaliação de 26/12)

O que já funciona:
- **Login:** o gestor recebe o parceiro da sua rede (pelo código IBGE da rede municipal ou pela UF da rede estadual).
  Sem parceiro próprio, recebe o de Alagoas (D1). Os especialistas atribuídos pelo administrador são mantidos.
- **Turno:** o servidor decide o parceiro e descarta o que vier do navegador. O gestor vai ao parceiro da rede. O
  docente vai ao especialista da turma e do componente.
- **Seletor de parceiros:** fica escondido para professor e gestor (`home-guiada`). O administrador continua livre.
- **Modo professor (D2):** só vale para o gestor com turmas na própria Ficha. O servidor confere isso.

Pontos fracos encontrados:
- **F1. Especialista atribuído à mão.** Professor e gestor só recebem Matemática/Português se o administrador atribuir
  o parceiro à conta. Professor novo fica sem especialista e cai no chat comum, sem aviso.
- **F2. Banco fora do ar no login prende o gestor em Alagoas** até o próximo login.
- **F3. Gestor com mais de uma rede** vai sempre à primeira, sem poder trocar (T1d, em aberto).
- **F4. Gestor escolar vai ao parceiro da rede.** O parceiro próprio dele continua pendente.
- **F5. O modo professor quase nunca aparece para o gestor.** Ele só aparece para quem tem turma própria.
- **F6. O modo fica gravado no navegador** e passa para a próxima conta no mesmo computador. O servidor confere, mas
  pode confundir (sobretudo no "ver como").

## O que os dados mostram (banco local, cópia de produção, 26/12)

- Vínculo do **gestor da rede**: tem `rede_id`, sem escola (4 contas, Maceió).
- Vínculo do **gestor escolar**: tem `escola_id` e `rede_id` (18 contas, até 4 por escola).
- **Turma** tem `escola_id`; **escola** tem `rede_id`. Maceió tem 158 escolas, mas só 7 com turma no EduTrilha
  (14 turmas, 5º e 9º ano, todas com estações).

## Ideia central: o alcance da conta

Uma regra só, no servidor, responde a pergunta "quais turmas esta conta alcança?":

| Perfil | Turmas que alcança |
|---|---|
| Docente | as turmas em que dá aula (como hoje) |
| Gestor escolar | as turmas da(s) escola(s) do vínculo |
| Gestor da rede | as turmas de todas as escolas da rede do vínculo |

Tudo o que hoje usa "as turmas da Ficha" passa a usar o alcance: a lista de turmas, a conferência da seleção, o bloco
da turma enviado ao modelo e a escolha do especialista. Um perfil novo no futuro só ganha uma linha nessa tabela.

## Requisitos

- **R1. Modo professor para todo gestor.** Gestor da rede e gestor escolar veem a troca "Como gestor / Como professor"
  sempre que alcançam ao menos uma turma. O servidor confere o perfil e o alcance, nunca só o navegador.
- **R2. Escolher escola, turma e estação.** No modo professor, o gestor escolhe a escola (só as escolas com turma no
  EduTrilha; o passo some quando há uma só escola), depois a turma e a estação. Daí em diante o chat é o do docente:
  o bloco da turma vai ao modelo e o especialista sai da turma e do componente.
- **R3. Fora do alcance, nada.** Turma de outra escola ou rede não aparece e é recusada pelo servidor, mesmo pedida
  direto pelo endereço ou pela API.
- **R4. Voltar à raiz.** Um botão "Voltar ao início" limpa escola, turma e estação e volta ao modo gestor, com o
  parceiro da rede. Trocar só a estação ou só a turma continua como hoje.
- **R5. Especialista sem atribuição à mão (F1).** No login, toda conta com alcance (docente e gestores) recebe os
  especialistas do mapa (`contexto/mapa_parceiros.json`). Como o seletor fica escondido e o servidor escolhe o
  especialista pela turma, isso não abre nada além do que a turma pede. Vale também para o docente comum.
- **R6. Mesmas regras do docente.** Aluno identificado por código para o modelo e por nome só na tela; nada de dado
  protegido. A cota do professor vale no modo professor. O turno guarda só os ids da seleção.
- **R7. Registro.** Cada turma consultada por um gestor fica registrada no log de auditoria do servidor (quem, qual turma,
  quando).
- **R8. "Ver como" continua funcionando.** O administrador vendo como um gestor faz o mesmo caminho, com o alcance
  daquele gestor.
- **R9. Consolidar antes de mexer.** Testes que fixam o comportamento atual: parceiro do gestor por IBGE/UF, padrão
  Alagoas, docente sem parceiro do gestor, destino do turno vindo do servidor e modo professor conferido no servidor.
- **R10. Modo por conta (F6).** A escolha "Como professor" fica guardada por conta, não só no navegador.

- **R11. Administrador "como gestor da rede", em tela separada.** O administrador continua com tudo como está hoje. Em
  paralelo, uma tela própria (aberta só quando ele quiser) deixa escolher a rede, sem precisar de um gestor com conta
  naquela rede, e passa a usar o papel de gestor daquela rede: home do gestor, "Como professor" com escola → turma →
  estação, e o parceiro de normas da rede (R12). "Voltar à minha tela" encerra e devolve tudo como antes. O "ver como
  pessoa" continua igual.
- **R12. Parceiro de normas da rede.** Um especialista em educação e nas normas do Conselho da rede (ex.: coordenação
  pedagógica de Maceió), ligado à rede, não à escola ou turma. Professor e gestor daquela rede (e o administrador como
  gestor dela) abrem por um link "Normas e regras da rede", que inicia uma conversa já com esse parceiro. O servidor
  confere que é o parceiro da rede da pessoa. Nesta rodada, estrutura e testes com um parceiro de exemplo; o de Maceió
  entra quando houver o material.
- **R13. Papéis num lugar só.** Quem é a pessoa na tela (professor, gestor escolar, gestor da rede, administrador,
  administrador como gestor) e o que ela pode (home, modo professor, turmas, parceiros) é decidido numa função do
  servidor e lido por um hook na tela. O professor nunca vê troca de modo nem tela de gestor. Os parceiros (da rede,
  especialista, de normas) vêm de um catálogo: parceiro novo desse tipo é uma linha, sem código.

## Fora do escopo (decidir depois)

- F2 (refazer a concessão quando o banco volta, sem novo login).
- F3 (escolher entre as redes do gestor).
- F4 (parceiro próprio do gestor escolar no modo gestor).
- Tela para consultar o registro do R7.

## Respostas do Thiago (26/12/2026)

1. "Voltar ao início" volta ao modo gestor (R4).
2. O gestor escolar entra nesta rodada, com as turmas da própria escola (R1, R2).
3. O especialista sem atribuição à mão vale para todos, inclusive o docente comum (R5).
4. O registro fica só no log de auditoria do servidor, sem tela (R7).
5. O administrador escolhe a rede numa tela separada e usa o papel de gestor dela; o superadmin fica com todos os
   recursos, sem alteração (R11).
6. Haverá um parceiro de normas da rede (Conselho Municipal), para professor e gestor da rede, aberto por um link que
   inicia o chat com ele; no fluxo do administrador, o da rede escolhida (R12).
7. Antes de implementar, papéis e parceiros consolidados e componentizados, código limpo (R13).
