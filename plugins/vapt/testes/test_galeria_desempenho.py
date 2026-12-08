# -*- coding: utf-8 -*-
"""O tempo da galeria: a particao guardada pela area e o KV denso em menos de 2 s."""
import time

from apoio import galeria as agal
from apoio import galeria_densa as agd
from vapt import limites
from vapt.derivacao import galeria as mg


ORCAMENTO_S = 2.0  # a previa de um formato (decisao do Duda: menos de 2 s)


def test_particao_guardada_pelo_tamanho_da_area(monkeypatch):
    """Achado 3: a chave do cache da particao tinha a posicao da area, e cada banda, imagem livre ou faixa refazia a
    mesma conta. Duas areas do mesmo tamanho em lugares diferentes fazem a particao uma vez so."""
    ctx, kv, fs = agal.kv_a_derivado([('q1080', 1080, 1080)])
    cf = mg._contexto(ctx, kv, fs['q1080'])
    contas = []
    real = mg._particao_calc

    def conta(*args):
        contas.append(1)
        return real(*args)
    monkeypatch.setattr(mg, '_particao_calc', conta)
    idx = list(range(len(cf['an']['atomos'])))
    cap = limites.valor('derivacao.galeria_teto_sobre_regra') * cf['regra_ref']
    um = mg._particao(cf, cf['an'], idx, [60.0, 60.0, 500.0, 1020.0], cap, 'melhor', False, None)
    outro = mg._particao(cf, cf['an'], idx, [580.0, 60.0, 1020.0, 1020.0], cap, 'melhor', False, None)
    assert len(contas) == 1 and um[1] == outro[1]


def test_kv_denso_em_menos_de_2_s():
    """Achado 3: a previa de um KV vertical denso (17 atomos com foto) passava de 2 s no 728 x 90."""
    ctx, kv, fs = agd.job(*agd.kv_denso(), [('b728x90', 728, 90), ('faixa', 1920, 192), ('w970x250', 970, 250)],
                       regras=dict(agd.REGRAS, texto_legal='altura'))
    mg.variantes(ctx, kv, fs['w970x250'])  # aquecimento
    for fid, f in fs.items():
        t0 = time.perf_counter()
        vs = mg.variantes(ctx, kv, f)
        t = time.perf_counter() - t0
        assert vs and t < ORCAMENTO_S, (fid, t)


def test_kv_denso_com_a_chamada_na_base_em_menos_de_2_s():
    """n 216, 3: o mesmo KV denso com uma chamada colada a base. A versao a mais entra (a chamada na base no deitado,
    o texto centralizado em pe) e custa mais geracoes e mais solver; a previa do 728 x 90 passava de 2 s."""
    W, H, cams, fun, anc = agd.kv_denso()
    cams = cams + [(90, 'texto', [80, 1810, 500, 1860], 40)]
    ctx, kv, fs = agd.job(W, H, cams, {**fun, 90: 'cta'}, dict(anc, cta=('esquerda', 'base')),
                       [('b728x90', 728, 90), ('faixa', 1920, 192), ('v1080x1920', 1080, 1920),
                        ('w970x250', 970, 250)], regras=dict(agd.REGRAS, texto_legal='altura'))
    mg.variantes(ctx, kv, fs['w970x250'])  # aquecimento
    for fid in ('b728x90', 'faixa', 'v1080x1920'):
        t0 = time.perf_counter()
        vs = mg.variantes(ctx, kv, fs[fid])
        t = time.perf_counter() - t0
        assert any(v['a_mais'] for v in vs), (fid, [v['id'] for v in vs])  # o caso: a versao a mais entra
        assert t < ORCAMENTO_S, (fid, t)
