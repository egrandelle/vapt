# -*- coding: utf-8 -*-
"""O ato de render pela tela: o job de duas linhas derivado e a espera da tarefa."""
import json
import sys

import pytest

from apoio import derivacao as ap
from apoio import job as ajob
from apoio import material as amat
from apoio import pagina as apag
from apoio import servidor as asrv
from apoio import tarefas as atar
from apoio.derivacao import ROT0
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.job import nucleo
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import servidor as ts


RENDER = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')


# nada de comando para o DA (o nome do produto pode aparecer, o comando nao), de arquivo, de travessao nem de Trezion
PROIBIDOS = ('"vapt', 'vapt render','--', 'Rode', 'rode ', 'terminal', 'comando', '.json', 'render/',
             chr(0x2013), chr(0x2014), 'Trezion')


def modelo(tmp_path_factory):
    """O job de duas linhas com os tres formatos derivados (mesma, perto e largo), briefing de teste."""
    from vapt.render import autoteste
    base = tmp_path_factory.mktemp('ato-render')
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    nucleo.criar(job, amat.psd_duas_linhas(base / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids['fundo-sintetico']: 'fundo', ids['duas-linhas']: 'titulo',
               ids['quadrado-sintetico']: 'logo_principal'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h, rotacao=ROT0) for i, w, h in amat.FORMATOS_DUAS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    nd.derivar(job)
    return job


def servidor(job):
    conteudo = te.montar(job)
    return ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo))


def esperar_fim(s, biscoito, ident):
    return apag.esperar_ate(lambda: (lambda v: v if v and v['situacao'] not in ('na_fila', 'rodando') else None)(
        atar.tarefa(s, biscoito, ident)), teto_s=600)  # numero-neutro: teto do teste para um lote de render


def pedir(s, biscoito, formatos):
    """O pedido do ato de render: 202 com a tarefa do preparo; devolve (codigo, vista da tarefa no fim ou None)."""
    codigo, _c, corpo = asrv.escrever(s, '/api/ato/pedir', {'ato': 'render', 'dados': {'formatos': formatos}},
                                      cookie=biscoito)
    if codigo != 202:  # numero-neutro: codigo HTTP
        return codigo, None
    return codigo, esperar_fim(s, biscoito, json.loads(corpo)['tarefa'])


def confirmar(s, biscoito, pedido):
    codigo, _c, corpo = asrv.escrever(s, '/api/ato/confirmar', {'pedido': pedido, 'resposta': 'confirmar'},
                                      cookie=biscoito)
    if codigo != 202:  # numero-neutro: codigo HTTP
        return codigo, None
    return codigo, esperar_fim(s, biscoito, json.loads(corpo)['tarefa'])
