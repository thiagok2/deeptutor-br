# Requisitos: parceiro especialista em mercado

Status: pedido pelo Thiago em 26/12/2026; aguardando aprovação.

## Pedido (Thiago, 26/12/2026)

"Quero que esse md seja nosso especialista do nosso mercado (...) ao concluir PB, já pode iniciar a construção ou adição do
parceiro especialista em mercado, que acredito que esteja disponível apenas para o administrador."

A base já existe: `conhecimento/mercado/` (README, `<UF>.md` e `<UF>-contratos.md`), gerada por
`specs/20261225-1800-mercado-pe-se-pb-rn/scripts/especialista_mercado.py`. Hoje há PE; AL, PB, RN e SE entram quando as
coletas do PNCP terminarem.

## Requisitos

- **R1. Só o administrador.** Uso interno da equipe do EduTrilha. O parceiro é criado pelo administrador, não entra em
  nenhum mapa (gestor, especialista, normas) e não é concedido a ninguém. Nenhum código novo.
- **R2. Uma base só, `mercado`,** com os arquivos de `conhecimento/mercado/`. Estado novo = regenerar o `.md` e trocar a
  base, sem mexer na alma.
- **R3. Tema.** Mercado de educação pública: quem compra o quê, de quem, por quanto e por qual caminho; concorrentes;
  quem perdeu VAAR e ICMS educacional; onde o EduTrilha cabe. Fora disso, recusa (bloco no topo, regra de todos os parceiros).
- **R4. Como responde.** Base primeiro, sem internet; fato com fonte e ano, leitura marcada como leitura; valor é o
  homologado ou contratado, não o pago; nunca nome de pessoa física (empresa individual fica "empresa individual").
- **R5. Produção.** Criar em produção só com ok explícito e com o token de administrador dado na hora (não fica salvo).

## Fora

- Acesso de gestor, professor ou parceiro comercial externo.
- Consulta ao banco em tempo real (só a base).
- Estados além dos que já têm `.md`.
