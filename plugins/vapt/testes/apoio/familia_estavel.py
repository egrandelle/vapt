# -*- coding: utf-8 -*-
"""As abas da familia montadas sem job."""
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.tela import estado as te


TRAVESSOES = (chr(0x2013), chr(0x2014))  # numero-neutro: meia-risca e travessao


def derivacao(largura, altura):
    return {'formato': {'composicao': [largura, altura], 'largura': largura, 'altura': altura,
                        'rotacao': {'graus': 0, 'sentido': None}},
            'situacao': 'derivado', 'mestre': {'id': 'kv', 'tipo': 'kv'}, 'caminho': 'solver'}


def abas(formatos, conhecidas=None, **marcas):
    b = {'formatos': [{'id': fid} for fid, _l, _a in formatos]}
    ds = {fid: derivacao(lg, al) for fid, lg, al in formatos}
    return te.abas(None, b, ds, conhecidas=conhecidas, **marcas)


def grupos(orientacoes):
    """[(id, [formatos], aviso)] na ordem das abas."""
    return [(g['id'], [x['id'] for co in g['composicoes'] for x in co['formatos']], g['aviso'])
            for o in orientacoes for g in o['grupos']]


def ids(orientacoes):
    return {gid: sorted(fids) for gid, fids, _av in grupos(orientacoes)}


def avisos(orientacoes):
    return {gid: av for gid, _f, av in grupos(orientacoes)}


def mexer_formatos(job, mexer):
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    mexer(b['formatos'])
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')


def grupo(estado, gid):
    return next(g for o in estado['orientacoes'] for g in o['grupos'] if g['id'] == gid)
