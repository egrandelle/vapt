# -*- coding: utf-8 -*-
"""Propriedades de render.filho.colocar_transformada, chamada direto, sem o processo filho.

Com entradas sorteadas de semente fixa:
  - a caixa do asset vai a caixa certa do destino (p' = s . (p - origem) + destino), por eixo no esticado;
  - um ponto do asset (o centro de uma marca opaca) vai ao ponto certo do destino;
  - a escala por igual mantem a proporcao do asset;
  - o esticado respeita sx na largura e sy na altura;
  - o recorte corta o asset na caixa dele;
  - a conta devolvida e o numero de pixels que o asset tocou no canvas.
A tolerancia e de um pixel em cada borda e de dois no lado: o filtro de reamostragem espalha a borda por meio
pixel, e a caixa do alfa vai ao pixel inteiro."""
import random

import pytest

from vapt.render import filho

CASOS = 120
SEMENTE = 20261214
BORDA_PX = 1.0  # a borda do alfa em pixel inteiro, com o meio pixel do filtro
LADO_PX = 2.0 * BORDA_PX  # o lado tem duas bordas
CENTRO_PX = 0.35  # o centro da marca, medido pelo alfa
SEM_LADOS = {'esq': False, 'topo': False, 'dir': False, 'base': False}
W, H = 160, 120


def _asset(w, h, cor=(200, 40, 40, 255)):
    from PIL import Image
    return Image.new('RGBA', (w, h), cor)


def _caixa_do_alfa(canvas, limiar=0.5):
    import numpy as np
    ys, xs = np.nonzero(canvas.A > limiar)
    return [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]


def _centro_do_alfa(canvas):
    import numpy as np
    a = canvas.A
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    return float((a * (xs + 0.5)).sum() / a.sum()), float((a * (ys + 0.5)).sum() / a.sum())


def _levar(tr, x, y):
    sx, sy = tr.get('sx', tr['s']), tr.get('sy', tr['s'])
    return sx * (x - tr['origem_doc'][0]) + tr['destino'][0], sy * (y - tr['origem_doc'][1]) + tr['destino'][1]


def _casos(semente, esticado, minimo=6):
    """(asset, caixa_asset, tr) com o asset inteiro dentro do canvas e o recorte igual a caixa do asset."""
    rng = random.Random(semente)
    saida = []
    for _ in range(CASOS):
        w, h = minimo + rng.randrange(30), minimo + rng.randrange(24)
        ax, ay = rng.randrange(-50, 300), rng.randrange(-50, 300)
        s = 0.4 + 1.6 * rng.random()
        tr = {'s': s, 'origem_doc': [ax + 3.0 * rng.random(), ay + 3.0 * rng.random()], 'sangra': dict(SEM_LADOS),
              'recorte_doc': [float(ax), float(ay), float(ax + w), float(ay + h)]}
        if esticado:
            tr['sx'], tr['sy'] = 0.4 + 1.6 * rng.random(), 0.4 + 1.6 * rng.random()
        sx, sy = tr.get('sx', s), tr.get('sy', s)
        tr['destino'] = [8.0 + (W - 16 - sx * (w + 3)) * rng.random(), 8.0 + (H - 16 - sy * (h + 3)) * rng.random()]
        saida.append((w, h, [ax, ay, ax + w, ay + h], tr))
    return saida


@pytest.mark.parametrize('esticado', [False, True])
def test_caixa_do_asset_vai_a_caixa_do_destino(esticado):
    for w, h, ca, tr in _casos(SEMENTE + esticado, esticado):
        canvas = filho.Canvas(W, H)
        n = filho.colocar_transformada(canvas, _asset(w, h), ca, tr)
        x0, y0 = _levar(tr, ca[0], ca[1])
        x1, y1 = _levar(tr, ca[2], ca[3])
        assert _caixa_do_alfa(canvas) == pytest.approx([x0, y0, x1, y1], abs=BORDA_PX), (w, h, ca, tr)
        assert n == int((canvas.A > 0).sum()), (n, tr)


