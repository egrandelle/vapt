# -*- coding: utf-8 -*-
"""O KV do packshot (circulo, garrafa e copo) e a derivacao do grupo."""
import json

import pytest

from apoio import confirmacao as aconf
from apoio import derivacao as ap
from apoio import job as ajob
from apoio import leitura as alei
from apoio import material as amat
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd


CONF = aconf.confirmacao(em='2026-11-11T10:00:00-03:00')


GRUPO = ['el%d' % amat.GARRAFA, 'el%d' % amat.COPO, 'el%d' % amat.CIRCULO]


FUN = {1: 'fundo', 30: 'logo_principal', amat.CIRCULO: 'grafismo', amat.GARRAFA: 'sujeito', amat.COPO: 'sujeito'}


# uma familia horizontal de tres arquivos (derivacao.grupo_proporcao_dif_max)
HORIZONTAIS = [('h1', 800, 400), ('h2', 840, 400), ('h3', 880, 400)]


# decisao 199: o arquivo de edicao da familia, o de maior area; os outros copiam o layout aprovado nele
REF = 'h3'


TOL = 0.5  # numero-neutro: px de folga do arredondamento da derivacao


def confere_grupo(antes, depois, k, fx, fy, ids, tol=TOL, ponto=True):
    """Cada caixa do grupo depois e a de antes escalada por k em volta do mesmo ponto (fx, fy da caixa que junta o
    grupo antes); as distancias entre os centros mudam na razao k. ponto=False: so as distancias e os tamanhos (o grupo
    pode ter andado inteiro pelo alinhamento)."""
    u = alei.uniao([antes[i] for i in ids])
    px, py = u[0] + fx * (u[2] - u[0]), u[1] + fy * (u[3] - u[1])
    for i in ids:
        a, d = antes[i], depois[i]
        assert d[2] - d[0] == pytest.approx(k * (a[2] - a[0]), abs=tol), (i, a, d)
        assert d[3] - d[1] == pytest.approx(k * (a[3] - a[1]), abs=tol), (i, a, d)
        if ponto:
            esperado = [px + k * (a[0] - px), py + k * (a[1] - py), px + k * (a[2] - px), py + k * (a[3] - py)]
            assert d == pytest.approx(esperado, abs=tol), (i, d, esperado)
    for i in ids:
        for j in ids:
            if i < j:
                (ax, ay), (bx, by) = alei.centro(antes[i]), alei.centro(antes[j])
                (cx, cy), (dx, dy) = alei.centro(depois[i]), alei.centro(depois[j])
                assert cx - dx == pytest.approx(k * (ax - bx), abs=tol), (i, j)
                assert cy - dy == pytest.approx(k * (ay - by), abs=tol), (i, j)


def laudo():
    camadas = [ap.camada(1, 'pixel', [0, 0, 400, 200]), ap.camada(30, 'smart_embutido', [20, 150, 70, 185])]
    camadas += [ap.camada(k, 'pixel', amat.CAIXAS_KV[k]) for k in (amat.CIRCULO, amat.GARRAFA, amat.COPO)]
    return ap.laudo(400, 200, camadas)


def briefing(edicoes):
    b = ap.briefing(funcoes=FUN, formatos=[ap.formato(i, w, h) for i, w, h in HORIZONTAIS])
    b['composicoes'] = [{'familia': 'horizontal-1', 'formatos': [i for i, _w, _h in HORIZONTAIS], 'versao': None,
                         'edicoes': list(edicoes), 'confirmada': True, 'confirmacao': dict(CONF)}]
    return b


def derivar(edicoes):
    b = briefing(edicoes)
    contratos.validar(b, mb.ESQUEMA)
    assert mb.conferir(laudo(), b) == []
    return nd.derivar_em_memoria(nd.contexto(laudo(), b), specs={})['formatos']


def job_grupo(tmp_path_factory):
    from apoio import fontes as fap
    from vapt.job import nucleo
    from vapt.render import autoteste
    base = tmp_path_factory.mktemp('grupo')
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    nucleo.criar(job, amat.psd_packshot(base / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids[amat.NOMES['fundo']]: 'fundo', ids[amat.NOMES['titulo']]: 'titulo',
               ids[amat.NOMES['circulo']]: 'grafismo',
               ids[amat.NOMES['garrafa']]: 'sujeito', ids[amat.NOMES['copo']]: 'sujeito'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h) for i, w, h in HORIZONTAIS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    return {'job': job, 'grupo': ['el%d' % ids[amat.NOMES[k]] for k in ('garrafa', 'copo', 'circulo')]}


def conteudo_grupo(job_grupo):
    from vapt.tela import estado as te
    return te.montar(job_grupo['job'])


def familia(conteudo):
    return next(g for g, f in conteudo['familias'].items() if 'h1' in f['formatos'])
