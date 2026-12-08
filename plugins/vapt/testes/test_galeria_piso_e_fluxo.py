# -*- coding: utf-8 -*-
"""O piso e o fluxo da galeria: o arredondamento das caixas, a frase do piso, a margem, a escala do fluxo e a fileira
empilhada."""
import pytest

from apoio import galeria as agal
from apoio import galeria_densa as agd
from vapt import limites
from vapt.derivacao import escala as mesc
from vapt.derivacao import galeria as mg
from vapt.derivacao import nucleo as nd
from vapt.derivacao import solver as ms


try:
    # a geometria do cartaz fica so na maquina do Duda, fora do repositorio (autorizada so para calibrar, 19/11)
    from sinteticos import kv_cartaz as KC
except ImportError:
    KC = None
SEM_CARTAZ = pytest.mark.skipif(KC is None, reason='testes/sinteticos/kv_cartaz.py fica fora do repositorio')


FOLGA = 1e-6


@SEM_CARTAZ
def test_arredondamento_das_caixas_nao_fura_o_piso():
    """Achado 4: a escala colocada um fio acima do piso (folga de 1e-6) caia abaixo dele quando _elementos arredonda a
    caixa a 4 casas, e a conferencia acusava "fica com 50% da escala prevista, abaixo do minimo de 50%" no cartaz em
    160 x 600."""
    ctx = nd.contexto(KC.laudo(), KC.briefing([('s160x600', 160, 600)]))
    r = nd.derivar_em_memoria(ctx, specs={})
    kv, f = r['kv'], ctx['briefing']['formatos'][0]
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra')
    for v in mg.variantes(ctx, kv, f):
        assert all(x['codigo'] != 'abaixo_do_piso_da_regra' for x in v['falhas_obrigatorias']), v['id']
        cx = {e['id']: e for e in v['elementos']}
        for e in kv['elementos']:
            if ms.conteudo_da_derivacao(e):
                regra = mesc.escala(e['regra'], (kv['largura'], kv['altura']), (f['largura'], f['altura']))
                assert cx[e['id']]['escala'] >= piso * regra, (v['id'], e['id'])


def test_frase_do_piso_nunca_diz_o_proprio_minimo():
    """Achado 4: a fracao um fio abaixo do piso arredondava para o proprio minimo na frase do DA. Fica um ponto
    abaixo."""
    ctx, kv, fs = agal.kv_a_derivado([('w970x250', 970, 250)])
    f = fs['w970x250']
    v = mg.variantes(ctx, kv, f)[0]
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra')
    regra = mesc.escala('altura', (kv['largura'], kv['altura']), (f['largura'], f['altura']))
    e = next(x for x in kv['elementos'] if x['funcao'] == 'cta')
    escala = piso * regra * (1.0 - 1e-5)
    m = e['caixa']
    els = [dict(x, caixa=[x['caixa'][0], x['caixa'][1], x['caixa'][0] + (m[2] - m[0]) * escala,
                          x['caixa'][1] + (m[3] - m[1]) * escala]) if x['id'] == e['id'] else x for x in v['elementos']]
    falhas = mg.conferir(ctx, kv, f, els)['falhas_obrigatorias']
    textos = [x['texto'] for x in falhas if x['codigo'] == 'abaixo_do_piso_da_regra']
    assert textos == ['A chamada fica com 49% da escala prevista, abaixo do mínimo de 50%.'], textos
    falha = next(x for x in falhas if x['codigo'] == 'abaixo_do_piso_da_regra')
    cf = mg.contexto_do_formato(ctx, kv, f)
    _ficam, decisoes = mg.decisoes_do_da(cf, [falha], [e['id']])
    assert decisoes[0]['texto'] == 'A chamada fica com 49% da escala prevista. O mínimo é 50%.', decisoes


def test_conteudo_no_meio_do_kv_nao_vira_margem():
    """Achado 5: com um titulo so, centrado no KV 1920 x 1080, a margem do quadro (a menor distancia de um item a
    borda) virava 400 px no quadrado 1080; o conteudo ia ao piso, duas versoes saiam iguais e a galeria ficava com 2."""
    camadas = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [600, 400, 1300, 600], 120)]
    ctx, kv, fs = agd.job(1920, 1080, camadas, {1: 'fundo', 3: 'titulo'},
                       {'fundo': ('centro', 'meio'), 'titulo': ('centro', 'meio')}, [('q1080', 1080, 1080)])
    f = fs['q1080']
    cf = mg._contexto(ctx, kv, f)
    assert cf['quadro'][0] <= limites.valor('derivacao.galeria_margem_max_lado_curto') * 1080 + FOLGA
    vs = mg.variantes(ctx, kv, f)
    assert limites.valor('derivacao.galeria_variantes_min') <= len(vs), [v['id'] for v in vs]


def test_aviso_diz_a_escala_que_a_versao_mostra():
    """Achado menor: o aviso dizia "o conteudo so cabe com 39%" numa versao que mostra o conteudo a 50%, porque o
    piso por bloco o sobe. Agora diz que o conteudo ficou no minimo e passa do espaco livre. Desde 23/11 (n 204) a
    fileira de icones fica junta e o conteudo cabe no 1080 x 1920; o caso que nao cabe e o 300 x 1050."""
    ctx, kv, fs = agal.kv_a_derivado([('v300x1050', 300, 1050)])
    textos = [a['texto'] for v in mg.variantes(ctx, kv, fs['v300x1050']) for a in v['avisos']
              if a['codigo'] == 'conteudo_nao_cabe']
    assert textos
    for t in textos:
        assert t == ('O conteúdo fica no mínimo de 50% da escala prevista e passa do espaço livre. Vale ver se '
                     'algum texto secundário pode sair.'), t


