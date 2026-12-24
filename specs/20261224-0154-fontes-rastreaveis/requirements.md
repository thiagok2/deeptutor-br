# Requisitos: fontes rastreáveis nas respostas do parceiro do gestor

> 24/12/2026. Pedido do Thiago: cada fonte citada numa resposta deve ficar disponível e com link, não como `.md` mas
> como o seu equivalente em HTML. "O primeiro passo é ler: ter autocrítica e saber o momento de referenciar o
> Observatório e outras fontes. Seria uma tarefa de IA fazer os HTMLs, para ajustar e fazer links para o Observatório.
> Ponto negativo: para qualquer atualização da base seria preciso recriar as páginas, mas pelo menos neste momento prova
> o conceito de rastreio da informação."

## Como está hoje
- Os parceiros do gestor terminam a resposta com `Fonte: nome-do-arquivo.md` (regra 6 da alma). Desde 24/12 essa linha
  aparece menor, sem serifa e em cinza (`fonteDaResposta.ts`), mas é só texto: o gestor não tem como abrir o arquivo.
- A base do gestor tem cerca de 200 arquivos em `conhecimento/gestor/`, escritos para a busca do modelo. Cada um abre
  com "Uso: …" (instrução para o modelo) e "Como ler" (fontes e limites). Há links para o Observatório
  (edutrilha.com.br) e para fontes oficiais (gov.br, IBGE/Sidra, FNDE, Câmara, Portal da Transparência), mas não em
  toda escola, município ou indicador. Dez arquivos têm frases dirigidas ao modelo ("responda", "não diga").

## Escopo desta rodada (prova do conceito)
As fontes que o **parceiro de Maceió** pode citar: as suas três bases, ou seja, `maceio/` (22 arquivos), `comum/` e
`financiamento/` (12) e os da ficha de Maceió (`municipios-al/2704302-maceio-ficha.md` e os 3 `AL-municipios-*.md`).
São 38 arquivos e cerca de 176 mil palavras. Murici, Palmeira, Alagoas e as outras 101 fichas ficam para depois.

## Decisões
1. **Leitura crítica pela IA, uma vez por arquivo**, gravada como anotação ao lado do arquivo. A página é gerada por
   **script, sem IA**, a partir do `.md` e da anotação. Atualizar a base reduz o trabalho a rodar o script e reler
   com a IA só os arquivos que mudaram.
2. A página mostra o **conteúdo do arquivo** (o mesmo que o modelo leu), não um resumo: é isso que prova o rastreio.
3. O `.md` original não é reescrito por esta spec. O que é só para o modelo sai na página, não no arquivo.

## Glossário
- **Arquivo-fonte:** um `.md` da base do gestor.
- **Página da fonte:** o HTML gerado de um arquivo-fonte.
- **Anotação:** o resultado da leitura crítica de um arquivo-fonte (o que esconder, o que linkar, alertas).

## Requisitos

### R1. Leitura crítica
1. Para cada arquivo-fonte do escopo, a IA SHALL produzir uma anotação que diga:
   (a) os trechos que são instrução para o modelo e não devem aparecer na página;
   (b) onde vale um link para o Observatório (escola pelo código INEP, município, série do Ideb, comparação) e para
       qual endereço;
   (c) onde vale um link para a fonte oficial (Inep, FNDE, IBGE, Tesouro, legislação) e para qual endereço;
   (d) alertas: número que parece errado, afirmação sem fonte, texto que pode confundir o gestor.
2. A IA SHALL ser econômica nos links: só quando o link ajuda a conferir o número ou a ver mais. Repetir o mesmo link
   em cada linha não é desejado.
3. A IA SHALL NOT inventar endereços: link oficial só se o endereço já aparecer na base ou for de uma lista de
   endereços conhecidos (definida no design); link do Observatório só nos formatos que o Observatório tem.
4. Os alertas (d) SHALL ir para uma lista para o Thiago decidir; esta spec não corrige números.

### R2. Página da fonte
1. Um script SHALL gerar uma página por arquivo-fonte, juntando o `.md` e a anotação, sem chamar a IA.
2. A página SHALL ter: título, "de onde vêm estes dados" (o "Como ler" do arquivo), o conteúdo, os links da
   anotação e a data da última atualização do arquivo.
3. A página SHALL NOT mostrar os trechos marcados como instrução para o modelo.
4. A página SHALL ter o visual do Tutor (mesmas fontes e cores das respostas) e funcionar impressa.
5. Rodar o script de novo sem mudança no `.md` nem na anotação SHALL gerar a mesma página.
6. Se o `.md` mudou depois da anotação, o script SHALL avisar que a anotação está velha (e gerar mesmo assim, com o
   aviso também na página).

### R3. Link na resposta
1. Na resposta do parceiro, cada nome de arquivo da linha "Fonte:" que tenha página SHALL virar link para ela, aberto
   em outra aba.
2. Nome de arquivo sem página SHALL continuar como texto, sem link quebrado.
3. A linha da fonte SHALL manter o visual discreto de hoje.

### R4. Acesso e dados
1. As páginas SHALL ter só o que já está na base do parceiro: dados abertos de escolas e redes públicas, sem dado de
   pessoa (nome de aluno, professor ou CPF).
2. Quem pode abrir as páginas (só logado ou público) é decisão do design, com a recomendação justificada.

### R5. Atualização
1. SHALL haver um comando que diz quais arquivos-fonte do escopo estão sem anotação ou com anotação velha.
2. O README da pasta SHALL explicar como reler um arquivo com a IA e regerar as páginas.

## Fora do escopo
- Os outros parceiros e as 101 fichas restantes (depois da prova do conceito).
- Corrigir números ou reescrever os `.md` da base.
- Fonte nas respostas do professor (a base do professor é outra).
