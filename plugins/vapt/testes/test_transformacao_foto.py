# -*- coding: utf-8 -*-
"""Foto dos seis lugares que levam uma caixa do documento ao formato pela transformacao do elemento.

Cada lugar recebe 500 entradas de semente fixa, com e sem sx e sy, com numeros inteiros e com floats. A foto e o
sha do repr das saidas, com o tipo de cada numero: um lugar que passe a converter 5 em 5.0 muda o sha.
  - render.derivado._caixa
  - tela.estado._mapear
  - derivacao.proposta._no_formato
  - derivacao.proposta.caixa_visivel
  - tela.edicao._levar
  - render.filho.colocar_transformada (o canvas inteiro entra pelo sha dos bytes)
Duas fotos a mais:
  - um_eixo: a transformacao com so sx ou so sy, nos quatro lugares que leem os dois (derivado._caixa,
    estado._mapear, proposta._no_formato e colocar_transformada); o erro de uma entrada entra como saida. Uma
    leitura que trate sx e sy juntos muda o sha.
  - estado._mapear sem _arred: a conta antes do arredondamento de 4 casas, que esconde a ordem das operacoes.

As tres copias da escala por igual que voltam a 1 com a largura zero ficam num teste de falha esperada: ele exige
que concordem com a regra da tela (edicao._eixos_da_caixa, a mesma de edicao._transformacao).

Os shas de FOTOS ficam fixos. So se regravam com o numero de uma decisao do Duda, citado no commit que os troca."""
import random

import pytest

from apoio.foto import ou_erro, rep, sha_das_saidas
from vapt.derivacao import galeria as mg
from vapt.derivacao import proposta
from vapt.derivacao import solver as mod_solver
from vapt.derivacao import validacao as mod_validacao
from vapt.render import derivado
from vapt.render import filho
from vapt.tela import edicao
from vapt.tela import estado as te

CASOS = 500
CASOS_UM_EIXO = 100
SEMENTE = 20261214

# A foto fixa. So se regrava com o numero de uma decisao do Duda.
FOTOS = {
    'derivado._caixa': '34ff7abc41fe0f429db0768b98405d1051b739e1b4ec8a5e84495737bf188349',
    'edicao._levar': '9a90e143da2bd88ab7fec5574eadabb1b42af5c4c0a452599e3490239ff826b7',
    'estado._mapear': '5650ec91cd551c261a7c29372e34d07c48a76549c3f51cad17453a12a25f4a28',
    'filho.colocar_transformada': '5e16f6c899f8f556e108609b61e092dfb54f79efe3345867f84f6c29cb9b8044',
    'proposta._no_formato': '78cc1819a6ffcc43b9b8ab5155c0a25007c0dc2305c0ef1ccfc75e6f4725f463',
    'proposta.caixa_visivel': '9c24e9426c1ea0e997a7d8959f61a023f7db0d40fab55c604ecaad3e40189bf9',
    'um_eixo': '1e77953f51e35e5c5779c1783abef57f2bd09538bf2d04c5744e08ee11e2cd44',
    'estado._mapear sem _arred': '42d0497f8b01458c2db882b5f12f2546d667155d0f00b038c7f8f8878e3ac2b4',
}


# ------------------------------------------------------------------ as entradas
def _num(rng, lo, hi):
    """Metade inteiro, metade float. O float vem cheio ou com poucas casas."""
    x = lo + (hi - lo) * rng.random()
    tipo = rng.randrange(3)
    if tipo == 0:
        return int(round(x))
    if tipo == 1:
        return round(x, rng.randrange(1, 7))
    return x


def _escala(rng):
    tipo = rng.randrange(3)
    if tipo == 0:
        return rng.randrange(1, 4)
    return 0.05 + 3.0 * rng.random() if tipo == 1 else round(0.05 + 3.0 * rng.random(), 6)


