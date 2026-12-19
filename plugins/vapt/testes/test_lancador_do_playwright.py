# -*- coding: utf-8 -*-
"""O lancamento do Chromium pelo Playwright nos quatro usos do motor, com um Playwright falso.

Os quatro usos: a medida fria (navegador.conferir), o render (navegador.imprimir), a janela da tela
(navegador.Janela._abrir) e o Chromium aberto da tela (aberto._Fio._abrir). O Playwright falso grava os argumentos de
cada launch_persistent_context e a ordem das chamadas ao contexto, e o teste compara com os valores escritos aqui,
copiados do codigo, com o tipo de cada um. Nenhum Chromium abre.

Valem tambem: cada chamada recebe lista e dicionario novos (mudar o que uma chamada recebeu nao muda a seguinte nem as
constantes do navegador), o uso desconhecido falha e o launch_persistent_context aparece uma vez so no motor.

O launch que falha: cada uso devolve o ErroNavegador com a frase escrita aqui, sem causa ligada, e fecha o que abriu
na mesma ordem. O aberto grava no rastro o erro do proprio Playwright.
"""
import ast
import sys
import traceback
import types
from pathlib import Path
from types import SimpleNamespace

import pytest

from apoio.job import PASTA_PACOTE
from vapt import limites, rastro
from vapt.chromium import aberto as ab
from vapt.chromium import navegador, processos, servidor

VERSAO = '1.2.3'
PID_DRIVER = 4242
PID_CHROMIUM = 4343
IDENTIDADE = 77
URL_ENTRADA = 'http://127.0.0.1:1/entrada'
URL_CONTROLE = 'http://127.0.0.1:1/controle'
NOME_LANCAMENTO = 'launch_persistent_context'

# os argumentos de linha de comando de cada uso, escritos por extenso
ARGS_BASE = ['--disable-lcd-text', '--no-first-run', '--disable-background-networking', '--disable-component-update',
             '--disable-sync', '--disable-default-apps', '--disable-extensions',
             '--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1']
ARGS_RENDER = ARGS_BASE + ['--disable-gpu', '--force-color-profile=srgb']
ARGS_JANELA = ARGS_BASE + ['--no-proxy-server', '--disable-breakpad', '--start-maximized']
VIEWPORT = {'width': 1200, 'height': 800}
OPCOES_JANELA = {'headless': False, 'no_viewport': True, 'accept_downloads': False, 'service_workers': 'block',
                 'color_scheme': 'null'}


def _tempo_ms():
    return float(limites.valor('chromium.tempo_max_s')) * 1000


def _esperado(uso, perfil):
    """(args posicionais, kwargs, tipos dos kwargs) de cada uso."""
    t = _tempo_ms()
    if uso == 'medida':
        kw = {'headless': True, 'args': ARGS_BASE, 'viewport': VIEWPORT, 'device_scale_factor': 1, 'timeout': t}
        tipos = {'headless': bool, 'args': list, 'viewport': dict, 'device_scale_factor': int, 'timeout': float}
    elif uso == 'render':
        kw = {'headless': True, 'args': ARGS_RENDER, 'device_scale_factor': 1, 'timeout': t}
        tipos = {'headless': bool, 'args': list, 'device_scale_factor': int, 'timeout': float}
    elif uso == 'aberto':
        kw = {'headless': True, 'args': ARGS_BASE, 'viewport': VIEWPORT, 'device_scale_factor': 1, 'timeout': t,
              'accept_downloads': False, 'artifacts_dir': str(perfil / 'artefatos')}
        tipos = {'headless': bool, 'args': list, 'viewport': dict, 'device_scale_factor': int, 'timeout': float,
                 'accept_downloads': bool, 'artifacts_dir': str}
    else:
        kw = {'args': ARGS_JANELA, 'timeout': t, **OPCOES_JANELA}
        tipos = {'args': list, 'timeout': float, 'headless': bool, 'no_viewport': bool, 'accept_downloads': bool,
                 'service_workers': str, 'color_scheme': str}
    return (str(perfil),), kw, tipos


# ------------------------------------------------------------------ o Playwright falso
class _ErroFalso(Exception):
    pass


class _Pagina:
    def __init__(self, log):
        self.log = log

    def goto(self, url, wait_until=None):
        self.log.append(('pg.goto', url, wait_until))


class _Cdp:
    def __init__(self, log):
        self.log = log

    def send(self, metodo, params=None):
        self.log.append(('cdp.send', metodo))
        if metodo == 'Browser.getVersion':
            return {'product': 'HeadlessChrome/' + VERSAO}
        return {}


