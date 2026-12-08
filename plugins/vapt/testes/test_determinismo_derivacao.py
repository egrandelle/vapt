# -*- coding: utf-8 -*-
"""Determinismo da derivacao (M7b, A0): o mesmo briefing sintetico derivado de novo, no mesmo processo e em processos
separados (PYTHONHASHSEED diferente), da o mesmo derivacao/<f>.json normalizado (sem gerado_em) nos tres caminhos:
transformacao, solver e galeria. A impressao por formato (vapt.derivacao.impressao) parte disto. A medicao de 30
rodadas fica fora do repositorio (scratchpad/m7/medicoes/determinismo.txt)."""
import json
import os
import subprocess
from pathlib import Path

from apoio.determinismo import CAMINHOS, rodada


def test_derivacao_igual_no_mesmo_processo_nos_tres_caminhos():
    a = rodada()
    assert {c for c, _j in a.values()} >= CAMINHOS
    for _ in range(2):
        b = rodada()
        assert sorted(a) == sorted(b)
        diferentes = sorted(k for k in a if a[k] != b[k])
        assert not diferentes, diferentes


def test_derivacao_igual_em_processos_separados(python):
    raiz = Path(__file__).parent
    codigo = chr(10).join([
        'import sys, json; sys.path[:0] = [%r, %r]' % (str(raiz), str(raiz.parent / 'motor')),
        'lixo = [object() for _ in range(int(sys.argv[1]))]',
        'from apoio import determinismo as t',
        'print(json.dumps(t.rodada(), sort_keys=True))'])
    saidas = []
    for n, semente in ((0, '0'), (7919, '1'), (31337, '29')):
        r = subprocess.run([python, '-c', codigo, str(n)], capture_output=True, text=True,
                           env=dict(os.environ, PYTHONHASHSEED=semente))
        assert r.returncode == 0, r.stderr[-800:]
        saidas.append(json.loads(r.stdout))
    assert {c for c, _j in saidas[0].values()} >= CAMINHOS
    for s in saidas[1:]:
        diferentes = sorted(k for k in saidas[0] if saidas[0][k] != s.get(k))
        assert not diferentes, diferentes
    assert saidas[0] == rodada()
