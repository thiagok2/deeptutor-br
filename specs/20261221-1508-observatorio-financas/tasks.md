# Tarefas: finanças da educação no Observatório

Tudo no banco local. Produção só com autorização do Thiago.

## Etapa 1: seções 1 a 4

- [x] 1. Carga `financas_educacao.py`: da visão para `contexto_municipio`, `dicionario` (com "o que é" e "o que faz mudar") e `contexto_aviso`. Só troca linhas de Alagoas. Pode rodar de novo sem duplicar.
- [x] 2. Conferência: cada valor publicado igual ao da visão, para os 102 municípios.
- [x] 3. API: seções novas em `contexto_abas.py`; avisos e explicações na resposta. Município de outro Estado responde como antes.
- [x] 4. Tela: topo com quatro números e seções 1 a 4, com o botão (i) em todos.
- [x] 5. Testes da API e da tela, com Murici, Maceió, Palmeira, Arapiraca e um município de fora de Alagoas.
- [x] 6. Ver no navegador, com o banco local.
- [ ] 7. Conferência do Thiago.

## Revisão da aba inteira (pedido do Thiago em 21/12/2026)

- [x] Comparação com o valor do meio dos municípios do estado, só em percentual e valor por aluno.
- [x] VAAR com "Sim" e "Não" no lugar de 1 e 0, e o valor de cada ano em lista.
- [x] Sai o que repetia ou contradizia: empenhado, três medidas do Siope que só tinham 2024, marca "fora do esperado" (virou aviso), gráfico do PIB (ficou o número).
- [x] A despesa em educação e assistência só aparece onde não há o gasto por área, mais completo.

## Etapa 2: seções 5 e 6

- [x] 8a. Repasses do FNDE (salário-educação, merenda, transporte) na carga e na tela, para o país todo. Conferidos em Alagoas com a Liberação de Recursos: 1.219 valores, 6 com diferença acima de 1%.
- [ ] 8b. Nota e parcela do ICMS educacional.
- [ ] 8c. Dezembro de 2025 do salário-educação, que ainda falta na base.
- [ ] 9. Detalhe da administração e da folha por etapa (`Despesas_Siope`) para os 102 municípios; trocar o texto escrito à mão de Maceió em `gastos_educacao.py`.

## Produção (só com autorização)

- [x] 10a. Banco (21/12/2026): backup, 326.649 linhas novas, `contexto_aviso` e colunas do dicionário; conferido igual ao local. Backup e `desfazer.sql` em `../backups/20261221-observatorio/`, fora do Git.
- [x] 10b. (no ar em 21/12/2026) Aplicativo: publicar a imagem `v2026.12.21.1`, trocar `APP_IMAGE` no Coolify do EduTrilha e reiniciar.
