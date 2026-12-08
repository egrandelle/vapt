# -*- coding: utf-8 -*-
"""O job novo, do laudo ao primeiro "Salvar e seguir", pelas rotas da tela."""
import json

from apoio import job as ajob
from apoio import material as amat
from apoio import servidor as asrv
from apoio import specs as sap
from apoio.derivacao import ROT0
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.tela import estado as te
from vapt.tela import rascunho as tr


USADAS = {'fundo': ('cover', 'centro', 'meio'), 'titulo': ('raiz_area', 'esquerda', 'topo'),
          'logo_principal': ('raiz_area', 'direita', 'base'), 'texto_de_apoio': ('raiz_area', 'esquerda', 'meio')}


# duas folhas no jeito das paginas de midia kit: a mesma proporcao do KV (320 x 160) e uma vertical
FOLHAS = {'globo/mesma.html': sap.html_ficha('Mesma Exemplo', [('dimensão', '640x320'), ('peso (hosted)', 'até 250KB')]),
          'globo/meia.html': sap.html_meia_pagina()}


def criar(tmp_path, psd=None, folhas=FOLHAS):
    """Job sintetico novo: laudo, fontes e specs lidos, sem briefing nenhum. Devolve (job, funcoes por layer_id)."""
    from vapt.job import nucleo
    from vapt.render import autoteste
    fontes = tmp_path / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    specs = None
    if folhas:
        specs = tmp_path / 'origem-specs'
        for rel, texto in folhas.items():
            (specs / rel).parent.mkdir(parents=True, exist_ok=True)
            (specs / rel).write_text(texto, encoding='utf-8')
    job = tmp_path / 'job'
    psd = psd or amat.psd_hostil
    nucleo.criar(job, psd(tmp_path / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes], specs=specs)
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids['fundo-sintetico']: 'fundo', ids[amat.NOME_FORM]: 'titulo',
               ids['quadrado-sintetico']: 'logo_principal',
               ids[amat.NOME_APOIO]: 'texto_de_apoio', ids['solto-sintetico']: 'fora_da_peca'}
    return job, funcoes


def passo_2(funcoes):
    return {'funcoes': {str(k): {'funcao': v, 'observacao': None} for k, v in funcoes.items()},
            'design': {f: {'regra': r, 'x': x, 'y': y} for f, (r, x, y) in USADAS.items()}}


def ato(s, biscoito, nome, dados):
    codigo, p = asrv.pedir_ato(s, biscoito, nome=nome, dados=dados)
    if codigo != 200:
        return codigo, None
    return codigo, asrv.escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                                 cookie=biscoito)[0]


def estado(s, biscoito):
    codigo, _cab, corpo = asrv.pedir(s, '/api/estado', cookie=biscoito)[:3]
    assert codigo == 200
    return json.loads(corpo)


def previa(s, biscoito, fid):
    codigo, _cab, corpo = asrv.pedir(s, '/api/previa/%s' % fid, cookie=biscoito)[:3]
    assert codigo == 200, fid
    return json.loads(corpo)


def rascunho(s, biscoito, familias, passo_2):
    corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias}, **passo_2)
    return asrv.escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0]


def vista(job):
    dados = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))
    return {k: dados[k] for k in ('job_id', 'laudo_sha256', 'familias', 'funcoes', 'cobertas', 'design',
                                  'design_camadas', 'quadro', 'rotacoes') if k in dados}


def servidor(job):
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    return conteudo, s


def passo_1(e, rotacoes=None, quadro=None):
    """As escolhas do passo 1 que vao ao rascunho: o giro de cada formato (pela chave da folha) e a prancheta."""
    rotacoes = rotacoes or {}
    saida = {'rotacoes': {f['chave']: rotacoes.get(f['id'], ROT0) for f in e['lido']['specs']['formatos']}}
    if quadro is not None:
        saida['quadro'] = quadro
    return saida


def confirmar_medida(s, biscoito, job, sufixo=''):
    """O clique do DA em Valores de spec, no passo 1: confirma a dimensao do formato cuja chave termina no sufixo (a
    primeira dimensao pendente sem sufixo). Devolve a chave."""
    alvo = next(x for x in te.specs_pendentes(job) if x['campo'] == 'dimensão' and not x['leituras'] and
                x['onde'].endswith(sufixo))
    assert ato(s, biscoito, 'spec_valor', {'valor_id': alvo['valor_id']}) == (200, 200)
    return alvo['onde']