def _caixa(rng, lo=-500, hi=2000, minimo=0):
    x0, y0 = _num(rng, lo, hi), _num(rng, lo, hi)
    return [x0, y0, x0 + abs(_num(rng, minimo, 900)), y0 + abs(_num(rng, minimo, 900))]


def _tr(rng):
    tr = {'s': _escala(rng), 'origem_doc': [_num(rng, -200, 900), _num(rng, -200, 900)],
          'destino': [_num(rng, -900, 2000), _num(rng, -900, 2000)]}
    if rng.randrange(2):
        tr['sx'], tr['sy'] = _escala(rng), _escala(rng)
    tr['recorte_doc'] = _caixa(rng)
    return tr


def _entradas_caixa(semente, casos=CASOS):
    rng = random.Random(semente)
    return [(_tr(rng), _caixa(rng)) for _ in range(casos)]


def _entradas_visivel(semente):
    rng = random.Random(semente)
    saida = []
    for _ in range(CASOS):
        m = _caixa(rng, minimo=1)
        lado = rng.randrange(6)
        if lado == 0:
            m[2] = m[0]
        elif lado == 1:
            m[2], m[3] = m[0], m[1]
        el = {'caixa': m, 'caixa_doc': _caixa(rng)}
        if rng.randrange(2):
            el['escala_na_mestre'] = _escala(rng)
        saida.append((el, _caixa(rng, minimo=1), _caixa(rng)))
    return saida


def _entradas_levar(semente):
    rng = random.Random(semente)
    saida = []
    for _ in range(CASOS):
        s = _escala(rng)
        sx, sy = (s, s) if rng.randrange(2) else (_escala(rng), _escala(rng))
        t = (sx, sy, [_num(rng, -200, 900), _num(rng, -200, 900)], [_num(rng, -900, 2000), _num(rng, -900, 2000)])
        saida.append((t, _caixa(rng)))
    return saida


def _entradas_colocar(semente, casos=CASOS):
    """Asset pequeno com cor e alfa sorteados, num canvas 48 x 32."""
    import numpy as np
    from PIL import Image
    rng = random.Random(semente)
    saida = []
    for _ in range(casos):
        w, h = 4 + rng.randrange(20), 4 + rng.randrange(14)
        ax, ay = rng.randrange(-20, 60), rng.randrange(-20, 60)
        caixa_asset = [ax, ay, ax + w, ay + h]
        px = np.frombuffer(bytes(rng.randrange(256) for _ in range(w * h * 4)), np.uint8).reshape(h, w, 4)
        img = Image.fromarray(np.ascontiguousarray(px), 'RGBA')
        r0, r1 = _num(rng, ax - 4, ax + w / 2.0), _num(rng, ay - 4, ay + h / 2.0)
        recorte = [r0, r1, _num(rng, ax + w / 2.0, ax + w + 4), _num(rng, ay + h / 2.0, ay + h + 4)]
        s = 0.25 + 2.5 * rng.random() if rng.randrange(2) else rng.randrange(1, 3)
        tr = {'s': s, 'origem_doc': [_num(rng, ax - 5, ax + 5), _num(rng, ay - 5, ay + 5)],
              'destino': [_num(rng, -10, 40), _num(rng, -10, 28)], 'recorte_doc': recorte,
              'sangra': {k: bool(rng.randrange(2)) for k in ('esq', 'topo', 'dir', 'base')}}
        if rng.randrange(2):
            tr['sx'], tr['sy'] = 0.25 + 2.5 * rng.random(), 0.25 + 2.5 * rng.random()
        saida.append((img, caixa_asset, tr))
    return saida


# ------------------------------------------------------------------ os seis lugares
def _colocar(img, caixa_asset, tr):
    canvas = filho.Canvas(48, 32)
    n = filho.colocar_transformada(canvas, img, caixa_asset, tr)
    return n, canvas.C, canvas.A


