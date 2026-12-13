# Pendências de interface (anotadas nos testes do especialista)

Lista de ajustes visuais e de texto vistos nos testes de 12/12/2026. Ficam para a rodada de design; nada aqui bloqueia o especialista.

| # | Onde | O que | Estado |
|---|---|---|---|
| 1 | Chat do parceiro | Coluna de mensagens e campo de digitação estreitos (`max-w-2xl`) | **Feito**: passou para `max-w-4xl` em `web/components/partners/PartnerChat.tsx` |
| 2 | Painel lateral do chat principal | Abria sozinho a cada consulta ao parceiro e duplicava a resposta | **Feito**: só abre por clique, em `web/components/chat/home/SessionViewerPanel.tsx` |
| 3 | Barra lateral, faixa de parceiros | Nome do parceiro cortado ("Parceir…") e avatar pequeno (32 px, item de 46 px) | A fazer. Componente `web/components/sidebar/PartnerRoster.tsx`, estilo `web/features/ui-layout/modern/modern.css` (`.dt-partner-roster-item`). A faixa foi pensada para muitos parceiros; para o professor serão poucos |
| 4 | Topo da barra lateral | "Espaço de trabalho geral" é tradução literal de "General workspace" | A decidir o nome. Texto em `web/locales/pt/app.json` (chave `General workspace`) |
| 5 | Chat principal | Com parceiro selecionado, reescreve a pergunta, pesquisa na web e perde dados do professor | A decidir na spec: com parceiro, só repassar a mensagem |
| 6 | Chat do parceiro | Sem botão **Nova conversa** visível; só o comando `/new` ou arquivar | A fazer |
| 7 | Chat do parceiro | Apareceram em inglês "Done" (cabeçalho da resposta) e "Type a message..." (campo). As duas chaves existem em português em `web/locales/pt/app.json` ("Concluído", "Digite uma mensagem...") e em `web/overlays/pt-BR.json`. O parceiro está com `language: pt` | Investigar: recarregar a página e ver se persiste; se sim, ver qual idioma o chat do parceiro usa para os textos da tela |

Os itens 1 e 2 alteram arquivos que vêm do projeto original (DeepTutor): conferir no sync com o upstream.
