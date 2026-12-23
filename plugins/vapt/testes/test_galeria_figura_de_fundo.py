# -*- coding: utf-8 -*-
"""A foto de fundo (decisoes-v1.md, n 202, de 20/11, revendo a 96 so neste caso): no KV deitado com a figura
(galeria.figura), no formato em pe ou quadrado, a versao da galeria sem a foto numa banda deixa a foto de fundo, atras
do conteudo, e o conteudo sobre ela nao e falha. So numeros: o KV A sintetico de test_galeria_generalidade (1920 x
1080, a pessoa a direita, encostada so na base).
  - no v1080x1920, no m300x600 e no q1080, ao menos uma versao de fundo e limpa e esta na galeria; o conteudo dela
    fica sobre a foto sem falha, e a foto fica com o piso da 133;
  - no s160x600, o titulo no piso da 133 e mais largo que o formato: a versao de fundo continua com falha, mas
    nenhuma falha e da foto (sobreposicao, 135, colisao, quadro);
  - as versoes com banda continuam na galeria (a primeira nao e de fundo; so derivacao.galeria_fundo_max de fundo vem
    antes das com banda) e saem iguais com e sem a regra, na galeria inteira de tres KVs deitados com sujeito;
  - o formato deitado do KV A e o KV em pe com sujeito (o denso), nos formatos em pe, quadrados e deitados, nunca
    ganham a foto de fundo, e a guarda de fundo_elegivel e o que segura isso;
  - a copia para outro arquivo da familia mantem a versao limpa, e a derivacao grava o registro e o campo (nunca da
    foto que o DA apagou);
  - a validacao do motor: a foto de fundo sai da colisao, e a foto acima de um texto ou de um objeto solto na pilha
    reprova, com a frase da causa na galeria."""
import math

import pytest

from apoio import derivacao as ap
from apoio import galeria as agal
from apoio import galeria_densa as agd
from vapt import contratos
from vapt import limites
from vapt.derivacao import escala as mesc
from vapt.derivacao import galeria as mg
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta
from vapt.derivacao import solver as ms
from vapt.derivacao import validacao as mval

FOLGA = 1e-6
FIG = 'el2'  # a pessoa do KV A
EM_PE = ('v1080x1920', 'm300x600', 's160x600', 'q1080')
LIMPAS = ('v1080x1920', 'm300x600', 'q1080')
DEITADOS = ('w970x250', 'b728x90')
FRASE = 'fica de fundo, atrás do conteúdo'
KW = {'specs': {}, 'arquivo_specs': None, 'params': None}


def _area(c):
    return max(0.0, c[2] - c[0]) * max(0.0, c[3] - c[1])