def test_escala_por_igual_mantem_a_proporcao():
    for w, h, ca, tr in _casos(SEMENTE + 2, False):
        canvas = filho.Canvas(W, H)
        filho.colocar_transformada(canvas, _asset(w, h), ca, tr)
        c = _caixa_do_alfa(canvas)
        lw, lh = c[2] - c[0], c[3] - c[1]
        assert lw == pytest.approx(tr['s'] * w, abs=LADO_PX) and lh == pytest.approx(tr['s'] * h, abs=LADO_PX)
        # a proporcao, com a folga das duas bordas em cada lado
        assert abs(lw * h - lh * w) <= LADO_PX * (w + h), (lw, lh, w, h)


def test_esticado_respeita_sx_e_sy():
    for w, h, ca, tr in _casos(SEMENTE + 3, True):
        canvas = filho.Canvas(W, H)
        filho.colocar_transformada(canvas, _asset(w, h), ca, tr)
        c = _caixa_do_alfa(canvas)
        assert c[2] - c[0] == pytest.approx(tr['sx'] * w, abs=LADO_PX), (w, tr)
        assert c[3] - c[1] == pytest.approx(tr['sy'] * h, abs=LADO_PX), (h, tr)


@pytest.mark.parametrize('esticado', [False, True])
def test_ponto_do_asset_vai_ao_ponto_do_destino(esticado):
    """Uma marca opaca de 6 x 6 px num asset transparente: o centro do alfa no canvas e o centro da marca levado."""
    import numpy as np
    from PIL import Image
    rng = random.Random(SEMENTE + 4 + esticado)
    for w, h, ca, tr in _casos(SEMENTE + 6 + esticado, esticado, minimo=10):
        mx, my = 2 + rng.randrange(w - 8), 2 + rng.randrange(h - 8)
        px = np.zeros((h, w, 4), np.uint8)
        px[my:my + 6, mx:mx + 6] = (10, 200, 30, 255)
        canvas = filho.Canvas(W, H)
        filho.colocar_transformada(canvas, Image.fromarray(px, 'RGBA'), ca, tr)
        esperado = _levar(tr, ca[0] + mx + 3.0, ca[1] + my + 3.0)
        assert _centro_do_alfa(canvas) == pytest.approx(esperado, abs=CENTRO_PX), (w, h, mx, my, tr)


def test_recorte_corta_o_asset_na_caixa_dele():
    """O recorte menor que o asset: so a parte dentro dele chega ao canvas."""
    rng = random.Random(SEMENTE + 8)
    for w, h, ca, tr in _casos(SEMENTE + 9, rng.randrange(2) == 1):
        r = [ca[0] + rng.randrange(1, 3), ca[1] + rng.randrange(1, 3), ca[2] - rng.randrange(1, 3),
             ca[3] - rng.randrange(1, 3)]
        tr = dict(tr, recorte_doc=[float(v) for v in r])
        canvas = filho.Canvas(W, H)
        filho.colocar_transformada(canvas, _asset(w, h), ca, tr)
        x0, y0 = _levar(tr, r[0], r[1])
        x1, y1 = _levar(tr, r[2], r[3])
        assert _caixa_do_alfa(canvas) == pytest.approx([x0, y0, x1, y1], abs=BORDA_PX), (ca, r, tr)


def test_recorte_fora_do_asset_nao_desenha():
    canvas = filho.Canvas(W, H)
    tr = {'s': 1.0, 'origem_doc': [0.0, 0.0], 'destino': [10.0, 10.0], 'recorte_doc': [50.0, 50.0, 60.0, 60.0],
          'sangra': dict(SEM_LADOS)}
    assert filho.colocar_transformada(canvas, _asset(20, 20), [0, 0, 20, 20], tr) == 0
    assert float(canvas.A.sum()) == 0.0
