# Regiões das escolas de Maceió: requisitos

> Status: aprovado em 02/01/2027, com a lista corrigida pela imagem ("passei os dados errados... use a imagem e
> seguir").

## Pedidos do Thiago (02/01/2027)

- "essas são as regiões das escolas de maceió. quero colocar essa informação no cadastro das escolas no banco e também
  colocar isso em nível de mapa visual na interface do observatório"
- Lista corrigida (imagem), 8 regiões e 50 bairros:

| Região | Bairros |
|---|---|
| R1 | Poço, Jaraguá, Ponta da Terra, Pajuçara, Ponta Verde, Jatiúca, Mangabeiras |
| R2 | Centro, Pontal da Barra, Trapiche da Barra, Prado, Levada, Vergel do Lago, Ponta Grossa |
| R3 | Farol, Pitanguinha, Pinheiro, Gruta de Lourdes, Canaã, Santo Amaro, Jardim Petrópolis, Ouro Preto |
| R4 | Bom Parto, Mutange, Bebedouro, Chã de Bebedouro, Petrópolis, Chã da Jaqueira, Santa Amélia, Fernão Velho, Rio Novo |
| R5 | Jacintinho, Barro Duro, Serraria, São Jorge, Feitosa |
| R6 | Benedito Bentes, Antares |
| R7 | Santos Dumont, Cidade Universitária, Santa Lúcia, Tabuleiro do Martins, Clima Bom |
| R8 | Cruz das Almas, Jacarecica, Guaxuma, Garça Torta, Riacho Doce, Pescaria, Ipioca |

(Na imagem: "Prada" = Prado, "Pintaguinha" = Pitanguinha, "Santa Amaro" = Santo Amaro.)

## O que existe hoje

- **A lista é a do IBGE.** A malha de bairros do Censo 2022 (IBGE) tem os 50 bairros de Maceió, cada um com seu
  subdistrito "Primeira Região" … "Oitava Região". Conferido em 02/01: as 8 regiões da imagem batem bairro por bairro
  com os subdistritos. O contorno de cada bairro (e, juntando, de cada região) vem pronto do IBGE.
- O bairro de cada escola vem do Censo Escolar (`staging.tb_unidade_ensino_censo_inep.no_bairro`), escrito à mão e com
  variações ("TABULEIRO", "BENEDITO BENTES II", "CIDADE UNIVERTARIA").
- Das 158 escolas da rede municipal no EduTrilha (`identidade.escolas`), 157 caem numa região pelo nome do bairro (com
  as variações juntadas); a do "Conj. João Sampaio I" cai pelo CEP (57062, o de Petrópolis, R4).
- Em 19/12 um script (`specs/20261219-1100-base-de-achados/scripts/bairros_censo.py`) já ligou 515 das 517 escolas de
  Maceió (todas as redes) a um bairro do IBGE e somou população e vagas por região, mas só gravou no .md do gestor
  (`2704302-maceio-censo-bairros-vagas.md`), não no banco.
- O Observatório desenha o mapa do estado pela malha municipal do IBGE (`MapaDosMunicipios.tsx`, `malha.py`), mas não
  tem mapa dentro do município.

## R1. Bairro e região no cadastro da escola

1. Toda escola de Maceió (todas as redes, não só a municipal) passa a ter bairro do IBGE e região gravados
   no banco.
2. O bairro vem do Censo Escolar mais recente, pelo nome; se o nome não casar, por uma tabela de variações; se ainda
   não casar, pelo CEP (bairro mais comum entre as escolas do mesmo CEP). O banco guarda por qual caminho cada escola
   foi ligada.
3. A região vem do bairro (subdistrito do IBGE), nunca digitada escola a escola.
4. Escola sem bairro fica "sem região" e aparece numa lista para conferir; nada é chutado.
5. Dá para corrigir o bairro de uma escola à mão (mudou de endereço, Censo errado), e nova carga não desfaz a correção.
6. A localização (endereço, CEP, bairro, região) fica em colunas novas do cadastro das instituições do Observatório
   (`observatorio.instituicoes`), pedido do Thiago em 02/01.
7. O cadastro da rede no EduTrilha (`identidade.escolas`) enxerga a região pela ligação do código INEP, sem cópia que
   possa divergir.

8. O nome da região é o do IBGE ("Segunda Região"), que vale para qualquer município. A sigla "R1" … "R8" é apelido
   de Maceió: fica gravada como apelido local e aparece entre parênteses ("Segunda Região (R2)"); a tela e o código
   não assumem prefixo "R" (pedido do Thiago, 02/01).

## R2. Segue o caminho do dado

1. Staging: a malha de bairros do IBGE como veio (atributos e geometria).
2. Observatorio: bairros com região e contorno compacto; escola → bairro; correções à mão.
3. Observatório web: o mapa e a tabela de R3.
4. .md do gestor de Maceió: os números de R4, iguais aos da tela.

## R3. Mapa das regiões no Observatório

1. No Início do município, depois do quadro "O que há em cada aba" (só em município que tem regiões). Ajuste de 02/01:
   antes era página própria com um cartão no Início; o endereço `/municipio/{ibge}/regioes` leva ao Início, em `#regioes`.
2. O mapa mostra os 50 bairros, pintados pela região (8 cores), com o contorno das regiões mais forte que o dos bairros.
3. Um botão troca a pintura para o Ideb das escolas municipais da região (anos iniciais ou finais), com a cor pela
   média do Brasil, como no resto do Observatório.
4. Passar o mouse ou tocar num bairro mostra: bairro, região, escolas (municipais e total) e o Ideb da região.
5. Abaixo do mapa, uma tabela por região: bairros, escolas municipais, matrículas, Ideb anos iniciais e finais. Clicar
   na região lista as escolas dela, com link para a página de cada escola.
6. A página da escola passa a dizer o bairro e a região.
7. Teclado e leitor de tela usam a tabela (a mesma informação do mapa).

## R4. Um .md próprio das regiões para o gestor de Maceió

> 02/01/2027 (spec 20270102-0053, D3): o PME 2015–2025 confirma a lista: as mesmas 8 regiões e bairros são as "Regiões
> Administrativas de Ensino" da SEMED (tabela 22, p. 51). Ver tarefa 18c.

Pedido do Thiago (02/01): "os achados sobre escolas devem ir para um .md do gestor maceió".

1. Arquivo novo na base do parceiro gestor de Maceió, só sobre as regiões: a tabela por região de R3.5 (escolas,
   matrículas, Ideb), para responder "como está a R5?" com número e fonte.
2. No mesmo arquivo, "O que difere entre as regiões": para cada indicador por escola (Ideb, nível socioeconômico,
   formação e regularidade docente, distorção, infraestrutura, porte, apoio pedagógico), se as regiões diferem mais do
   que o acaso explica, qual a maior e a menor, e o tamanho da diferença. Só vira frase o que passa no teste; o resto
   aparece como "sem diferença clara". Sempre com número de escolas, fonte, ano e o aviso de que correlação não é causa.
3. Por região, as escolas que se destacam para cima e para baixo no Ideb dentro da própria região (a comparação justa
   é com as vizinhas, não com a cidade inteira).
4. A correspondência de nomes do .md de 19/12 ("a confirmar") passa a vir do banco, a mesma da tela.
5. Texto curto, no padrão do gestor: números com fonte e o que eles sugerem, sem definição longa.

## R5. Na página da escola, as escolas da mesma região

Pedido do Thiago (02/01): "a página das escolas de maceió devem listar indicadores das escolas da mesma regional".

1. Na página de uma escola de Maceió, um bloco "Escolas da mesma região" com as escolas municipais da mesma região, uma por linha:
   nome (link), bairro, alunos, Ideb anos iniciais e finais, nível socioeconômico, formação adequada, distorção,
   infraestrutura.
2. A escola da página aparece destacada na lista; a última linha traz a mediana da região e a do município, para ler a
   escola contra as vizinhas.
3. A lista ordena por qualquer coluna; começa pelo nome (ordem neutra: a regra do sis2tea proíbe ranking de escolas na
   tela; ajuste de 02/01 na implementação).
4. Escola de rede estadual ou privada vê as municipais da região também (é o que há de indicador por escola), com o
   aviso de que a lista é da rede municipal.
5. Só em município com regiões; nos outros o bloco não aparece.
6. Leva para a comparação de escolas (spec à parte, ver abaixo): cada linha tem "Comparar com esta".

## Comparar escolas

Pedido do Thiago (02/01): "vamos criar uma alternativa de comparar escolas, assim como comparamos municípios". Vale
para qualquer escola do Brasil, não só Maceió, por isso tem spec própria:
[20270102-0039-comparar-escolas](../20270102-0039-comparar-escolas/requirements.md). Esta spec só liga as duas
(R5.6).

## Fora

- Regiões de outros municípios: o desenho serve para qualquer município com subdistritos no IBGE, mas só Maceió é
  carregado e conferido agora.
- Ponto exato de cada escola no mapa (latitude e longitude): o Censo Escolar não traz; fica para uma fonte futura.
- População e vagas por bairro no banco (hoje só no .md de 19/12).
- Telas do EduTrilha fora do Observatório (filtro por região nos painéis do gestor, cadastro de escola pela tela).