class _Navegador:
    def __init__(self, log):
        self.log = log

    @property
    def version(self):
        self.log.append('browser.version')
        return VERSAO


class _Contexto:
    def __init__(self, log):
        self.log = log
        self._paginas = []

    @property
    def pages(self):
        self.log.append('ctx.pages')
        return list(self._paginas)

    @property
    def browser(self):
        self.log.append('ctx.browser')
        return _Navegador(self.log)

    def set_default_timeout(self, t):
        self.log.append(('ctx.set_default_timeout', t))

    def new_page(self):
        self.log.append('ctx.new_page')
        pg = _Pagina(self.log)
        self._paginas.append(pg)
        return pg

    def new_cdp_session(self, pg):
        self.log.append('ctx.new_cdp_session')
        return _Cdp(self.log)

    def close(self):
        self.log.append('ctx.close')


class _Chromium:
    def __init__(self, pw):
        self.pw = pw

    def launch_persistent_context(self, *args, **kwargs):
        self.pw.lancamentos.append((args, kwargs))
        self.pw.log.append('launch')
        if self.pw.falha is not None:
            raise self.pw.falha
        return _Contexto(self.pw.log)


class _Pw:
    def __init__(self):
        self.log = []
        self.lancamentos = []
        self.falha = None  # o erro que o launch levanta, quando o Chromium nao abre
        self.chromium = _Chromium(self)
        # o caminho privado que aberto._driver le
        proc = SimpleNamespace(pid=PID_DRIVER)
        self._impl_obj = SimpleNamespace(_connection=SimpleNamespace(_transport=SimpleNamespace(_proc=proc)))

    def stop(self):
        self.log.append('pw.stop')


class _Gerente:
    def __init__(self, pw):
        self.pw = pw

    def __enter__(self):
        self.pw.log.append('pw.enter')
        return self.pw

    def __exit__(self, *exc):
        self.pw.log.append('pw.exit')
        return False

    def start(self):
        self.pw.log.append('pw.start')
        return self.pw


class _ServidorFalso:
    def __init__(self, pagina, fontes, intervalo_s=None):
        self.url_entrada = URL_CONTROLE
        self.marcador_controle = b'marcador'

    def __enter__(self):
        _ServidorFalso.log.append('srv.enter')
        return self

    def __exit__(self, *exc):
        _ServidorFalso.log.append('srv.exit')
        return False


@pytest.fixture
def pw_falso(monkeypatch):
    pw = _Pw()
    modulo = types.ModuleType('playwright.sync_api')
    modulo.Error = _ErroFalso
    modulo.sync_playwright = lambda: _Gerente(pw)
    monkeypatch.setitem(sys.modules, 'playwright.sync_api', modulo)
    monkeypatch.setattr(navegador, 'apontar_playwright', lambda: pw.log.append('apontar'))
    monkeypatch.setattr(ab, 'apontar_playwright', lambda: pw.log.append('apontar'))

    def medir(ctx, pg, url, familias, ids):
        pw.log.append('medir_na_pagina')
        return {'status': {}, 'larguras': {}, 'tintas': {}, 'cdp': {}}
    monkeypatch.setattr(navegador, 'medir_na_pagina', medir)
    monkeypatch.setattr(processos, 'amarrar_ao_processo', lambda: (pw.log.append('amarrar'), True)[1])
    monkeypatch.setattr(processos, 'identidade', lambda pid: IDENTIDADE)
    monkeypatch.setattr(processos, 'vivo', lambda pid, inicio: True)
    monkeypatch.setattr(processos, 'descendentes',
                        lambda pid: (pw.log.append(('descendentes', pid)), [(PID_CHROMIUM, 'chrome.exe')])[1])
    monkeypatch.setattr(_ServidorFalso, 'log', pw.log, raising=False)
    monkeypatch.setattr(servidor, 'ServidorFontes', _ServidorFalso)
    return pw


def _dono(pw, pasta):
    return SimpleNamespace(amarrar=processos.amarrar_ao_processo, pasta_temp=pasta,
                           _abriu=lambda: pw.log.append('dono._abriu'),
                           _falhou_abertura=lambda: pw.log.append('dono._falhou_abertura'),
                           _contar=lambda chave: pw.log.append(('dono._contar', chave)),
                           _desligar=lambda: pw.log.append('dono._desligar'),
                           _registrar_fecho=lambda *a: pw.log.append('dono._registrar_fecho'))


