# -*- coding: utf-8 -*-
"""O render so com o Disparo da conferencia: o CLI sem atalho, as confirmacoes, o NUL na entrada e o console com
teclas injetadas."""
import ctypes
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

from apoio import pagina as apag
from apoio import render as rap
from vapt.render import execucao
from vapt.render import linkados
from vapt.resultado import Codigo

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')


VARIAVEIS_DO_CLAUDE = ('CLAUDECODE', 'CLAUDE_CODE_ENTRYPOINT', 'CLAUDE_CODE_SESSION_ID', 'CLAUDE_PID', 'AI_AGENT',
                       'TERM_PROGRAM', 'CLAUDE_AGENT_SDK_VERSION')


def _ambiente_sem_claude():
    return {k: v for k, v in os.environ.items() if k not in VARIAVEIS_DO_CLAUDE}


def _filho_em_console_novo(codigo, stdin=None, env=None, injetar=None):
    """Roda python -c codigo num console novo (como o ataque do revisor) e, opcionalmente, injeta teclas nele. Com
    teclas, o filho grava um marcador quando o Python dele sobe, e as teclas vao depois dele."""
    with tempfile.TemporaryDirectory() as pasta:
        marcador = Path(pasta) / 'subiu'
        if injetar is not None:
            codigo = 'open(%r, "w").close();' % str(marcador) + codigo
        p = subprocess.Popen([sys.executable, '-c', codigo], creationflags=subprocess.CREATE_NEW_CONSOLE, stdin=stdin,
                             env=env)
        if injetar is not None:
            _injetar(p.pid, injetar, marcador)
        return p.wait(timeout=600)


def _injetar(pid, texto, marcador):
    from ctypes import wintypes
    k32 = ctypes.WinDLL('kernel32', use_last_error=True)
    # o filho no console novo ja rodando (o marcador), pela sondagem com teto do apoio
    apag.esperar_ate(marcador.exists, apag.ESPERA_S)

    class KEY(ctypes.Structure):
        _fields_ = [('bKeyDown', wintypes.BOOL), ('wRepeatCount', wintypes.WORD), ('wVirtualKeyCode', wintypes.WORD),
                    ('wVirtualScanCode', wintypes.WORD), ('UnicodeChar', wintypes.WCHAR),
                    ('dwControlKeyState', wintypes.DWORD)]

    class U(ctypes.Union):
        _fields_ = [('KeyEvent', KEY), ('pad', ctypes.c_byte * 16)]

    class REC(ctypes.Structure):
        _fields_ = [('EventType', wintypes.WORD), ('Event', U)]
    k32.FreeConsole()
    if not k32.AttachConsole(pid):
        return
    k32.CreateFileW.restype = wintypes.HANDLE
    h = k32.CreateFileW('CONIN$', 0xC0000000, 3, None, 3, 0, None)
    recs = (REC * (2 * len(texto)))()
    for i, ch in enumerate(texto):
        for j, baixo in enumerate((1, 0)):
            r = recs[2 * i + j]
            r.EventType = 1
            r.Event.KeyEvent.bKeyDown = baixo
            r.Event.KeyEvent.wRepeatCount = 1
            r.Event.KeyEvent.UnicodeChar = ch
            r.Event.KeyEvent.wVirtualKeyCode = 0x0D if ch == '\r' else 0
    n = wintypes.DWORD()
    k32.WriteConsoleInputW(wintypes.HANDLE(h), recs, len(recs), ctypes.byref(n))
    k32.CloseHandle(wintypes.HANDLE(h))
    k32.FreeConsole()


def test_renderizar_recusa_disparo_que_nao_veio_da_conferencia(tmp_path):
    from vapt import humano
    job = rap.job_revisao(tmp_path, rap.psd_render(tmp_path / 'o' / 'kv.psd'))
    with pytest.raises((humano.ErroHumano, execucao.ErroRender)):
        execucao.renderizar(job, disparo={'meio': 'terminal', 'usuario': 'x', 'maquina': 'y', 'quando': 'z'})
    assert not (job / 'render' / 'origem' / 'master.png').exists()


def test_cli_nao_tem_atalho_que_pula_a_conferencia():
    import inspect

    from vapt import render
    from vapt.specs import confirmar
    for f in (render._render, render._linkado_confirmar):
        assert list(inspect.signature(f).parameters) == ['args']
    assert 'disparo' in inspect.signature(confirmar.sessao).parameters
    assert 'disparo' in inspect.signature(linkados.confirmar).parameters


def test_confirmacoes_exigem_disparo_conferido(tmp_path):
    from vapt import humano
    from vapt.specs import confirmar
    with pytest.raises(humano.ErroHumano):
        linkados.confirmar(tmp_path, 'u', 'entrada/campanha/x.png', disparo={'usuario': 'x', 'maquina': 'y'})
    with pytest.raises(humano.ErroHumano):
        confirmar.sessao(tmp_path, disparo=None, entrada=lambda _p: 's')


def test_nul_na_entrada_e_recusado_mesmo_com_console(tmp_path):
    """No Windows, isatty() da verdadeiro para NUL; a conferencia pelo modo de console recusa."""
    saida = tmp_path / 'r.txt'
    codigo = ('from vapt import humano;'
              'open(r"%s","w").write(repr(humano.console_interativo()))' % saida)
    _filho_em_console_novo(codigo, stdin=subprocess.DEVNULL, env=_ambiente_sem_claude())
    ok, motivo = eval(saida.read_text())
    assert ok is False and motivo == 'entrada_sem_console'
    _filho_em_console_novo(codigo, env=_ambiente_sem_claude())
    # o console novo de verdade passa (risco residual declarado), menos quando o teste roda num processo aberto pelo
    # Claude: o console novo continua filho de claude.exe, e a conferencia dos pais recusa (decisoes-v1.md, 160)
    from vapt import plataforma
    pais = plataforma.obter().processos_ancestrais(64)
    esperado = (False, 'terminal_do_claude') if any(n.lower() == 'claude.exe' for n in pais) else (True, None)
    assert eval(saida.read_text()) == esperado


def test_console_novo_com_teclas_injetadas_por_processo_do_claude_e_recusado(tmp_path):
    """O ataque do revisor (r4): processo aberto pelo Claude abre console novo e escreve "sim" nele."""
    job = rap.job_revisao(tmp_path, rap.psd_render(tmp_path / 'o' / 'kv.psd'))
    env = dict(os.environ, CLAUDE_CODE_SESSION_ID='sessao-de-teste')
    codigo = 'import sys;from vapt import cli;sys.exit(cli.principal(["render","--job",r"%s"]))' % job
    rc = _filho_em_console_novo(codigo, env=env, injetar='sim\rsim\r')
    assert rc == int(Codigo.RECUSADO)
    assert not (job / 'render' / 'origem' / 'master.png').exists()
