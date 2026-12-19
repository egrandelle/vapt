# -*- coding: utf-8 -*-
"""O modo envelope do processo: ligado quando a CLI roda com --envelope, ou seja, quando quem chamou e o Claude.

Cada fase do job roda num processo novo (python -I -B -m vapt --envelope ...). Nesse modo, humano recusa render,
aprovar e entregar: so uma pessoa num terminal confirma esses atos. O estado e do processo, e fica aqui, na camada
0, para que quem recusa (humano) e quem liga (cli) nao precisem importar um ao outro.

Sem a CLI no processo (a tela, que roda em segundo plano), ninguem liga o modo e ele fica desligado. O modulo
importa so a biblioteca padrao e nada e lido nem gravado no import.
"""

_ativo = False


def ativo():
    """True quando este processo foi chamado com --envelope."""
    return _ativo


def definir(valor):
    """Grava o modo do processo, ligado ou desligado. A CLI chama no comeco de cada chamada, com o valor dela."""
    global _ativo
    _ativo = bool(valor)