def _rodar(uso, pw, pasta):
    """Roda o chamador do uso uma vez. Devolve (perfil, resultado do chamador)."""
    del pw.log[:]
    if uso == 'medida':
        perfil = pasta / 'medida'
        return perfil, navegador.conferir(URL_ENTRADA, perfil, ['F'], ['l0'])
    if uso == 'render':
        perfil = pasta / 'render'
        return perfil, navegador.imprimir(URL_ENTRADA, lambda i: URL_ENTRADA, perfil, ['F'], [])
    if uso == 'janela':
        perfil = pasta / 'janela'
        perfil.mkdir(exist_ok=True)
        with navegador.Janela(perfil) as j:
            versao = j.versao
        return perfil, {'versao': versao, 'perfil_apagado': j.perfil_apagado}
    pasta.mkdir(exist_ok=True)
    fio = ab._Fio(_dono(pw, pasta))
    fio._abrir()
    perfil, chromium, versao = fio.perfil, list(fio.chromium), fio.versao
    fio._fechar_navegador(exigir_controle=False)
    fio._parar_playwright()
    return perfil, {'versao': versao, 'chromium': chromium, 'perfil_existe': perfil.exists()}


def _sequencia(uso, t):
    """A ordem das chamadas ao Playwright falso em cada uso, do apontar ao fecho."""
    versao = ['ctx.browser', 'ctx.browser', 'browser.version']
    if uso == 'medida':
        return (['apontar', 'pw.enter', 'launch', ('ctx.set_default_timeout', t), 'ctx.pages', 'ctx.new_page',
                 'medir_na_pagina'] + versao + ['ctx.close', 'pw.exit'])
    if uso == 'render':
        return (['apontar', 'pw.enter', 'launch', ('ctx.set_default_timeout', t), 'ctx.pages', 'ctx.new_page',
                 ('pg.goto', URL_ENTRADA, 'load'), 'ctx.new_cdp_session', ('cdp.send', 'DOM.enable'),
                 ('cdp.send', 'CSS.enable'), ('cdp.send', 'Page.enable')] + versao + ['ctx.close', 'pw.exit'])
    if uso == 'janela':
        return ['amarrar', 'apontar', 'pw.start', 'launch', ('ctx.set_default_timeout', t), 'ctx.pages',
                'ctx.new_page', 'ctx.new_cdp_session', ('cdp.send', 'Browser.getVersion'), 'ctx.close', 'pw.stop']
    # o aberto: o retrato dos filhos do driver fica entre o launch e o set_default_timeout
    return (['amarrar', 'apontar', 'pw.start', 'launch', ('descendentes', PID_DRIVER),
             ('ctx.set_default_timeout', t)] + versao
            + ['srv.enter', 'ctx.pages', 'ctx.new_page', ('pg.goto', URL_CONTROLE, 'load'), 'srv.exit', 'dono._abriu',
               'ctx.close', 'dono._registrar_fecho', 'pw.stop'])


USOS = ('medida', 'render', 'janela', 'aberto')


# ------------------------------------------------------------------ os quatro chamadores
@pytest.mark.parametrize('uso', USOS)
def test_cada_uso_lanca_com_os_argumentos_escritos(uso, pw_falso, tmp_path):
    perfil, _resultado = _rodar(uso, pw_falso, tmp_path)
    assert len(pw_falso.lancamentos) == 1
    args, kw = pw_falso.lancamentos[0]
    posicionais, esperado, tipos = _esperado(uso, perfil)
    assert args == posicionais and type(args[0]) is str
    assert kw == esperado
    assert {k: type(v) for k, v in kw.items()} == tipos


@pytest.mark.parametrize('uso', USOS)
def test_cada_uso_chama_o_contexto_na_mesma_ordem(uso, pw_falso, tmp_path):
    _perfil, resultado = _rodar(uso, pw_falso, tmp_path)
    assert pw_falso.log == _sequencia(uso, _tempo_ms())
    if uso in ('medida', 'render'):
        assert resultado['chromium'] == VERSAO
    elif uso == 'janela':
        assert resultado == {'versao': VERSAO, 'perfil_apagado': True}
    else:
        assert resultado == {'versao': VERSAO, 'chromium': [(PID_CHROMIUM, IDENTIDADE)], 'perfil_existe': False}


