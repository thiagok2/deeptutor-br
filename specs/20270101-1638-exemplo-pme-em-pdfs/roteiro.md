# Roteiro do Thiago: conferir a coleção de PDFs e os títulos

Vale para as specs 20270101-1638 (exemplo do PME em PDFs) e 20270101-2353 (títulos e termos da leitura). No local:
secretaria demo (CPF e senha 11144477735), em http://localhost:8036. Na produção, depois do deploy: a conta de gestor
da rede de Maceió. Tempo total: uns 15 minutos.

## 1. A coleção

- **Fazer:** Painel > Leitura imersiva > "Novo PME de Maceió: fundamentação".
- **Conferir:**
  - 11 materiais: 10 PDFs oficiais e o "Resumo do Tutor: Maceió, síntese integrada da rede";
  - o primeiro é a "Lei 15.388/2026 (PNE) no Diário Oficial, com as metas";
  - os PDFs abrem com as páginas de verdade (lei, guia do MEC, PME de Maceió de 2015, Fortaleza e outros);
  - o painel ao lado se chama "Tutor de leitura", sem "Companion" nem "companheiro".

## 2. As conversas prontas

- **Fazer:** na barra lateral, abaixo da coleção, abrir "Metas de aprendizagem do novo PNE no ensino fundamental".
- **Conferir:**
  - são 4 conversas na coleção: metas do PNE, alfabetização no PME de 2015, Maceió no ICA 2025 e a meta de Fortaleza;
  - cada resposta cita a página de onde tirou o dado, por exemplo [p.3];
  - nenhuma lista mostra "New conversation".

## 3. Uma pergunta sua sobre um PDF

- **Fazer:** abrir o PME de Fortaleza e perguntar, por exemplo, "Como Fortaleza organizou o monitoramento do plano?".
- **Conferir:**
  - a resposta vem do PDF aberto, com página ([p.N]), e não das bases do Tutor;
  - a sugestão na caixa de pergunta ("→ Tab para completar") está em português.

## 4. O título pelo objetivo

- **Fazer:** continuar a mesma conversa até a 3ª pergunta. Depois, voltar à lista da coleção (ou recarregar).
- **Conferir:**
  - a conversa ganha um título que diz o objetivo, como "Monitoramento do PME de Fortaleza";
  - se você renomear a conversa à mão, o seu título fica, mesmo depois de mais perguntas.

## 5. A minuta

- **Fazer:** Escrita com IA > "Comece aqui: o cenário do novo PME".
- **Conferir:**
  - o passo 2 aponta a conversa das metas de aprendizagem do PNE;
  - os passos falam em "Tutor de leitura";
  - em cada página da minuta, as fontes aparecem em duas linhas: "Bases do Tutor: …" e "Na coleção: …".

## 6. O custo (chave no `cota.json` do sistema)

- A leitura pelo documento gasta cerca de 2,5 vezes mais cota do que ir pelo parceiro.
- Se pesar, `"leitura_pelo_documento": false` volta ao parceiro sem deploy. `"leitura_max_rodadas"` (padrão 2) ajusta
  o teto.
