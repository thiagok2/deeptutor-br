# Requirements: Fonte em todas as respostas, com página em HTML

Status: aprovado em 26/12/2026 (com as respostas assumidas).

## Introdução

Pedido do Thiago (26/12/2026), a partir de uma resposta do parceiro de normas de Maceió que citou "(normas-casos)" e
artigos, mas terminou sem a linha de fonte: **citar a fonte (.md da base) deve ser regra de todos os parceiros e conversas,
e no fim a resposta referencia o .md, aberto como página HTML.**

Como está hoje:
- A spec 20261224-0154 (fontes rastreáveis) já faz o caminho completo para **o parceiro do gestor de Maceió**: a alma
  manda terminar com `Fonte: arquivo.md`; a tela mostra essa linha menor e transforma cada arquivo que tem página em link
  para `/fontes/<nome>`; um script gera as páginas (38 arquivos), com leitura crítica pela IA antes (anotação).
- A regra "Fonte:" está nas almas dos 24 parceiros de gestor municipais e uma vez na de Alagoas. **Não está** nos parceiros
  de normas (Maceió, Alagoas) nem nos especialistas (Matemática e Língua Portuguesa 9º ano).
- As bases somam cerca de 250 `.md`: 207 de gestor, 36 de normas, 3 de mercado, mais os dos especialistas.
- Cada resposta já registra os arquivos que a busca (`rag`) trouxe (ex.: `normas-casos:CASO-infrequencia-e-abandono.md`).

## Glossário

- **Linha da fonte**: a última linha da resposta, `Fonte: arquivo.md, outro.md`.
- **Página da fonte**: o `.md` mostrado em HTML no Tutor (`/fontes/<nome>`), com o visual do Tutor.
- **Arquivos consultados**: os que a busca devolveu naquela resposta.

## Requisitos

### R1. Regra igual em todas as almas

**User story:** como professor ou gestor, quero saber de onde veio cada resposta, em qualquer parceiro.

1. Toda alma de parceiro com base de conhecimento DEVE ter a mesma regra: terminar a resposta com `Fonte:` e os nomes dos
   `.md` usados (até 3, os que mais pesaram), sem inventar nome.
2. A regra DEVE estar num bloco só, com o mesmo texto em todas as almas, para manter fácil (trocar num lugar e publicar).
3. Resposta que não usou a base (recusa fora do tema, conversa curta) NÃO DEVE ter linha de fonte.

### R2. O sistema confere a linha da fonte

**User story:** como responsável pelo Tutor, não quero depender só do modelo lembrar ou acertar o nome.

1. QUANDO a resposta tem linha de fonte, o sistema DEVE manter só os nomes que estão entre os arquivos consultados
   (nome inventado sai).
2. QUANDO a resposta usou a busca e não tem linha de fonte, o sistema DEVE acrescentar `Fonte:` com os arquivos mais
   consultados (até 3).
3. A conferência NÃO DEVE mudar o resto do texto da resposta.
4. Vale para parceiros conversados direto e para a consulta a parceiro dentro da conversa do professor e do gestor
   (especialista, normas, gestor).

### R3. Página em HTML para todo arquivo citável

**User story:** como professor ou gestor, quero clicar na fonte e ler o texto, não um `.md`.

1. Todo `.md` das bases dos parceiros DEVE ter página em `/fontes/<nome>`, gerada por script, sem IA.
2. Arquivos ainda sem leitura crítica (fora do piloto de Maceió) DEVEM ter página mesmo assim, com o conteúdo do arquivo
   e sem os trechos que são instrução para o modelo (ex.: linhas "Uso:"), e com o aviso discreto "texto da base, sem revisão".
3. Nomes de arquivo DEVEM ser únicos entre as bases (já é regra da publicação); o script DEVE parar se achar repetido.
4. A página DEVE ter o visual do Tutor e funcionar impressa (como as de hoje).
5. Atualizar a base DEVE se resolver rodando o script de novo.

### R4. Link no fim da resposta

1. Cada nome da linha da fonte que tem página DEVE virar link (como hoje), em qualquer parceiro e conversa.
2. As páginas DEVEM ser vistas só por quem está logado (como hoje).

### R5. Publicação

1. Almas: publicar com o script que já existe (`publicar_alma.py` ou o da spec dos parceiros), só com ok do Thiago.
2. Páginas: vão junto com o deploy do Tutor (são arquivos do site).

## Perguntas (com a resposta que assumo se não houver outra)

1. Escopo = todos os parceiros com base (24 de gestor municipais, Alagoas, 2 de normas, 2 especialistas) e a consulta a
   parceiro dentro das conversas. A conversa comum sem base (sem `rag`) fica sem fonte. **Assumo que sim.**
2. R2.2 (o sistema acrescenta a fonte quando o modelo esquece): "consultado" não é garantia de "usado". **Assumo que sim**
   mesmo assim, com os mais consultados; prefiro fonte aproximada a nenhuma.
3. Leitura crítica pela IA (anotação) dos ~210 arquivos fora do piloto: **fica para depois**; agora só a página simples.
4. Arquivos de mercado (`conhecimento/mercado/`): especialista interno, ainda não publicado. **Assumo que entram** nas páginas
   (só quem tem acesso ao parceiro chega à resposta com o link).