def test_vao_da_135_usa_a_escala_do_fluxo():
    """Achado 2 do revisor geral: a escala que da o vao da 135 entre a foto e o conteudo comecava na regra e so subia;
    no KV A em 1080 x 1920 a regra e 1,78 e o fluxo fica em 0,89, e o vao saia 557 px no lugar de 372 (o conteudo
    preso no piso com o espaco vazio). O vao fica perto do que a escala do fluxo pede, sem ficar abaixo dele."""
    ctx, kv, fs = agal.kv_a_derivado([('v1080x1920', 1080, 1920)])
    cf = mg._contexto(ctx, kv, fs['v1080x1920'])
    fx = cf['_figura']
    ins = cf['an']['margem_rel'] * min(cf['W'], cf['H'])
    for vid in ('figura_base', 'figura_base__outra_estrutura'):
        v = mg.gerar(cf, mg.parametros_do_id(vid))
        fig = v['fig_caixa']
        s_fig = (fig[2] - fig[0]) / (fx['caixa'][2] - fx['caixa'][0])
        esc = mg._escalas(kv, v['caixas'])
        maior = max(esc[e['id']] for e in kv['elementos'] if mg.em_fluxo(e))
        pede = mg._vao_135(cf, {fx['id']: fig}, s_fig, maior, ins)
        vao = fig[1] - v['q'][3]
        assert pede * (1.0 - FOLGA) <= vao <= 1.1 * pede, (vid, vao, pede)


def test_legal_de_regra_constante_nao_prende_o_titulo():
    """Achado 3 do revisor geral: o fluxo poe uma escala so, e o legal de regra constante (regra 1, contra 5,09 do
    titulo no 1080 x 1920) ficava a 3,16 vezes a regra dele, com a largura dele prendendo o titulo a 0,62 da regra.
    Cada bloco cresce sobre a regra dele: o titulo nunca fica abaixo dos outros textos sobre a regra, e a primeira
    versao da ao titulo pelo menos 0,8 da regra (a galeria de antes de 19/11 dava 0,84 e 0,79). Desde 27/11 (n 216, 1),
    a margem lateral da peca em pe sai do respiro do conteudo do KV: no 300 x 600 a coluna fica mais estreita e o
    titulo da 1a versao fica exatamente no 0,8 (a menos do arredondamento), por isso a folga numerica."""
    ctx, kv, fs = agal.kv_horizontal_derivado([('alto', 1080, 1920), ('v', 300, 600)])
    for fid, f in fs.items():
        vs = mg.variantes(ctx, kv, f)
        for v in vs:
            rel = {e['funcao']: e['escala'] / e['escala_regra'] for e in v['elementos']
                   if e['escala_regra'] and ms.conteudo_da_derivacao(e)}
            assert all(rel['titulo'] >= x - FOLGA for k, x in rel.items() if k != 'titulo'), (fid, v['id'], rel)
            if v is vs[0]:
                assert rel['titulo'] >= 0.8 - FOLGA, (fid, rel)


def test_fileira_empilhada_nao_vira_escada():
    """Achado 4 do revisor geral: ao empilhar a fileira de 3 icones, cada um guardava o x que tinha no KV e o conjunto
    virava uma diagonal (x 60, 129 e 210). Os itens que ficavam lado a lado no KV e agora vao um embaixo do outro
    comecam no mesmo x. Desde 23/11 (n 204) a fileira do KV deitado fica junta (_atomos, mesma linha): os icones
    seguem lado a lado, no mesmo y; se um dia forem empilhados, comecam no mesmo x."""
    ctx, kv, fs = agal.kv_a_derivado([('q1080', 1080, 1080)])
    cf = mg._contexto(ctx, kv, fs['q1080'])
    icones = [e['id'] for e in kv['elementos'] if e['funcao'] == 'grafismo']
    vistos = 0
    for p in mg._parametros(cf):
        v = mg.gerar(cf, p)
        if v is None:
            continue
        vistos += 1
        cx = [v['caixas'][k] for k in icones]
        # um embaixo do outro: nenhum par divide a mesma faixa de altura
        empilhados = all(a[3] <= b[1] or b[3] <= a[1] for k, a in enumerate(cx) for b in cx[k + 1:])
        if empilhados:
            assert max(c[0] for c in cx) - min(c[0] for c in cx) <= FOLGA, (mg._id(p), cx)
        else:
            assert max(c[1] for c in cx) - min(c[1] for c in cx) <= FOLGA, (mg._id(p), cx)
            assert all(a[2] <= b[0] + FOLGA for a, b in zip(cx, cx[1:])), (mg._id(p), cx)
    assert vistos


def test_frase_concorda_com_o_genero_do_rotulo():
    """Achado menor do revisor geral: "com as informacoes um embaixo do outro" passa a "uma embaixo da outra"."""
    ctx, kv, fs = agd.job(*agd.kv_c(), [('q1080', 1080, 1080)])
    frases = [v['descricao'] for v in mg.variantes(ctx, kv, fs['q1080'])]
    assert any('com as informações uma embaixo da outra' in x for x in frases), frases
    assert not any('as informações um embaixo do outro' in x for x in frases), frases
