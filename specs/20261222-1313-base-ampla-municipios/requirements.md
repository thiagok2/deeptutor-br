# Requisitos: base ampla de todos os municípios

Pedido do Thiago em 22/12/2026: "além das redes alvo dos testes, que terão seu perfil gestor, vamos criar uma base ampla com dados de todos os municípios, comparações, oportunidades etc., com tudo o que carregamos em nossa base. Assim, quando atualizarmos, fica mais fácil."

## O problema de hoje

- A base do gestor (`conhecimento/gestor/`) tem 100 arquivos, todos de quatro redes: Maceió, Murici, Palmeira dos Índios e a rede estadual de Alagoas. Cada rede tem cerca de 21 arquivos, feitos por scripts diferentes, e uma síntese escrita à mão.
- O Observatório já mostra qualquer município, mas o parceiro do gestor não sabe nada das outras redes. Ele não responde "quem no estado ganha mais VAAR por aluno?" nem "com quem Murici se parece?".
- Cada carga nova (Siconfi, Saeb, VAAR) pede rodar vários scripts à mão. É fácil a base e o Observatório ficarem com números diferentes.

## O que se quer

1. **Uma ficha por município**, com a rede municipal, gerada só a partir do banco do Observatório, sem texto escrito à mão.
2. **Tudo o que já está carregado**, organizado pelas perguntas do gestor:
   - **Quem é:** população, alunos da rede, renda e CadÚnico, porte.
   - **Resultado:** Ideb dos anos iniciais e finais de 2019 a 2025, aprendizado adequado no Saeb (5º e 9º ano), alfabetização, distorção idade-série e escolas com Ideb de referência.
   - **Dinheiro:**
     - gasto com educação por aluno;
     - Fundeb;
     - VAAR de 2023 a 2026;
     - o que deixou de entrar em 2025 e 2026;
     - a estimativa para 2027;
     - receita corrente e repasses do FNDE.
   - **Oferta:** pública e privada, creche e pré-escola, tempo integral.
   - **Oportunidades:** as alavancas do plano de ganho com valor (abandono, aprendizado adequado, condições do VAAR), da maior para a menor.
   - **Posição no estado:** em que lugar a rede fica em cada critério do ranking do ganho, e quanto falta para a mediana do estado.
   - **Com quem comparar:** os municípios parecidos (mesmo estado, população mais próxima) e a diferença em cada indicador.
3. **Arquivos do estado:**
   - o ranking do ganho em cada critério;
   - quem mais perdeu VAAR por aluno;
   - quem ganha e quem perde em 2027;
   - a lista de redes com resultado a conferir.
4. **As mesmas regras do Observatório:**
   - comparações só relativas (por aluno, por habitante, em % ou em variação), com o total em reais ao lado, nunca como critério;
   - cada número com o ano e a fonte;
   - "não se sabe" é diferente de "não": dado ausente aparece como ausente, não como zero;
   - resultado fora do comum leva o aviso "a conferir", com a mesma regra do Observatório (`a_conferir.py`);
   - estimativa é faixa e não promessa de valor.
5. **Atualizar com um comando.** Depois de uma carga nova, um comando refaz todas as fichas. Arquivo que não mudou continua igual, para a diferença no Git mostrar só o que mudou. Cada ficha diz a data dos dados.
6. **Um lugar só para a lógica.** As contas vêm das mesmas funções que servem o Observatório (comparação, plano de ganho, ranking, aviso). Se o Observatório muda uma regra, a base muda junto.
7. **As redes alvo continuam como estão.** Os arquivos detalhados e as sínteses de Maceió, Murici, Palmeira e da Seduc ficam. A ficha delas também é gerada, para todas as redes terem o mesmo formato.

## Fora deste pedido

- Escrever síntese à mão para cada município.
- Dados de escola de cada município, além do agregado: só nas redes alvo, como hoje.
- Investigar casos pontuais de outros municípios: a base informa, mas não abre investigação (regra de 20/12/2026).

## Organização (decisão do Thiago, 22/12/2026)

- **Escopo: Alagoas.** As 102 redes municipais.
- **Três tipos de base:**
  1. **Comum:** as regras de financiamento (Fundeb, VAAR, ICMS educacional, FNDE; hoje uma base separada), o PNE e o PME, a metodologia e o panorama de Alagoas (números do estado). É a mesma para todos; o especialista de finanças, que é geral, também usa esta base.
  2. **Base da rede:** os arquivos detalhados de cada município que fechar contrato com a ferramenta (hoje Maceió, Murici e Palmeira) e da Seduc.
  3. **Municípios de Alagoas:** as 102 fichas e os arquivos do estado (ranking do ganho, perdas e 2027, resultado a conferir), para comparar.
- **Quem usa o quê** (o DeepTutor junta até 3 bases por parceiro; o desenho usa as 3):

| Parceiro | Bases |
|---|---|
| Gestor de um município com contrato | comum + a sua rede + municípios de Alagoas |
| Gestor de Alagoas (Seduc) | comum + Seduc + municípios de Alagoas |
| Especialista de finanças | comum + municípios de Alagoas |

- **O gestor de Alagoas acessa todas as redes** pelas 102 fichas. Os arquivos detalhados das redes com contrato não cabem como quarta base. As sínteses integradas delas já entram na base da Seduc como extras, como hoje.
- **Município novo com contrato:** ganha a sua base detalhada, e a ficha dele continua na base geral.
