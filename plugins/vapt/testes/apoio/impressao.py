# -*- coding: utf-8 -*-
"""O briefing da impressao do formato."""
from apoio import confirmacao as aconf
from apoio import derivacao as ap
from vapt.derivacao import impressao as mi
from vapt.derivacao import nucleo as nd


CONF = aconf.confirmacao()


CH = 'teste|folha|800x400'


def briefing():
    """mesmo (transform, com folha, el20 apagado pelo DA na familia dele), perto (solver), vertical e alto
    (galeria)."""
    fmts = [ap.formato('mesmo', 800, 400, chave=CH), ap.formato('perto', 480, 300), ap.formato('vertical', 300, 600),
            ap.formato('alto', 1080, 1920)]
    b = ap.briefing(formatos=fmts)
    b['composicoes'] = [
        {'familia': 'grande', 'formatos': ['mesmo'], 'versao': None, 'edicoes': [{'elemento': 'el20', 'acao': 'apagar'}],
         'confirmada': True, 'confirmacao': CONF},
        {'familia': 'horizontais', 'formatos': ['perto'], 'versao': None, 'edicoes': [], 'confirmada': True,
         'confirmacao': CONF},
        {'familia': 'verticais', 'formatos': ['vertical', 'alto'], 'versao': None, 'edicoes': [], 'confirmada': True,
         'confirmacao': CONF}]
    return b


def specs_de_teste(util=360):
    return {CH: ap.spec(CH, {'dimensao': {'largura': 800, 'altura': 400}, 'area_util': {'largura': 800, 'altura': util}})}


def todas(b, specs=None, laudo=None):
    """{id: impressao} de cada formato, derivado de novo."""
    specs = specs_de_teste() if specs is None else specs
    ctx = nd.contexto(laudo or ap.laudo(), b)
    r = nd.derivar_em_memoria(ctx, specs=specs, arquivo_specs='specs/rascunho.json')
    res = mi.resolvido(ctx['briefing'], ctx['resolvidas'], specs)
    return {k: mi.impressao(d, res, k) for k, d in r['formatos'].items()}, r


def funcao(b, lid, funcao):
    next(x for x in b['funcoes'] if x['layer_id'] == lid)['funcao'] = ap.decisao(funcao)


def regra(b, funcao, regra):
    item = next((x for x in b['regras_escala'] if x['funcao'] == funcao), None)
    if item is None:
        b['regras_escala'].append({'funcao': funcao, 'regra': ap.decisao(regra)})
    else:
        item['regra'] = ap.decisao(regra)
