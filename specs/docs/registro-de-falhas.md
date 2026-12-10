# Registro de falhas e aprendizados

Falhas reais do projeto, com causa, correção e o que fazer para não repetir. Entradas novas no topo.

## 10/12/2026

### Regra de projeto (decisão do Thiago)
**Restrição de recurso fica só no front; o back não ganha bloqueio novo.** Menos mudanças no upstream e evolução mais fácil: liberar um recurso é tirar a trava da tela. O back só ganhou **aberturas** (lista de bases, cadernos e notas) e a verificação da cota do turno, que falha aberta. Revertido no mesmo dia: lista fechada de WebSockets, voz recusada no servidor e cota nas rotas de apoio.

### 1. "Conexão perdida durante a geração" (professor e admin)
- **Sintoma:** após deploy, o chat não enviava; o filtro WS do navegador não mostrava nada. Voltou a funcionar sozinho depois de alguns minutos.
- **O que se viu:** certificado padrão do Traefik (Let's Encrypt não renovava: porta 80 fechada no firewall da Oracle); nenhuma tentativa de WebSocket do navegador chegava ao servidor.
- **Causa provável (não confirmada):** janela logo após o reinício, em que o front (Next) já responde e o back ainda importa módulos, somada ao certificado inválido.
- **Pendente:** liberar a porta 80 no Oracle Cloud (sem acesso hoje) ou usar DNS-01 do DuckDNS; medir o tempo de estabilização após cada reinício.

### 2. Cota ligada, medidor invisível
- **Causa:** `cota.json` era lido da pasta de configurações do usuário logado (`get_path_service()`), não da do sistema onde o arquivo está.
- **Correção:** `get_admin_path_service()`; teste `test_a_configuracao_vem_da_pasta_do_sistema_e_nao_da_do_professor`.
- **Lição:** configuração do sistema nunca se lê pelo serviço de caminho do usuário.

### 3. Estado da cota em pasta diferente do uso
- **Causa:** a API da equipe usava a raiz do workspace; o turno usava a pasta do dono. O medidor mostraria 0%.
- **Correção:** `_raiz()` resolve pela mesma pasta; teste `test_a_pasta_da_equipe_e_a_do_turno_sao_a_mesma`.

### 4. Painel "Nota" com "This learning account cannot use the requested server surface"
- **Causa:** o painel usa `/api/documents` (Co-Writer), não `/api/notebooks`; o primeiro conserto liberou a rota errada.
- **Correção:** `/api/notebooks` e `/api/documents` mapeados para `chat` (`superficie_dos_cadernos`).
- **Lição:** ler o código do front para achar a rota real antes de liberar.

### 5. `cota.json` no volume de produção
- **Tentativas que não funcionaram:** tarefa agendada do Coolify (recusa `>`, `|`, aspas e parênteses); arquivo montado criado pela API do Coolify (sumiu depois do reinício: o compose é a fonte de verdade).
- **Caminho que funcionou:** o Thiago colou o arquivo pelo terminal do contêiner.
- **Lição:** configuração de produção entra por terminal ou pelo compose, não por tarefa agendada.

### 6. `git stash` por engano
- Um `git stash` entrou num comando de verificação e guardou 9 arquivos modificados. Restaurado com `git stash pop` em seguida; os testes confirmaram a integridade.
- **Lição:** nunca juntar comandos de git a verificações; conferir `git stash list` e `git status` antes e depois.

### 7. Rota nova do upstream não pode quebrar o sync
- A primeira versão do teste de rotas falhava para rota não classificada. Trocado por aviso; depois removido junto com o bloqueio no back.
