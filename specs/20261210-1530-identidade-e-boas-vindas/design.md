# Design Document: identidade, boas-vindas e escola do professor

> Versão 1 (10/12/2026), rascunho para aprovação. Nada foi alterado no código.

## 1. Visão geral

Tudo é **front do fork** (módulos em `web/features/edutrilha/`) lendo duas
fontes: o status de login (já existe: `display_name`, `perfil`) e a **Ficha**
(escola, rede, turmas, etapa, estações). Sem a Ficha, cada peça cai para o
comportamento de hoje. Só o item da tela de usuários precisa de rota nova no servidor.

```
 status de login ──► nome, perfil ─┐
 Ficha (JSON)    ──► escola, rede, turmas, estações ─┤
                                                      ├─► Cabecalho_Identidade (header)
                                                      ├─► Saudacao (turma sorteada + conteúdo)
                                                      └─► rodapé (link + tooltip)
 Ficha (todas as contas) ─► /api/edutrilha/usuarios (paginada, busca) ─► tela de usuários do admin
```

## 2. Onde mora cada coisa

| Peça | Local | Tipo | Custo no sync |
|---|---|---|---|
| Cabecalho_Identidade | `web/features/edutrilha/identidade/CabecalhoIdentidade.tsx` + uma linha no cabeçalho da conversa/Home | módulo do fork + ligação | baixo, com teste |
| Hook de dados | `web/features/edutrilha/identidade/useIdentidade.ts` (status + Ficha, com queda graciosa) | módulo do fork | nenhum |
| Saudação | `web/features/edutrilha/boas-vindas/` (montagem, sorteio, banco de conteúdos) | módulo do fork | nenhum |
| Rodapé | componente do fork no rodapé atual; textos em `web/overlays/pt-BR.json` | fork + overlay | nenhum |
| Lista de usuários | `deeptutor/edutrilha/usuarios.py` (rota nova, manifesto) + `web/features/edutrilha/usuarios/` | módulo do fork | nenhum |
| Ligação na tela de usuários do upstream | uma linha | ligação | baixo, com teste |

## 3. Cabeçalho sutil

```
 ◂ Chat / Resposta à dúvida …                       Maria Silva · Docente · EMEF José de Alencar ▾
```

- Texto pequeno, cor de apoio (`--muted-foreground`), alinhado à direita, fora do menu lateral.
- Em tela estreita some a escola; em tela muito estreita, só as iniciais num círculo.
- Menu ao clicar: "Sair" e a nota "Dados da integração com o EduTrilha" (Req. 1.5).
- Perfil por extenso vem de uma tabela de rótulos no overlay.

## 4. Saudação com turma e sugestão

**Fonte da sugestão (sem modelo):** um **banco de conteúdos por etapa** em
arquivo (`boas-vindas/conteudos.ts`), montado a partir das **estações e
habilidades** do EduTrilha (a Ficha traz a etapa da turma e a estação). O
sorteio é determinístico por visita (semente = id do professor + data), para
não mudar a cada renderização; "Outra ideia" gira a semente.

Exemplo: *"Olá, Maria. Que tal trabalhar **frações equivalentes** com o **5º ano B**
(anos iniciais)?"* — botões: **Planejar aula** · **Criar 5 exercícios** · **Outra ideia**.

- O botão preenche o compositor com turma, etapa e conteúdo; o envio é do professor (nada é enviado sozinho).
- Sem Ficha ou sem turmas: "Olá, Maria" + atalhos gerais de hoje.
- Só entram nome da turma, etapa e conteúdo. Nada de estudante (Req. 2.7).

## 5. Rodapé e entrada única

- Link "EduTrilha" à direita do rodapé, com tooltip (lista em overlay, editável).
- **Entrada única:** pedido ao EduTrilha de uma rota de **troca de código de uso único** (o Tutor pede um código curto, abre `edutrilha.com.br/entrar?codigo=…`, o EduTrilha troca por sessão). Enquanto não existir, link comum. O Tutor **nunca guarda a senha**.

## 6. Tela de usuários do admin

Rota nova `GET /api/edutrilha/usuarios?q=&escola=&rede=&pagina=&por_pagina=`:

- Junta as contas vinculadas com a Ficha em cache (escola e rede). Contas sem ficha entram com "—".
- Paginação e filtros **no servidor**; resposta traz `total`, `pagina`, `por_pagina` e as linhas (nome, função, escola, rede).
- Permissão no servidor: admin e gestor de rede veem tudo; gestor escolar só a própria escola; os demais, 403.
- A tela mostra o aviso "Dados da integração com o EduTrilha" e os filtros de escola e rede (listas vindas da própria rota, também paginadas por busca).
- A tela de usuários do upstream recebe só uma ligação (coluna/aba), ou a tela nova da equipe passa a ser o caminho principal, a decidir na aprovação.

## 7. Evolução e riscos

| Risco | Tratamento |
|---|---|
| Ficha indisponível | cada peça degrada para o atual; nunca erro |
| Escola/rede não vêm no contrato do EduTrilha | pedir à equipe os campos `escola.nome` e `rede.nome` na view `tutor_leitura` (spec da Ficha) |
| Sugestão de conteúdo fraca | banco editável por arquivo; começar com poucas estações e crescer |
| Dado de estudante vazar na tela | testes que falham se um campo de estudante aparecer nas respostas |
| Entrada única não existir | link comum; pedido à equipe registrado |
| Mudança de upstream | ligações mínimas, registradas e testadas |
