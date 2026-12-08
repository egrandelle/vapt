# -*- coding: utf-8 -*-
"""Os casos e a rodada do teste de determinismo da derivacao (test_determinismo_derivacao): o processo filho do teste
importa daqui, sem importar um arquivo de teste."""
import json

from apoio import derivacao as ap
from apoio import confirmacao as aconf
from vapt.derivacao import nucleo as nd

CONF = aconf.confirmacao()
CAMINHOS = {'transform', 'solver', 'galeria'}


def casos():
    """[(ctx, specs)]: o KV horizontal do apoio com tres familias (uma com edicao do DA) e o KV degenerado (muita
    restricao redundante) com folha de faixa."""
    fmts = [ap.formato('mesmo', 800, 400), ap.formato('perto', 480, 300), ap.formato('vertical', 300, 600),
            ap.formato('alto', 1080, 1920), ap.formato('quadrado', 500, 500)]
    b = ap.briefing(formatos=fmts)
    b['composicoes'] = [
        {'familia': 'horizontais', 'formatos': ['mesmo', 'perto'], 'versao': None, 'edicoes': [], 'confirmada': True,
         'confirmacao': CONF},
        {'familia': 'verticais', 'formatos': ['vertical', 'alto'], 'versao': None,
         'edicoes': [{'elemento': 'el20', 'acao': 'mover', 'dx': 0.03, 'dy': 0.05}], 'confirmada': True,
         'confirmacao': CONF},
        {'familia': 'quadrados', 'formatos': ['quadrado'], 'versao': None, 'edicoes': [], 'confirmada': True,
         'confirmacao': CONF}]
    laudo, funcoes = ap.laudo_degenerado()
    ch = 'teste|faixa|1080x1920'
    specs = {ch: ap.spec(ch, {'area_util': {'largura': 1080, 'altura': 1848}, 'faixas': [{'lado': 'inferior', 'px': 72}]})}
    deg = ap.briefing(funcoes=funcoes, formatos=[ap.formato('d%d' % k, w, h, chave=ch) for k, (w, h) in
                                                 enumerate([(1080, 1920), (360, 1080), (400, 600), (320, 448)])])
    return [(nd.contexto(ap.laudo(), b), {}), (nd.contexto(laudo, deg), specs)]


def rodada():
    """{n/formato: [caminho, json normalizado]}."""
    saida = {}
    for n, (ctx, specs) in enumerate(casos()):
        for k, d in nd.derivar_em_memoria(ctx, specs=specs, arquivo_specs='specs/rascunho.json')['formatos'].items():
            d = dict(d)
            d.pop('gerado_em')
            saida['%d/%s' % (n, k)] = [d['caminho'], json.dumps(d, sort_keys=True)]
    return saida
