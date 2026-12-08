# -*- coding: utf-8 -*-
"""O passo 1 (O que eu li) pelas rotas da tela."""

from apoio import servidor as asrv
from apoio import specs as sap
from vapt.tela import atos as ta
from vapt.tela import servidor as ts


PROIBIDOS = ('"vapt', 'vapt job', 'Rode', 'terminal', '--job', '\u2014', '\u2013', 'grupo')


def laudo_de_mentira(job):
    arq = job / 'laudo' / 'laudo.json'
    if not arq.is_file():
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text('{"laudo": "sintetico"}', encoding='utf-8')


def servidor(job, teste=True):
    return ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=teste, atos=ta.atos_do_job(job)).iniciar()


def ato(s, nome, dados):
    """Pede o ato e confirma. (codigo do pedido, codigo da confirmacao, texto do dialogo)."""
    if not hasattr(s, 'biscoito_do_teste'):
        s.biscoito_do_teste = asrv.entrar(s)  # a entrada vale uma vez
    biscoito = s.biscoito_do_teste
    codigo, p = asrv.pedir_ato(s, biscoito, nome=nome, dados=dados)
    if codigo != 200:
        return codigo, None, None
    c2 = asrv.escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'}, cookie=biscoito)[0]
    return codigo, c2, p


def job_spec(tmp_path):
    from vapt.specs import importar
    job = sap.job_com_folhas(tmp_path, {'pme/folha.pdf': sap.folha_pme_sintetica()})
    importar.importar(job)
    laudo_de_mentira(job)
    return job


def job_divergente(tmp_path):
    from vapt.specs import importar
    job = sap.job_com_folhas(tmp_path,
                             {'globo/meia.html': sap.html_meia_pagina(), 'globo/vertical.html': sap.html_vertical(),
                              'globo/orientacoes.html': sap.html_orientacoes()})
    importar.importar(job)
    laudo_de_mentira(job)
    return job
