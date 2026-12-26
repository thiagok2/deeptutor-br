# Requisitos: custo por pergunta (cota do gestor, conversas longas; alma adiada)

> 24/12/2026. Pedidos do Thiago, depois de ver US$ 9 gastos num dia de testes:
> - ideias aprovadas: enxugar a alma do gestor (4), cota (5) e conversas longas (6);
> - "a 5 já há política de cotas para professor. Basta estender para gestor caso não esteja";
> - "atenção a não resumir e perder precisão ao diminuir a alma";
> - hoje tudo é teste e dev, não há uso em produção. Testes passam a usar o gpt-4.1-mini (já feito em `rodar_perguntas.py`).

## Decisões do Thiago (24/12)

0. Requisitos aprovados. Limite da conversa longa: ~20 mil tokens de histórico. Ordem: alma, cota, conversa longa.
1. "Temos que ter atenção para não piorar nossa precisão. No início do projeto é pouquíssimo gestor usando e vão ser
   tomadores de decisão... só posso mudar pra melhor." A alma nova só entra se for igual ou melhor em toda medida.
2. Alma adiada; seguir com cota e conversa longa.
3. "A cota pode ser apenas ampliada em relação ao professor, mas seguir mesma lógica." Sai o peso por modelo.

## Achado ao preparar o design (24/12)

- O bloco "Números da minha rede" está na alma **de propósito** (`numeros_da_rede.py`): a busca às vezes traz números
  de outra rede, e o número que o parceiro vê de cara precisa ser o da ficha. Movê-lo para a base (critério 1.2) iria
  contra essa decisão e pode piorar a precisão.
- Composição dos ~16 mil tokens de uma pergunta do gestor: alma ~7 mil (regras ~4,7 mil + números ~2,5 mil), trechos da
  busca ~7 mil (top_k 5 em cada uma das 3 bases, ~15 trechos de 512 tokens), ferramentas e pergunta ~2 mil.
- Testar a alma no gpt-4.1, o modelo de produção do gestor, custa ~US$ 7 por bateria completa. O gasto previsto do gestor
  no início é de poucos dólares por mês.

## Como está hoje (levantado no local em 24/12)

- **Custo medido por pergunta:** professor (gpt-4o-mini) ~6 mil tokens, US$ 0,001; gestor (gpt-4.1) ~16 mil tokens,
  US$ 0,02 a 0,035. O gestor no gpt-4.1-mini sairia por ~US$ 0,005.
- **Alma do gestor:** ~27 a 29 mil caracteres (~7 mil tokens), enviada inteira em toda pergunta. Cerca de 19 mil são
  regras e método, e 10 mil são a seção "Números da minha rede" (placar do PME, VAAR ano a ano, melhores e piores
  escolas, evolução do nível adequado). O resto dos 16 mil vem das ferramentas e dos trechos da base.
- **Cota:** o gestor **já tem cota**. Ele usa a mesma política do professor (`politica_docente.py`, `guiada: True`), e o
  gasto do parceiro já cai na conta de quem perguntou (`cota/especialista.py`). **Lacuna:** a unidade de uso (UU)
  conta tokens sem olhar o modelo. Uma pergunta no gpt-4.1 pesa igual a uma no mini, apesar de custar ~5 vezes mais.
- **Conversa longa:** cada pergunta reenvia o histórico. Não há aviso nem limite.

## Glossário

- **Alma:** texto fixo do parceiro (SOUL.md), enviado em toda pergunta.
- **Base:** arquivos do parceiro; só os trechos ligados à pergunta entram no pedido ao modelo.
- **UU:** unidade de uso da cota (entrada×1 + cache×0,1 + saída×4).
- **Pergunta de controle:** pergunta-teste com resposta conhecida, usada para medir a precisão antes e depois.

## Requisitos

### Requisito 1: alma enxuta — ADIADO (decisão de 24/12)

Adiado até haver uso real de gestores. Testar no gpt-4.1 custaria mais do que a economia no início, e o risco recairia
sobre quem toma decisão. Quando voltar: regras ficam palavra por palavra, o bloco de números continua na alma, e a alma
nova só entra se a bateria no gpt-4.1 for igual ou melhor.

### Requisito 2: cota do gestor maior que a do professor, mesma lógica

**Como** Thiago, **quero** que o gestor tenha uma cota maior que a do professor, com a mesma lógica **para que** o
gasto tenha teto sem travar quem toma decisão.

1. O gestor (perfis GESTOR_REDE e GESTOR_ESCOLAR) DEVE ter os mesmos mecanismos do professor: janela de horas, limite
   semanal, medidor, aviso e bloqueio iguais.
2. Os limites do gestor DEVEM ser maiores ou iguais aos do professor. Nunca menores.
3. QUANDO não houver `cota.json`, o sistema DEVE usar os limites padrão do gestor definidos no código (a cota é sempre
   ligada; o arquivo só ajusta números).
4. A mudança NÃO DEVE zerar nem apagar o consumo já registrado de ninguém.
5. A medida em UU NÃO muda (sem peso por modelo; decisão de 24/12).

### Requisito 3: conversas longas

**Como** Thiago, **quero** que conversas muito longas não reenviem todo o histórico a cada pergunta **para que** a
décima pergunta não custe dez vezes a primeira.

1. QUANDO a conversa passar de um limite de tokens de histórico (configurável), a tela DEVE sugerir ao professor ou
   gestor começar uma conversa nova, com um botão, sem bloquear.
2. O sistema NÃO DEVE resumir o histórico automaticamente, para não perder precisão. Fica para depois, se a sugestão não
   bastar.
3. A sugestão DEVE aparecer uma vez por conversa.

## Fora do escopo

- Trocar o modelo do parceiro do gestor em produção (fica no gpt-4.1, decisão de 24/12).
- Separar as chaves da OpenAI de teste e produção (ideia 1, não pedida agora).
- Resumo automático do histórico.

## Perguntas em aberto

1. (Respondida: ok.) Limite do Requisito 3: proponho sugerir conversa nova quando o histórico passar de ~20 mil tokens (cerca de 10 a 15
   perguntas). Serve?
2. (Respondida: ok; a alma foi adiada.) Ordem: proponho fazer primeiro a alma (maior ganho por pergunta), depois a cota e por fim a conversa longa.
