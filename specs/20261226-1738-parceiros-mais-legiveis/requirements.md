# Requisitos: parceiros mais fáceis de achar e de entender

Status: aprovado pelo Thiago em 26/12/2026, com as respostas abaixo.

## Problema

Há 25 parceiros e a maioria se chama "Parceiro do Gestor · <município>". No menu lateral, os nomes são cortados
depois de "Parceir…" e todas as bolinhas mostram "P". No seletor de parceiros do chat, todas as linhas começam
com o mesmo texto. Não dá para distinguir um parceiro do outro sem abrir.

Na listagem de parceiros:
- o status "Interrompido" parece erro, mas só quer dizer que o parceiro não está carregado no servidor (o chat o liga
  sozinho);
- a descrição se repete em quase todos os cards ("Evidências da rede municipal de X para a secretaria de educação, na
  ordem do Panorama da rede").

Um parceiro carregado ocupa memória no servidor até alguém clicar em Parar ou até o servidor reiniciar.

## Pedido (Thiago, 26/12/2026)

Usar nome curto ou sigla no lugar da parte genérica, com a inicial do município na bolinha e uma dica com o nome completo.
Tirar a repetição também do seletor. Trocar "Interrompido" por algo como "Disponível", "Desligado" ou "Ativo" (quando há
uma conversa aberta). Perguntou se dá para desligar. Aprovou as três propostas. Cuidado: menu e seletor são do core do
DeepTutor.

## Requisitos

- **R1. Nome curto em uma regra só.** Quando o nome tem a forma "<prefixo> · <nome próprio>", as telas compactas mostram
  só o nome próprio ("Traipu", "Alagoas"). Os nomes sem "·" (Língua Portuguesa 9º ano, Matemática 9º ano) ficam como estão.
  A regra fica em um arquivo nosso, novo, e as telas do core só chamam esse arquivo. O nome salvo do parceiro não muda.
- **R2. Bolinha com a inicial do nome curto.** Parceiro sem emoji nem imagem mostra as duas primeiras letras do nome curto
  ("Tr", "Pi", "Ma"). Para "São José da Tapera" e "São Sebastião", que começam igual, aparece a inicial de cada palavra
  principal ("SJ", "SS"). Emoji e imagem continuam com prioridade.
- **R3. Menu lateral.** No menu lateral aparecem o nome curto e a bolinha do R2. Ao passar o mouse, aparece uma dica com o nome
  completo. O leitor de tela lê o nome completo.
- **R4. Seletor de parceiros do chat.** No seletor, o título de cada linha é o nome curto. Os parceiros do gestor ficam juntos
  sob um título "Gestor da rede", e os do professor sob "Professor". A descrição da linha continua, sem o trecho repetido do
  R6. A busca continua achando pelo nome completo e pelo nome curto.
- **R5. Status que não assusta.** Na listagem e na página do parceiro:
  - carregado → **"Ativo"** (ponto verde + texto);
  - não carregado → **"Disponível"** (ponto cinza + texto). O chat funciona normalmente.
  - **"Desligado"** só quando o parceiro não pode responder: se isso não existir hoje, essa palavra não é usada.
  No card da listagem há um botão pequeno **Parar/Iniciar**, com dica, que faz o mesmo que o botão da página do parceiro.
  Clicar nele não abre o parceiro.
  O texto "Interrompido" do chat (resposta cancelada) não muda: a troca é feita na tela de parceiros, não na tradução comum.
- **R6. Listagem em dois blocos.** A listagem de parceiros tem dois blocos: **"Professor"** (cards como hoje) e
  **"Gestor da rede"**. No segundo bloco, os cards são menores: nome curto, bolinha, status e uma linha curta ("Rede municipal ·
  AL", "Rede estadual · AL"). O texto completo continua na página do parceiro. A descrição salva de cada parceiro é revisada
  pela tela, sem script, para não repetir o título.
- **R7. Desligar sozinho quando parado.** Um parceiro sem canal externo é descarregado depois de 30 minutos sem mensagem.
  O tempo pode ser mudado por configuração, e 0 desliga esse recurso. A conversa seguinte o carrega de novo, sem o usuário
  perceber. Parceiro com canal externo não é descarregado. O botão Parar/Iniciar continua como está. Assim, "Ativo" passa a
  querer dizer, na prática, que alguém conversou com ele há pouco.
- **R8. Mexer pouco no core.** As mudanças em arquivos do DeepTutor ficam pequenas e marcadas, para a próxima sincronização
  com o original ser fácil. Pontos tocados: `PartnerRoster`, `PartnerAvatar`, o seletor de parceiros do chat,
  `partners/page.tsx`, `partners/[partnerId]/page.tsx` e o gerenciador de parceiros (R7).
- **R9. Conferência local.** Testes existentes do web e do backend passam, e há um teste novo para a regra do nome curto
  (R1, R2) e para o descarregamento (R7). Antes de publicar, conferir na tela local: menu, seletor, listagem e uma conversa
  com parceiro "Disponível".

- **R10. Ajustes depois da 1ª conferência (Thiago, 26/12).** Menu lateral com itens mais largos, nome em até duas linhas
  e duas fileiras de parceiros. Seletor de parceiros da conversa mais largo, com nome curto, blocos e busca, pensando em
  centenas de parceiros.

## Fora do escopo

- Mudar o nome salvo dos parceiros.
- Grupos de parceiros: o recurso de grupo do DeepTutor serve para conversa conjunta, não para pasta.
- Produção: depois, com ok.
- Canais externos (WhatsApp etc.): depois de explorar outras features. Agora o foco é parceiros, bases e almas, um de cada vez.

## Respostas (Thiago, 26/12/2026)

1. "Ativo / Disponível": ok.
2. 30 minutos: ok.
3. Pediu um botão de desligar na listagem (entrou no R5).
