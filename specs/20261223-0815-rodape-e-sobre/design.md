# Design: rodapé, entrada automática no EduTrilha e página Sobre

Decisões do Thiago (23/12): pode alterar o EduTrilha "sem correr riscos sobre o que funciona lá"; imagens do
EduTrilha a partir de prints locais (dados de demonstração); a página Sobre não cita nomes internos.

## Requisito 1 — link do Observatório
`web/components/branding/Footer.tsx`: "Observatório ↗" ao lado de "EduTrilha ↗", só no rodapé azul (`brand`),
para `NEXT_PUBLIC_OBSERVATORIO_URL` ou https://edutrilha.com.br/observatorio.

## Requisito 2 — entrada automática no EduTrilha

```
Tutor (tela)          Tutor (servidor)                 EduTrilha (tela)             EduTrilha (servidor)
clique em EduTrilha → POST /api/edutrilha/entrada  →  abre /entrar-pelo-tutor#bilhete=…
                      assina o bilhete (60 s)          lê o fragmento, limpa o   → POST /api/auth/entrada-pelo-tutor
                      devolve a URL                    endereço                     confere e devolve o token normal
                                                       guarda o token como o login faz e vai para a rota inicial
```

**Bilhete:** JWT HS256 com o segredo combinado; campos `iss="edutrilha-tutor"`, `aud="edutrilha-entrada"`,
`sub` = id da pessoa no EduTrilha (o `edutrilha_id` da conta vinculada, que é o `sub` do token do EduTrilha),
`iat`, `exp = iat + 60`, `jti` aleatório. Nada de CPF, nome, senha ou token.

**Segredo combinado:** `EDUTRILHA_ENTRADA_SEGREDO` no Tutor e `TUTOR_ENTRADA_SEGREDO` no EduTrilha, o mesmo valor,
só no Coolify. Vazio em qualquer dos dois = recurso desligado; o link abre como hoje.

### No EduTrilha, só acréscimo (nada do login de hoje muda)
- `app/core/config.py`: campo novo `TUTOR_ENTRADA_SEGREDO: str = ""`.
- `app/api/entrada_pelo_tutor.py` (novo): `POST /api/auth/entrada-pelo-tutor` com `{"bilhete": "..."}`.
  - Segredo vazio → 404 (a porta não existe).
  - Confere assinatura, `iss`, `aud`, `exp`, `iat`, validade máxima de 60 s, `jti` ainda não usado (memória do
    processo, que é um só no Coolify; guarda até o bilhete vencer). Bilhete repetido, vencido ou inválido → 401.
  - Pessoa inexistente ou inativa → 401. Pessoa que precisa trocar a senha (`exige_troca`) → 401: vai pelo login
    normal, que leva à troca.
  - Usa o mesmo `exigir_nao_bloqueado`/`registrar_falha` do login por origem, contra tentativa em série.
  - Sucesso: atualiza `ultimo_acesso_em`, emite o token com o mesmo `claims_de` do login, grava auditoria
    (`entidade="entrada_pelo_tutor"`, `ACESSO`, autor = a pessoa) e devolve o mesmo `TokenResponse` do login.
- `app/main.py`: uma linha de `include_router`, antes do catch-all do frontend.
- Tela: rota pública `/entrar-pelo-tutor` (`src/pages/EntrarPeloTutor.tsx`): lê `#bilhete=`, apaga o fragmento
  com `history.replaceState`, chama a porta e usa o `login(token)` do `AuthContext`; depois vai para a rota inicial.
  Falhou → `/login`.

### No Tutor
- `deeptutor/edutrilha/entrada.py` (novo): `bilhete(edutrilha_id)` e `url_de_entrada(user)`.
- `POST /api/edutrilha/entrada` (usuário logado): conta vinculada e segredo configurado → `{"url": base + "/entrar-pelo-tutor#bilhete=…"}`;
  senão `{"url": base}`. Nunca loga o bilhete.
- Rodapé: o clique abre a aba na hora (`window.open` antes do pedido, para o navegador não bloquear), pede a URL e
  leva a aba até ela; sem resposta, a aba vai para o endereço de hoje.

## Requisito 3 — página Sobre
`web/app/(utility)/about/page.tsx` ganha, acima do que existe, três blocos com imagem: EduTrilha, Observatório e
EduTrilha Tutor, e um trecho "Como as três se ligam". Imagens em `web/public/sobre/`:
- Observatório: print do site público (https://edutrilha.com.br/observatorio), tela de uma rede.
- EduTrilha: print do EduTrilha local com dados de demonstração (banco semeado), sem nome real.
- Tutor: print do Tutor local.
Prints tirados com Playwright em 1280×800, convertidos para WebP. Em uma coluna no celular, duas no computador.
