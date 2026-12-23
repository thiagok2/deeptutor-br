# Requisitos: o administrador vê o Tutor como uma pessoa (escolhida ou sorteada)

> 23/12/2026. Pedido do Thiago: o "Ver como professor" de hoje mostra a tela do professor sem escola nem turmas, e
> isso confunde. Decisão: "2 e 3 misturados", ou seja, escolher a pessoa na lista de usuários **e** sortear um professor
> (ou gestor), "com atenção para o código não ficar confuso e de difícil manutenção".

## Como está hoje
- "Ver como professor" (perto da caixa de texto) liga uma prévia **só no navegador**: aplica à conta do administrador
  a lista de liberação do docente. O servidor não sabe da prévia; não há Ficha, turmas nem parceiro.
- Não existe "entrar como".

## Decisões
1. **Não é "entrar como".** O administrador continua ele mesmo: o que ele envia fica no histórico **dele**, ele não vê
   as conversas da pessoa e nada é gravado na conta dela.
2. **O que muda é de quem é a tela:** perfil, política (o que pode usar), Ficha, turmas, estações, PEI, parceiro do
   gestor e o contexto que vai com cada mensagem passam a ser os da pessoa escolhida.
3. **Uma fonte de verdade, no servidor.** A escolha fica guardada no servidor, por administrador, e vale por 8 horas.
   A prévia do navegador sai.
4. Nome de estudante continua sem ir à IA (o contexto já leva só códigos).

## Requisitos

### R1. Escolher a pessoa
1. A lista de usuários do administrador SHALL ter, em cada conta ligada ao EduTrilha (docente ou gestor), o botão
   "Ver como".
2. O botão "Ver como professor" da home SHALL sortear um docente que tenha turmas; ao lado, "Ver como gestor" sorteia
   um gestor. Sem ninguém para sortear, SHALL dizer isso.

### R2. Enquanto vê como alguém
1. O alto da tela SHALL mostrar "Vendo como <nome> · <perfil> · Sortear outro · Voltar à minha tela".
2. A home, as turmas, a página da turma, a Ficha, o PEI e o parceiro SHALL ser os da pessoa.
3. O turno SHALL seguir a política da pessoa (o que ela pode usar) e levar o contexto dela.
4. O histórico de conversas, a memória e os cadernos SHALL continuar sendo do administrador.

### R3. Segurança e registro
1. Só administrador SHALL poder ver como alguém; o alvo SHALL ser conta ligada ao EduTrilha, ativa e não
   administradora.
2. Cada início e fim SHALL ser registrado na auditoria (administrador, pessoa, hora).
3. Depois de 8 horas, ou se a pessoa deixar de existir, SHALL voltar sozinho à tela do administrador.