@pytest.mark.parametrize('uso', USOS)
def test_cada_chamada_recebe_lista_e_dicionario_novos(uso, pw_falso, tmp_path):
    _rodar(uso, pw_falso, tmp_path)
    _rodar(uso, pw_falso, tmp_path)
    (_a1, kw1), (_a2, kw2) = pw_falso.lancamentos
    assert kw1['args'] is not kw2['args']
    assert kw1['args'] is not navegador.ARGUMENTOS and kw1['args'] is not navegador.ARGUMENTOS_RENDER
    assert kw1['args'] is not navegador.ARGUMENTOS_JANELA
    # mexe no que as duas chamadas receberam: se lancar devolvesse a propria tabela, a terceira chamada herdaria
    for kw in (kw1, kw2):
        if 'viewport' in kw:
            assert kw['viewport'] is not navegador.JANELA_MEDIDA
            kw['viewport']['width'] = -1
        kw['args'].append('--mudado')
        kw['args'][0] = '--mudado'
    if 'viewport' in kw1:
        assert kw1['viewport'] is not kw2['viewport']
    perfil, _r = _rodar(uso, pw_falso, tmp_path)
    _a3, kw3 = pw_falso.lancamentos[-1]
    assert kw3 == _esperado(uso, perfil)[1]
    assert navegador.ARGUMENTOS == tuple(ARGS_BASE) and navegador.ARGUMENTOS_RENDER == tuple(ARGS_RENDER)
    assert navegador.ARGUMENTOS_JANELA == tuple(ARGS_JANELA)
    assert navegador.JANELA_MEDIDA == VIEWPORT and navegador.OPCOES_JANELA == OPCOES_JANELA


# ------------------------------------------------------------------ o launch que falha
FRASE_FALHA = 'launch falso falhou'
# a frase que cada uso devolve quando o Chromium nao abre, escrita por extenso
FRASES_DE_ERRO = {
    'medida': 'O Chromium do Playwright não abriu ou não respondeu a tempo.',
    'render': 'O Chromium do Playwright não abriu, não respondeu a tempo ou não gravou o PDF.',
    'janela': 'O Chromium com janela não abriu ou não respondeu a tempo.',
    'aberto': 'O Chromium aberto da tela não abriu.',
}
# o que cada uso chama no Playwright falso quando o launch falha, do apontar ao fecho
SEQUENCIAS_DA_FALHA = {
    'medida': ['apontar', 'pw.enter', 'launch', 'pw.exit'],
    'render': ['apontar', 'pw.enter', 'launch', 'pw.exit'],
    'janela': ['amarrar', 'apontar', 'pw.start', 'launch', 'pw.stop'],
    'aberto': ['amarrar', 'apontar', 'pw.start', 'launch', ('rastro', 'aberto_nao_abriu', '_ErroFalso'),
               ('dono._registrar_fecho', None, 0, True, False), 'pw.stop', 'dono._falhou_abertura'],
}


def _rodar_com_falha(uso, pw, pasta, monkeypatch):
    """Roda o chamador do uso com o launch que falha. Devolve (erro que saiu, estado depois)."""
    del pw.log[:]
    pw.falha = _ErroFalso(FRASE_FALHA)
    gravados = []

    def registrar(evento, erro, pasta=None, **kw):
        gravados.append(erro)
        pw.log.append(('rastro', evento, type(erro).__name__))
    monkeypatch.setattr(rastro, 'registrar', registrar)
    if uso in ('medida', 'render'):
        with pytest.raises(BaseException) as e:
            if uso == 'medida':
                navegador.conferir(URL_ENTRADA, pasta / uso, ['F'], ['l0'])
            else:
                navegador.imprimir(URL_ENTRADA, lambda i: URL_ENTRADA, pasta / uso, ['F'], [])
        return e.value, {'perfil_existe': (pasta / uso).exists(), 'rastro': gravados}
    if uso == 'janela':
        perfil = pasta / uso
        perfil.mkdir()
        j = navegador.Janela(perfil)
        with pytest.raises(BaseException) as e:
            with j:
                pass
        return e.value, {'perfil_existe': perfil.exists(), 'rastro': gravados, 'perfil_apagado': j.perfil_apagado,
                         'ctx': j.ctx, 'pw': j._pw, 'versao': j.versao}
    dono = _dono(pw, pasta)
    dono._registrar_fecho = lambda *a: pw.log.append(('dono._registrar_fecho',) + a)
    fio = ab._Fio(dono)
    with pytest.raises(BaseException) as e:
        fio._abrir()
    perfil = Path(pw.lancamentos[-1][0][0])
    return e.value, {'perfil_existe': perfil.exists(), 'rastro': gravados, 'sair': fio.sair, 'ctx': fio.ctx,
                     'pw': fio.pw, 'perfil': fio.perfil, 'chromium': fio.chromium, 'versao': fio.versao,
                     'driver': fio.driver}


