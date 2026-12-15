# -*- coding: utf-8 -*-
"""Duas fotos a mais da transformacao do elemento, nos lugares que a foto dos seis lugares nao ve por inteiro.

  - proposta._modelo: a caixa_asset do elemento de base que sangra, com uma silhueta so. A silhueta e o modelo da
    familia ficam trocados por um duble (o ponto de entrada mais proximo da conta e o proprio _modelo). A foto e a
    caixa_asset de cada caso.
  - filho.colocar_transformada: X0, Y0, X1 e Y1 antes do floor e do ceil. O math do filho fica trocado por um que
    anota o que recebe. A foto do canvas so ve o pixel inteiro, e esta ve a ordem da conta.

Cada foto recebe 500 entradas de semente fixa, com e sem sx e sy, com numeros inteiros e com floats. A foto e o sha
do repr das saidas, com o tipo de cada numero.

Os shas de FOTOS ficam fixos. So se regravam com o numero de uma decisao do Duda, citado no commit que os troca."""
import math
import random

import pytest

from apoio.foto import sha_das_saidas
from vapt.derivacao import familia as mod_familia
from vapt.derivacao import proposta
from vapt.derivacao import silhueta as mod_silhueta
from vapt.render import filho

CASOS = 500
SEMENTE = 20261215

# A foto fixa. So se regrava com o numero de uma decisao do Duda.
FOTOS = {
    'proposta._modelo caixa_asset': 'd8a3098e5843242c1a2c108924a85c37eef598709b4a4e386c7de82421acf5a7',
    'filho.colocar_transformada cantos': 'fc6b19346dbca1408249adddf578ae5e9a81c21832c5df7795742b285302b20b',
}


# ------------------------------------------------------------------ as entradas
def _num(rng, lo, hi):
    """Um terco inteiro, um terco float com poucas casas e um terco float cheio."""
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


def _caixa(rng, lo=-500, hi=2000):
    x0, y0 = _num(rng, lo, hi), _num(rng, lo, hi)
    return [x0, y0, x0 + abs(_num(rng, 1, 900)), y0 + abs(_num(rng, 1, 900))]


def _entradas_modelo(semente):
    """(canvas_doc ou None, largura, altura, tr, a): a e a caixa da silhueta no espaco da mestre."""
    rng = random.Random(semente)
    saida = []
    for _ in range(CASOS):
        tr = {'s': _escala(rng), 'origem_doc': [_num(rng, -200, 900), _num(rng, -200, 900)],
              'destino': [_num(rng, -900, 2000), _num(rng, -900, 2000)],
              'sangra': {'esq': True, 'topo': bool(rng.randrange(2)), 'dir': bool(rng.randrange(2)),
                         'base': bool(rng.randrange(2))}}
        if rng.randrange(2):
            tr['sx'], tr['sy'] = _escala(rng), _escala(rng)
        canvas = _caixa(rng, -300, 300) if rng.randrange(2) else None
        saida.append((canvas, _num(rng, 100, 3000), _num(rng, 100, 3000), tr, _caixa(rng)))
    return saida


def _entradas_colocar(semente):
    """Asset pequeno com cor e alfa sorteados, num canvas 48 x 32."""
    import numpy as np
    from PIL import Image
    rng = random.Random(semente)
    saida = []
    for _ in range(CASOS):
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


# ------------------------------------------------------------------ proposta._modelo
def caixas_asset_do_modelo(mp, semente=SEMENTE + 1):
    """[caixa_asset] de proposta._modelo em cada entrada. mp: o monkeypatch dos dubles."""
    mp.setattr(mod_silhueta, 'partes_do_elemento', lambda ctx, e, canvas: [(ctx['a'], {'grade': 'g'})])
    mp.setattr(mod_familia, 'extrair_modelo', lambda referencia, elementos, **k: elementos)
    saida = []
    for canvas, W, H, tr, a in _entradas_modelo(semente):
        kv = {'largura': W, 'altura': H,
              'elementos': [{'id': 'el1', 'classe': 'base', 'funcao': 'fundo', 'layer_ids': ['l1']}]}
        if canvas is not None:
            kv['canvas_doc'] = canvas
        lay = {'elementos': [{'id': 'el1', 'transformacao': tr}], 'caixas': {'el1': [0, 0, W, H]}, 'quadros': []}
        elementos = proposta._modelo({'a': a}, {'kv': kv, 'W': W, 'H': H}, lay, [], 'f1')
        saida.append(elementos[0]['caixa_asset'])
    return saida


def foto_do_modelo():
    with pytest.MonkeyPatch.context() as mp:
        return sha_das_saidas(caixas_asset_do_modelo(mp))


def test_modelo_leva_a_caixa_asset_em_todo_caso():
    """Todo caso passa pela conta da caixa_asset: sem isso a foto nao a veria."""
    with pytest.MonkeyPatch.context() as mp:
        caixas = caixas_asset_do_modelo(mp)
    assert len(caixas) == CASOS and all(len(c) == 4 for c in caixas)
    entradas = _entradas_modelo(SEMENTE + 1)
    assert any('sx' in e[3] for e in entradas) and any('sx' not in e[3] for e in entradas)
    assert any(e[0] is None for e in entradas) and any(e[0] is not None for e in entradas)


def test_foto_do_modelo():
    assert foto_do_modelo() == FOTOS['proposta._modelo caixa_asset']


# ------------------------------------------------------------------ filho.colocar_transformada antes do arredondamento
class _MathQueAnota:
    """O math do filho, com floor e ceil anotando o valor que recebem."""

    def __init__(self):
        self.vistos = []

    def __getattr__(self, nome):
        return getattr(math, nome)

    def floor(self, v):
        self.vistos.append(('floor', v))
        return math.floor(v)

    def ceil(self, v):
        self.vistos.append(('ceil', v))
        return math.ceil(v)


def cantos_do_filho(mp, semente=SEMENTE + 2):
    """[(X0, Y0, X1, Y1) ou None] de colocar_transformada em cada entrada, antes do floor e do ceil. None: a
    funcao volta antes da conta (o recorte vazio). X0 e Y0 sao os dois floor; X1 e Y1, os dois ultimos ceil."""
    anota = _MathQueAnota()
    mp.setattr(filho, 'math', anota)
    saida = []
    for img, caixa_asset, tr in _entradas_colocar(semente):
        anota.vistos = []
        filho.colocar_transformada(filho.Canvas(48, 32), img, caixa_asset, tr)
        pisos = [v for f, v in anota.vistos if f == 'floor']
        tetos = [v for f, v in anota.vistos if f == 'ceil']
        saida.append(None if not pisos else (pisos[0], pisos[1], tetos[-2], tetos[-1]))
    return saida


def foto_do_filho():
    with pytest.MonkeyPatch.context() as mp:
        return sha_das_saidas(cantos_do_filho(mp))


def test_cantos_do_filho_vem_da_conta():
    """A maioria dos casos chega a conta, e os cantos anotados sao os floats dela."""
    with pytest.MonkeyPatch.context() as mp:
        cantos = cantos_do_filho(mp)
    feitos = [c for c in cantos if c is not None]
    assert len(feitos) > CASOS // 2
    assert all(isinstance(v, float) for c in feitos for v in c)
    assert any(v != math.floor(v) for c in feitos for v in c)


def test_foto_do_filho():
    assert foto_do_filho() == FOTOS['filho.colocar_transformada cantos']