LUGARES = {
    'derivado._caixa': (lambda: _entradas_caixa(SEMENTE + 1), lambda e: derivado._caixa(e[0], e[1])),
    'estado._mapear': (lambda: _entradas_caixa(SEMENTE + 2), lambda e: te._mapear(e[1], e[0])),
    'proposta._no_formato': (lambda: _entradas_caixa(SEMENTE + 3), lambda e: proposta._no_formato(e[0], e[1])),
    'proposta.caixa_visivel': (lambda: _entradas_visivel(SEMENTE + 4), lambda e: proposta.caixa_visivel(*e)),
    'edicao._levar': (lambda: _entradas_levar(SEMENTE + 5), lambda e: edicao._levar(*e)),
    'filho.colocar_transformada': (lambda: _entradas_colocar(SEMENTE + 6), lambda e: _colocar(*e)),
}


def foto_do_lugar(nome):
    gerar, chamar = LUGARES[nome]
    return sha_das_saidas(chamar(e) for e in gerar())


def test_entradas_cobrem_int_float_e_sx():
    """O gerador cria entradas dos dois tipos, com e sem sx e sy. Sem isso a foto nao guardaria o tipo."""
    trs = [tr for tr, _c in _entradas_caixa(SEMENTE + 1)]
    numeros = [v for tr in trs for v in tr['origem_doc'] + tr['destino'] + [tr['s']]]
    assert any(isinstance(v, int) for v in numeros) and any(isinstance(v, float) for v in numeros)
    assert any('sx' in tr for tr in trs) and any('sx' not in tr for tr in trs)
    assert any(isinstance(tr['s'], int) and 'sx' not in tr and all(isinstance(v, int) for v in tr['origem_doc'])
               for tr in trs)
    assert rep(5) != rep(5.0) and rep([1, 2.0]) == '[i1,f2.0]'


@pytest.mark.parametrize('nome', sorted(LUGARES))
def test_foto_do_lugar(nome):
    assert foto_do_lugar(nome) == FOTOS.get(nome), nome


# ------------------------------------------------------------------ so sx ou so sy
UM_EIXO = ('derivado._caixa', 'estado._mapear', 'proposta._no_formato', 'filho.colocar_transformada')


def _um_eixo(tr, rng):
    """A transformacao com uma escala de eixo so, sx ou sy, sorteada; a outra fica sem chave."""
    tr = {k: v for k, v in tr.items() if k not in ('sx', 'sy')}
    tr[rng.choice(('sx', 'sy'))] = _escala(rng)
    return tr


def _entradas_um_eixo(nome, semente):
    rng = random.Random(semente)
    if nome == 'filho.colocar_transformada':
        return [(img, ca, _um_eixo(tr, rng)) for img, ca, tr in _entradas_colocar(semente, CASOS_UM_EIXO)]
    return [(_um_eixo(tr, rng), c) for tr, c in _entradas_caixa(semente, CASOS_UM_EIXO)]


def foto_um_eixo():
    saidas = []
    for k, nome in enumerate(UM_EIXO):
        chamar = LUGARES[nome][1]
        saidas += [(nome, ou_erro(chamar, e)) for e in _entradas_um_eixo(nome, SEMENTE + 10 + k)]
    return sha_das_saidas(saidas)


def test_entradas_de_um_eixo_tem_so_sx_ou_so_sy():
    for k, nome in enumerate(UM_EIXO):
        trs = [e[-1] if nome == 'filho.colocar_transformada' else e[0]
               for e in _entradas_um_eixo(nome, SEMENTE + 10 + k)]
        assert all(('sx' in tr) != ('sy' in tr) for tr in trs), nome
        assert any('sx' in tr for tr in trs) and any('sy' in tr for tr in trs), nome


def test_foto_com_um_eixo():
    assert foto_um_eixo() == FOTOS.get('um_eixo')


# ------------------------------------------------------------------ a conta de _mapear sem o arredondamento
def test_foto_do_mapear_sem_arredondar(monkeypatch):
    """estado._mapear com _arred trocado pela identidade: a foto ve a ordem da conta, que as 4 casas escondem."""
    monkeypatch.setattr(te, '_arred', lambda v: v)
    assert foto_do_lugar('estado._mapear') == FOTOS.get('estado._mapear sem _arred')


