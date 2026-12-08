# -*- coding: utf-8 -*-
"""O Disparo dos testes: o de verdade, com o selo registrado no motor, e so a conferencia do console simulada.

Os falsos (sem selo ou com selo forjado) tem nome proprio e servem so aos testes de recusa."""
from contextlib import contextmanager

import pytest

from vapt import humano
from vapt.vocabulario import origem_do_disparo as vori

QUANDO = '2026-11-04T10:00:00-03:00'


def simular_console(mp):
    """Troca a conferencia do console pelo console do DA no MonkeyPatch dado. Devolve o modulo humano."""
    mp.setattr(humano, 'console_interativo', lambda: (True, None))
    return humano


@contextmanager
def console_do_da():
    """O console do DA simulado. Serve em fixture de modulo e em funcao comum, onde o fixture pessoa nao entra."""
    with pytest.MonkeyPatch.context() as mp:
        yield simular_console(mp)


def disparo(comando, *, meio=vori.MEIO_TERMINAL, alvo=None):
    """Um Disparo de verdade. terminal: humano.exigir com o console simulado. tela: exigir_tela numa sessao de teste
    (meio medicao e origem fixture_de_teste, como a tela em modo de teste), fechada aqui: conferir nao olha a sessao."""
    if meio == vori.MEIO_TERMINAL:
        with console_do_da():
            return humano.exigir(comando)
    sessao = humano.abrir_sessao_tela(teste=True)
    try:
        return humano.exigir_tela(comando, sessao, confirmado=True, alvo=alvo)
    finally:
        humano.fechar_sessao_tela(sessao)


def registro(meio=vori.MEIO_TERMINAL, usuario='teste', maquina='teste', quando=QUANDO):
    """O registro() de um Disparo, para os arquivos gravados a mao."""
    return {'meio': meio, 'usuario': usuario, 'maquina': maquina, 'quando': quando}


class DisparoFalso:
    """So registro(), sem selo: o motor tem de recusar."""

    def registro(self):
        return registro()


def disparo_forjado(comando):
    """Um Disparo com selo que o motor nunca emitiu."""
    return humano.Disparo(comando=comando, meio=vori.MEIO_TELA, usuario=None, maquina=None, quando='x', selo='forjado')


def ambiente_limpo(monkeypatch):
    for v in humano.VARIAVEIS_DO_CLAUDE + humano.VARIAVEIS_DO_PAINEL + tuple(humano.MARCAS_DO_PAINEL):
        monkeypatch.delenv(v, raising=False)
    from vapt import cli
    monkeypatch.setattr(cli._Analisador, 'modo_envelope', False, raising=False)
