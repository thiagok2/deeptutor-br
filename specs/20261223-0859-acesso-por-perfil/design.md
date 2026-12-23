# Design: o Tutor de acordo com o perfil (proposta, depende das decisões D1–D3)

## Servidor
- Novo `GET /api/edutrilha/meu-parceiro` (conta logada): `{"perfil": "...", "parceiro": {"id", "nome", "rede",
  "observatorio_url"} | null, "motivo": "sem_rede" | "nao_gestor" | null}`. Lê a concessão do login
  (`gestor/acesso.parceiro_do_turno`), sem consultar o banco a cada abertura. Nome e rede vêm do
  `mapa_parceiros_gestor.json` (o bloco `busca` já tem o nome da rede); a URL do Observatório sai do código IBGE
  (`/observatorio/municipio/<ibge>`) ou da UF (`/observatorio/uf/AL`, conferir a rota real antes).
- D1 (a): em `contexto/ligacao._rota_do_gestor`, gestor sem parceiro recebe recusa do turno com a mesma frase da
  home, em vez de seguir para o chat genérico. Teste: o turno não chega ao modelo.

## Tela
- `web/features/edutrilha/gestor/HomeDoGestor.tsx` (novo): cartão com "Parceiro do Gestor · <rede>", frase do que ele
  faz, link do Observatório; sem parceiro, o aviso de D1.
- `ChatWorkspace.tsx`: com perfil de gestor, a home troca `ContextoDaConversa` e `SaudacaoDoProfessor` por
  `HomeDoGestor`, e o convite da caixa de texto vira o de gestor. Docente: nada muda.
- O perfil vem do `fetchAuthStatus` que a tela já usa (`perfil`), sem pedido novo; o parceiro vem do endpoint acima.

## Testes
- Servidor: gestor de Maceió → parceiro e URL; gestor sem rede → `null` e motivo; docente → `nao_gestor`; turno do
  gestor sem parceiro recusado (D1 a).
- Tela: home do gestor com parceiro, sem parceiro e home do docente sem mudança.
- Local: com o EduTrilha de demonstração (gestora de exemplo da rede de Maceió) e print da home do gestor.
