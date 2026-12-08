# -*- coding: utf-8 -*-
"""O job renderizado do aprovar."""
import json


from apoio import cadeia as acad
from apoio import derivacao as ap
from apoio import fontes as fap
from apoio import job as ajob
from apoio import render as rap
from apoio.derivacao import ROT0
from vapt import arquivos
from vapt import contratos
from vapt import humano
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.job import nucleo
from vapt.render import execucao


ROT90 = {'graus': 90, 'sentido': None}


# perto (f1) tem o texto de apoio; mesma (f2) e giro nao (a familia de cada um apagou); giro vai girado 90 graus para o
# veiculo, com a composicao de pe na mesma medida de mesma
FORMATOS = [ap.formato('perto', 400, 240, rotacao=ROT0), ap.formato('mesma', 640, 320, rotacao=ROT0),
            ap.formato('giro', 320, 640, rotacao=ROT90)]


IDS = [f['id'] for f in FORMATOS]


TIPOS = {'perto': ['image/jpeg'], 'mesma': ['image/jpeg', 'image/png'], 'giro': ['image/jpeg', 'image/png']}


NOMES = {'perto': '400x240', 'mesma': '640x320', 'giro': '320x640'}


def campos(tipos):
    return {'tipos_aceitos': {'id': 'tipos', 'valor': tipos, 'situacao': 'confirmado'},
            'peso_max': {'id': 'peso', 'valor': {'alvo_bytes': 10 ** 6, 'reprova_acima_bytes': 10 ** 6 + 6000},
                         'condicao': None, 'situacao': 'confirmado'}}


def renderizado(tmp_path_factory):
    """O job da cadeia por formato (test_cadeia_por_formato) com a folha que o encoder le, o briefing de teste com uma
    familia por formato e os tres formatos renderizados por selos de teste presos a cada um."""
    from vapt.job import fases as mod_fases
    base = tmp_path_factory.mktemp('aprovar')
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'inventada.ttf', fap.fonte(ps=rap.FONTE))
    job = base / 'job'
    nucleo.criar(job, ap.psd_derivacao(base / 'origem' / 'kv.psd'), fontes=[fontes])
    assert nucleo.proxima(job, todas=True).codigo == 0
    arquivos.gravar_json_atomico(job / mb.ARQUIVO_FORMATOS, {'tipo': 'formatos_do_job', 'formatos': [
        {'id': f['id'], 'chave': f['chave'], 'campos': campos(TIPOS[f['id']])} for f in FORMATOS]})
    estado = nucleo.ler_estado(job)
    estado['fases']['specs']['hash_saidas'] = nucleo.hashes_das_saidas(
        job, next(f for f in mod_fases.ESTEIRA if f.id == 'specs'))
    nucleo.gravar_estado(job, estado)
    assert nucleo.proxima(job, todas=True).codigo == 0
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    b, ids = ap.briefing_do_job(laudo, FORMATOS)
    apagar = [{'elemento': 'el%d' % ids['texto-apoio'], 'acao': 'apagar'}]
    b['composicoes'] = [acad.familia('perto'), acad.familia('mesma', apagar), acad.familia('giro', apagar)]
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    nd.derivar(job)
    sessao = humano.abrir_sessao_tela(teste=True)
    try:
        for f in IDS:
            _c, _b, pede = execucao.montar_contrato(job, f)
            d = humano.exigir_tela('render', sessao, confirmado=True, alvo=f)
            execucao.renderizar(job, disparo=d, formato=f, aceites=sorted({c['codigo'] for c in pede}))
    finally:
        humano.fechar_sessao_tela(sessao)
    return job


def salvar_seletivo(job, mexer):
    """O salvar seletivo do A6 (briefing.salvar) sem a tela: a impressao de cada formato com o briefing novo contra a
    gravada, o briefing gravado e a derivacao so dos que mudaram. Devolve os afetados. (A derivacao em memoria do
    salvar, salvar._mudancas, marca os tres formatos como devolvidos neste job de teste, cujas familias vem do briefing
    de teste e nao da confirmacao da tela; a comparacao da impressao e o criterio que o salvar usa depois dela.)"""
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    mexer(b)
    gravadas = {f: contratos.ler(job / nd.PASTA / ('%s.json' % f), nd.ESQUEMA) for f in IDS}
    afetados = [f for f, d in gravadas.items() if nd.impressao_de_agora(job, d, b) != d['impressao_formato']]
    acad.mexer_briefing(job, mexer)
    nd.derivar(job, so=afetados)
    return afetados
