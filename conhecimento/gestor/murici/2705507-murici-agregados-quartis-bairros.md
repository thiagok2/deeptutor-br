# Murici (AL, IBGE 2705507): rede municipal, sumarização e agregações

Uso: visão agregada da rede municipal de Murici (29 escolas com Censo 2025): médias e medianas por etapa, grupos por quartil do Ideb, correlações simples, diferenças e semelhanças por bairro e território. Contexto: Murici, rede municipal, Ideb 2025 (Inep) e Censo Escolar 2025.

## Como ler

- **Quartis:** as escolas com Ideb em 2025 são ordenadas e divididas em quatro grupos de tamanho igual (Q4 = quarto mais alto; Q1 = quarto mais baixo). São grupos **dentro da própria rede**, não comparação com o Brasil.
- **Médias simples por escola:** cada escola pesa igual, qualquer que seja o tamanho. Escolas pequenas pesam o mesmo que grandes.
- **Correlação (Spearman, de −1 a +1)** mede se duas coisas andam juntas na ordem das escolas. **Não mostra causa**, e com poucas escolas oscila muito.
- **Grupos com menos de 3 escolas não são interpretados.** Diferença entre grupos pequenos pode ser acaso.
- Ideb, aprovação e Saeb: Inep. Alunos por turma = matrículas ÷ turmas do Censo. Tempo integral = matrículas integrais ÷ matrículas totais. INSE: nível socioeconômico do Inep (1 a 7, maior = mais favorável).

## Anos iniciais: resumo e quartis do Ideb 2025

Contexto: Murici, rede municipal, anos iniciais, 2025. **5 escolas com Ideb.** Média 9,26, mediana 9,20, mínimo 9,1, máximo 9,5, desvio-padrão 0,14. Amplitude (máx − mín): 0,4 pontos.

- Atingiram a meta do Inep: 5 de 5 escolas (100%).
- Abaixo dos pares em Alagoas e no Brasil de mesmo INSE ao mesmo tempo: 0 escolas.
- Aprovação média: 100% (mediana 100%).
- Saeb Matemática médio: 307,5 (mediana 307,9).
- Saeb Português médio: 299,2 (mediana 297,9).
- Variação média do Ideb 2023→2025 (5 escolas com os dois anos): +2,54; subiram 5, ficaram estáveis 0, caíram 0 (corte de 0,3 ponto).

Com 5 escolas não se formam quartis estáveis; use a lista da rede.

## Anos finais: resumo e quartis do Ideb 2025

Contexto: Murici, rede municipal, anos finais, 2025. **3 escolas com Ideb.** Média 8,03, mediana 8,00, mínimo 7,9, máximo 8,2, desvio-padrão 0,12. Amplitude (máx − mín): 0,3 pontos.

- Atingiram a meta do Inep: 3 de 3 escolas (100%).
- Abaixo dos pares em Alagoas e no Brasil de mesmo INSE ao mesmo tempo: 0 escolas.
- Aprovação média: 100% (mediana 100%).
- Saeb Matemática médio: 346,6 (mediana 344,4).
- Saeb Português médio: 334,1 (mediana 337,1).
- Variação média do Ideb 2023→2025 (3 escolas com os dois anos): +2,83; subiram 3, ficaram estáveis 0, caíram 0 (corte de 0,3 ponto).

Com 3 escolas não se formam quartis estáveis; use a lista da rede.

## Por bairro

Contexto: Murici, rede municipal. A informação de bairro cobre só 3 de 29 escolas; a análise por bairro não foi feita.

## Zona urbana e rural

Contexto: Murici, rede municipal, Ideb 2025 por localização. 29 de 29 escolas têm a informação de localização. Grupos com menos de 3 escolas com Ideb na etapa não são comparados (diferença pode ser acaso).

**Anos iniciais:** não há dois ou mais grupos de localização com 3 ou mais escolas com Ideb; sem comparação possível (grupos encontrados: urbana (5)).

**Anos finais:** não há dois ou mais grupos de localização com 3 ou mais escolas com Ideb; sem comparação possível (grupos encontrados: urbana (3)).

## Por setor

Contexto: Murici, rede municipal. A agregação por setor (regional, distrito ou outro agrupamento territorial) ainda não foi feita: falta o mapa escola → setor. Basta fornecer um CSV com `codigo_inep,setor` e rodar o mesmo script com `--setores`; a análise será idêntica à dos bairros.

