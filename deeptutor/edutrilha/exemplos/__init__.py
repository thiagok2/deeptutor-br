"""Cenários de exemplo prontos para as contas (specs/20270101-0050-exemplo-pme-maceio).

Um cenário é um pacote em ``exemplos/<nome>/``: materiais de leitura, páginas da Escrita com IA e conversas já
respondidas. O montador (``montar``) gera os materiais a partir das bases em ``conhecimento/``; o semeador
(``semear``) copia o pacote para as contas, sem IA, pelos mesmos serviços das rotas; ``conversas`` exporta do ensaio
local e importa nas contas.
"""
