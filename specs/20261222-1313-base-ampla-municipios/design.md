# Design: base ampla de todos os municípios

## Onde fica

- **Gerador:** `specs/20261219-1100-base-de-achados/scripts/base_ampla.py`, junto dos outros geradores da base.
  - Importa as funções do backend do Observatório (`sis2tea-backend/app/observatorio`), com `PYTHONPATH` apontando para o backend. Não copia a lógica.
  - Lê o banco local `postgresql://localhost/edutrilha`. Só lê; não escreve.
- **Saída:** `conhecimento/gestor/municipios-<uf>/`, com:
  - um arquivo por município: `<ibge>-<nome-sem-acento>-ficha.md`;
  - os arquivos do estado: `<UF>-municipios-ranking-do-ganho.md`, `<UF>-municipios-perdas-e-2027.md` e `<UF>-municipios-a-conferir.md`.
- **Manifesto (`conhecimento/gestor/bases.yaml`):**
  - a base `financiamento` deixa de ser separada: a pasta entra na base `comum`, que passa a ter as regras de financiamento;
  - uma base nova, `municipios-al`, compartilhada, com as fichas e os arquivos do estado;
  - os parceiros ficam com `[comum, <rede>, municipios-al]`;
  - o especialista de finanças fica com `[comum, municipios-al]`.
- **Panorama de Alagoas na comum:** `AL-panorama-municipios.md`, gerado pelo mesmo comando. Traz os números do estado: soma e mediana das redes, quantas ganham e quantas perdem, e o Ideb e o aprendizado adequado do estado. Não traz nenhuma rede em particular.

## O que se reaproveita do backend

| Parte da ficha | Função |
|---|---|
| Porte, indicadores, séries, Ideb, Saeb, VAAR, perda, extras | `comparar.do_municipio` |
| Alavancas do plano de ganho, Ideb da rede, medida (gasto e Fundeb) | `plano.da_rede` |
| Ranking do estado, mediana, quem ganha e quem perde | `plano.municipais_do_estado` |
| Municípios parecidos | `comparar.parecidos` |
| Oferta pública e privada | a função da rota `/contexto/municipios/{ibge}/oferta` |
| Aviso de resultado fora do comum | `a_conferir.de_linhas` (já vem em `a_conferir` nas respostas) |

Se faltar alguma conta, ela entra no backend, com teste, e não no gerador.

## Formato da ficha

Markdown curto (meta de até 6 KB), com títulos fixos para a busca achar o trecho certo. Cada título leva o nome do município, porque o trecho chega sozinho ao modelo.

```
# Murici (AL): ficha da rede municipal
Dados de 22/12/2026. Fonte de cada número entre parênteses. Gerado; não editar à mão.

## Murici: quem é
## Murici: resultado (Ideb, Saeb, alfabetização)
   > A conferir: Ideb 9,2 nos anos iniciais e 8,0 nos anos finais em 2025...
## Murici: dinheiro da educação (por aluno, VAAR, perda, 2027)
## Murici: oportunidades do plano de ganho
## Murici: posição entre as 102 redes municipais de Alagoas
## Murici: com quem comparar
## Murici: o que não se sabe
```

- **Números:** formato brasileiro, com faixa quando for estimativa. O total em reais aparece entre parênteses, ao lado do valor relativo.
- **Posição:** "7ª de 102 em VAAR por aluno (2025 e 2026)". Rede sem dado não entra na conta, e a ficha diz isso.
- **Com quem comparar:** uma tabela pequena com a rede e 3 parecidos, só em valores relativos.
- **O que não se sabe:** a lista de indicadores sem dado, para o parceiro dizer "não há dado" em vez de supor zero.

## Atualizar

```
cd specs/20261219-1100-base-de-achados/scripts
PYTHONPATH=<backend> python3 base_ampla.py --uf AL      # refaz as fichas e os arquivos do estado
```

- A ordem é fixa (municípios por código; listas por valor e depois por nome), e o arquivo só é regravado se o texto mudou.
- A data da ficha é a da última carga do banco (`max(carregado_em)`), não a hora em que o gerador rodou. Assim, rodar de novo sem carga nova não muda nada.
- Ao fim, o gerador mostra quantas fichas foram criadas, mudadas ou mantidas.

## Testes

- Um teste do gerador com Murici e Maceió:
  - os títulos esperados estão na ficha;
  - os números batem com a resposta da API;
  - Murici tem o aviso "a conferir" e Maceió não;
  - nenhum valor ausente aparece como 0.
- Um teste de que rodar duas vezes seguidas não muda nenhum arquivo.

## Riscos

- **A busca traz o município errado.** Por isso o nome do município vai em cada título e cada ficha fica curta. Conferir com perguntas-teste antes de publicar.
- **Tamanho.** 102 fichas de cerca de 6 KB somam uns 600 KB, menos que a base atual (3,4 MB).
- **Repositório público.** As fichas só têm dado público, agregado por rede, sem nome de aluno ou professor.