def _inter(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def _kv_a(formatos=None):
    laudo, funcoes, ancoras, fmts = agal.kv_a()
    b = ap.briefing(funcoes=funcoes, regras=agal.REGRAS, ancoras=ancoras,
                    formatos=[ap.formato(i, w, h) for i, w, h in (formatos or fmts)])
    ctx = nd.contexto(laudo, b)
    r = nd.derivar_em_memoria(ctx, specs={})
    return ctx, r, {f['id']: f for f in b['formatos']}


@pytest.fixture(scope='module')
def kv_a():
    ctx, r, fs = _kv_a()
    kv = r['kv']
    assert mg.figura(kv)['id'] == FIG
    return {'ctx': ctx, 'kv': kv, 'formatos': fs,
            'galerias': {fid: mg.variantes(ctx, kv, fs[fid]) for fid in EM_PE + DEITADOS}}


def _de_fundo(vs):
    return [v for v in vs if v['estrutura'].get('figura_de_fundo') == FIG]


# ------------------------------------------------------------------ a galeria
def test_versao_de_fundo_limpa_e_listada(kv_a):
    for fid in LIMPAS:
        vs = kv_a['galerias'][fid]
        limpas = [v for v in _de_fundo(vs) if not v['falhas_obrigatorias']]
        assert limpas, (fid, [(v['id'], v['estrutura'].get('figura_de_fundo'), v['falhas_obrigatorias']) for v in vs])
        for v in limpas:
            assert v['estrutura']['figura'] is None
            assert FRASE in v['descricao'], v['descricao']
            # a foto que passa a sangrar nao e a arte da parte livre
            assert not [a for a in v['avisos'] if a['codigo'] == 'sangria_da_arte_mudou'], v['avisos']


def test_conteudo_sobre_a_foto_sem_falha(kv_a):
    kv = kv_a['kv']
    for fid in ('v1080x1920', 'm300x600'):
        for v in [x for x in _de_fundo(kv_a['galerias'][fid]) if not x['falhas_obrigatorias']]:
            cx = {e['id']: e['caixa'] for e in v['elementos']}
            sobre = [e['id'] for e in kv['elementos']
                     if e['id'] != FIG and ms.conteudo_da_derivacao(e)
                     and _inter(cx[e['id']], cx[FIG]) > FOLGA * _area(cx[e['id']])]
            assert sobre, (fid, v['id'])


def test_foto_de_fundo_fica_com_o_piso_da_133(kv_a):
    kv = kv_a['kv']
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra')
    e = next(x for x in kv['elementos'] if x['id'] == FIG)
    for fid in EM_PE:
        f = kv_a['formatos'][fid]
        regra = mesc.escala(e['regra'], (kv['largura'], kv['altura']), (f['largura'], f['altura']))
        vs = _de_fundo(kv_a['galerias'][fid])
        assert vs, fid
        for v in vs:
            el = next(x for x in v['elementos'] if x['id'] == FIG)
            assert el['escala'] >= piso * regra - FOLGA, (fid, v['id'], el['escala'], regra)


def test_nenhuma_falha_da_foto_de_fundo_nos_formatos_em_pe(kv_a):
    """Tambem no s160x600, onde o titulo no piso da 133 nao cabe na largura: a falha que fica e do conteudo, nunca da
    foto (antes: sobreposicao, 135, colisao, cena e o quadro da foto)."""
    for fid in EM_PE:
        for v in _de_fundo(kv_a['galerias'][fid]):
            for f in v['falhas_obrigatorias']:
                assert FIG not in f['elementos'], (fid, v['id'], f)
                assert (f.get('medidas') or {}).get('validacao') not in (
                    'colisao_nova_contra_a_origem', 'cena_cobre_conteudo', 'figura_de_fundo_acima_do_conteudo'), \
                    (fid, v['id'], f)
    s160 = kv_a['galerias']['s160x600']
    assert _de_fundo(s160)
    # o titulo no piso da 133 e mais largo que o formato (o que fica nao e da foto)
    assert any(f['codigo'] == 'fora_do_quadro' for v in _de_fundo(s160) for f in v['falhas_obrigatorias'])


def test_formato_deitado_nao_ganha_foto_de_fundo(kv_a):
    ctx, kv, fs = kv_a['ctx'], kv_a['kv'], kv_a['formatos']
    for fid in DEITADOS:
        assert not _de_fundo(kv_a['galerias'][fid]), fid
        cf = mg._contexto(ctx, kv, fs[fid])
        p = mg.parametros_do_id('reorganizado')
        assert mg.figura_de_fundo(cf, p) is None
        v = dict(mg.gerar(cf, p), id='reorganizado')
        out = mg._saida(cf, mg._resolvida(cf, v), 0)
        assert out['estrutura']['figura_de_fundo'] is None
        assert any(f['codigo'] == 'sobreposicao_nova' and FIG in f['elementos'] for f in out['falhas_obrigatorias']), \
            (fid, out['falhas_obrigatorias'])


# o KV A com a foto estreita no meio: nos formatos em pe, a de fundo que saiu para a gemea com banda volta quando o
# teto tira a gemea (a volta do fundo)
CAMADAS_A_ESTREITA = [(1, 'pixel', [0, 0, 1920, 1080], None), (2, 'pixel', [760, 400, 1160, 1080], None),
                      (3, 'texto', [120, 160, 1020, 420], 120), (4, 'texto', [120, 470, 940, 560], 40),
                      (5, 'pixel', [120, 620, 300, 760], None), (6, 'pixel', [340, 620, 520, 760], None),
                      (7, 'pixel', [560, 620, 740, 760], None), (8, 'texto', [120, 820, 480, 900], 44),
                      (9, 'pixel', [120, 940, 420, 1020], None)]
# o KV deitado com a foto no meio (test_foto_no_meio_do_kv_nao_tem_lado): nele o laco da volta do fundo roda
CAMADAS_MEIO = [(1, 'pixel', [0, 0, 1920, 1080], None), (2, 'pixel', [760, 200, 1160, 1080], None),
                (3, 'texto', [120, 160, 1000, 420], 120), (4, 'texto', [120, 470, 900, 560], 40),
                (5, 'pixel', [120, 900, 420, 1000], None)]
FUNCOES_MEIO = {1: 'fundo', 2: 'sujeito', 3: 'titulo', 4: 'texto_de_apoio', 5: 'logo_principal'}
ANCORAS_MEIO = {'fundo': ('centro', 'meio'), 'sujeito': ('centro', 'base'), 'titulo': ('esquerda', 'topo'),
                'texto_de_apoio': ('esquerda', 'meio'), 'logo_principal': ('esquerda', 'base')}


def _job_do_kv_a(formatos):
    ctx, r, fs = _kv_a(formatos)
    return ctx, r['kv'], fs


def _job_do_kv_a_foto_estreita(formatos):
    _laudo, funcoes, ancoras, _f = agal.kv_a()
    return agd.job(1920, 1080, CAMADAS_A_ESTREITA, funcoes, ancoras, formatos, regras=agal.REGRAS)


def _job_da_foto_no_meio(formatos):
    return agd.job(1920, 1080, CAMADAS_MEIO, FUNCOES_MEIO, ANCORAS_MEIO, formatos)


def _job_do_denso(formatos):
    w, h, cams, fun, anc = agd.kv_denso()
    return agd.job(w, h, cams, fun, anc, formatos)


# os KVs deitados com sujeito, nos formatos em pe e quadrados em que a regra de fundo muda a galeria
COM_FUNDO = [
    ('kv_a', _job_do_kv_a, [('v1080x1920', 1080, 1920), ('m300x600', 300, 600), ('s160x600', 160, 600),
                            ('q1080', 1080, 1080)]),
    ('kv_a_foto_estreita', _job_do_kv_a_foto_estreita, [('v1080x1920', 1080, 1920), ('m300x600', 300, 600),
                                                        ('q1080', 1080, 1080)]),
    ('foto_no_meio', _job_da_foto_no_meio, [('s160x600', 160, 600), ('q1080', 1080, 1080),
                                            ('v1080x1350', 1080, 1350)]),
]
# os casos em que a regra nunca da a de fundo: o KV deitado com sujeito no formato deitado e o KV em pe com sujeito,
# tambem no formato deitado (o KV em pe em formato deitado: nem o KV nem o formato na linha de fundo de TIPOS)
SEM_FUNDO = [
    ('kv_a', _job_do_kv_a, [('w970x250', 970, 250), ('b728x90', 728, 90), ('h1280x720', 1280, 720)]),
    ('denso', _job_do_denso, [('v1080x1920', 1080, 1920), ('q1080', 1080, 1080), ('m300x600', 300, 600),
                              ('w970x250', 970, 250), ('h1280x720', 1280, 720)]),
]


def _sem_ordem(v):
    return {k: x for k, x in v.items() if k != 'ordem'}


def _ids_de_fundo(vs):
    return [v['id'] for v in vs if v['estrutura']['figura_de_fundo']]


@pytest.mark.parametrize('nome, job, formatos', COM_FUNDO, ids=[c[0] for c in COM_FUNDO])
@pytest.mark.parametrize('limite', [2, 3, 4])
def test_versoes_com_banda_nao_mudam(nome, job, formatos, limite, monkeypatch):
    """A versao que nao e de fundo sai igual (fora o lugar na galeria) com e sem a regra da n 202, na galeria inteira
    de um KV deitado com sujeito. A troca e em fundo_elegivel, que desliga a regra inteira (a de fundo, a nota e a
    distancia): a troca de figura_de_fundo so mexeria na versao sem banda. Em algum formato de cada KV a regra muda a
    galeria (o caso nao e vazio), e em cada um ha versoes nos dois lados para comparar."""
    ctx, kv, fs = job(formatos)
    assert mg.figura(kv) is not None and kv['largura'] > kv['altura'], nome
    mudou = []
    for fid, _w, _h in formatos:
        real = mg.variantes(ctx, kv, fs[fid], limite, **KW)
        with monkeypatch.context() as m:
            m.setattr(mg, 'fundo_elegivel', lambda _cf: False)
            sem = mg.variantes(ctx, kv, fs[fid], limite, **KW)
        assert not _ids_de_fundo(sem), (nome, fid, limite)
        mudou.append(real != sem)
        por_id = {v['id']: _sem_ordem(v) for v in sem}
        comuns = [v for v in real if not v['estrutura']['figura_de_fundo'] and v['id'] in por_id]
        assert comuns, (nome, fid, [v['id'] for v in real], list(por_id))
        for v in comuns:
            assert _sem_ordem(v) == por_id[v['id']], (nome, fid, limite, v['id'])
    # o caso: a regra muda a galeria em algum formato
    assert any(mudou), (nome, limite)


def test_o_fundo_da_candidata_e_o_da_versao(kv_a):
    """O fundo que a candidata leva desde a geracao e o que a versao tem pelo id (fundo_da_versao), e a candidata
    montada sem o campo da o mesmo fundo e a mesma nota previa pela conta dos parametros."""
    ctx, kv, fs = kv_a['ctx'], kv_a['kv'], kv_a['formatos']
    vistos = set()
    for fid in EM_PE + DEITADOS:
        cf = mg._contexto(ctx, kv, fs[fid])
        for p in mg._parametros(cf):
            v = mg.gerar(cf, p)
            if v is None:
                continue
            assert v['fundo'] == mg.fundo_da_versao(cf, mg._id(p)), (fid, mg._id(p))
            sem = {k: x for k, x in v.items() if k != 'fundo'}
            assert mg._fundo_da_candidata(cf, sem) == v['fundo'], (fid, mg._id(p))
            assert mg.nota_previa(cf, sem) == mg.nota_previa(cf, v), (fid, mg._id(p))
            vistos.add(bool(v['fundo']))
    # o caso: versoes com e sem a figura de fundo
    assert vistos == {True, False}


def _com_banda(vs):
    return [v['id'] for v in vs if mg.parametros_do_id(v['id'])['fig'] is not None]


def test_versoes_com_banda_continuam_na_galeria(kv_a, monkeypatch):
    """A versao de fundo e uma opcao a mais, nunca o lugar das versoes com a foto numa banda (revisao da 0.11.0): a
    primeira versao e a de antes (a partida de quem nao escolheu versao nao muda), as com banda vem na ordem de antes,
    as limpas com banda de antes ficam ate o teto menos derivacao.galeria_fundo_max, e so esse tanto de versoes de
    fundo vem antes da ultima com banda."""
    ctx, kv, fs = kv_a['ctx'], kv_a['kv'], kv_a['formatos']
    limite = int(limites.valor('derivacao.galeria_variantes_max'))
    fundo_max = int(limites.valor('derivacao.galeria_fundo_max'))
    monkeypatch.setattr(mg, 'figura_de_fundo', lambda _cf, _p: None)
    for fid in EM_PE:
        antes, agora = mg.variantes(ctx, kv, fs[fid]), kv_a['galerias'][fid]
        assert agora[0]['id'] == antes[0]['id'], fid
        assert agora[0]['estrutura']['figura_de_fundo'] is None, fid
        banda = _com_banda(agora)
        assert banda == _com_banda(antes)[:len(banda)], (fid, banda, _com_banda(antes))

        def limpas(vs):
            return [x for x in _com_banda(vs) if not next(v for v in vs if v['id'] == x)['falhas_obrigatorias']]
        assert limpas(agora) == limpas(antes)[:limite - fundo_max], (fid, limpas(agora), limpas(antes))
        ultima = max(i for i, v in enumerate(agora) if v['id'] in banda)
        assert len(_de_fundo(agora[:ultima])) <= fundo_max, fid


@pytest.mark.parametrize('nome, job, formatos', SEM_FUNDO, ids=[c[0] for c in SEM_FUNDO])
def test_kv_em_pe_e_formato_deitado_nao_ganham_a_foto_de_fundo(nome, job, formatos, monkeypatch):
    """O KV deitado com sujeito no formato deitado, e o KV em pe com sujeito em qualquer formato (em pe, quadrado e
    deitado: o KV em pe em formato deitado tambem fica sem a de fundo), nunca ganham a foto de fundo: a galeria sai
    igual com a figura_de_fundo trocada pelo nome por uma que nunca da fundo, e nenhuma versao e de fundo. A
    testemunha: com fundo_elegivel forcado, cada formato ganha a versao de fundo (a guarda dele e o que segura a
    galeria)."""
    ctx, kv, fs = job(formatos)
    assert mg.figura(kv) is not None, nome
    for fid, _w, _h in formatos:
        cf = mg._contexto(ctx, kv, fs[fid])
        assert mg.figura_de_fundo(cf, mg.parametros_do_id('reorganizado')) is None, (nome, fid)
    real = {fid: mg.variantes(ctx, kv, fs[fid], **KW) for fid, _w, _h in formatos}
    with monkeypatch.context() as m:
        m.setattr(mg, 'figura_de_fundo', lambda _cf, _p: None)
        sem = {fid: mg.variantes(ctx, kv, fs[fid], **KW) for fid, _w, _h in formatos}
    assert real == sem, nome
    assert not [x for vs in real.values() for x in _ids_de_fundo(vs)], nome
    with monkeypatch.context() as m:
        m.setattr(mg, 'fundo_elegivel', lambda _cf: True)
        forcada = {fid: mg.variantes(ctx, kv, fs[fid], **KW) for fid, _w, _h in formatos}
    assert all(_ids_de_fundo(vs) for vs in forcada.values()), {f: [v['id'] for v in vs] for f, vs in forcada.items()}


# ------------------------------------------------------------------ a familia e o "Salvar e seguir"
def test_copia_da_familia_mantem_a_versao_de_fundo_limpa():
    """O arquivo de edicao (1080x1920) parte da versao de fundo limpa; o 300x600 da mesma familia copia o layout dele
    com a foto de fundo (recalculada pela orientacao do 300x600) e sai sem falha. A derivacao de cada um grava o
    registro figura_de_fundo e o campo no elemento, sem validacao que reprova, no contrato derivacao/1."""
    ctx, r, fs = _kv_a([('v1080x1920', 1080, 1920), ('m300x600', 300, 600)])
    kv = r['kv']
    formatos = [fs['v1080x1920'], fs['m300x600']]
    gal, _mestre, sem = proposta.galeria_dos_devolvidos(ctx, kv, r['formatos'], formatos, **KW)
    assert not sem
    versoes = {fid: {v['id']: v for _n, v in pares} for fid, pares in gal.items()}
    vid = next(k for k, v in versoes['v1080x1920'].items()
               if v['estrutura'].get('figura_de_fundo') == FIG and not v['falhas_obrigatorias'])
    familia = {'familia': 'g', 'formatos': ['v1080x1920', 'm300x600'], 'versao': vid, 'edicoes': []}
    lays = proposta.layout_da_familia(ctx, kv, familia, derivados=r['formatos'], versoes=versoes, **KW)
    ref, copia = lays['v1080x1920'], lays['m300x600']
    assert ref['versao'] == vid and ref['figura_de_fundo'] == FIG
    assert copia['versao'] == vid and copia['figura_de_fundo'] == FIG
    for lay in (ref, copia):
        assert not lay['falhas'] and not lay['reprovadas'], lay['falhas']
    assert copia['situacao'] in ('igual', 'ajustado'), copia['situacao']
    # o conteudo da copia fica sobre a foto, sem falha
    cx = copia['caixas_visiveis']
    assert any(_inter(cx[e['id']], cx[FIG]) > 0
               for e in kv['elementos'] if e['id'] != FIG and ms.conteudo_da_derivacao(e))
    pr = {'familia': 'g', 'versao': vid, 'edicoes': 0, 'confirmada': False, 'confirmacao': None}
    for fid, lay in lays.items():
        novo = proposta._derivacao(ctx, kv, lay['cf'], r['formatos'][fid], lay, lay['caminho'], pr, 'da',
                                   d_ref=r['formatos']['v1080x1920'])
        assert novo['situacao'] == 'derivado', (fid, novo['devolucao'])
        reg = [x for x in novo['registros'] if x['codigo'] == 'figura_de_fundo']
        assert reg == [{'codigo': 'figura_de_fundo', 'medidas': {'elemento': FIG, 'versao': vid}}], fid
        assert [e['id'] for e in novo['elementos'] if e.get('figura_de_fundo')] == [FIG]
        assert not mval.reprovadas(novo['validacoes']), (fid, mval.reprovadas(novo['validacoes']))
        assert not [x for x in novo['registros'] if x['codigo'] == 'proposta_com_falha'], fid
        contratos.validar(novo, nd.ESQUEMA)
    # sem a versao escolhida, a partida e a primeira sem falha (a com a foto numa banda), e o id efetivo vai junto
    sem_versao = proposta.layout_da_familia(ctx, kv, dict(familia, versao=None), derivados=r['formatos'],
                                            versoes=versoes, **KW)
    assert sem_versao['v1080x1920']['versao'] == proposta.versao_de_partida(None, versoes['v1080x1920'], None)
    assert sem_versao['v1080x1920']['figura_de_fundo'] is None
    # a foto que o DA apagou no palco nao fica de fundo: nem o layout nem a derivacao dizem que fica
    apagada = proposta.layout_da_familia(ctx, kv, dict(familia, edicoes=[{'elemento': FIG, 'acao': 'apagar'}]),
                                         derivados=r['formatos'], versoes=versoes, **KW)
    for fid, lay in apagada.items():
        assert FIG in lay['apagados'] and lay['figura_de_fundo'] is None, fid
        novo = proposta._derivacao(ctx, kv, lay['cf'], r['formatos'][fid], lay, lay['caminho'], pr, 'da',
                                   d_ref=r['formatos']['v1080x1920'])
        assert not [x for x in novo['registros'] if x['codigo'] == 'figura_de_fundo'], fid
        assert not [e for e in novo['elementos'] if e.get('figura_de_fundo')], fid


def test_copia_para_arquivo_deitado_confere_a_foto_como_conteudo():
    """A regra vale por arquivo: o arquivo deitado na familia de um arquivo de edicao em pe com a foto de fundo confere
    a foto como conteudo (a sobreposicao com ela pede ajuste)."""
    ctx, r, fs = _kv_a([('v1080x1920', 1080, 1920), ('w970x250', 970, 250)])
    kv = r['kv']
    formatos = [fs['v1080x1920'], fs['w970x250']]
    gal, _mestre, _sem = proposta.galeria_dos_devolvidos(ctx, kv, r['formatos'], formatos, **KW)
    versoes = {fid: {v['id']: v for _n, v in pares} for fid, pares in gal.items()}
    vid = next(k for k, v in versoes['v1080x1920'].items() if v['estrutura'].get('figura_de_fundo') == FIG)
    familia = {'familia': 'g', 'formatos': ['v1080x1920', 'w970x250'], 'versao': vid, 'edicoes': []}
    lays = proposta.layout_da_familia(ctx, kv, familia, derivados=r['formatos'], versoes=versoes, **KW)
    assert lays['v1080x1920']['figura_de_fundo'] == FIG
    deitado = lays['w970x250']
    assert deitado['figura_de_fundo'] is None
    assert any(f['codigo'] == 'sobreposicao_nova' and FIG in f['elementos'] for f in deitado['falhas'])


# ------------------------------------------------------------------ a validacao do motor
def _validar(z_foto, fundo):
    sg = {'esq': False, 'topo': False, 'dir': False, 'base': False}
    els = [{'id': 'el1', 'funcao': 'titulo', 'regra': 'x', 'classe': 'texto', 'sangra': sg, 'z': [2, 2]},
           {'id': 'el2', 'funcao': 'sujeito', 'regra': 'x', 'classe': 'base', 'sangra': dict(sg, base=True),
            'z': [z_foto, z_foto]}]
    kv = {'el1': {'caixa': [0, 0, 10, 10], 'z': [2, 2]}, 'el2': {'caixa': [20, 0, 30, 100], 'z': [z_foto, z_foto]}}
    esperado = {'el1': ('titulo', 'x'), 'el2': ('sujeito', 'x')}
    val = mval.validar((100, 100), {}, els, [[0, 0, 25, 10], [5, 0, 100, 100]], [1.0, 1.0], kv, esperado,
                       fundo=fundo)
    return {v['nome']: v for v in val}


def test_validacao_da_foto_de_fundo():
    # sem a foto de fundo, a foto sobre o titulo e colisao nova (decisoes-v1.md, 96), e a validacao nova nao aparece
    v = _validar(1, ())
    assert v['colisao_nova_contra_a_origem']['situacao'] == 'reprova'
    assert 'figura_de_fundo_acima_do_conteudo' not in v
    # de fundo, abaixo do titulo na pilha: nada reprova
    v = _validar(1, ('el2',))
    assert v['colisao_nova_contra_a_origem']['situacao'] == 'ok'
    assert v['figura_de_fundo_acima_do_conteudo']['situacao'] == 'ok'
    # de fundo, mas acima do titulo na pilha: o render pintaria a foto por cima dele
    v = _validar(3, ('el2',))
    assert v['colisao_nova_contra_a_origem']['situacao'] == 'ok'
    acima = v['figura_de_fundo_acima_do_conteudo']
    assert acima['situacao'] == 'reprova' and acima['medidas']['pares'] == [['el2', 'el1']]
    assert '202' in acima['fonte']['ref']


def _validar_icone(z_foto):
    """O icone opaco que nao sangra (objeto solto) embaixo da foto de fundo: o "nao sobrepor" o protege."""
    sg = {'esq': False, 'topo': False, 'dir': False, 'base': False}
    els = [{'id': 'el1', 'funcao': 'grafismo', 'regra': 'x', 'classe': 'base', 'opaco': True, 'sangra': sg,
            'z': [2, 2]},
           {'id': 'el2', 'funcao': 'sujeito', 'regra': 'x', 'classe': 'base', 'sangra': dict(sg, base=True),
            'z': [z_foto, z_foto]}]
    assert ms.objeto_solto(els[0]) and ms.par_que_nao_sobrepoe(els[0], els[1])
    kv = {'el1': {'caixa': [0, 0, 10, 10], 'z': [2, 2]}, 'el2': {'caixa': [20, 0, 30, 100], 'z': [z_foto, z_foto]}}
    esperado = {'el1': ('grafismo', 'x'), 'el2': ('sujeito', 'x')}
    val = mval.validar((100, 100), {}, els, [[0, 0, 25, 10], [5, 0, 100, 100]], [1.0, 1.0], kv, esperado,
                       fundo=('el2',))
    return {v['nome']: v for v in val}


def test_foto_de_fundo_acima_de_objeto_solto_reprova():
    v = _validar_icone(1)
    assert v['colisao_nova_contra_a_origem']['situacao'] == 'ok'
    assert v['figura_de_fundo_acima_do_conteudo']['situacao'] == 'ok'
    v = _validar_icone(3)
    acima = v['figura_de_fundo_acima_do_conteudo']
    assert acima['situacao'] == 'reprova' and acima['medidas']['pares'] == [['el2', 'el1']]


def test_foto_de_fundo_acima_do_conteudo_tem_frase_propria(kv_a, monkeypatch):
    """Na galeria e no palco, a foto de fundo acima de um conteudo na pilha vem com a causa e o que fazer, nunca so
    "a conferencia do motor reprova"; a validacao continua reprovando (o "Salvar e seguir" devolve). No aviso aceito
    pelo DA, a frase da validacao nao repete a da falha."""
    from vapt.tela import estado
    v = next(x for x in kv_a['galerias']['q1080'] if x['estrutura'].get('figura_de_fundo') == FIG)
    cf = mg._contexto(kv_a['ctx'], kv_a['kv'], kv_a['formatos']['q1080'])
    caixas = {e['id']: e['caixa'] for e in v['elementos']}
    tit = next(e['id'] for e in kv_a['kv']['elementos'] if e['funcao'] == 'titulo')
    item = {'nome': mg.FUNDO_ACIMA, 'situacao': 'reprova', 'fonte': mval.FONTE_FUNDO, 'elementos': [FIG, tit],
            'medidas': {'pares': [[FIG, tit]]}}
    monkeypatch.setattr(mg, '_validacoes', lambda *_a, **_k: [item])
    falhas, _avisos, nomes = mg._conferir(cf, caixas, {}, com_validacoes=True, fundo=(FIG,))
    assert nomes == [mg.FUNDO_ACIMA]
    assert not [f for f in falhas if f['codigo'] == 'validacao_reprova']
    f = next(f for f in falhas if f['codigo'] == mg.FUNDO_ACIMA)
    assert f['elementos'] == [FIG, tit]
    assert f['texto'].startswith('A foto fica acima do título') and 'ordem das camadas do PSD' in f['texto'], f['texto']
    d = {'elementos': [], 'registros': [{'codigo': proposta.CODIGO_APROVADO_COM_AVISO,
                                         'medidas': {'falhas': [f], 'validacoes': [item]}}]}
    assert estado.avisos_aceitos(d) == [f['texto']]


# o conteudo do KV horizontal 1920 x 1080 dos casos de borda: titulo, apoio e marca a esquerda
CONTEUDO_H = [(3, 'texto', [120, 160, 1000, 420], 120), (4, 'texto', [120, 470, 900, 560], 40),
              (5, 'pixel', [120, 900, 420, 1000], None)]
FUNCOES_H = {1: 'fundo', 2: 'sujeito', 3: 'titulo', 4: 'texto_de_apoio', 5: 'logo_principal'}
ANCORAS_H = {'fundo': ('centro', 'meio'), 'sujeito': ('direita', 'meio'), 'titulo': ('esquerda', 'topo'),
             'texto_de_apoio': ('esquerda', 'meio'), 'logo_principal': ('esquerda', 'base')}


def _com_sujeito(caixa):
    """O KV horizontal com o fundo, a foto na caixa dada e o conteudo a esquerda."""
    return [(1, 'pixel', [0, 0, 1920, 1080], None), (2, 'pixel', caixa, None)] + CONTEUDO_H


def _asset(kv, e_id, caixa):
    """A borda do asset do elemento no formato (a caixa visivel mais o que passa da prancheta no KV)."""
    e = next(x for x in kv['elementos'] if x['id'] == e_id)
    m, am = e['caixa'], e.get('caixa_asset') or e['caixa']
    s = (caixa[2] - caixa[0]) / (m[2] - m[0])
    return [caixa[k] + s * (am[k] - m[k]) for k in range(4)]


def test_foto_que_sangra_em_cima_e_embaixo_fica_limpa_na_banda():
    """Achado 1 do revisor de codigo: a banda de lado centrava a foto que sangra em cima e embaixo dentro da area
    util, com o corte a vista; so o solver a levava as bordas, e quando ele nao fechava ficavam a validacao_reprova do
    enquadramento e o solver_nao_fecha (no 800 x 600 e no 300 x 250, nenhuma banda limpa). Agora ela ja sai do fluxo
    passando das duas bordas, e as versoes com a foto ao lado saem limpas."""
    ctx, kv, fs = agd.job(1920, 1080, _com_sujeito([1200, 0, 1700, 1080]), FUNCOES_H, ANCORAS_H,
                       [('p800x600', 800, 600), ('r300x250', 300, 250)])
    for fid, f in fs.items():
        cf = mg._contexto(ctx, kv, f)
        for lado in ('esq', 'dir'):
            v = mg.gerar(cf, mg.parametros_do_id('figura_%s' % lado))
            a = _asset(kv, 'el2', v['caixas']['el2'])
            assert a[1] <= 0.0 and a[3] >= f['altura'], (fid, lado, a)
        vs = mg.variantes(ctx, kv, f)
        bandas = [v for v in vs if v['estrutura']['figura'] in ('esq', 'dir')]
        assert bandas, (fid, [v['id'] for v in vs])
        for v in bandas:
            assert not v['falhas_obrigatorias'], (fid, v['id'], v['falhas_obrigatorias'])
            c = next(e['caixa'] for e in v['elementos'] if e['id'] == 'el2')
            a = _asset(kv, 'el2', c)
            assert a[1] <= 0.0 and a[3] >= f['altura'], (fid, v['id'], a)


def test_banda_do_lado_oposto_ao_corte_nao_existe():
    """Achado 1: a banda que deixa a vista o corte do lado oposto (a foto que sangra embaixo posta na banda de cima;
    a que sangra a esquerda e a direita posta numa banda de lado) nao gera candidata."""
    ctx, kv, fs = agd.job(1920, 1080, _com_sujeito([1200, 0, 1700, 1080]), FUNCOES_H, ANCORAS_H,
                          [('q1080', 1080, 1080)])
    cf = mg._contexto(ctx, kv, fs['q1080'])
    for lado in ('topo', 'base'):
        assert mg.gerar(cf, mg.parametros_do_id('figura_%s' % lado)) is None, lado
    ctx, kv, fs = agd.job(1920, 1080, _com_sujeito([0, 60, 1920, 1080]), FUNCOES_H, ANCORAS_H, [('w970x250', 970, 250)])
    cf = mg._contexto(ctx, kv, fs['w970x250'])
    for lado in ('esq', 'dir', 'topo'):
        assert mg.gerar(cf, mg.parametros_do_id('figura_%s' % lado)) is None, lado


def test_falha_prevista_conta_o_lado_que_sangra_sem_passar_da_borda():
    """Achado 1: falhas_previstas nao conferia o lado que sangra, e a candidata com o corte a vista entrava com zero
    falha prevista. Descer a foto da banda (o topo dela fica dentro da peca) soma uma falha prevista."""
    ctx, kv, fs = agd.job(1920, 1080, _com_sujeito([1200, 0, 1700, 1080]), FUNCOES_H, ANCORAS_H,
                          [('w970x250', 970, 250)])
    cf = mg._contexto(ctx, kv, fs['w970x250'])
    v = mg.gerar(cf, mg.parametros_do_id('figura_dir'))
    antes = mg.falhas_previstas(cf, v['caixas'], v['sangra'])
    c = v['caixas']['el2']
    desce = 0.2 * cf['H']
    caixas = dict(v['caixas'], el2=[c[0], c[1] + desce, c[2], c[3] + desce])
    assert mg.falhas_previstas(cf, caixas, v['sangra']) >= antes + 1


def test_foto_que_nao_cabe_em_banda_fica_de_fundo_com_versoes_limpas():
    """Achado 1 (e o 2): a foto que cobre quase o KV todo (sangra a esquerda, a direita e embaixo) nao cabe em banda
    nenhuma no 728 x 90. A galeria abre com uma versao limpa, de 3 versoes para cima (antes: 3 bandas com o corte a
    vista e nenhuma limpa)."""
    ctx, kv, fs = agd.job(1920, 1080, _com_sujeito([0, 60, 1920, 1080]), FUNCOES_H, ANCORAS_H, [('b728x90', 728, 90)])
    vs = mg.variantes(ctx, kv, fs['b728x90'])
    assert 3 <= len(vs) <= limites.valor('derivacao.galeria_variantes_max'), [v['id'] for v in vs]
    assert not vs[0]['falhas_obrigatorias'], (vs[0]['id'], vs[0]['falhas_obrigatorias'])
    assert all(v['estrutura']['figura'] is None for v in vs)


def test_foto_no_meio_do_kv_nao_tem_lado():
    """Achado menor: a foto centrada no KV contava como a direita (comparacao com <), e a nota punia a banda da
    esquerda sem motivo. A mesma candidata com a foto de um lado ou do outro tem a mesma nota."""
    ctx, kv, fs = agd.job(1920, 1080, _com_sujeito([760, 200, 1160, 1080]), FUNCOES_H,
                       dict(ANCORAS_H, sujeito=('centro', 'base')), [('w970x250', 970, 250)])
    cf = mg._contexto(ctx, kv, fs['w970x250'])
    v = mg.gerar(cf, mg.parametros_do_id('figura_esq'))
    outro = dict(v, p=dict(v['p'], fig=('x', 'dir')))
    assert mg.nota(cf, v, 0) == pytest.approx(mg.nota(cf, outro, 0), abs=1e-12)


def test_arte_livre_nao_passa_por_baixo_do_conteudo():
    """Achado menor do revisor geral: no KV H em 1080 x 1920, a arte livre crescia para cobrir a largura e passava de
    80% da altura, por baixo do conteudo. O que sobra dela sai pelo lado de fora da peca."""
    ctx, kv, fs = agal.kv_horizontal_derivado([('alto', 1080, 1920)])
    f = fs['alto']
    vs = [v for v in mg.variantes(ctx, kv, f) if v['estrutura']['imagem_livre']]
    assert vs
    for v in vs:
        cx = {e['id']: e['caixa'] for e in v['elementos']}
        arte = cx['el80']
        for e in kv['elementos']:
            if mg.em_fluxo(e) and ms.conteudo_da_derivacao(e):
                c = cx[e['id']]
                inter = max(0.0, min(c[2], arte[2]) - max(c[0], arte[0])) * \
                    max(0.0, min(c[3], arte[3]) - max(c[1], arte[1]))
                assert inter <= FOLGA, (v['id'], e['id'], c, arte)
        assert math.isclose(arte[2] - arte[0], f['largura'], rel_tol=1e-9) or arte[2] - arte[0] > f['largura']
