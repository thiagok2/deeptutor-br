# Requisitos: uma tela de professores, folha da conversa até o fim e carga do CPF

> 23/12/2026. Pedidos do Thiago depois do "Ver como":
> - `/equipe` e `/professores` são redundantes: "unificar e ficamos com um único link no menu lateral". Como é página
>   nova (do fork), a funcionalidade fica nela; "se deixar em admin/users vamos ter trabalho para merges do upstream".
> - O CPF não aparecia nas listas porque as contas entraram antes de o Tutor guardar o CPF no login. "1a. carga única ok;
>   1b. cpf nunca vai para a IA."
> - "Ver como": pela lista não ia para a tela inicial.
> - Relevo da conversa: "ela ser verticalmente infinita, ou seja, engloba a caixa de texto".

## R1. Tela única de professores (`/professores`)
1. A lista SHALL mostrar, por professor: nome (link para a Ficha), perfil, escola · rede, uso (semana · janela de horas,
   e "No limite" quando bloqueado) e as ações.
2. Para o administrador SHALL mostrar também o CPF (ou "CPF não informado") e o botão "Ver como".
3. O gestor de rede SHALL ver só professores da própria rede, sem CPF e sem "Ver como"; pode zerar o uso.
4. Zerar SHALL continuar pedindo confirmação e não apagar o histórico de uso.
5. `/equipe` SHALL levar para `/professores`; o menu lateral SHALL ter um link só ("Professores").
6. A lista do upstream (`/admin/users`) SHALL voltar a ser como no upstream: sem CPF e sem "Ver como".

## R2. "Ver como" vai para a tela inicial
1. Ao começar a ver alguém (pela lista ou pelo sorteio) SHALL ir para a tela inicial; "Voltar à minha tela" fica onde está.

## R3. Folha da conversa
1. Em tela larga, a folha levemente elevada SHALL ir do alto da conversa até o fim da tela, envolvendo a caixa de texto.

## R4. Carga única do CPF
1. Um comando SHALL gravar o CPF das contas ligadas que ainda não o têm, lendo `identidade.users` no banco do EduTrilha.
2. SHALL nunca trocar um CPF já gravado; SHALL imprimir só contagens (nenhum CPF na saída nem em log).
3. Sem `--gravar` SHALL só mostrar o que faria.
4. O CPF nunca vai para a IA; só o login, a carga e a tela de professores do administrador leem o campo (teste de guarda).