@pytest.mark.parametrize('uso', USOS)
def test_launch_que_falha_da_o_mesmo_erro_e_fecha_na_mesma_ordem(uso, pw_falso, tmp_path, monkeypatch):
    erro, estado = _rodar_com_falha(uso, pw_falso, tmp_path, monkeypatch)
    # o erro: ErroNavegador exato, a frase do uso, sem causa ligada (raise ... from None)
    assert type(erro) is navegador.ErroNavegador
    assert str(erro) == FRASES_DE_ERRO[uso] and erro.args == (FRASES_DE_ERRO[uso],)
    assert erro.__cause__ is None and erro.__suppress_context__ is True
    assert erro.__context__ is pw_falso.falha
    assert len(pw_falso.lancamentos) == 1
    assert pw_falso.log == SEQUENCIAS_DA_FALHA[uso]
    if uso in ('medida', 'render'):
        # o perfil frio fica no disco: a proxima chamada o apaga antes de abrir
        assert estado == {'perfil_existe': True, 'rastro': []}
    elif uso == 'janela':
        assert estado == {'perfil_existe': False, 'rastro': [], 'perfil_apagado': True, 'ctx': None, 'pw': None,
                          'versao': None}
    else:
        assert estado == {'perfil_existe': False, 'rastro': [pw_falso.falha], 'sair': True, 'ctx': None, 'pw': None,
                          'perfil': None, 'chromium': [], 'versao': None, 'driver': (PID_DRIVER, IDENTIDADE)}
        # o rastro le o primeiro quadro do erro gravado: o _Fio._abrir do aberto
        quadros = [q for q, _linha in traceback.walk_tb(pw_falso.falha.__traceback__)]
        assert (quadros[0].f_globals['__name__'], quadros[0].f_code.co_qualname) == \
            ('vapt.chromium.aberto', '_Fio._abrir')
        assert quadros[-1].f_code.co_qualname == '_Chromium.launch_persistent_context'


# ------------------------------------------------------------------ o lancador
def test_lancar_com_uso_desconhecido_falha_sem_chamar_o_playwright(pw_falso, tmp_path):
    with pytest.raises(KeyError):
        navegador.lancar(pw_falso, tmp_path / 'p', 'outro', _tempo_ms())
    assert pw_falso.lancamentos == [] and pw_falso.log == []


def test_lancar_devolve_o_contexto_do_playwright(pw_falso, tmp_path):
    ctx = navegador.lancar(pw_falso, tmp_path / 'p', 'medida', _tempo_ms())
    assert isinstance(ctx, _Contexto) and pw_falso.log == ['launch']


def test_tabela_tem_os_quatro_usos():
    assert set(navegador.LANCAMENTOS) == {'medida', 'render', 'janela', 'aberto'}


# ------------------------------------------------------------------ uma chamada so no motor
def lancamentos_na_fonte(fonte):
    """[(linha, funcao)] de cada launch_persistent_context na fonte, como atributo ou como texto (getattr)."""
    achados = []

    def visitar(no, dono):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            dono = (dono + '.' if dono else '') + no.name
        if (isinstance(no, ast.Attribute) and no.attr == NOME_LANCAMENTO) or \
                (isinstance(no, ast.Constant) and no.value == NOME_LANCAMENTO):
            achados.append((no.lineno, dono))
        for filho in ast.iter_child_nodes(no):
            visitar(filho, dono)

    visitar(ast.parse(fonte), '')
    return achados


def test_detector_acha_o_lancamento_plantado():
    plantado = ('def a(pw):\n    return pw.chromium.launch_persistent_context("p")\n'
                'class B:\n    def c(self, pw):\n        return getattr(pw.chromium, "launch_persistent_context")\n')
    assert lancamentos_na_fonte(plantado) == [(2, 'a'), (5, 'B.c')]
    assert lancamentos_na_fonte('def a(pw):\n    return pw.chromium.launch("p")\n') == []


def test_launch_persistent_context_aparece_uma_vez_so_no_motor():
    achados = []
    for arq in sorted(PASTA_PACOTE.rglob('*.py')):
        if '__pycache__' in arq.parts:
            continue
        rel = arq.relative_to(PASTA_PACOTE).as_posix()
        achados += [(rel, dono) for _linha, dono in lancamentos_na_fonte(arq.read_text(encoding='utf-8'))]
    assert achados == [('chromium/navegador.py', 'lancar')]