def confirmar_medidas(s, biscoito, job):
    """Confirma a dimensao de todo formato: a derivacao so monta a peca com a medida confirmada (revisao dos becos)."""
    while any(x['campo'] == 'dimensão' and not x['leituras'] for x in te.specs_pendentes(job)):
        confirmar_medida(s, biscoito, job)


def ate_salvar(s, biscoito, job, funcoes, quadro=None, rotacoes=None):
    """Do job novo ao "Salvar e seguir" pelas rotas de escrita, no modo de teste: o DA confirma a medida de cada
    formato no passo 1 e segue. Devolve as familias do rascunho."""
    confirmar_medidas(s, biscoito, job)
    # sem o passo 2, o passo 3 espera e nada e salvo
    assert ato(s, biscoito, 'salvar', {'rascunho': {}})[0] == 403
    p2 = dict(passo_2(funcoes), **passo_1(estado(s, biscoito), rotacoes, quadro))
    assert rascunho(s, biscoito, {}, p2) == 200
    assert not (job / mb.ARQUIVO).exists()
    # o GET do estado traz o passo 3 montado do passo 2 do rascunho, sem abrir a tela de novo
    e = estado(s, biscoito)
    assert e['passo_3']['aguarda_passo_2'] is False, e['passo_3']
    grupos = [g for o in e['orientacoes'] for g in o['grupos']]
    assert len(grupos) == 2
    familias = {}
    for g in grupos:
        fids = [x['id'] for c in g['composicoes'] for x in c['formatos']]
        versao = None
        for fid in fids:
            variantes = ((previa(s, biscoito, fid).get('galeria') or {}).get('variantes')) or []
            if variantes:
                versao = variantes[0]['id']
                break
        familias[g['id']] = {'versao': versao, 'confirmada': False, 'edicoes': []}
    assert any(f['versao'] for f in familias.values()), 'a vertical vem da galeria'
    # o DA escolhe a versao de cada familia (o clique grava no rascunho) e confirma cada uma
    assert rascunho(s, biscoito, familias, p2) == 200
    for gid, f in familias.items():
        assert ato(s, biscoito, 'familia', {'familia': gid, 'versao': f['versao'], 'edicoes': []}) == (200, 200), gid
    assert not (job / mb.ARQUIVO).exists()
    assert ato(s, biscoito, 'salvar', {'rascunho': vista(job)}) == (200, 200)
    assert estado(s, biscoito)['briefing']['salvo'] is True
    return familias


def depois_do_primeiro_salvar(job, funcoes, familias):
    b = mb.ler(job)
    assert b is not None and b['cabecalho']['origem'] == mb.ORIGEM_FIXTURE  # o modo de teste da tela
    estado = contratos.ler(job / 'estado.json', 'estado/1')
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    assert mb.conferir(laudo, b, estado['job_id']) == [] and mb.desatualizado(job, b) == []
    assert {x['layer_id']: x['funcao']['valor'] for x in b['funcoes']} == funcoes
    assert 'modo_dados' not in b
    assert {f['chave'].rsplit('|', 1)[1] for f in b['formatos']} == {'640x320', '300x600'}
    assert all(f['rotacao'] == ROT0 for f in b['formatos'])
    assert {c['familia'] for c in b['composicoes']} == set(familias)
    assert all(c['confirmada'] for c in b['composicoes'])
    # a derivacao gravada: todo formato derivado, nenhum devolvido
    for f in b['formatos']:
        d = contratos.ler(job / 'derivacao' / ('%s.json' % f['id']), 'derivacao/1')
        assert d['situacao'] == 'derivado', (f['id'], d['devolucao'])
    dev = json.loads((job / nd.ARQUIVO_DEVOLUCOES).read_text(encoding='utf-8'))
    assert dev['devolucoes'] == []
    # o entregar continua recusando o briefing do modo de teste
    assert mb.conferir_para_entrega(job) == (False, 'briefing_de_fixture_de_teste')


def antes(job):
    """Os valores de spec pelas rotas da tela, num servidor que fecha antes de a pagina abrir."""
    _conteudo, s = servidor(job)
    try:
        b = asrv.entrar(s)
        for _ in range(50):
            pend = [x for x in te.specs_pendentes(job) if not x['leituras']]
            if not pend:
                break
            assert ato(s, b, 'spec_valor', {'valor_id': pend[0]['valor_id']}) == (200, 200)
    finally:
        s.parar()
