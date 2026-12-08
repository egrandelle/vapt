# -*- coding: utf-8 -*-
"""A cadeia por formato: familias, ids e o briefing mexido."""
from apoio import confirmacao as aconf
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd


def caixa(job, fid):
    """O id e a caixa do elemento do texto de apoio no formato fid (o que a troca de funcao mexe)."""
    lid = ids(job)['texto-apoio']
    d = contratos.ler(job / nd.PASTA / ('%s.json' % fid), nd.ESQUEMA)
    e = next(e for e in d['elementos'] if lid in (e.get('layer_ids') or []) and e.get('caixa'))
    return e['id'], [float(v) for v in e['caixa']]


CONF = aconf.confirmacao_do_da()


def ids(job):
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    return {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}


def familia(fid, edicoes=()):
    return {'familia': 'familia-%s' % fid, 'formatos': [fid], 'versao': None, 'edicoes': list(edicoes),
            'confirmada': True, 'confirmacao': dict(CONF)}


def mexer_briefing(job, mexer):
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    mexer(b)
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
