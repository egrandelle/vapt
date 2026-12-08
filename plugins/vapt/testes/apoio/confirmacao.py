# -*- coding: utf-8 -*-
"""O carimbo da confirmacao de uma familia: dois so, o do DA pela tela e o da fixture de medicao.

A galeria e lida na hora (sem ela, ou com outra versao, a familia vale como nao confirmada). A hora (em) nao entra
na impressao nem na derivacao (impressao.sem_carimbo); cada arquivo guarda a sua so para nao mexer em nada."""
from vapt.derivacao import galeria as mg
from vapt.vocabulario import origem_do_disparo as vori
import json
from apoio import kv_hostil as ahos
from apoio import servidor as asrv
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.tela import estado as te
from vapt.tela import rascunho as tr

EM = '2026-11-06T10:00:00'


def confirmacao(origem=vori.ORIGEM_FIXTURE, meio=vori.MEIO_MEDICAO, *, em=EM, galeria=None, **extra):
    """Dict novo a cada chamada; galeria None e a versao de agora; extra entra depois (formatos, arquivo_de_edicao)."""
    return dict({'origem': origem, 'meio': meio, 'em': em,
                 'galeria': mg.GALERIA_VERSAO if galeria is None else galeria}, **extra)


def confirmacao_do_da(**kw):
    return confirmacao(vori.ORIGEM_DA, vori.MEIO_TELA, **kw)


IDS = [fid for fid, _w, _h in ahos.FORMATOS]


def salvo(job, modelo):
    """O DA confirma todas as familias na tela e salva. Devolve as escolhas."""
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    return escolhas


def sem_a_galeria(conf):
    return {k: v for k, v in conf.items() if k != 'galeria'} if isinstance(conf, dict) else conf


def de_antes(job):
    """O job como um Vapt de antes da 0.19.4 o deixa: a confirmacao sem a versao da galeria no rascunho, no briefing e
    na proposta das derivacoes gravadas. O resto dos arquivos fica igual."""
    arq = job / tr.ARQUIVO
    dados = json.loads(arq.read_text(encoding='utf-8'))
    for f in dados['familias'].values():
        if isinstance(f.get('confirmacao'), dict):
            f['confirmacao'] = sem_a_galeria(f['confirmacao'])
    contratos.gravar(arq, dados, tr.ESQUEMA)
    b = mb.ler(job)
    for c in b['composicoes']:
        c['confirmacao'] = sem_a_galeria(c['confirmacao'])
    contratos.gravar(job / mb.ARQUIVO, b, mb.ESQUEMA)
    for fid in IDS:
        arq = job / nd.PASTA / ('%s.json' % fid)
        if not arq.is_file():
            continue
        d = contratos.ler(arq, nd.ESQUEMA)
        if isinstance(d.get('proposta'), dict):
            d['proposta']['confirmacao'] = sem_a_galeria(d['proposta']['confirmacao'])
        contratos.gravar(arq, d, nd.ESQUEMA)


def codigos(falhas):
    return [x['codigo'] for x in falhas]


def do_da(b):
    """O briefing b com a confirmacao de cada familia como a da janela do DA (o job sintetico confirma no modo de
    teste, que o portao recusa por si): so a versao da galeria decide no portao."""
    b = json.loads(json.dumps(b))
    for c in b['composicoes']:
        if isinstance(c.get('confirmacao'), dict):
            c['confirmacao'].update(origem=mb.ORIGEM_DA, meio='tela')
    return b