# ------------------------------------------------------------------ as tres copias da escala por igual
# (caixa no formato, caixa na mestre): a comum, a de largura zero e uma desproporcional
PARES = [([10.0, 20.0, 110.0, 70.0], [0.0, 0.0, 50.0, 25.0]),
         ([20.0, 20.0, 20.0, 100.0], [10.0, 10.0, 10.0, 50.0]),
         ([0.0, 0.0, 30.0, 60.0], [5.0, 5.0, 15.0, 35.0])]


def _regra_da_tela(c, m):
    """A escala por igual da tela: a largura sobre a largura; com a largura zero, a altura sobre a altura."""
    return edicao._eixos_da_caixa(c, m)[0]


def _da_galeria(c, m, monkeypatch):
    """galeria._resolver: a escala k que ele da a caixa_asset da mestre sintetica, lida pela altura."""
    pegos = []

    def resolver(sint, *a, **k):
        pegos.extend(sint)
        return [x['caixa'] for x in sint], None, None
    monkeypatch.setattr(mod_solver, 'resolver', resolver)
    cf = {'W': 1000.0, 'H': 1000.0, 'kv': {'elementos': [{'id': 'el1', 'caixa': m, 'sangra': {}}]},
          '_figura': None, 'regras': {'el1': None}, 'areas': None}
    mg._resolver(cf, {'el1': c}, {})
    a = pegos[0]['caixa_asset']
    return (a[3] - a[1]) / (m[3] - m[1])


def _do_solver(c, m, _mp):
    """solver.membro_no_formato: o membro do tamanho do bloco, sem deslocamento, lido pela altura."""
    out = mod_solver.membro_no_formato({'caixa': c, 'caixa_kv': m}, {'caixa': m}, 0.0, 0.0, 1.0, 1.0)
    return (out[3] - out[1]) / (m[3] - m[1])


def _da_validacao(c, m, _mp):
    """validacao.membros_no_formato sem por_eixo: o membro do tamanho do bloco, lido pela altura."""
    (_r, _c, out), = mod_validacao.membros_no_formato(
        {'caixa_kv': m, 'membros_caixas': [{'raiz': 1, 'classe': 'base', 'caixa': m}]}, c)
    return (out[3] - out[1]) / (m[3] - m[1])


COPIAS = {'galeria._resolver': _da_galeria, 'solver.membro_no_formato': _do_solver,
          'validacao.membros_no_formato': _da_validacao}


def test_regra_da_tela_na_largura_zero_usa_a_altura():
    assert _regra_da_tela(*PARES[0]) == pytest.approx(2.0)
    assert _regra_da_tela(*PARES[1]) == pytest.approx(2.0)
    assert _regra_da_tela(*PARES[2]) == pytest.approx(3.0)


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason='as tres copias voltam a 1 com a largura zero na mestre; a regra da tela usa a altura '
                          '(galeria.py, _resolver; solver.py, membro_no_formato; validacao.py, membros_no_formato)')
@pytest.mark.parametrize('copia', sorted(COPIAS))
def test_copia_da_escala_concorda_com_a_tela(copia, monkeypatch):
    for c, m in PARES:
        assert COPIAS[copia](c, m, monkeypatch) == pytest.approx(_regra_da_tela(c, m)), (copia, c, m)


@pytest.mark.parametrize('copia', sorted(COPIAS))
def test_copia_da_escala_concorda_fora_da_largura_zero(copia, monkeypatch):
    """Fora da largura zero as copias ja dao a regra da tela: o teste de cima falha so pelo caso de canto."""
    for c, m in (PARES[0], PARES[2]):
        assert COPIAS[copia](c, m, monkeypatch) == pytest.approx(_regra_da_tela(c, m)), (copia, c, m)
