# -*- coding: utf-8 -*-
"""O KV A no 970x250 e no 1008x432 e a previa das edicoes, para conferir o que o DA nao mexeu e os limites do
Tamanho."""
import pytest
from sinteticos import kv_a_b as kv
from vapt.tela import estado as te


TOL = 0.01  # numero-neutro: px, o arredondamento da caixa
FORMATOS = [('f970x250', 970, 250), ('p1008', 1008, 432)]
F970 = 'f970x250'
ORIGEM = 'fixture_de_teste'


def job(base):
    with pytest.MonkeyPatch.context() as m:
        m.setattr(kv, 'FORMATOS', FORMATOS)
        return kv.criar_job(base, 'a')


def el(j, papel):
    return 'el%d' % j['ids'][papel]


def gid(conteudo, fid=F970):
    return next(g for g, f in conteudo['familias'].items() if fid in f['formatos'])


def previa(conteudo, edicoes, fid=F970):
    r = conteudo['editar']({'familia': gid(conteudo, fid), 'versao': None, 'edicoes': edicoes, 'quebras': []},
                           ORIGEM)
    assert r is not None, edicoes
    return r


def caixas(previa):
    return {m['formato']: {e['id']: [float(x) for x in e['caixa']] for e in m['palco']['elementos']}
            for m in previa['membros'] if m.get('palco')}


def conteudo(j):
    return te.montar(j['job'])
