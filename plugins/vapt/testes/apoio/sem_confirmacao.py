# -*- coding: utf-8 -*-
"""A familia sem confirmacao: o job e as leituras."""
import json


from apoio import confirmacao as aconf
from apoio import kv_hostil as ahos
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.tela import ato_render as tar
from vapt.tela import rascunho as tr


IDS = [fid for fid, _w, _h in ahos.FORMATOS]


VERTICAIS = [fid for fid, _w, _h in ahos.VERTICAIS]


# nada de comando para o DA, de arquivo, de travessao, de codigo nem de Trezion (os de test_tela_ato_render)
PROIBIDOS = ('"vapt', 'vapt render', '--', 'Rode', 'rode ', 'terminal', 'comando', '.json', 'render/',
             'familia_sem_confirmacao', chr(0x2013), chr(0x2014), 'Trezion', '?')


def proposta(job, fid):
    d = ahos.deriv(job, fid)
    return d.get('caminho') in ('galeria', 'familia'), (d.get('proposta') or {}).get('confirmada')


def de_antes_so(job, formatos):
    """Como test_confirmacao_da_galeria._de_antes, so na familia que tem os formatos: a confirmacao dela sem a versao
    da galeria no rascunho e no briefing. Depois, o "vapt derivar" grava a proposta dela sem a confirmacao."""
    alvo = set(formatos)
    arq = job / tr.ARQUIVO
    dados = json.loads(arq.read_text(encoding='utf-8'))
    for f in dados['familias'].values():
        if alvo & set(f.get('formatos') or []) and isinstance(f.get('confirmacao'), dict):
            f['confirmacao'] = aconf.sem_a_galeria(f['confirmacao'])
    contratos.gravar(arq, dados, tr.ESQUEMA)
    b = mb.ler(job)
    for c in b['composicoes']:
        if alvo & set(c['formatos']):
            c['confirmacao'] = aconf.sem_a_galeria(c['confirmacao'])
    contratos.gravar(job / mb.ARQUIVO, b, mb.ESQUEMA)
    nd.derivar(job)


def sem_familia(job, modelo):
    """O job com todas as familias confirmadas na tela (modo de teste) e a familia vertical de antes da 0.19.4,
    derivado de novo. Devolve (job, formatos sem confirmacao, formatos confirmados)."""
    aconf.salvo(job, modelo)
    de_antes_so(job, VERTICAIS)
    fora = [fid for fid in IDS if proposta(job, fid) == (True, False)]
    dentro = [fid for fid in IDS if fid not in fora]
    # o caso: a familia vertical saiu da galeria sem a confirmacao; as outras seguem confirmadas
    assert fora and set(fora) <= set(VERTICAIS), fora
    assert dentro and all(proposta(job, fid)[1] is not False for fid in dentro), dentro
    return job, fora, dentro


def nomes(job, fids):
    return [tar._formatos_do_briefing(job)[f] for f in fids]


def sem_proibido(texto):
    for p in PROIBIDOS:
        assert p not in texto, (p, texto)
