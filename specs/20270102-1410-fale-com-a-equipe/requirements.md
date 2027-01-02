# Fale com a equipe: requisitos

Pedido do Thiago em 02/01/2027. **Status: aprovado em 02/01/2027, com as decisões propostas.**

Quem usa o Tutor escreve para a gestão do sistema (erro, sugestão, elogio) sem sair da tela, e recebe a resposta ali
mesmo. O administrador lê, responde e arquiva numa lista só.

## R1. Escrever
1. Um botão flutuante na lateral, junto do de novidades, abre um modal em qualquer tela do Tutor.
2. A pessoa escolhe o tipo (Erro, Sugestão, Elogio, Outro) e escreve a mensagem. Só isso é obrigatório.
3. O sistema guarda sozinho: data e hora, pessoa, perfil, rede, escola, tela em que estava e versão do Tutor.
4. O modal diz o que será enviado junto e pede para não escrever nome nem dados de alunos.
5. Depois de enviar, a pessoa vê a confirmação. Se falhar, o texto não se perde.

## R2. Receber a resposta
1. A área "Minhas mensagens" mostra cada mensagem da pessoa com a resposta embaixo, da mais nova para a mais antiga.
2. Resposta ainda não lida acende um aviso com número no botão; abrir "Minhas mensagens" apaga o aviso.
3. Cada pessoa só vê as próprias mensagens.

## R3. Administrador
1. O painel do administrador ganha o quadro "Mensagens", com quantas esperam resposta, que leva à lista.
2. A lista vem da mais nova para a mais antiga, com data, pessoa, rede, tipo, situação e o começo do texto.
3. Filtros por situação e por tipo. As arquivadas só aparecem no filtro delas.
4. Ao abrir uma mensagem, o administrador lê tudo, responde, arquiva ou desarquiva.
5. Situações: **Nova**, **Respondida**, **Arquivada**. Arquivar sem responder é permitido; a pessoa não é avisada.
6. Só o administrador abre a lista e responde; o servidor confere.

## R4. Limites
1. Mensagem com até 2.000 letras e no máximo 10 por pessoa por dia.
2. Não usa inteligência artificial e não gasta cota.
3. Sem o banco, o botão avisa que não foi possível enviar e o resto do Tutor continua.

## Decisões (aprovadas)
| | Proposta | Alternativa |
|---|---|---|
| D1 | Um botão só: o modal tem as abas "Escrever" e "Minhas mensagens", e o aviso aparece nele | um sino separado no alto |
| D2 | Uma resposta por mensagem, que o administrador pode corrigir; para continuar, a pessoa escreve outra | conversa com ida e volta |
| D3 | Só texto | anexar imagem da tela |
| D4 | Aviso só dentro do Tutor | também por e-mail |
| D5 | Professores e gestores; alunos ficam fora | incluir alunos |
| D6 | Administrador em "ver como" lê a tela da pessoa, mas não envia por ela nem apaga o aviso dela | – |

## Para entrar em produção
Uma tabela nova no banco (`tutor.mensagens`), criada antes do deploy e só com o ok do Thiago.
