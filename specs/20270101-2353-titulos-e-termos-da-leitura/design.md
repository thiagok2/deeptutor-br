# Títulos e termos da leitura: design

> Status: aprovado junto com os requisitos (01/01/2027).

## D1. Marcador traduzido (R1)

Nas quatro telas, `title || t(...)` vira `displaySessionTitle(title, t(...))` (`web/lib/session-title.ts`, do
upstream, que já troca o marcador pelo texto traduzido). Uma linha em cada arquivo, com comentário "fork (EduTrilha)",
registradas em `como-estender-o-fork.md`. Guarda: `web/tests/edutrilha-titulos.spec.ts` confere as quatro chamadas.

## D2. Termos pt (R2)

Em `web/locales/pt/app.json`: "companheiro de leitura"/"companheiro" (leitura, mídia, notas) → "Tutor de leitura"/
"Tutor"; "companheiros" (companions) → "parceiros". O mesmo teste confere que nenhum valor pt contém "companheir".

## D3. Título pelo objetivo (R3)

Módulo do fork `deeptutor/edutrilha/titulos.py`:

- `quando_renomear(n)`: `n` = perguntas da pessoa na conversa; verdadeiro em 3, 6, 10, 15, 20…
- `titulo_pelo_objetivo(mensagens)`: prompt em pt com as perguntas da pessoa (cortadas) e a última resposta; mesmo
  escopo de modelo do título do upstream (`TaskKind.SESSION_TITLE`), mesma limpeza (`_sanitize_session_title`).
- Registro por conta, `user/edutrilha/titulos.json`: `{sessão: último título automático}`.
  - No 1º turno, o título que o upstream acabou de gerar entra no registro como automático.
  - Nos turnos da regra, só renomeia se o título atual é o do registro. Se a pessoa renomeou à mão, os dois diferem, e
    o título dela fica.
  - Conversa sem registro (anterior a esta spec) não é mexida no turno: ela é da R4.
- `depois_do_turno(runtime, execution, session_id)`: chamado pelo executor logo depois do título do upstream (uma
  chamada protegida, falha aberta). Publica o mesmo evento `session_meta` do upstream, para a tela trocar o título na
  hora.

## D4. Conversas anteriores (R4)

`python -m deeptutor.edutrilha.titulos renomear [--conta u_… | --todas] [--aplicar]`:

- Passa pelas sessões das contas com pelo menos uma resposta.
- Pula as que estão no registro de exemplos (`exemplos.json`).
- Sem `--aplicar`, lista a contagem e os títulos atuais. Com `--aplicar`, gera o título pelo objetivo, grava, atualiza
  a lista da Leitura imersiva (`retitle_session`) e põe o título no registro de D3.

## D5. Sugestão da próxima pergunta em português (achado na conferência, 02/01)

A caixa de pergunta do chat e da leitura mostra uma sugestão escrita pelo modelo ("→ Tab para completar"). O pedido do
upstream está em inglês e não diz o idioma; a sugestão às vezes vinha em inglês. `edutrilha/idioma.linha_de_idioma`
acrescenta ao fim do pedido "Write the line in Brazilian Portuguese". Uma linha em `chat_hints.py` e em
`reading_hints.py`.

## D6. Testes

- `tests/multi_user/test_edutrilha_titulos.py`:
  - a regra de quando renomear;
  - o registro (1º turno, título à mão mantido, conversa sem registro);
  - o comando (plano sem IA, exemplos de fora) com o modelo trocado por um falso;
  - a guarda de sync no executor.
- `web/tests/edutrilha-titulos.spec.ts`: as quatro telas e os termos pt.
- Nenhuma chamada real ao modelo nos testes. Medição local com uma conversa real no gpt-4.1-mini.
