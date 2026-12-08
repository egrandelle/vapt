# -*- coding: utf-8 -*-
"""O KV da diagonal (sinteticos.kv_diagonal) pelas rotas da tela."""
import json

import pytest

from apoio import servidor as asrv
from apoio.previa import ato
from apoio import leitura as alei
from sinteticos import kv_diagonal as KD
from vapt import contratos
from vapt import plataforma
from vapt.derivacao import nucleo as nd
from vapt.tela import estado as te
from vapt.tela import rascunho as tr


TOL = 0.01  # numero-neutro: px, o arredondamento da caixa gravada


REF = 'f1080x1920'


FORMATOS = [('f1080x1080', 1080, 1080, 0), ('f970x250', 970, 250, 0), ('f1080x1920', 1080, 1920, 0),
            ('f300x600', 300, 600, 0), ('g1920x1080r270', 1920, 1080, 270), ('g640x360r90', 640, 360, 90)]


VERTICAIS = ['f1080x1920', 'f300x600', 'g1920x1080r270', 'g640x360r90']


def passo_2_diagonal(funcoes):
    return {'funcoes': {str(k): {'funcao': v, 'observacao': None} for k, v in funcoes.items()},
            'design': {f: {'regra': r, 'x': x, 'y': y} for f, (r, x, y) in KD.USADAS.items()}}


def salvar(job, conteudo, escolhas, passo_2, fids):
    """Grava o rascunho com as escolhas de cada familia, confirma todas e clica "Salvar e seguir" pelas rotas da tela
    (modo de teste), como test_tela_previa_igual_ao_salvar._salvar. Devolve {id do formato: derivacao gravada}."""
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        familias = {gid: {'versao': e['versao'], 'confirmada': False, 'edicoes': e['edicoes'],
                          'quebras': e.get('quebras') or []} for gid, e in escolhas.items()}
        corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias}, **passo_2)
        assert asrv.escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
        for gid, e in familias.items():
            ato(s, biscoito, 'familia', {'familia': gid, 'versao': e['versao'], 'edicoes': e['edicoes'],
                                          'quebras': e['quebras']})
        dados = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))
        vista = {k: dados[k] for k in ('job_id', 'laudo_sha256', 'familias', 'funcoes', 'cobertas', 'design',
                                       'design_camadas') if k in dados}
        ato(s, biscoito, 'salvar', {'rascunho': vista})
    finally:
        s.parar()
    return {fid: contratos.ler(job / nd.PASTA / ('%s.json' % fid), nd.ESQUEMA) for fid in fids}


def com_os_pequenos_juntados(job, conteudo):
    """A tela como o DA a deixa depois de clicar "Juntar de volta" nas familias que a regra do tamanho separou
    (decisao 208, revisao da 163; vapt.tela.estado.agrupar_por_tamanho): no KV da diagonal, o 640x360 girado (360x640,
    escala 0,33) e o 300x600 saem do 1080x1920 por tamanho (test_tela_grupo_por_tamanho cobre a separacao). Estes
    testes sao da copia do layout numa familia so com os quatro verticais, que o DA pede com o ato pelo servidor da
    tela; o rascunho guarda os juntados, e a familia montada de novo os tem."""
    separadas = [g for g, f in conteudo['familias'].items() if f.get('separado_por_tamanho')]
    if not separadas:
        return conteudo
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        for gid in separadas:
            ato(s, biscoito, 'familia_juntar', {'familia': gid})
    finally:
        s.parar()
    return te.montar(job)


def versao_limpa(conteudo, gid):
    """Como a tela abre a familia: a primeira versao sem falha (sem galeria, None)."""
    vs = conteudo['familias'][gid].get('versoes') or []
    for v in vs:
        r = conteudo['editar']({'familia': gid, 'versao': v, 'edicoes': []}, 'fixture_de_teste')
        if not any(m.get('falhas') for m in r['membros']):
            return v
    return vs[0] if vs else None


def caixas_previa(m):
    return {e['id']: [float(x) for x in e['caixa']] for e in m['palco']['elementos']}


caixas_gravadas = alei.caixas  # a mesma leitura do apoio


def confere_igual(m, d):
    """A previa do membro e a derivacao gravada: as mesmas caixas (0,00 px, no arredondamento da caixa gravada) e as
    mesmas falhas."""
    previa, gravada = caixas_previa(m), caixas_gravadas(d)
    assert sorted(previa) == sorted(gravada)
    for k, c in previa.items():
        assert gravada[k] == pytest.approx(c, abs=TOL), (k, c, gravada[k])
    registro = next((r for r in d['registros'] if r['codigo'] == 'proposta_com_falha'), None)
    assert sorted({f['codigo'] for f in m['falhas']}) == (registro['medidas']['falhas'] if registro else []), \
        (m['falhas'], d['registros'])
    assert d['situacao'] == 'derivado', d.get('devolucao')


PLAT = plataforma.obter()


def job_juntado(base):
    if PLAT.nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    j = KD.criar_job(base, FORMATOS)
    # decisao 208: os quatro verticais numa familia so, como o DA os deixa com "Juntar de volta"
    j['conteudo'] = com_os_pequenos_juntados(j['job'], te.montar(j['job']))
    j['el'] = {papel: 'el%d' % lid for papel, lid in j['ids'].items()}
    return j
