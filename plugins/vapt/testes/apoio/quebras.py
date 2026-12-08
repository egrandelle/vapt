# -*- coding: utf-8 -*-
"""As quebras da familia."""
from apoio import confirmacao as aconf
from apoio import derivacao as ap


Q = chr(13)


TEXTO = 'VOX AH' + Q + 'OX HA' + Q


# espacos de TEXTO nas posicoes 3 e 9; a quebra gravada (a unica que abre linha) na 6
FUN = {1: 'fundo', 10: 'titulo', 30: 'logo_principal'}


CONF = aconf.confirmacao(em='2026-11-10T10:00:00-03:00')


def laudo():
    c = ap.camada(10, 'texto', [20, 40, 260, 110], corpo=30)
    c['texto'].update({'conteudo': TEXTO, 'paragrafos': [], 'justificacao': 'LEFT', 'tipo_caixa': 'ponto'})
    c['texto']['runs'][0].update({'inicio': 0, 'fim': len(TEXTO), 'texto': TEXTO, 'entrelinha_efetiva_px': 23.0})
    return ap.laudo(400, 200, [ap.camada(1, 'pixel', [0, 0, 400, 200]), c,
                               ap.camada(30, 'smart_embutido', [330, 150, 380, 185])])


def quebra(manter=(0,), inseridas=(3,), familia='vertical-1', formatos=('v1', 'v2'), origem='da', aprovada=True,
            layer_id=10):
    return {'layer_id': layer_id, 'familia': familia, 'formatos': list(formatos), 'quebras': ap.decisao(list(manter)),
            'inseridas': list(inseridas), 'origem': origem, 'aprovada': aprovada}


def b(quebras, edicoes=None, edicoes_largo=None, confirmada=True):
    b = ap.briefing(funcoes=FUN, formatos=[ap.formato('v1', 300, 600), ap.formato('v2', 320, 600),
                                           ap.formato('largo', 760, 240)])
    b['composicoes'] = [
        {'familia': 'vertical-1', 'formatos': ['v1', 'v2'], 'versao': None, 'edicoes': list(edicoes or []),
         'confirmada': confirmada, 'confirmacao': dict(CONF) if confirmada else None},
        {'familia': 'horizontal-1', 'formatos': ['largo'], 'versao': None, 'edicoes': list(edicoes_largo or []),
         'confirmada': True, 'confirmacao': dict(CONF)}]
    if quebras:
        b['quebras_por_familia'] = quebras
    return b


def texto(t):
    return {'elemento': 'el10', 'acao': 'texto', 'texto': t}
