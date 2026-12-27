"""Prática do aluno sem IA (specs/20261227-0037-pratica-do-aluno).

O aluno não é conta do DeepTutor: tem a sessão própria da Prática (``sessao``) e só alcança ``/api/edutrilha/aluno``.
Tudo dele fica no Postgres do EduTrilha (esquema ``tutor``), por um pool de conexões com limite (``banco``).
"""
