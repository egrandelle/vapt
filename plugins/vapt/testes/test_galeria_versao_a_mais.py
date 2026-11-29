# -*- coding: utf-8 -*-
"""A galeria nas trocas extremas de proporcao (decisoes-v1.md, n 216; item 11 dos pedidos de 25/11), escrita com o
codigo. So numeros: caixas, funcoes, regras e ancoras inventadas aqui ou nos KVs sinteticos dos outros testes da
galeria (o KV horizontal de test_derivacao_galeria e os KVs A e B de test_galeria_generalidade).
  - o respiro lateral da peca em pe sai do conteudo do KV, e o quadro do membro nao muda (1; desde a n 217, 6, tambem
    no formato deitado, medido na largura);
  - quando o respiro deixaria um bloco pequeno demais, a versao volta a margem de antes (1);
  - os blocos que comecam juntos, acabam juntos ou tem o mesmo centro no KV continuam alinhados (2; o recuo, n 217, 5);
  - a versao a mais: centralizada na peca em pe, com a chamada (e o destaque) na base no formato deitado ou quadrado,
    em 2o lugar (em 3o quando a 2a e a versao de fundo), nunca a 1a, so quando a 1a nao tem falha e quando ela nao repete outra versao (3);
  - a galeria continua com ate derivacao.galeria_variantes_max cartoes: com a versao a mais, sai a ultima regular (4);
  - o id da versao a mais vai e volta pelos parametros, e a tela e o "Salvar e seguir" a refazem igual;
  - revisao de 27/11: o legal colado fica na margem de antes tambem embaixo da linha da base e na peca em pe, o
    companheiro que nao cabe na linha volta ao fluxo, a linha nao passa por cima da figura da direita, a chamada fica
    na distancia propria dela a base, a versao a mais vem depois da de fundo, tira a regular com falha que so
    completava o minimo, e a frase so fala da chamada quando o KV tem uma;
  - revisao 2 de 27/11: a linha da base sai da estimada do ponto fixo sem limite (a revisao 4 diz em que escala ela
    fica), fora do legal colado de lado e acima da faixa de borda da base; com limite explicito, a versao a mais que sai de uma regular
    depois dele continua e sai a ultima regular; o derivar do terminal tira a escolha da versao que saiu da galeria; e
    os testes que faltavam (o maior deslocamento de ponta a ponta, os blocos que acabam juntos, a figura embaixo e o KV
    com dois atomos);
  - revisao 3 de 27/11: na versao centralizada, a chamada que divide o atomo com o logo fica centralizada junto com
    ele e o bloco mais largo que a coluna fica centrado nela; o legal colado de lado na peca em pe guarda o vao do KV
    ate o fluxo; e, no empate da menor escala (as duas no piso da 133), fica a margem de antes;
  - revisao 4 de 27/11: a escala da linha da base. Com o titulo acima da regra, a linha fica no maior ponto fixo entre
    a regra e o titulo (o titulo nunca abaixo dela). Com o titulo abaixo da regra, o ramo sai do titulo da regular de
    origem: acima da regra, a linha desce ate o ponto fixo abaixo dela; ja abaixo da regra sem a linha, a linha fica na
    regra, acima do titulo (como o DA fez no 1080 x 1080). Abaixo do piso da guarda do A1, o ponto fixo de baixo, sem
    furar a 133 dos blocos da linha. E, na versao centralizada, a chamada que divide o atomo com o logo fica centralizada
    com ele tambem quando o logo e o maior dos dois;
  - revisao 5 de 27/11: a frase da versao com a chamada na base sempre nomeia a chamada, tambem quando ela divide o
    atomo com um elemento maior; o bloco da base da n 204 na peca em pe volta ao fim do quadro (a n 216, 1, so muda as
    laterais); e o legal colado da base reserva a partir da margem de antes, sem tirar altura do fluxo duas vezes;
  - revisao 6 de 27/11: o grupo de mesmo centro (ou de mesmo fim) com o bloco mais largo que a coluna continua no
    mesmo eixo; no empate da base, fica o atomo com a chamada (o destaque ao lado dela desce junto); o titulo e a marca
    nunca sao o companheiro dela; e a linha da base mede o legal colado na escala do fluxo, em que ele e posto;
  - revisao 7 de 27/11: a versao centralizada so sai de uma regular em colunas (o centro so age nelas); o lugar do
    grupo de mesmo centro ou de mesmo fim com o bloco mais largo que a coluna; e a linha da base logo no titulo quando
    ele nao cai abaixo dela;
  - n 217, 2 (28/11): a versao a mais so entra se a nota dela nao for menor que a da regular que ela tira pelo teto
    (nas faixas muito alongadas ela fica de fora); quando a da 1a perde, entra a da regular seguinte que nao perde. Os
    testes da geometria da versao a mais da 1a regular a pegam sem essa regra (_sem_a_regra_da_nota);
  - n 217, 3 (28/11): na versao centralizada, a marca que o KV ja centrava no texto continua centrada (e, no KV ja
    centrado, a versao centralizada repete a regular e nao entra); a que ele alinhava ao comeco vai ao comeco do texto;
  - n 217, 4 (28/11): na versao com a chamada na base, a chamada fica na distancia propria dela a base, e o destaque
    ao lado dela se alinha pela base com ela, sem descer mais que ela, tambem quando e mais alto, separado dela ou no
    mesmo atomo;
  - n 217, 1 (28/11): com o titulo da regular abaixo do tamanho do KV, a chamada fica do tamanho do KV, mesmo maior
    que o titulo; abaixo do piso da guarda do A1, a linha so desce quando isso tira o titulo do piso da 133;
  - n 217, 5 (28/11): o grupo que comeca junto guarda o recuo do KV e pode passar por cima da arte livre ate o quadro
    do membro, mas nunca ate a coluna seguinte (para o vao antes dela);
  - n 217, 6 (28/11): no deitado, a margem lateral do fluxo sai da borda lateral mais perto da caixa do conteudo, com
    o teto e o piso da margem de antes; o legal colado fica na margem de antes;
  - n 217, 3, o texto que comeca junto: a marca centrada no titulo continua centrada na versao centralizada, tambem
    quando o texto entrou no grupo que comeca junto;
  - n 217, 7 (28/11): a versao de figura de fundo com o texto quase igual ao de uma versao com banda e repetida (so a
    foto muda) e sai;
  - revisao 8 de 28/11: no empate da base pela tolerancia da n 168 (o logo poucos px abaixo da chamada), fica o atomo
    com a chamada; na versao centralizada, a marca ligada ao texto por outra marca no grupo de mesmo centro continua
    centrada, e a marca larga nunca passa do fim da coluna;
  - revisao 9 de 28/11: a versao de fundo sai para a gemea com banda tambem quando chega antes dela (n 217, 7), e a
    marca mais larga que a coluna fica centrada nela na versao centralizada;
  - revisao 10 de 28/11: o membro do atomo da chamada todo abaixo dela fica abaixo dela na base (n 217, 4); a de fundo
    so sai para a gemea com banda que entra na mesma passada (n 217, 7); as marcas centradas so uma na outra vao ao
    comeco do texto (n 217, 3); e a versao com a chamada na base refeita com a estrutura forcada sai igual a da galeria
    (n 217, 1);
  - revisao 11 de 29/11: na familia com mais de um membro, o cartao da versao com a chamada na base e o da galeria do
    membro (a estrutura forcada vale so no fluxo final, na escala da linha que a busca acha sem ela);
  - revisao 12 de 29/11: a candidata que nao sai no respiro (a faixa de borda abaixo do piso na largura dele) sai na
    margem de antes e nao some da galeria (n 216, 1);
  - n 218, 2 (29/11): no deitado, a foto numa banda de lado fica na margem de antes, dos dois lados; o respiro do
    conteudo vale so para o texto;
  - n 218, 5 (29/11): no deitado, quando o respiro troca a divisao do texto e a nota cai, a regular sai na margem de
    antes (a de nota melhor das duas); a versao a mais fica no respiro. Os testes da geometria da linha da base em que
    a margem de antes mudaria o caso a tiram (so_no_respiro);
  - n 218, 6 (29/11): na versao com a chamada na base, a linha da base segue o alinhamento do KV (alinhada a direita
    quando o titulo, o destaque e a chamada terminam juntos a direita)."""
import math
import re

import pytest

import test_derivacao_apoio as ap
import test_derivacao_galeria as tg
import test_galeria_generalidade as tgg
from vapt import limites
from vapt.derivacao import escala as mesc
from vapt.derivacao import galeria as mg
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta
from vapt.derivacao import solver as ms

TOL_PX = 1.0
KW = {'specs': {}, 'arquivo_specs': None, 'params': None}
# o KV deitado com a chamada colada a base e o destaque (o numero e o texto dele, na mesma linha) logo acima dela
CAMADAS_BASE = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                (4, 'texto', [120, 700, 300, 800], 100), (5, 'texto', [320, 720, 600, 780], 40),
                (6, 'texto', [120, 900, 560, 1030], 60), (7, 'pixel', [1500, 80, 1800, 200], None)]
FUNCOES_BASE = {1: 'fundo', 3: 'titulo', 4: 'destaque_numerico', 5: 'texto_de_apoio', 6: 'cta', 7: 'logo_principal'}
# o KV em pe com o logo, o titulo, o apoio e a chamada de centros quase iguais (a menos da tolerancia da n 168) e
# comecos e fins diferentes
CAMADAS_CENTRO = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [400, 100, 680, 200], None),
                  (3, 'texto', [100, 300, 980, 700], 150), (4, 'texto', [150, 760, 946, 880], 44),
                  (5, 'texto', [296, 1620, 776, 1720], 50)]
FUNCOES_CENTRO = {1: 'fundo', 2: 'logo_principal', 3: 'titulo', 4: 'texto_de_apoio', 5: 'cta'}
REGRAS = dict(tgg.REGRAS, destaque_numerico='altura')
ANCORAS = {'fundo': ('centro', 'meio'), 'titulo': ('esquerda', 'topo'), 'destaque_numerico': ('esquerda', 'meio'),
           'texto_de_apoio': ('esquerda', 'meio'), 'cta': ('esquerda', 'base'), 'logo_principal': ('direita', 'topo')}
# o mesmo KV com a chamada a 62 px da base (acima da margem minima, ainda colada a ela) e o logo a 30 px do topo (o item
# mais colado, que deixa a margem da mestre no piso): a distancia propria da chamada a base difere da margem
CAMADAS_BASE_LONGE = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                      (4, 'texto', [120, 688, 300, 788], 100), (5, 'texto', [320, 708, 600, 768], 40),
                      (6, 'texto', [120, 888, 560, 1018], 60), (7, 'pixel', [1500, 30, 1800, 150], None)]
# o mesmo conteudo todo a esquerda (a arte do KV fica a direita, n 204), com o logo em cima do titulo
CAMADAS_ARTE_A_DIREITA = [(1, 'pixel', [0, 0, 1920, 1080], None), (7, 'pixel', [120, 30, 420, 150], None),
                          (3, 'texto', [120, 190, 1100, 450], 120), (4, 'texto', [120, 688, 300, 788], 100),
                          (5, 'texto', [320, 708, 600, 768], 40), (6, 'texto', [120, 888, 560, 1018], 60)]
# o legal fino colado a base, de ponta a ponta (cruza a linha da base em x)
LEGAL_NA_BASE = (8, 'texto', [120, 1046, 1800, 1066], 14)
# a figura (a foto) na banda da direita
SUJEITO_DIR = (2, 'pixel', [1250, 250, 1900, 1080], None)
# o destaque e a chamada largos, um atomo so na base; o apoio logo acima, companheiro deles
CAMADAS_LINHA_LARGA = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                       (5, 'texto', [120, 450, 900, 520], 40), (4, 'texto', [120, 880, 1000, 1030], 120),
                       (6, 'texto', [1040, 900, 1800, 1030], 90), (7, 'pixel', [1500, 80, 1800, 200], None)]

# o KV deitado com a arte que sangra em tres lados a direita (a imagem livre) e, a esquerda, o logo, o titulo e o
# apoio comecando juntos, um pouco depois da chamada (o recuo do KV)
CAMADAS_RECUO = [(1, 'pixel', [0, 0, 1920, 1080], None), (2, 'pixel', [1200, 0, 1920, 1080], None),
                 (7, 'pixel', [180, 60, 420, 150], None), (3, 'texto', [180, 200, 1050, 460], 120),
                 (5, 'texto', [180, 520, 800, 600], 40), (6, 'texto', [120, 860, 520, 960], 60)]
FUNCOES_RECUO = {1: 'fundo', 2: 'imagem', 3: 'titulo', 5: 'texto_de_apoio', 6: 'cta', 7: 'logo_principal'}


def _job(laudo, funcoes, formatos, regras=REGRAS, ancoras=ANCORAS):
    b = ap.briefing(funcoes=funcoes, regras=regras, ancoras=ancoras,
                    formatos=[ap.formato(i, w, h) for i, w, h in formatos])
    ctx = nd.contexto(laudo, b)
    r = nd.derivar_em_memoria(ctx, specs={})
    return ctx, r, {f['id']: f for f in b['formatos']}


def _laudo(largura, altura, camadas):
    return ap.laudo(largura, altura, [ap.camada(lid, tipo, c, corpo=corpo) for lid, tipo, c, corpo in camadas])


def _kv_horizontal(formatos):
    laudo, funcoes = tg._kv_horizontal()
    return _job(laudo, funcoes, formatos, regras=None, ancoras=None)


def _kv_a(formatos=None):
    laudo, funcoes, ancoras, fmts = tgg.kv_a()
    return _job(laudo, funcoes, formatos or fmts, regras=tgg.REGRAS, ancoras=ancoras)


def _kv_b():
    laudo, funcoes, ancoras, fmts = tgg.kv_b()
    return _job(laudo, funcoes, fmts, regras=tgg.REGRAS, ancoras=ancoras)


def _kv_base(formatos=(('w970x250', 970, 250), ('q1080', 1080, 1080))):
    return _job(_laudo(1920, 1080, CAMADAS_BASE), FUNCOES_BASE, list(formatos))


def _a_mais(vs):
    return [v for v in vs if v['a_mais'] is not None]


def _sem_a_versao_a_mais(ctx, kv, f, **kw):
    """A galeria so com as regulares (sem _com_a_versao_a_mais)."""
    with pytest.MonkeyPatch.context() as m:
        m.setattr(mg, '_com_a_versao_a_mais', lambda _cf, final, *_resto: final)
        return mg.variantes(ctx, kv, f, **dict(KW, **kw))


@pytest.fixture
def so_no_respiro(monkeypatch):
    """Sem a melhor das duas margens da n 218, 5 (no deitado, a regular fica sempre no respiro): para os testes da
    geometria da linha da base em que o KV e o formato foram escolhidos com a regular no respiro (n 217, 6), e em que
    a margem de antes a deixaria melhor e mudaria o caso."""
    monkeypatch.setattr(mg, '_melhor_das_margens',
                        lambda cf, p, forcada, v: {k: x for k, x in v.items() if k != 'margem_pendente'})


def _sem_a_regra_da_nota(ctx, kv, f, **kw):
    """A galeria sem a regra da n 217, 2 (a versao a mais entra mesmo com a nota menor que a da regular que ela tira):
    para os testes da geometria da versao a mais da 1a regular, onde ela perde na nota."""
    real = mg._galeria_com
    with pytest.MonkeyPatch.context() as m:
        m.setattr(mg, '_galeria_com', lambda final, a_mais, limite: (real(final, a_mais, limite)[0], []))
        return mg.variantes(ctx, kv, f, **dict(KW, **kw))


def _do_elemento(kv, lid):
    return next(e['id'] for e in kv['elementos'] if lid in e['layer_ids'])


def _caixa_do_atomo(v, a):
    return mg._uniao([v['caixas'][el['id']] for el in a['els']])


def _trilhas_em_colunas(cf):
    """(candidata, [atomos efetivos de cada coluna, fora do grupo de _lado_a_lado]) de cada arquetipo que existe e
    corre em colunas."""
    for p in mg._parametros(cf):
        v = mg.gerar(cf, p)
        if v is None or v['tipo'] != 'colunas':
            continue
        at = v['an2']['atomos']
        for seq in v['part']:
            grupo = mg._lado_a_lado(at, seq, 1)
            yield p, v, [at[i] for i in seq if grupo[i] is None]


# ------------------------------------------------------------------ 1. o respiro lateral da peca em pe
def test_respiro_lateral_da_peca_em_pe_sai_do_conteudo_do_kv():
    """Na peca em pe, a margem lateral do conteudo do fluxo sai do respiro do conteudo do KV (a mediana da distancia
    de cada atomo a borda mais perto), e nao do item mais colado; o topo e a base do quadro ficam como antes. O quadro
    do membro (o alinhar a margem, o palco e a copia entre familias) nao muda, e no quadrado o quadro do fluxo e o de
    antes (o formato deitado, n 217, 6, fica em test_respiro_lateral_do_deitado_sai_da_largura_do_conteudo_do_kv)."""
    ctx, r, fs = _kv_horizontal([('alto', 1080, 1920), ('q', 1080, 1080), ('w', 970, 250)])
    kv = r['kv']
    cf = mg._contexto(ctx, kv, fs['alto'], **KW)
    an = cf['an']
    W, H = cf['W'], cf['H']
    ins = an['margem_rel'] * min(W, H)
    assert cf['quadro'] == [ins, ins, W - ins, H - ins]
    m = an['margem_conteudo_rel'] * W
    assert m > ins + TOL_PX, (m, ins)  # o KV deste teste tem o respiro do conteudo maior que o item mais colado
    assert cf['quadro_do_fluxo'] == [m, cf['quadro'][1], W - m, cf['quadro'][3]]
    v1 = mg.variantes(ctx, kv, fs['alto'], **KW)[0]
    fluxo = [e for e in v1['elementos'] if mg.em_fluxo(next(x for x in kv['elementos'] if x['id'] == e['id']))
             and ms.conteudo(e)]
    assert fluxo
    assert min(e['caixa'][0] for e in fluxo) >= m - TOL_PX, v1['id']
    assert max(e['caixa'][2] for e in fluxo) <= W - m + TOL_PX, v1['id']
    margem = proposta.quadros_do_membro(mg.contexto_do_formato(ctx, kv, fs['alto'], **KW))['margem']
    assert margem == [ins, ins, W - ins, H - ins]
    cf = mg._contexto(ctx, kv, fs['q'], **KW)
    assert cf['quadro_do_fluxo'] == cf['quadro']


def test_respiro_que_deixa_bloco_pequeno_volta_a_margem_de_antes():
    """No KV A em 1080 x 1920, o respiro do conteudo deixa o conteudo de quatro arquetipos abaixo de
    derivacao.escala_conteudo_min_da_regra / derivacao.familia_ajuste_escala_min da regra (o que a copia da familia
    ainda pode encolher sem furar a 133). Nessas, a versao sai com a margem de antes; nas outras, com o respiro."""
    ctx, r, fs = _kv_a([('v1080x1920', 1080, 1920)])
    cf = mg._contexto(ctx, r['kv'], fs['v1080x1920'], **KW)
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra') / limites.valor('derivacao.familia_ajuste_escala_min')
    voltaram = 0
    for p in mg._parametros(cf):
        v = mg.gerar(cf, p)
        antes = mg._gerar_no_quadro(cf, p, None, cf['quadro'])
        com_respiro = mg._gerar_no_quadro(cf, p, None, cf['quadro_do_fluxo'])
        if v is None or antes is None or com_respiro is None:
            continue
        if mg._menor_sobre_a_regra(cf, antes) >= piso:
            assert mg._menor_sobre_a_regra(cf, v) >= piso, mg._id(p)
        m_com, m_antes = mg._menor_sobre_a_regra(cf, com_respiro), mg._menor_sobre_a_regra(cf, antes)
        voltaram += m_com < piso <= m_antes
        # abaixo do piso com o respiro, fica a de maior menor escala sobre a regra; no empate, a margem de antes
        if m_com < piso and m_antes > m_com - mg.MESMA_ESCALA:
            assert v['caixas'] == antes['caixas'], mg._id(p)
        else:
            assert v['caixas'] == com_respiro['caixas'], mg._id(p)
    assert voltaram


def _respiro_da_largura(cf):
    """A margem lateral do fluxo no formato deitado (n 217, 6), refeita aqui: a borda lateral mais perto da caixa do
    conteudo do KV, em fracao da largura dele, com o teto da margem, vezes a largura do formato, e nunca abaixo da
    margem de antes."""
    an = cf['an']
    b = an['bbox']
    borda = min(b[0], an['Wm'] - b[2]) / an['Wm']
    teto = limites.valor('derivacao.galeria_margem_max_lado_curto')
    return max(an['margem_rel'] * min(cf['W'], cf['H']), min(borda, teto) * cf['W'])


def test_respiro_lateral_do_deitado_sai_da_largura_do_conteudo_do_kv():
    """n 217, 6 (revisa a 216, 1): no formato deitado, a margem lateral do fluxo tambem sai do respiro do conteudo do
    KV, medido na largura (a borda lateral mais perto da caixa do conteudo, em fracao da largura do KV, vezes a
    largura do formato), e nao do item mais colado a borda. O topo e a base ficam como antes, o quadro do membro (o
    alinhar a margem, o palco e a copia entre familias) nao muda, e o quadrado fica como antes. KV deitado
    CAMADAS_BASE: o conteudo comeca a 120 px da borda num KV de 1920, mais longe que o item mais colado."""
    fmts = [('w', 970, 250), ('h', 1200, 628), ('t', 728, 90), ('s', 300, 150), ('q', 1080, 1080)]
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_BASE), FUNCOES_BASE, fmts)
    kv = r['kv']
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        W, H = cf['W'], cf['H']
        ins = cf['an']['margem_rel'] * min(W, H)
        assert cf['quadro'] == [ins, ins, W - ins, H - ins], fid
        margem = proposta.quadros_do_membro(mg.contexto_do_formato(ctx, kv, f, **KW))['margem']
        assert margem == cf['quadro'], fid
        if fid == 'q':
            assert cf['quadro_do_fluxo'] == cf['quadro']
            continue
        m = _respiro_da_largura(cf)
        assert m > ins + TOL_PX, (fid, m, ins)  # o caso: o respiro do conteudo e maior que o item mais colado
        assert cf['quadro_do_fluxo'] == [m, cf['quadro'][1], W - m, cf['quadro'][3]], fid
        for v in mg.variantes(ctx, kv, f, **KW):
            fluxo = [e for e in v['elementos'] if mg.em_fluxo(next(x for x in kv['elementos'] if x['id'] == e['id']))
                     and ms.conteudo(e)]
            x0, x1 = min(e['caixa'][0] for e in fluxo), max(e['caixa'][2] for e in fluxo)
            if x0 >= m - TOL_PX and x1 <= W - m + TOL_PX:
                vistos += 1
                continue
            # n 218, 5: a regular (ou a versao a mais dela) que ficou na margem de antes, porque o respiro trocava a
            # divisao do texto e a nota caia
            p = mg.parametros_do_id(v['id'])
            regular = {k: x for k, x in p.items() if k not in mg.SUFIXO_A_MAIS}
            com = mg._gerar_no_quadro(cf, regular, None, cf['quadro_do_fluxo'])
            antes = mg._gerar_no_quadro(cf, regular, None, cf['quadro'])
            assert com is not None and antes is not None and mg._divisao(com) != mg._divisao(antes), (fid, v['id'])
            assert x0 >= ins - TOL_PX and x1 <= W - ins + TOL_PX, (fid, v['id'])
    assert vistos


def test_legal_colado_do_deitado_fica_na_margem_de_antes():
    """n 217, 6 com a 216, 1: no formato deitado, o fluxo vai no respiro do conteudo, mas o legal colado a esquerda
    continua na margem de antes (cf['quadro']): nas versoes da galeria em que o fluxo encosta na margem lateral do
    respiro (a arte livre nao fica a esquerda), o legal fica na margem de antes, fora do respiro."""
    funcoes = dict(FUNCOES_BASE)
    funcoes[8] = 'texto_legal'
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_BASE + [LEGAL_COLADO_ESQ]), funcoes,
                      [('w', 970, 250), ('h', 1200, 628), ('s', 300, 150)])
    kv = r['kv']
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        (legal, lado), = cf['an']['colados']
        assert lado == 'esq', fid
        assert cf['quadro_do_fluxo'][0] > cf['quadro'][0] + TOL_PX, (fid, cf['quadro_do_fluxo'], cf['quadro'])
        for v in mg.variantes(ctx, kv, f, **KW):
            c = next(e['caixa'] for e in v['elementos'] if e['id'] == legal['id'])
            resto = [e['caixa'][0] for e in v['elementos'] if e['id'] != legal['id'] and ms.conteudo(e)
                     and mg.em_fluxo(next(x for x in kv['elementos'] if x['id'] == e['id']))]
            if abs(min(resto) - cf['quadro_do_fluxo'][0]) > TOL_PX:
                continue
            assert abs(c[0] - cf['quadro'][0]) <= TOL_PX, (fid, v['id'], c, cf['quadro'])
            vistos += 1
    assert vistos


def test_respiro_do_deitado_que_deixa_bloco_pequeno_volta_a_margem_de_antes():
    """n 217, 6 com a guarda da 216, 1: KV deitado inventado com o conteudo largo e longe das bordas (a borda dele
    passa do teto da margem, derivacao.galeria_margem_max_lado_curto, que limita o respiro). No 300 x 150, o respiro
    deixa o conteudo de algumas versoes abaixo de derivacao.escala_conteudo_min_da_regra /
    derivacao.familia_ajuste_escala_min da regra; nessas, a versao sai com a margem de antes, e nas outras com o
    respiro."""
    x0 = 300
    camadas = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [x0, 120, 1920 - x0, 380], 120),
               (5, 'texto', [x0, 450, 1920 - x0, 520], 40), (6, 'texto', [x0, 900, x0 + 500, 1030], 60)]
    ctx, r, fs = _job(_laudo(1920, 1080, camadas), {1: 'fundo', 3: 'titulo', 5: 'texto_de_apoio', 6: 'cta'},
                      [('s', 300, 150)])
    cf = mg._contexto_da_galeria(ctx, r['kv'], fs['s'], **KW)
    teto = limites.valor('derivacao.galeria_margem_max_lado_curto')
    assert x0 / 1920.0 > teto
    assert abs(cf['quadro_do_fluxo'][0] - teto * cf['W']) <= TOL_PX, cf['quadro_do_fluxo']
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra') / limites.valor('derivacao.familia_ajuste_escala_min')
    voltaram = ficaram = 0
    for p in mg._parametros(cf):
        v = mg.gerar(cf, p)
        antes = mg._gerar_no_quadro(cf, p, None, cf['quadro'])
        com_respiro = mg._gerar_no_quadro(cf, p, None, cf['quadro_do_fluxo'])
        if v is None or antes is None or com_respiro is None:
            continue
        m_com, m_antes = mg._menor_sobre_a_regra(cf, com_respiro), mg._menor_sobre_a_regra(cf, antes)
        if m_com < piso and m_antes > m_com - mg.MESMA_ESCALA:
            assert v['caixas'] == antes['caixas'], mg._id(p)
            voltaram += m_antes >= piso
        else:
            assert v['caixas'] == com_respiro['caixas'], mg._id(p)
            ficaram += com_respiro['caixas'] != antes['caixas']
    assert voltaram and ficaram, (voltaram, ficaram)


# o KV em pe com a faixa de borda larga no topo (a informacao do evento de ponta a ponta), o titulo, o apoio, a chamada e
# o destaque colados a base, e a foto embaixo
CAMADAS_FAIXA_NO_TOPO = [(1, 'pixel', [0, 0, 1080, 1920], None), (10, 'texto', [80, 24, 1000, 91], 40.2),
                         (3, 'texto', [80, 151, 944, 351], 90), (5, 'texto', [80, 391, 771, 471], 40),
                         (6, 'texto', [80, 1740, 500, 1840], 45), (4, 'texto', [540, 1740, 780, 1840], 90),
                         (2, 'pixel', [0, 1056, 1080, 1920], None)]
FUNCOES_FAIXA_NO_TOPO = {1: 'fundo', 10: 'informacao_de_evento', 3: 'titulo', 5: 'texto_de_apoio', 6: 'cta',
                         4: 'destaque_numerico', 2: 'sujeito'}


def test_versao_que_nao_sai_no_respiro_volta_a_margem_de_antes_e_nao_some():
    """n 216, 1, o bloco pequeno demais que impede a versao: no 160 x 600, a faixa de borda do topo cabe na margem de
    antes acima do piso da 133, e no respiro do conteudo (mais estreito) fica abaixo dele, e as candidatas com a faixa
    nao saem no quadro do fluxo. Elas saem na margem de antes, e a 1a versao da galeria e uma com a faixa presa a
    borda. Antes, essas candidatas sumiam, e a galeria ficava com 3 versoes, sem a faixa e com a 1a de nota pior."""
    ancoras = dict(ANCORAS, informacao_de_evento=('esquerda', 'topo'), cta=('esquerda', 'base'),
                   destaque_numerico=('esquerda', 'base'), sujeito=('centro', 'base'))
    regras = dict(REGRAS, informacao_de_evento='altura', sujeito='altura')
    ctx, r, fs = _job(_laudo(1080, 1920, CAMADAS_FAIXA_NO_TOPO), FUNCOES_FAIXA_NO_TOPO, [('s', 160, 600)],
                      regras=regras, ancoras=ancoras)
    cf = mg._contexto(ctx, r['kv'], fs['s'], **KW)
    assert cf['quadro_do_fluxo'] != cf['quadro']
    voltaram = 0
    for p in mg._parametros(cf):
        if mg._gerar_no_quadro(cf, p, None, cf['quadro_do_fluxo']) is not None:
            continue
        antes = mg._gerar_no_quadro(cf, p, None, cf['quadro'])
        v = mg.gerar(cf, p)
        if antes is None:
            assert v is None, mg._id(p)
            continue
        assert v is not None and v['caixas'] == antes['caixas'], mg._id(p)
        voltaram += bool(p['faixa'])
    assert voltaram  # o caso: as candidatas com a faixa so saem na margem de antes
    vs = mg.variantes(ctx, r['kv'], fs['s'], **KW)
    assert '__faixa_' in vs[0]['id'], [v['id'] for v in vs]
    assert len(vs) == limites.valor('derivacao.galeria_variantes_max'), [v['id'] for v in vs]


# ------------------------------------------------------------------ 2. sem escada
def test_blocos_que_comecam_juntos_no_kv_continuam_alinhados():
    """KV A: o titulo, o apoio, os icones, a chamada e a marca comecam no mesmo x no KV. Em toda candidata em colunas de
    todo formato, os que ficam na mesma coluna comecam no mesmo x (sem o alinhamento, cada um guardava o centro
    relativo e a coluna virava escada)."""
    ctx, r, fs = _kv_a()
    kv = r['kv']
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto(ctx, kv, f, **KW)
        for p, v, ats in _trilhas_em_colunas(cf):
            comeco = [a for a in ats if a['caixa_kv'][0] == 120]
            if len(comeco) < 2:
                continue
            vistos += 1
            x0 = [_caixa_do_atomo(v, a)[0] for a in comeco]
            assert max(x0) - min(x0) <= TOL_PX, (fid, mg._id(p), x0)
    assert vistos


def test_grupo_alinhado_guarda_o_recuo_do_kv_sobre_a_imagem_livre():
    """KV deitado inventado: o logo, o titulo e o apoio comecam juntos no KV, depois da chamada; a arte sangra a
    direita. Na versao com a imagem livre no fim, em colunas, o titulo enche a coluna dele. Os do grupo continuam
    comecando juntos (n 216, 2) e depois da chamada, como no KV, sem passar do quadro do membro: o grupo pode passar
    por cima da arte livre. Sem isso, o titulo levava o grupo todo para o comeco da coluna e o recuo sumia."""
    fmts = [('w970x250', 970, 250), ('h1280', 1280, 720), ('r300x250', 300, 250)]
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_RECUO), FUNCOES_RECUO, fmts,
                      regras=dict(REGRAS, imagem='contain'), ancoras=dict(ANCORAS, imagem=('direita', 'meio')))
    kv = r['kv']
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto(ctx, kv, f, **KW)
        for p, v, ats in _trilhas_em_colunas(cf):
            # a espelhada poe a trilha da marca depois da do grupo: ali nao ha espaco livre, e a folga e zero
            if p['arte'] != 'fim' or p['fig'] is not None or p['espelhar']:
                continue
            grupo = [a for a in ats if a['caixa_kv'][0] == 180]
            chamada = [a for a in ats if a['caixa_kv'][0] == 120]
            if len(grupo) < 2 or not chamada:
                continue
            vistos += 1
            x0 = [_caixa_do_atomo(v, a)[0] for a in grupo]
            assert max(x0) - min(x0) <= TOL_PX, (fid, mg._id(p), x0)
            x_ch = _caixa_do_atomo(v, chamada[0])[0]
            assert min(x0) > x_ch + TOL_PX, (fid, mg._id(p), x0, x_ch)
            x1 = max(_caixa_do_atomo(v, a)[2] for a in grupo)
            assert x1 <= cf['quadro'][2] + TOL_PX, (fid, mg._id(p), x1, cf['quadro'])
    assert vistos


def test_blocos_de_mesmo_centro_no_kv_continuam_centrados():
    """KV em pe inventado: o logo, o titulo, o apoio e a chamada tem o centro a menos da tolerancia da n 168 um do
    outro no KV, e comecos e fins diferentes. Em toda candidata em colunas, os que ficam na mesma coluna tem o mesmo
    centro (sem o alinhamento, cada centro guardava o lugar relativo dele, alguns px fora). O 160 x 600 deixa o titulo
    mais largo que a coluna (o fluxo no piso da 133): o grupo continua no mesmo eixo, com a sobra do titulo dividida
    pelos dois lados, e nao com o titulo preso no comeco e os outros centrados no que sobra."""
    ctx, r, fs = _job(_laudo(1080, 1920, CAMADAS_CENTRO), FUNCOES_CENTRO,
                      [('h1920', 1920, 1080), ('q1080', 1080, 1080), ('w970x250', 970, 250),
                       ('s160x600', 160, 600)])
    kv = r['kv']
    vistos, largos = 0, 0
    for fid, f in fs.items():
        cf = mg._contexto(ctx, kv, f, **KW)
        for p, v, ats in _trilhas_em_colunas(cf):
            if len(ats) < 2:
                continue
            vistos += 1
            cxs = [_caixa_do_atomo(v, a) for a in ats]
            cx = [(c[0] + c[2]) / 2.0 for c in cxs]
            assert max(cx) - min(cx) <= TOL_PX, (fid, mg._id(p), cx)
            # o lugar do grupo com o bloco mais largo que a coluna (so ela, no fluxo): o eixo comum no meio dela, com a
            # sobra do maior dividida pelos dois lados (sem a regra, toda a sobra ia para a esquerda: o eixo em
            # q[2] - maior / 2)
            q = v['q']
            if len(v['part']) == 1 and max(c[2] - c[0] for c in cxs) > q[2] - q[0] + TOL_PX:
                largos += 1
                assert abs(cx[0] - (q[0] + q[2]) / 2.0) <= TOL_PX, (fid, mg._id(p), cx, q)
    assert vistos and largos


# ------------------------------------------------------------------ 3. a versao centralizada
def test_versao_centralizada_na_peca_em_pe():
    """KV horizontal em 1080 x 1920: a 2a versao e a 1a com o texto e a chamada centralizados na coluna, e a marca
    comeca no x do texto (o que vem depois dela, ou o anterior quando ela fecha a coluna). No 970 x 250 e no
    1080 x 1080 nao ha versao centralizada. Este KV nao tem chamada: a frase diz so "com o texto centralizado"."""
    ctx, r, fs = _kv_horizontal([('alto', 1080, 1920), ('q', 1080, 1080), ('w', 970, 250)])
    kv = r['kv']
    vs = mg.variantes(ctx, kv, fs['alto'], **KW)
    extra = _a_mais(vs)
    assert [(v['id'], v['ordem'], v['a_mais']) for v in extra] == [(vs[0]['id'] + '__centralizado', 2, 'centralizado')]
    assert extra[0]['descricao'] == vs[0]['descricao'] + ', com o texto centralizado'
    assert not extra[0]['falhas_obrigatorias']
    cf = mg._contexto_da_galeria(ctx, kv, fs['alto'], **KW)
    v = mg.gerar(cf, mg.parametros_do_id(extra[0]['id']))
    assert v['tipo'] == 'colunas'
    at = v['an2']['atomos']
    vistos = 0
    for seq in v['part']:
        texto = [i for i in seq if not any(el['classe'] == 'marca' for el in at[i]['els'])]
        cx = [(c[0] + c[2]) / 2.0 for c in (_caixa_do_atomo(v, at[i]) for i in texto)]
        assert max(cx) - min(cx) <= TOL_PX, cx
        for n, i in enumerate(seq):
            if i in texto:
                continue
            viz = [j for j in seq[n + 1:] if j in texto] or [j for j in seq[:n][::-1] if j in texto]
            vistos += 1
            assert abs(_caixa_do_atomo(v, at[i])[0] - _caixa_do_atomo(v, at[viz[0]])[0]) <= TOL_PX
    assert vistos
    for fid in ('q', 'w'):
        assert not [v for v in mg.variantes(ctx, kv, fs[fid], **KW) if v['a_mais'] == 'centralizado'], fid


# ------------------------------------------------------------------ 3. a versao com a chamada na base
def test_versao_com_a_chamada_e_o_destaque_na_base():
    """KV deitado inventado com a chamada colada a base e o destaque (numero e texto) logo acima dela: no 970 x 250 e
    no 1080 x 1080, a 2a versao e a 1a com a chamada presa a base, na distancia propria dela a base no KV (nunca
    abaixo da margem minima), e o destaque na mesma linha, a esquerda, alinhado pela base com ela (n 217, 4); o resto
    fica acima da linha, sem sobreposicao e
    sem falha. A frase nomeia cada bloco pelo maior elemento dele: o destaque, nao o texto do destaque. Sem a regra da
    nota (n 217, 2): no 970 x 250, essa versao perde na nota para a regular que ela tira, e quem entra e a de outra
    regular (test_versao_a_mais_cuja_gemea_da_1a_perde_na_nota_sai_de_outra_regular)."""
    ctx, r, fs = _kv_base()
    kv = r['kv']
    cta, numero, texto = _do_elemento(kv, 6), _do_elemento(kv, 4), _do_elemento(kv, 5)
    margem_min = limites.valor('derivacao.galeria_margem_min_lado_curto')
    for fid, f in fs.items():
        assert r['formatos'][fid]['situacao'] == 'devolvido', fid
        vs = _sem_a_regra_da_nota(ctx, kv, f)
        extra = _a_mais(vs)
        assert [(v['id'], v['ordem'], v['a_mais']) for v in extra] == \
            [(vs[0]['id'] + '__chamada_na_base', 2, 'chamada_na_base')], (fid, [v['id'] for v in vs])
        # o resto do fluxo sem a linha da base pode mudar de trilhas, e a 1a versao muda com a margem lateral do
        # deitado (n 217, 6: no 970 x 250, a imagem livre a esquerda): so o fim da frase e fixo
        assert extra[0]['descricao'].endswith(', com o destaque e a chamada na base'), (fid, extra[0]['descricao'])
        assert not extra[0]['falhas_obrigatorias'], (fid, extra[0]['falhas_obrigatorias'])
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        W, H = cf['W'], cf['H']
        v = mg.gerar(cf, mg.parametros_do_id(extra[0]['id']))
        cx = v['caixas']
        y1 = H - max(margem_min, (1080 - 1030) / 1080.0) * min(W, H)
        assert abs(cx[cta][3] - y1) <= TOL_PX, (fid, cx[cta], y1)
        destaque = mg._uniao([cx[numero], cx[texto]])
        assert destaque[2] <= cx[cta][0] + TOL_PX, fid
        # alinhado pela base com a chamada (n 217, 4)
        assert abs(destaque[3] - cx[cta][3]) <= TOL_PX, (fid, destaque, cx[cta])
        topo = min(cx[cta][1], destaque[1])
        linha = {cta, numero, texto}
        for e in kv['elementos']:
            if e['id'] not in linha and mg.em_fluxo(e) and ms.conteudo(e):
                assert cx[e['id']][3] <= topo + TOL_PX, (fid, e['id'])


def test_com_a_versao_a_mais_sai_a_ultima_regular():
    """A galeria continua com ate derivacao.galeria_variantes_max cartoes (n 216, 4): a versao a mais entra em 2o lugar
    (em 3o quando a 2a e a versao de fundo) e a ultima regular sai. As outras regulares sao as mesmas e na mesma ordem da galeria sem a versao a mais."""
    ctx, r, fs = _kv_base()
    maximo = limites.valor('derivacao.galeria_variantes_max')
    for fid, f in fs.items():
        vs = mg.variantes(ctx, r['kv'], f, **KW)
        with pytest.MonkeyPatch.context() as m:
            m.setattr(mg, '_com_a_versao_a_mais', lambda _cf, final, *_resto: final)
            sem = [v['id'] for v in mg.variantes(ctx, r['kv'], f, **KW)]
        regulares = [v['id'] for v in vs if v['a_mais'] is None]
        assert len(sem) == maximo and len(vs) == maximo, (fid, sem, [v['id'] for v in vs])
        assert regulares == sem[:-1], (fid, sem, regulares)
        assert [v['ordem'] for v in vs] == list(range(1, len(vs) + 1))


def test_sem_chamada_colada_a_base_nao_ha_versao_com_a_chamada_na_base():
    """KV A (o bloco mais baixo e a marca) e KV B (a chamada longe da base): nenhum formato ganha a versao com a
    chamada na base, e nenhuma candidata prende bloco a base nela."""
    for ctx, r, fs in (_kv_a(), _kv_b()):
        kv = r['kv']
        for fid, f in fs.items():
            if r['formatos'][fid]['situacao'] != 'devolvido':
                continue
            assert not [v for v in mg.variantes(ctx, kv, f, **KW) if v['a_mais'] == 'chamada_na_base'], fid
            cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
            if mesc.orientacao(cf['W'], cf['H']) == 'vertical':
                continue
            for p in mg._parametros(cf):
                assert mg._blocos_da_base(cf, dict(p, base=True)) == [], (fid, mg._id(p))


# ------------------------------------------------------------------ 3. nunca a 1a
def test_versao_a_mais_nunca_entra_quando_a_primeira_tem_falha(monkeypatch):
    """A versao a mais nunca vira a partida de quem nao escolheu versao: quando a 1a regular tem falha obrigatoria, ela
    nao entra, mesmo limpa. Aqui todas as regulares ganham uma falha de teste e a centralizada fica limpa."""
    ctx, r, fs = _kv_horizontal([('alto', 1080, 1920)])
    real = mg._saida

    def saida(cf_, v, ordem):
        out = real(cf_, v, ordem)
        if not v['p'].get('centro'):
            out['falhas_obrigatorias'] = out['falhas_obrigatorias'] + [mg._item('teste', 'Falha de teste.', [])]
        return out
    monkeypatch.setattr(mg, '_saida', saida)
    vs = mg.variantes(ctx, r['kv'], fs['alto'], **KW)
    assert vs[0]['falhas_obrigatorias'] and not _a_mais(vs), [v['id'] for v in vs]


def test_versao_a_mais_nao_entra_com_falha_nem_repetida():
    """KV A: no 160 x 600, todas as versoes tem falha, e nao ha versao a mais. No 1080 x 1920, a centralizada sai igual a
    regular dela (os blocos ja comecavam juntos e ocupam a coluna), e a regra da repetida a tira."""
    ctx, r, fs = _kv_a([('s160x600', 160, 600), ('v1080x1920', 1080, 1920)])
    vs = mg.variantes(ctx, r['kv'], fs['s160x600'], **KW)
    assert all(v['falhas_obrigatorias'] for v in vs) and not _a_mais(vs)
    vs = mg.variantes(ctx, r['kv'], fs['v1080x1920'], **KW)
    assert not vs[0]['falhas_obrigatorias'] and not _a_mais(vs), [v['id'] for v in vs]


def _media_do_deslocamento(cf, a, b):
    """A media do deslocamento do centro de cada elemento de conteudo entre duas saidas, sobre a diagonal: a conta de
    mg.distancia (que recebe as candidatas internas), sobre as saidas."""
    diag = math.hypot(cf['W'], cf['H'])
    ca = {e['id']: e['caixa'] for e in a['elementos']}
    cb = {e['id']: e['caixa'] for e in b['elementos']}
    ds = [math.hypot((ca[k][0] + ca[k][2] - cb[k][0] - cb[k][2]) / 2.0,
                     (ca[k][1] + ca[k][3] - cb[k][1] - cb[k][3]) / 2.0) / diag
          for k in (e['id'] for e in cf['kv']['elementos'] if ms.conteudo(e))]
    return sum(ds) / len(ds)


def test_repetida_da_versao_a_mais_conta_o_maior_deslocamento():
    """A versao a mais muda poucos blocos: a regra da repetida conta o bloco que mais anda (_distancia_max), nao a
    media, que a tirava quando so a chamada e o destaque andam. Aqui so a chamada anda: a media fica abaixo do limiar,
    e o maior deslocamento, acima."""
    ctx, r, fs = _kv_base((('w970x250', 970, 250),))
    kv = r['kv']
    cf = mg._contexto_da_galeria(ctx, kv, fs['w970x250'], **KW)
    v = mg.variantes(ctx, kv, fs['w970x250'], **KW)[0]
    dup = limites.valor('derivacao.galeria_duplicada_distancia_max')
    cta = _do_elemento(kv, 6)
    passo = 1.5 * dup * math.hypot(cf['W'], cf['H'])  # numero-neutro: um pouco acima do limiar
    movida = dict(v, elementos=[dict(e, caixa=[e['caixa'][0] - passo, e['caixa'][1], e['caixa'][2] - passo,
                                                e['caixa'][3]]) if e['id'] == cta else e for e in v['elementos']])
    assert _media_do_deslocamento(cf, v, movida) < dup
    assert mg._distancia_max(cf, v, movida) >= dup
    assert mg._distancia_max(cf, v, v) < dup


@pytest.mark.parametrize('fid, w, h', [('q1080', 1080, 1080), ('w970x250', 970, 250)])
def test_versao_a_mais_em_que_so_a_chamada_anda_entra_na_galeria(monkeypatch, fid, w, h):
    """De ponta a ponta: a versao com a chamada na base trocada (em memoria) pela 1a regular com so a chamada andando
    um pouco acima do limiar da repetida. A media do deslocamento contra a regular fica abaixo do limiar, e a versao a
    mais tem de entrar em 2o lugar: a regra da repetida da versao a mais conta o maior deslocamento."""
    ctx, r, fs = _kv_base(((fid, w, h),))
    kv = r['kv']
    cta = _do_elemento(kv, 6)
    dup = limites.valor('derivacao.galeria_duplicada_distancia_max')
    passo = 1.5 * dup * math.hypot(w, h)  # numero-neutro: um pouco acima do limiar
    real = mg.gerar

    def gerar(cf_, p, forcada=None, margens=True):
        if not p.get('base'):
            return real(cf_, p, forcada, margens)
        v = real(cf_, dict(p, base=False), forcada)
        if v is None:
            return None
        c = v['caixas'][cta]
        return dict(v, p=p, base_is=[0], caixas=dict(v['caixas'], **{cta: [c[0] + passo, c[1], c[2] + passo, c[3]]}))
    monkeypatch.setattr(mg, 'gerar', gerar)
    vs = mg.variantes(ctx, kv, fs[fid], **KW)
    extra = _a_mais(vs)
    assert [(v['id'], v['ordem']) for v in extra] == [(vs[0]['id'] + '__chamada_na_base', 2)], [v['id'] for v in vs]
    cf = mg._contexto_da_galeria(ctx, kv, fs[fid], **KW)
    assert _media_do_deslocamento(cf, extra[0], vs[0]) < dup <= mg._distancia_max(cf, extra[0], vs[0])


@pytest.mark.parametrize('limite, esperado', [(2, [None, 'centralizado']), (1, [None])])
def test_limite_explicito_e_o_teto_total(limite, esperado):
    """Com limite explicito, ele e o teto total e a versao a mais nunca sai para dar lugar a regular; com limite abaixo
    de dois, so a 1a."""
    ctx, r, fs = _kv_horizontal([('alto', 1080, 1920)])
    vs = mg.variantes(ctx, r['kv'], fs['alto'], limite=limite, **KW)
    assert [v['a_mais'] for v in vs] == esperado, [v['id'] for v in vs]
    assert vs[0]['id'] == mg.variantes(ctx, r['kv'], fs['alto'], **KW)[0]['id']


@pytest.mark.parametrize('limite', [3, 2])
def test_limite_explicito_tira_a_ultima_regular_quando_a_versao_a_mais_vem_de_uma_regular_depois_dele(limite):
    """KV com a foto a direita no 1080 x 1080: sem limite, a versao a mais sai da 3a regular e fica em 3o lugar, depois
    da versao de fundo. Com limite 3 ou 2, ela continua candidata (as candidatas sao as regulares ate
    derivacao.galeria_variantes_max, e nao so as que cabem no limite) e sai a ultima regular: [1a, fundo, a mais] e,
    sem a regra da nota (n 217, 2), [1a, a mais]. Com a regra, no limite 2 a regular que sairia e a de fundo, de nota
    maior que a da versao a mais, e a galeria fica [1a, fundo]."""
    ctx, r, fs = _kv_com_a_figura_a_direita([('q1080', 1080, 1080)])
    sem = mg.variantes(ctx, r['kv'], fs['q1080'], **KW)
    extra = _a_mais(sem)
    assert len(extra) == 1 and extra[0]['ordem'] == 3, [v['id'] for v in sem]  # numero-neutro: depois da de fundo
    vs = _sem_a_regra_da_nota(ctx, r['kv'], fs['q1080'], limite=limite)
    esperado = [sem[0]['id'], sem[1]['id'], extra[0]['id']] if limite == 3 else [sem[0]['id'], extra[0]['id']]
    assert [v['id'] for v in vs] == esperado, [v['id'] for v in vs]
    assert [v['ordem'] for v in vs] == list(range(1, limite + 1))
    vs = mg.variantes(ctx, r['kv'], fs['q1080'], limite=limite, **KW)
    if limite == 2:  # numero-neutro: a regular que sairia e a de fundo, a 2a
        assert sem[1]['nota'] > extra[0]['nota'] and [v['id'] for v in vs] == [sem[0]['id'], sem[1]['id']], \
            [v['id'] for v in vs]
    else:
        assert [v['id'] for v in vs] == esperado, [v['id'] for v in vs]


# ------------------------------------------------------------------ o id, a tela e o "Salvar e seguir"
@pytest.mark.parametrize('vid', ['imagem_livre_fim__centralizado', 'reorganizado__chamada_na_base',
                                 'figura_esq__faixa_inteira__serie_girada__outra_estrutura__espelhado__chamada_na_base'])
def test_id_da_versao_a_mais_vai_e_volta(vid):
    p = mg.parametros_do_id(vid)
    assert mg._id(p) == vid and re.fullmatch(r'[a-z][a-z0-9_-]*', vid)
    assert p['base'] == vid.endswith('__chamada_na_base') and p['centro'] == vid.endswith('__centralizado')
    regular = mg.parametros_do_id(vid.rsplit('__', 1)[0])
    assert not regular['base'] and not regular['centro']
    assert dict(p, base=False, centro=False) == regular


def test_versao_a_mais_refeita_pelo_id_e_igual_na_tela_e_no_salvar():
    """A versao a mais sai so do KV, do formato e das specs: a galeria dos devolvidos duas vezes da as mesmas versoes,
    variante_para_grupo a refaz igual pelo id, e o layout da familia que a escolheu sai igual duas vezes."""
    ctx, r, fs = _kv_horizontal([('alto', 1080, 1920)])
    kv = r['kv']
    formatos = [fs['alto']]
    gal, _m, sem = proposta.galeria_dos_devolvidos(ctx, kv, r['formatos'], formatos, **KW)
    gal2, _m2, _s2 = proposta.galeria_dos_devolvidos(ctx, kv, r['formatos'], formatos, **KW)
    assert not sem and gal == gal2
    versoes = {fid: {v['id']: v for _n, v in pares} for fid, pares in gal.items()}
    extra = [v for v in versoes['alto'].values() if v['a_mais']]
    assert len(extra) == 1
    vid = extra[0]['id']
    mestre = proposta.mestre_da_galeria(ctx, kv, formatos)[0]
    grupo = mg.variante_para_grupo(ctx, mestre, formatos, vid, **KW)['membros']['alto']
    assert {k: grupo[k] for k in ('id', 'descricao', 'elementos', 'a_mais')} == \
        {k: extra[0][k] for k in ('id', 'descricao', 'elementos', 'a_mais')}
    familia = {'familia': 'g', 'formatos': ['alto'], 'versao': vid, 'edicoes': []}
    lays = [proposta.layout_da_familia(ctx, kv, familia, derivados=r['formatos'], versoes=versoes, **KW)['alto']
            for _ in range(2)]
    assert lays[0]['versao'] == vid and not lays[0]['falhas']
    assert lays[0]['caixas_visiveis'] == lays[1]['caixas_visiveis']


# ------------------------------------------------------------------ revisao da versao a mais (27/11)
def _area_comum(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def _kv_com_a_figura_a_direita(formatos):
    camadas = CAMADAS_BASE[:1] + [SUJEITO_DIR] + CAMADAS_BASE[1:]
    funcoes = dict(FUNCOES_BASE)
    funcoes[2] = 'sujeito'
    return _job(_laudo(1920, 1080, camadas), funcoes, formatos, ancoras=dict(ANCORAS, sujeito=('direita', 'base')))


def test_legal_colado_na_base_continua_na_margem_na_versao_com_a_chamada_na_base():
    """n 216, 1 e 3: o legal colado a base continua na margem de antes tambem na versao com a chamada na base, embaixo
    da linha dela; quando cruza a linha em x, a linha sobe para acima dele. Antes, a regiao do legal ja acabava acima
    da linha, e ele ia para o alto da peca."""
    funcoes = dict(FUNCOES_BASE)
    funcoes[8] = 'texto_legal'
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_BASE + [LEGAL_NA_BASE]), funcoes,
                      [('w970x250', 970, 250), ('q1080', 1080, 1080)], regras=dict(REGRAS, texto_legal='altura'),
                      ancoras=dict(ANCORAS, texto_legal=('esquerda', 'base')))
    kv = r['kv']
    legal, cta, numero, texto = (_do_elemento(kv, k) for k in (8, 6, 4, 5))
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        assert [lado for _e, lado in cf['an']['colados']] == ['base'], fid
        vs = mg.variantes(ctx, kv, f, **KW)
        extra = _a_mais(vs)
        assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'chamada_na_base')], (fid, [v['id'] for v in vs])
        assert not extra[0]['falhas_obrigatorias'], (fid, extra[0]['falhas_obrigatorias'])
        for v in vs:
            cx = {e['id']: e['caixa'] for e in v['elementos']}
            assert abs(cx[legal][3] - cf['quadro'][3]) <= TOL_PX, (fid, v['id'], cx[legal], cf['quadro'])
        cx = {e['id']: e['caixa'] for e in extra[0]['elementos']}
        linha = mg._uniao([cx[cta], cx[numero], cx[texto]])
        assert linha[3] <= cx[legal][1] + TOL_PX, (fid, linha, cx[legal])


def test_linha_da_base_mede_o_legal_colado_na_escala_em_que_ele_e_posto():
    """O legal colado e posto na escala do fluxo; a linha da base decide se sobe por ele (ou recua dele, de lado) com o
    legal medido nessa escala, e nao na dela. KV do teste acima, no 970 x 250: em nenhuma candidata com a chamada na
    base os blocos da linha cruzam o legal. Antes, com a linha abaixo da escala do fluxo, o legal medido na escala da
    linha ficava mais estreito, a linha nao subia, e o legal posto encostava na chamada (sobreposicao_nova)."""
    funcoes = dict(FUNCOES_BASE)
    funcoes[8] = 'texto_legal'
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_BASE + [LEGAL_NA_BASE]), funcoes, [('w970x250', 970, 250)],
                      regras=dict(REGRAS, texto_legal='altura'), ancoras=dict(ANCORAS, texto_legal=('esquerda', 'base')))
    kv = r['kv']
    legal = _do_elemento(kv, 8)
    cf = mg._contexto_da_galeria(ctx, kv, fs['w970x250'], **KW)
    at = cf['an']['atomos']
    vistos = 0
    for p in mg._parametros(cf):
        v = mg.gerar(cf, dict(p, base=True))
        if v is None or not v['base_is']:
            continue
        vistos += 1
        cl = v['caixas'][legal]
        for j in v['base_is']:
            for el in at[j]['els']:
                c = v['caixas'][el['id']]
                cruza = min(c[2], cl[2]) - max(c[0], cl[0]) > 0 and min(c[3], cl[3]) - max(c[1], cl[1]) > 0
                assert not cruza, (mg._id(p), el['id'], c, cl)
    assert vistos


def test_legal_colado_na_base_nao_tira_altura_do_fluxo_de_novo_na_versao_com_a_chamada_na_base():
    """n 216, 1 e 3: na versao com a chamada na base, a faixa do legal colado da base e reservada a partir da margem de
    antes, e nao do topo da linha, que ja fica acima dele. O legal curto, a direita, que nao cruza a linha em x: no
    970 x 250 e no 728 x 90 a linha nao sobe por ele, e o fluxo da versao a mais fica com a mesma altura que a mesma
    versao no KV sem o legal. Reservado a partir do topo da linha, o legal tirava altura do fluxo duas vezes (no
    970 x 250, o fundo do fluxo subia de 100 para 91 px, e o titulo encolhia). Desde a n 217, 6, no 970 x 250 a 1a
    versao do KV sem o legal e outra (as notas ficam perto); a comparacao e entre as mesmas versoes. Sem a regra da nota
    (n 217, 2): no 728 x 90 com o legal, a versao a mais perde na nota para a regular que ela tira."""
    legal = (8, 'texto', [1100, 1046, 1800, 1066], 14)
    funcoes = dict(FUNCOES_BASE)
    funcoes[8] = 'texto_legal'
    fmts = [('w970x250', 970, 250), ('b728x90', 728, 90)]
    kw = {'regras': dict(REGRAS, texto_legal='altura'), 'ancoras': dict(ANCORAS, texto_legal=('direita', 'base'))}
    sem = _job(_laudo(1920, 1080, CAMADAS_BASE), funcoes, fmts, **kw)
    com = _job(_laudo(1920, 1080, CAMADAS_BASE + [legal]), funcoes, fmts, **kw)
    for fid, _w, _h in fmts:
        extras = []
        for ctx, r, fs in (sem, com):
            extra = _a_mais(_sem_a_regra_da_nota(ctx, r['kv'], fs[fid]))
            assert [v['a_mais'] for v in extra] == ['chamada_na_base'], (fid, [v['id'] for v in extra])
            extras.append(extra[0]['id'])
        vid = extras[1]
        fundos = []
        for ctx, r, fs in (sem, com):
            cf = mg._contexto_da_galeria(ctx, r['kv'], fs[fid], **KW)
            v = mg.gerar(cf, mg.parametros_do_id(vid))
            assert v is not None, (fid, vid)
            fundos.append(v['q'][3])
        q3_sem, q3_com = fundos
        assert q3_com >= q3_sem - TOL_PX, (fid, vid, extras, fundos)


def test_companheiro_que_nao_cabe_na_linha_da_base_volta_ao_fluxo():
    """Quando a linha da base so cabe com o companheiro abaixo do piso da 133, so a chamada desce (n 216, 3): o
    companheiro volta ao fluxo, dentro do quadro, e a frase nomeia so o que ficou na linha, o atomo do destaque e da
    chamada (a frase sempre nomeia a chamada). Antes, ele saia do fluxo e ficava na posicao do KV, como fundo, fora da
    margem."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_LINHA_LARGA), FUNCOES_BASE, [('q250', 250, 250), ('q200', 200, 200)])
    kv = r['kv']
    apoio = _do_elemento(kv, 5)
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        q = cf['quadro']
        for p in mg._parametros(cf):
            p2 = dict(p, base=True)
            v = mg.gerar(cf, p2)
            if v is None:
                continue
            pedidos = mg._blocos_da_base(cf, p2, [i for i, _l in v['faixas']])
            if len(pedidos) < 2 or v['base_is'] != pedidos[-1:]:  # numero-neutro: o companheiro e a chamada
                continue
            vistos += 1
            c = v['caixas'][apoio]
            assert q[0] - TOL_PX <= c[0] and c[2] <= q[2] + TOL_PX and q[1] - TOL_PX <= c[1], (fid, mg._id(p2), c, q)
            assert mg.descrever(cf, v).endswith(', com o destaque e a chamada na base'), (fid, mg.descrever(cf, v))
        for v in _a_mais(mg.variantes(ctx, kv, f, **KW)):
            c = next(e['caixa'] for e in v['elementos'] if e['id'] == apoio)
            assert q[0] - TOL_PX <= c[0] and c[2] <= q[2] + TOL_PX, (fid, v['id'], c, q)
    assert vistos


def test_frase_da_chamada_na_base_nomeia_a_chamada_que_divide_o_atomo():
    """n 216, 3: a frase da versao com a chamada na base sempre nomeia a chamada, tambem quando ela divide o atomo com
    um elemento maior (o destaque largo ao lado dela, no KV com a linha larga). Antes, o atomo levava so o rotulo do
    maior elemento, e a frase dizia ", com o texto e o destaque na base" no 970 x 250 e ", com o destaque na base" no
    1080 x 1080, sem a chamada, que e o que a versao leva para a base."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_LINHA_LARGA), FUNCOES_BASE,
                      [('w970x250', 970, 250), ('q1080', 1080, 1080)])
    kv = r['kv']
    cta = _do_elemento(kv, 6)
    fim = {'w970x250': ', com o texto, o destaque e a chamada na base', 'q1080': ', com o destaque e a chamada na base'}
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        at = cf['an']['atomos']
        assert any(len(at[i]['els']) > 1 and any(el['id'] == cta for el in at[i]['els']) for i in range(len(at))), fid
        extra = _a_mais(mg.variantes(ctx, kv, f, **KW))
        assert [v['a_mais'] for v in extra] == ['chamada_na_base'], (fid, [v['id'] for v in extra])
        assert extra[0]['descricao'].endswith(fim[fid]), (fid, extra[0]['descricao'])


def test_linha_da_base_nao_passa_por_cima_da_figura_da_direita():
    """Com a figura na banda da direita, a linha da base encolhe ate o fim do conteudo, e nao ate o fim do quadro: ela
    passa por cima da arte livre, nunca da figura. No 1200 x 628, a versao com a figura a direita ganha a chamada na
    base em 2o lugar."""
    ctx, r, fs = _kv_com_a_figura_a_direita([('q1080', 1080, 1080), ('h1200x628', 1200, 628), ('q300x250', 300, 250)])
    kv = r['kv']
    fig = _do_elemento(kv, 2)
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        for p in mg._parametros(cf):
            if p['fig'] != ('x', 'dir'):
                continue
            v = mg.gerar(cf, dict(p, base=True))
            if v is None or not v['base_is']:
                continue
            vistos += 1
            ids = [el['id'] for j in v['base_is'] for el in cf['an']['atomos'][j]['els']]
            assert all(_area_comum(v['caixas'][i], v['caixas'][fig]) < TOL_PX for i in ids), (fid, mg._id(p))
    assert vistos
    vs = mg.variantes(ctx, kv, fs['h1200x628'], **KW)
    assert [(v['id'], v['ordem']) for v in _a_mais(vs)] == [('figura_dir__chamada_na_base', 2)], [v['id'] for v in vs]


def test_versao_a_mais_vem_depois_da_versao_de_fundo_em_2o():
    """Quando a 2a regular e a versao com a figura de fundo (n 202), a versao a mais fica em 3o lugar, e a de fundo
    continua em 2o. KV com a foto a direita no 1080 x 1080."""
    ctx, r, fs = _kv_com_a_figura_a_direita([('q1080', 1080, 1080)])
    vs = mg.variantes(ctx, r['kv'], fs['q1080'], **KW)
    assert vs[1]['estrutura']['figura_de_fundo'] and vs[1]['a_mais'] is None, [v['id'] for v in vs]
    extra = _a_mais(vs)
    assert [(v['ordem'], v['a_mais']) for v in extra] == [(3, 'chamada_na_base')], [v['id'] for v in vs]
    assert not extra[0]['estrutura']['figura_de_fundo'] and not extra[0]['falhas_obrigatorias']


def test_versao_a_mais_tira_a_regular_com_falha_que_so_completava_o_minimo(monkeypatch):
    """A regular com falha so entra para chegar a derivacao.galeria_variantes_min (_finais). Quando a versao a mais,
    limpa, entra, a com falha que ja nao completa o minimo sai. Aqui a galeria regular fica so com o minimo e a ultima
    ganha uma falha de teste, como num KV com uma regular limpa a menos."""
    ctx, r, fs = _kv_horizontal([('alto', 1080, 1920)])
    minimo = int(limites.valor('derivacao.galeria_variantes_min'))
    real = mg._finais

    def finais(cf_, prontas, limite, minimo_):
        f = real(cf_, prontas, limite, minimo_)[:minimo_]
        v, out = f[-1]
        f[-1] = (v, dict(out, falhas_obrigatorias=[mg._item('teste', 'Falha de teste.', [])]))
        return f
    monkeypatch.setattr(mg, '_finais', finais)
    vs = mg.variantes(ctx, r['kv'], fs['alto'], **KW)
    assert [v['a_mais'] for v in vs][:2] == [None, 'centralizado'], [v['id'] for v in vs]  # numero-neutro: 1a e 2a
    assert len(vs) == minimo and not [v['id'] for v in vs if v['falhas_obrigatorias']], [v['id'] for v in vs]


def test_legal_colado_da_peca_em_pe_fica_na_margem_de_antes():
    """n 216, 1: na peca em pe, o fluxo vai no respiro do conteudo, mas o legal colado continua na margem de antes
    (cf['quadro']). KV B com o legal estreito, colado a base e a esquerda: nas candidatas sem figura ao lado, ele nunca
    sai do quadro do membro, e quando o lugar dele no KV o leva a borda, ele para no quadro do membro, e nao no quadro
    do fluxo."""
    laudo, funcoes, ancoras, _f = tgg.kv_b()
    laudo['camadas'][-1] = ap.camada(10, 'texto', [60, 1868, 500, 1892], corpo=12)
    ctx, r, fs = _job(laudo, funcoes, [('alto', 1080, 1920), ('m', 300, 600)], regras=tgg.REGRAS,
                      ancoras=dict(ancoras, texto_legal=('esquerda', 'base')))
    kv = r['kv']
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        (legal, lado), = cf['an']['colados']
        assert lado == 'base', fid
        assert cf['quadro_do_fluxo'][0] > cf['quadro'][0] + TOL_PX, fid
        na_margem = 0
        for p in mg._parametros(cf):
            if p['fig'] is not None and p['fig'][0] == 'x':
                continue
            v = mg.gerar(cf, p)
            if v is None:
                continue
            x0 = v['caixas'][legal['id']][0]
            assert x0 >= cf['quadro'][0] - TOL_PX, (fid, mg._id(p), x0, cf['quadro'])
            na_margem += abs(x0 - cf['quadro'][0]) <= TOL_PX
        assert na_margem, fid


def test_chamada_na_base_fica_na_distancia_propria_dela_a_base():
    """A chamada da linha da base fica na distancia propria dela a base no KV (n 216, 1), e nao na margem do item mais
    colado: aqui a chamada fica a 62 px da base do KV (acima da margem minima) e o logo a 30 px do topo, e as duas
    medidas diferem."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_BASE_LONGE), FUNCOES_BASE, [('w970x250', 970, 250),
                                                                             ('q1080', 1080, 1080)])
    kv = r['kv']
    cta = _do_elemento(kv, 6)
    d_kv = (1080 - 1018) / 1080.0
    assert d_kv > limites.valor('derivacao.galeria_margem_min_lado_curto')
    for fid, f in fs.items():
        vs = mg.variantes(ctx, kv, f, **KW)
        extra = _a_mais(vs)
        assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'chamada_na_base')], (fid, [v['id'] for v in vs])
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        y1 = cf['H'] - d_kv * min(cf['W'], cf['H'])
        assert abs(y1 - cf['quadro'][3]) > TOL_PX, (fid, y1, cf['quadro'])
        v = mg.gerar(cf, mg.parametros_do_id(extra[0]['id']))
        assert abs(v['caixas'][cta][3] - y1) <= TOL_PX, (fid, v['caixas'][cta], y1)


# o KV deitado com o destaque (o numero e o texto dele) mais alto que a chamada colada a base, logo acima dela
CAMADAS_COMPANHEIRO_ALTO = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                            (4, 'texto', [120, 610, 400, 860], 220), (5, 'texto', [420, 760, 700, 840], 40),
                            (6, 'texto', [120, 900, 560, 1030], 60), (7, 'pixel', [1500, 80, 1800, 200], None)]


def test_chamada_na_base_fica_na_distancia_propria_dela_tambem_com_o_companheiro_mais_alto():
    """n 217, 4: na versao com a chamada na base, quem fica na distancia propria a base e a chamada, e o destaque ao
    lado dela se alinha pela base com ela, sem descer mais que ela, tambem quando ele e mais alto. Antes, a linha
    centrava os dois na altura do mais alto: o destaque encostava na distancia da chamada e a chamada subia (no 1080 x
    1080, 47 px). Sem a regra da nota (n 217, 2), para pegar a versao a mais da 1a nos dois formatos; confere a saida
    do solver e a de gerar."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_COMPANHEIRO_ALTO), FUNCOES_BASE, [('w970x250', 970, 250),
                                                                                  ('q1080', 1080, 1080)])
    kv = r['kv']
    cta, numero, texto = _do_elemento(kv, 6), _do_elemento(kv, 4), _do_elemento(kv, 5)
    margem_min = limites.valor('derivacao.galeria_margem_min_lado_curto')
    for fid, f in fs.items():
        vs = _sem_a_regra_da_nota(ctx, kv, f)
        extra = _a_mais(vs)
        assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'chamada_na_base')], (fid, [v['id'] for v in vs])
        assert not extra[0]['falhas_obrigatorias'], (fid, extra[0]['falhas_obrigatorias'])
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        W, H = cf['W'], cf['H']
        y1 = H - max(margem_min, (1080 - 1030) / 1080.0) * min(W, H)
        saida = {e['id']: e['caixa'] for e in extra[0]['elementos']}
        for cx in (saida, mg.gerar(cf, mg.parametros_do_id(extra[0]['id']))['caixas']):
            destaque = mg._uniao([cx[numero], cx[texto]])
            # o destaque fica mais alto que a chamada tambem na peca
            assert destaque[3] - destaque[1] > cx[cta][3] - cx[cta][1] + TOL_PX, (fid, destaque, cx[cta])
            assert abs(cx[cta][3] - y1) <= TOL_PX, (fid, cx[cta], y1)
            assert abs(destaque[3] - cx[cta][3]) <= TOL_PX, (fid, destaque, cx[cta])


def test_bloco_da_base_da_peca_em_pe_fica_no_fim_do_quadro():
    """n 204 com a n 216, 1: no KV deitado com a arte de um lado, o bloco que fecha a leitura fica preso ao fim do
    quadro do membro no formato em pe, como antes da n 216, que na peca em pe so muda as laterais; a distancia propria
    dele a base no KV (62 px, acima da margem minima, com o logo a 30 px do topo) fica so para a linha da versao com a
    chamada na base, no formato deitado ou quadrado. Antes (revisao 1 de 27/11), ele subia ate a distancia propria e a
    versao regular de mesmo id mudava so por isso. Na versao centralizada, ele fica centrado no conteudo, e a frase
    fala da chamada."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_ARTE_A_DIREITA), FUNCOES_BASE, [('alto', 1080, 1920), ('m', 300, 600)],
                      ancoras=dict(ANCORAS, logo_principal=('esquerda', 'topo')))
    kv = r['kv']
    cta = _do_elemento(kv, 6)
    d_kv = (1080 - 1018) / 1080.0
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        y1 = cf['H'] - d_kv * min(cf['W'], cf['H'])
        assert abs(y1 - cf['quadro'][3]) > TOL_PX, (fid, y1, cf['quadro'])  # o caso: as duas medidas diferem
        vistos = 0
        for p in mg._parametros(cf):
            if mg._bloco_da_base(cf, p) is None:
                continue
            v = mg.gerar(cf, p)
            vistos += 1
            assert abs(v['caixas'][cta][3] - cf['quadro'][3]) <= TOL_PX, (fid, mg._id(p), v['caixas'][cta], cf['quadro'])
        assert vistos, fid
        vs = mg.variantes(ctx, kv, f, **KW)
        extra = _a_mais(vs)
        assert [(v['id'], v['ordem']) for v in extra] == [(vs[0]['id'] + '__centralizado', 2)], (fid, [v['id'] for v in vs])
        assert extra[0]['descricao'] == vs[0]['descricao'] + ', com o texto e a chamada centralizados'
        v = mg.gerar(cf, mg.parametros_do_id(extra[0]['id']))
        if mg._bloco_da_base(cf, v['p']) is not None:
            c = v['caixas'][cta]
            assert abs((c[0] + c[2]) / 2.0 - (v['q'][0] + v['q'][2]) / 2.0) <= TOL_PX, (fid, c, v['q'])


def test_frase_da_versao_centralizada_sem_chamada_no_kv():
    """A frase da versao centralizada so fala da chamada quando o KV tem uma: o KV denso de test_galeria_revisao (sem
    cta) ganha ", com o texto centralizado"."""
    import test_galeria_revisao as tr
    W, H, cams, fun, anc = tr._kv_denso()
    ctx, kv, fs = tr._job(W, H, cams, fun, anc, [('v300x600', 300, 600)], regras=dict(tr.REGRAS, texto_legal='altura'))
    extra = _a_mais(mg.variantes(ctx, kv, fs['v300x600'], **KW))
    assert [v['a_mais'] for v in extra] == ['centralizado']
    assert extra[0]['descricao'].endswith(', com o texto centralizado') and 'chamada' not in extra[0]['descricao']


# ------------------------------------------------------------------ revisao 2 da versao a mais (27/11)
FOLGA = 1e-6
# o legal fino e alto, colado a borda esquerda ou a direita do KV deitado, ate a base (cruza a linha da base em y); o
# conteudo comeca um pouco depois dele
CAMADAS_LEGAL_DE_LADO = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [180, 120, 1100, 380], 120),
                         (4, 'texto', [180, 700, 360, 800], 100), (5, 'texto', [380, 720, 660, 780], 40),
                         (6, 'texto', [180, 900, 620, 1030], 60), (7, 'pixel', [1500, 80, 1800, 200], None)]
LEGAL_ESQ = (8, 'texto', [20, 300, 60, 1050], 14)
LEGAL_DIR = (8, 'texto', [1860, 300, 1900, 1050], 14)
# a faixa de borda da base (um texto fino e largo) logo abaixo da chamada colada a base, com o destaque acima dela
CAMADAS_FAIXA_NA_BASE = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                         (4, 'texto', [120, 760, 300, 860], 100), (5, 'texto', [320, 780, 600, 840], 40),
                         (6, 'texto', [120, 905, 560, 1016], 60), (7, 'pixel', [1500, 80, 1800, 200], None),
                         (9, 'texto', [120, 1032, 1800, 1062], 24)]
# o KV em pe com o logo, o titulo, o apoio e a chamada acabando no mesmo x (980) e comecando em x diferentes
CAMADAS_FIM = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [700, 100, 980, 200], None),
               (3, 'texto', [100, 300, 980, 700], 150), (4, 'texto', [300, 760, 980, 880], 44),
               (5, 'texto', [500, 1620, 980, 1720], 50)]


def _sobre_a_regra(v):
    return {e['funcao']: e['escala'] / e['escala_regra'] for e in v['elementos']
            if e['escala_regra'] and ms.conteudo(e)}


@pytest.mark.parametrize('camadas', [CAMADAS_BASE, CAMADAS_BASE_LONGE, CAMADAS_LINHA_LARGA, CAMADAS_ARTE_A_DIREITA,
                                     CAMADAS_BASE[:1] + [SUJEITO_DIR] + CAMADAS_BASE[1:]],
                         ids=['base', 'longe', 'linha_larga', 'arte_a_direita', 'figura_a_direita'])
def test_linha_da_base_fica_na_escala_do_fluxo(camadas):
    """A linha da base nunca sai na estimada do ponto fixo sem limite (a do maior bloco, o titulo pesado pela
    hierarquia): antes, no 970 x 250 e no 728 x 90, a chamada ficava a 2 vezes a regra, e o titulo caia no piso da 133.
    Com o titulo acima da regra, ela fica no maior ponto fixo entre a regra e o titulo que ela deixa (o nome do teste
    vem da 1a correcao, que a punha so na escala do fluxo e a deixava menor que no layout do DA). Nos formatos deitados
    daqui (970 x 250, 728 x 90, 1200 x 628 e 300 x 50), o titulo da versao com a chamada na base nunca fica abaixo dos
    outros textos sobre a regra (a mesma regra de test_galeria_revisao), e fica acima do piso. Neles o titulo da
    regular de origem fica acima da regra, menos no 1200 x 628 dos KVs linha_larga e figura_a_direita, em que fica um
    pouco abaixo dela; ali a linha tambem fica abaixo da regra, sob o titulo, e a mesma assercao vale. Revisao 4:
    antes, no 1200 x 628 e no 300 x 50 (e no 970 x 250 da
    versao com a figura a direita), a linha ficava na regra e levava o titulo para baixo dela, abaixo da chamada.
    Com o titulo da regular abaixo da regra (o 300 x 250), a linha fica na regra, acima dele: esse caso fica em
    test_linha_da_base_acompanha_o_titulo_ou_fica_na_regra."""
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra')
    funcoes = dict(FUNCOES_BASE)
    funcoes[2] = 'sujeito'
    ctx, r, fs = _job(_laudo(1920, 1080, camadas), funcoes,
                      [('w970x250', 970, 250), ('b728x90', 728, 90), ('h1200x628', 1200, 628), ('m300x50', 300, 50)],
                      ancoras=dict(ANCORAS, sujeito=('direita', 'base')))
    vistos = 0
    for fid, f in fs.items():
        for v in _a_mais(mg.variantes(ctx, r['kv'], f, **KW)):
            vistos += 1
            rel = _sobre_a_regra(v)
            assert all(rel['titulo'] >= x - FOLGA for k, x in rel.items() if k not in ('titulo', 'sujeito')), \
                (fid, v['id'], rel)
            assert rel['titulo'] > piso + FOLGA, (fid, v['id'], rel)
    assert vistos


def _sobre_a_regra_em_gerar(cf, v):
    """{id do elemento: escala sobre a regra} das caixas de gerar (antes do solver)."""
    esc = mg._escalas(cf['kv'], v['caixas'])
    return {i: x / cf['regras'][i] for i, x in esc.items() if cf['regras'].get(i)}


def _titulo_da_regular(ctx, kv, f, vid):
    """A escala sobre a regra do titulo na regular de onde sai a versao vid (o mesmo id sem a chamada na base)."""
    cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
    v = mg.gerar(cf, dict(mg.parametros_do_id(vid), base=False))
    return _sobre_a_regra_em_gerar(cf, v)[_do_elemento(kv, 3)]


def test_linha_da_base_acompanha_o_titulo_ou_fica_na_regra(so_no_respiro):
    """A escala da linha da base (n 216, 3), como o DA fez no banner de 23/11. Com o titulo acima da regra (o 728 x 90
    deitado), a linha cresce com ele ate o ponto fixo, sem passar dele (na escala do fluxo ela ficava a 1,04 da regra,
    abaixo do que o DA fez). Com o titulo da regular de origem acima da regra, mas a linha na regra o levando para
    baixo dela (o 1200 x 628 e, desde a n 217, 6, o 970 x 250, com o fluxo mais estreito), a linha desce ate o ponto
    fixo abaixo da regra, e o titulo fica acima dela (revisao 4: antes, a linha ficava na regra e o titulo caia abaixo
    da chamada). Com o titulo da regular ja abaixo da regra sem a linha (o 300 x 250), a linha fica na regra, acima do
    titulo (o DA fez isso no 1080 x 1080), e o titulo fica acima do piso da guarda do A1 (o que a copia da familia
    ainda pode encolher sem furar a 133). A versao a mais da 1a regular, sem a regra da nota (n 217, 2), que a tira no
    970 x 250."""
    piso_a1 = limites.valor('derivacao.escala_conteudo_min_da_regra') / limites.valor(
        'derivacao.familia_ajuste_escala_min')
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_BASE), FUNCOES_BASE,
                      [('b728x90', 728, 90), ('w970x250', 970, 250), ('h1200x628', 1200, 628), ('q300x250', 300, 250)])
    kv = r['kv']
    for fid, f in fs.items():
        extra = _a_mais(_sem_a_regra_da_nota(ctx, kv, f))
        assert len(extra) == 1, fid
        rel = _sobre_a_regra(extra[0])
        t_reg = _titulo_da_regular(ctx, kv, f, extra[0]['id'])
        if fid == 'b728x90':
            assert rel['titulo'] > 1.0 and 1.2 <= rel['cta'] <= rel['titulo'] + FOLGA, (fid, rel)
        elif fid in ('w970x250', 'h1200x628'):
            assert t_reg > 1.0, (fid, t_reg)  # o caso: a regular tem o titulo acima da regra
            assert piso_a1 < rel['cta'] < 1.0 and rel['titulo'] >= rel['cta'] - FOLGA, (fid, rel)
        else:
            assert t_reg < 1.0, (fid, t_reg)  # o caso: a regular ja tem o titulo abaixo da regra
            assert rel['titulo'] < 1.0 and rel['cta'] >= rel['titulo'] - FOLGA, (fid, rel)
            assert rel['titulo'] >= piso_a1 - FOLGA, (fid, rel)


@pytest.mark.parametrize('camadas, fid, w, h, cta_min', [(CAMADAS_BASE, 'b728x90', 728, 90, 1.3),
                                                         (CAMADAS_ARTE_A_DIREITA, 'b728x90', 728, 90, 1.8)],
                         ids=['base_728x90', 'arte_a_direita_728x90'])
def test_linha_da_base_fica_no_maior_ponto_fixo(so_no_respiro, camadas, fid, w, h, cta_min):
    """Com o titulo acima da regra, a linha da base fica no maior ponto fixo (a maior escala em que o titulo nao fica
    abaixo dela), e nao num ponto fixo de baixo: o titulo salta quando a particao do fluxo muda, e a bisseccao sozinha
    para no ponto fixo de baixo. No 728 x 90 do KV com a chamada colada a base, a chamada fica a 1,32 da regra (1,25 so
    com a bisseccao; ate a n 217, 6, o mesmo caso era o do 970 x 250, que agora tem o titulo abaixo da regra com a
    linha); no 728 x 90 do KV com a arte a direita, a 1,85 (1,64 so com a bisseccao). Em todos, o titulo nao fica
    abaixo da chamada."""
    ctx, r, fs = _job(_laudo(1920, 1080, camadas), FUNCOES_BASE, [(fid, w, h)])
    extra = _a_mais(mg.variantes(ctx, r['kv'], fs[fid], **KW))
    assert extra and all(v['a_mais'] == 'chamada_na_base' for v in extra), [v['id'] for v in extra]
    rel = _sobre_a_regra(extra[0])
    assert cta_min <= rel['cta'] <= rel['titulo'] + FOLGA, (fid, extra[0]['id'], rel)


def test_linha_da_base_desce_ate_o_ponto_fixo_de_baixo_sem_furar_a_133():
    """Com o titulo abaixo do piso da guarda do A1 com a linha na regra (o KV com o destaque e a chamada largos, num
    atomo so, no 250 x 250 e no 200 x 200), a linha desce ate o maior ponto fixo de baixo: o titulo nao fica abaixo
    dos blocos dela sobre a regra (n 200), e nenhum bloco da linha fica abaixo do piso da 133 da regra dele. Sem esse
    ramo, a linha ficava na regra, acima do titulo; sem o piso dos blocos da linha, a bisseccao descia ate o titulo, e
    a chamada ficava abaixo da 133. A versao com a imagem livre a direita: nela a linha cai para so o atomo da
    chamada (o do destaque e da chamada; o apoio volta ao fluxo) e ainda entra no ramo de baixo. Desde a n 217, 1, a
    linha so desce ali porque isso tira o titulo do piso da 133 (com a linha na regra, ele ficava no piso);
    test_linha_da_base_fica_na_regra_quando_descer_nao_tira_o_titulo_do_piso tem o outro lado."""
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra')
    piso_a1 = piso / limites.valor('derivacao.familia_ajuste_escala_min')
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_LINHA_LARGA), FUNCOES_BASE, [('q250', 250, 250), ('q200', 200, 200)])
    kv = r['kv']
    titulo, linha = _do_elemento(kv, 3), [_do_elemento(kv, 4), _do_elemento(kv, 6)]
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        for vid in ('imagem_livre_fim__chamada_na_base',):
            v = mg.gerar(cf, mg.parametros_do_id(vid))
            assert v is not None and len(v['base_is']) == 1, (fid, vid)
            rel = _sobre_a_regra_em_gerar(cf, v)
            assert all(rel[i] < piso_a1 for i in linha), (fid, vid, rel)  # o caso: a linha saiu da regra
            assert all(rel[titulo] >= rel[i] - FOLGA for i in linha), (fid, vid, rel)
            assert all(rel[i] >= piso * (1.0 - FOLGA) for i in linha), (fid, vid, rel)
            assert not v['abaixo_do_piso'], (fid, vid, rel)
            vistos += 1
    assert vistos


@pytest.mark.parametrize('legal', [LEGAL_ESQ, LEGAL_DIR], ids=['esq', 'dir'])
def test_linha_da_base_nao_passa_por_cima_do_legal_colado_de_lado(legal):
    """O legal colado a borda esquerda ou a direita que desce ate a base fica fora da linha da base: ela comeca depois
    dele (ou acaba antes), com o vao de _reservar. Antes, ela comecava no inicio da regiao, onde o legal colado fica, o
    destaque caia em cima dele e a versao a mais sumia (ou vinha da 2a regular). No 970 x 250, no 1080 x 1080 e no
    1200 x 628, a versao a mais e a 1a com a chamada na base, em 2o lugar e sem falha, e nenhum bloco da linha cruza o
    legal. Sem a regra da nota (n 217, 2), que no 970 x 250 a tira."""
    funcoes = dict(FUNCOES_BASE)
    funcoes[8] = 'texto_legal'
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_LEGAL_DE_LADO + [legal]), funcoes,
                      [('w970x250', 970, 250), ('q1080', 1080, 1080), ('h1200x628', 1200, 628)],
                      regras=dict(REGRAS, texto_legal='altura'),
                      ancoras=dict(ANCORAS, texto_legal=('esquerda', 'meio')))
    kv = r['kv']
    lid, linha = _do_elemento(kv, 8), {_do_elemento(kv, k) for k in (4, 5, 6)}
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        assert [lado for _e, lado in cf['an']['colados']] == ['esq' if legal is LEGAL_ESQ else 'dir'], fid
        vs = _sem_a_regra_da_nota(ctx, kv, f)
        extra = _a_mais(vs)
        assert [(v['id'], v['ordem']) for v in extra] == [(vs[0]['id'] + '__chamada_na_base', 2)], \
            (fid, [v['id'] for v in vs])
        assert not extra[0]['falhas_obrigatorias'], (fid, extra[0]['falhas_obrigatorias'])
        cx = {e['id']: e['caixa'] for e in extra[0]['elementos']}
        assert all(_area_comum(cx[i], cx[lid]) < TOL_PX for i in linha), (fid, cx[lid], [cx[i] for i in linha])


def test_faixa_de_borda_da_base_fica_embaixo_da_linha_da_base():
    """KV com a faixa de borda da base (fina e larga) logo abaixo da chamada colada a base. A chamada e o destaque
    descem so na versao com a faixa presa a borda, e ficam acima dela, com o vao da 135; sem a faixa presa, ela ficaria
    no fluxo, acima da linha, e trocaria a ordem de leitura: essa versao nao tem a chamada na base. Antes, o atomo mais
    baixo era a propria faixa (sem a chamada), e com a faixa presa a linha ficava em cima dela: nenhum formato tinha a
    versao a mais."""
    funcoes = dict(FUNCOES_BASE)
    funcoes[9] = 'texto_de_apoio'
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_FAIXA_NA_BASE), funcoes, [('q1080', 1080, 1080),
                                                                           ('h1200x628', 1200, 628)])
    kv = r['kv']
    faixa, linha = _do_elemento(kv, 9), {_do_elemento(kv, k) for k in (4, 5, 6)}
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        (i_f, lado), = cf['_faixas']
        assert lado == 'base', fid
        for p in mg._parametros(cf):
            pedidos = mg._blocos_da_base(cf, dict(p, base=True))
            if p['faixa'] is None:
                assert pedidos == [], (fid, mg._id(p))
            elif p['fig'] is None:
                assert pedidos and i_f not in pedidos, (fid, mg._id(p), pedidos)
        extra = _a_mais(mg.variantes(ctx, kv, f, **KW))
        assert [v['ordem'] for v in extra] == [2], fid
        assert 'faixa_' in extra[0]['id'] and not extra[0]['falhas_obrigatorias'], (fid, extra[0]['id'])
        cx = {e['id']: e['caixa'] for e in extra[0]['elementos']}
        assert all(cx[i][3] <= cx[faixa][1] + TOL_PX for i in linha), (fid, cx[faixa], [cx[i] for i in linha])


def test_figura_na_banda_de_baixo_nao_ganha_a_chamada_na_base():
    """Com a figura na banda de baixo (p['fig'] ('y', 'base')), a chamada nao desce: a linha ficaria na mesma banda
    da figura. KV com a foto a direita: a mesma candidata sem a figura numa banda tem a chamada na base, e com a figura
    embaixo, nao."""
    ctx, r, fs = _kv_com_a_figura_a_direita([('q1080', 1080, 1080), ('h1200x628', 1200, 628)])
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, r['kv'], f, **KW)
        for p in mg._parametros(cf):
            if p['fig'] != ('y', 'base'):
                continue
            vistos += 1
            assert mg._blocos_da_base(cf, dict(p, base=True)) == [], (fid, mg._id(p))
            assert mg._blocos_da_base(cf, dict(p, base=True, fig=None)), (fid, mg._id(p))
    assert vistos


def test_kv_com_dois_atomos_nao_ganha_a_chamada_na_base():
    """Com menos de tres atomos, a chamada colada a base e o proprio conteudo: nao ha versao com a chamada na base."""
    camadas = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
               (6, 'texto', [120, 900, 560, 1030], 60)]
    ctx, r, fs = _job(_laudo(1920, 1080, camadas), {1: 'fundo', 3: 'titulo', 6: 'cta'}, [('q1080', 1080, 1080)])
    cf = mg._contexto_da_galeria(ctx, r['kv'], fs['q1080'], **KW)
    assert len(cf['an']['atomos']) == 2  # numero-neutro: o titulo e a chamada
    for p in mg._parametros(cf):
        assert mg._blocos_da_base(cf, dict(p, base=True)) == [], mg._id(p)


def test_blocos_que_acabam_juntos_no_kv_continuam_alinhados():
    """KV em pe inventado: o logo, o titulo, o apoio e a chamada acabam no mesmo x no KV e comecam em x diferentes. Em
    toda candidata em colunas, os que ficam na mesma coluna acabam no mesmo x (n 216, 2: a direita, como a esquerda e o
    centro). No 160 x 600 o titulo fica mais largo que a coluna: os outros acabam com ele, e nao no fim da coluna."""
    ctx, r, fs = _job(_laudo(1080, 1920, CAMADAS_FIM), FUNCOES_CENTRO,
                      [('h1920', 1920, 1080), ('q1080', 1080, 1080), ('w970x250', 970, 250),
                       ('s160x600', 160, 600)])
    kv = r['kv']
    vistos, largos = 0, 0
    for fid, f in fs.items():
        cf = mg._contexto(ctx, kv, f, **KW)
        for p, v, ats in _trilhas_em_colunas(cf):
            fim = [a for a in ats if abs(a['caixa_kv'][2] - 980) <= TOL_PX]
            if len(fim) < 2:
                continue
            vistos += 1
            cxs = [_caixa_do_atomo(v, a) for a in fim]
            x1 = [c[2] for c in cxs]
            assert max(x1) - min(x1) <= TOL_PX, (fid, mg._id(p), x1)
            # o lugar do grupo com o bloco mais largo que a coluna (so ela, no fluxo): o fim comum e o do maior, que
            # comeca no inicio da coluna (sem a regra, o grupo acabava no fim da coluna e o maior sobrava a esquerda)
            q = v['q']
            maior = max(cxs, key=lambda c: c[2] - c[0])
            if len(v['part']) == 1 and maior[2] - maior[0] > q[2] - q[0] + TOL_PX:
                largos += 1
                assert abs(maior[0] - q[0]) <= TOL_PX, (fid, mg._id(p), maior, q)
                assert x1[0] > q[2] + TOL_PX, (fid, mg._id(p), x1, q)
    assert vistos and largos


def test_derivar_com_a_versao_que_saiu_da_galeria_perde_a_escolha():
    """n 216, 4: a familia na regular que saiu da galeria (a ultima, quando a versao a mais entra) perde a escolha
    tambem no derivar do terminal (proposta.aplicar): o layout parte da 1a. A composicao do job gravado antes da 0.19.4
    (a confirmacao sem a versao da galeria) vale como nao confirmada (n 218, 7): a derivacao grava a proposta sem a
    confirmacao, e sem registro. A familia confirmada na galeria de agora, numa versao que a galeria ainda tem, fica
    confirmada."""
    laudo, funcoes = tg._kv_horizontal()
    formatos = [ap.formato('alto', 1080, 1920)]
    b0 = ap.briefing(funcoes=funcoes, formatos=formatos, regras=None, ancoras=None)
    ctx0 = nd.contexto(laudo, b0)
    r0 = nd.derivar_em_memoria(ctx0, specs={})
    fs = {f['id']: f for f in b0['formatos']}
    vs = mg.variantes(ctx0, r0['kv'], fs['alto'], **KW)
    with pytest.MonkeyPatch.context() as m:
        m.setattr(mg, '_com_a_versao_a_mais', lambda _cf, final, *_resto: final)
        sem = [v['id'] for v in mg.variantes(ctx0, r0['kv'], fs['alto'], **KW)]
    saiu = [vid for vid in sem if vid not in {v['id'] for v in vs}]
    assert _a_mais(vs) and saiu == sem[-1:], ([v['id'] for v in vs], sem)
    de_antes = {'origem': 'da', 'meio': 'tela', 'em': '2026-11-27T10:00:00'}
    de_agora = dict(de_antes, galeria=mg.GALERIA_VERSAO)

    def derivado(versao, conf):
        b = ap.briefing(funcoes=funcoes, formatos=formatos, regras=None, ancoras=None)
        b['composicoes'] = [{'familia': 'g', 'formatos': ['alto'], 'versao': versao, 'edicoes': [], 'confirmada': True,
                             'confirmacao': dict(conf)}]
        return nd.derivar_em_memoria(nd.contexto(laudo, b), specs={})['formatos']['alto']

    d = derivado(saiu[0], de_antes)
    assert d['caminho'] == 'galeria', d['caminho']
    assert not d['proposta']['confirmada'] and d['proposta']['confirmacao'] is None, d['proposta']
    assert not [x for x in d['registros'] if 'galeria' in x['codigo'] and 'saiu' in x['codigo']], d['registros']
    # o layout e o da 1a (a partida)
    p = derivado(vs[0]['id'], de_agora)
    assert [e['caixa'] for e in d['elementos']] == [e['caixa'] for e in p['elementos']]
    ficou = vs[2]['id']  # numero-neutro: uma regular que ficou
    f = derivado(ficou, de_agora)
    assert f['proposta']['versao'] == ficou and f['proposta']['confirmada'], f['proposta']
    assert f['proposta']['confirmacao'] == de_agora


# ------------------------------------------------------------------ revisao 3 da versao a mais (27/11)
# o KV deitado com a chamada e o logo lado a lado no meio da pilha (_atomos junta os dois num atomo so) e o titulo
# largo, que passa da coluna na peca em pe (o fluxo no piso da 133)
CAMADAS_CHAMADA_COM_LOGO = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                            (6, 'texto', [120, 480, 560, 610], 60), (7, 'pixel', [600, 500, 860, 590], None),
                            (5, 'texto', [120, 760, 900, 830], 40)]
FUNCOES_CHAMADA_COM_LOGO = {1: 'fundo', 3: 'titulo', 5: 'texto_de_apoio', 6: 'cta', 7: 'logo_principal'}
# o mesmo, com o logo maior que a chamada (o maior elemento do atomo e o logo)
CAMADAS_CHAMADA_COM_LOGO_MAIOR = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                                  (6, 'texto', [120, 500, 420, 580], 40), (7, 'pixel', [460, 480, 920, 600], None),
                                  (5, 'texto', [120, 760, 560, 830], 40)]
# o legal fino e alto colado a borda esquerda do KV deitado com a chamada na base
LEGAL_COLADO_ESQ = (8, 'texto', [30, 150, 70, 950], 14)


@pytest.mark.parametrize('camadas', [CAMADAS_CHAMADA_COM_LOGO, CAMADAS_CHAMADA_COM_LOGO_MAIOR],
                         ids=['chamada_maior', 'logo_maior'])
def test_versao_centralizada_centra_a_chamada_ao_lado_do_logo_e_o_bloco_mais_largo_que_a_coluna(camadas):
    """n 216, 3: na versao centralizada, o titulo, o apoio e a chamada ficam no mesmo eixo, o meio da coluna. A
    chamada que divide o atomo com o logo ao lado dela fica centralizada junto com ele, como um bloco so, qualquer que
    seja o maior dos dois (revisao 4: com o logo maior, o atomo contava como marca e ia para o comeco do texto
    seguinte, e a frase dizia que a chamada ficava centralizada); o titulo mais largo que a coluna (o fluxo no piso da
    133) fica centrado nela, com a sobra dos dois lados, e nao encostado no comeco."""
    ctx, r, fs = _job(_laudo(1920, 1080, camadas), FUNCOES_CHAMADA_COM_LOGO, [('alto', 1080, 1920)])
    kv = r['kv']
    vs = mg.variantes(ctx, kv, fs['alto'], **KW)
    extra = _a_mais(vs)
    assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'centralizado')], [v['id'] for v in vs]
    assert extra[0]['descricao'].endswith(', com o texto e a chamada centralizados'), extra[0]['descricao']
    cf = mg._contexto_da_galeria(ctx, kv, fs['alto'], **KW)
    assert [sorted(e['funcao'] for e in a['els']) for a in cf['an']['atomos'] if len(a['els']) > 1] == \
        [['cta', 'logo_principal']]  # o caso: a chamada e o logo num atomo so
    v = mg.gerar(cf, mg.parametros_do_id(extra[0]['id']))
    assert v['tipo'] == 'colunas' and len(v['part']) == 1, (v['tipo'], v['part'])
    cx = {e['id']: e['caixa'] for e in extra[0]['elementos']}
    titulo, apoio = cx[_do_elemento(kv, 3)], cx[_do_elemento(kv, 5)]
    chamada = mg._uniao([cx[_do_elemento(kv, 6)], cx[_do_elemento(kv, 7)]])
    if camadas is CAMADAS_CHAMADA_COM_LOGO:
        assert titulo[2] - titulo[0] > v['q'][2] - v['q'][0], (titulo, v['q'])  # o caso: o titulo passa da coluna
    centros = [(c[0] + c[2]) / 2.0 for c in (titulo, apoio, chamada)]
    assert max(centros) - min(centros) <= TOL_PX, centros
    assert abs(centros[0] - (v['q'][0] + v['q'][2]) / 2.0) <= TOL_PX, (centros, v['q'])


def test_legal_colado_de_lado_na_peca_em_pe_guarda_o_vao_ate_o_fluxo():
    """n 216, 1: na peca em pe, o legal colado a esquerda fica na margem de antes (cf['quadro']), e a faixa dele parte
    dali: o fluxo comeca no vao tipico do KV depois do legal (sem passar da margem), e nao depois do respiro do
    conteudo mais a faixa do legal (a distancia entre as duas margens entrava duas vezes, o vao dobrava e o fluxo
    perdia largura)."""
    funcoes = dict(FUNCOES_BASE)
    funcoes[8] = 'texto_legal'
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_BASE + [LEGAL_COLADO_ESQ]), funcoes, [('alto', 1080, 1920)])
    cf = mg._contexto_da_galeria(ctx, r['kv'], fs['alto'], **KW)
    an = cf['an']
    (legal, lado), = an['colados']
    assert lado == 'esq'
    assert cf['quadro_do_fluxo'][0] > cf['quadro'][0] + TOL_PX, (cf['quadro_do_fluxo'], cf['quadro'])
    ins = an['margem_rel'] * min(cf['W'], cf['H'])
    vistos = 0
    for p in mg._parametros(cf):
        if p['fig'] is not None and p['fig'][1] == 'esq':
            continue
        # no quadro do fluxo (a guarda de gerar pode voltar a margem de antes, onde as duas margens coincidem)
        v = mg._gerar_no_quadro(cf, p, None, cf['quadro_do_fluxo'])
        if v is None:
            continue
        c = v['caixas'][legal['id']]
        assert abs(c[0] - cf['quadro'][0]) <= TOL_PX, (mg._id(p), c, cf['quadro'])
        assert v['q'][0] - c[2] <= ins + TOL_PX, (mg._id(p), v['q'], c, ins)
        vistos += 1
    assert vistos


def test_respiro_no_piso_da_133_fica_com_a_margem_de_antes(monkeypatch):
    """n 216, 1: quando o conteudo fica preso no piso da 133 com o respiro e com a margem de antes (a mesma menor
    escala sobre a regra nas duas), o empate fica com a margem de antes: o quadro do fluxo e mais estreito e so deixa
    o conteudo igual ou pior. KV denso C de test_galeria_revisao em 300 x 1050: sem o desempate, as tres versoes
    ganhavam oito blocos fora do quadro a mais; com ele, a galeria e a mesma de sem o respiro."""
    import test_galeria_revisao as tr
    ctx, kv, fs = tr._job(*tr._kv_c(), [('v', 300, 1050)])
    cf = mg._contexto_da_galeria(ctx, kv, fs['v'], **KW)
    assert cf['quadro_do_fluxo'] != cf['quadro']
    empates = 0
    for p in mg._parametros(cf):
        com = mg._gerar_no_quadro(cf, p, None, cf['quadro_do_fluxo'])
        antes = mg._gerar_no_quadro(cf, p, None, cf['quadro'])
        if com is None or antes is None:
            continue
        if com['abaixo_do_piso'] and \
                abs(mg._menor_sobre_a_regra(cf, com) - mg._menor_sobre_a_regra(cf, antes)) < mg.MESMA_ESCALA:
            empates += 1
            assert mg.gerar(cf, p)['caixas'] == antes['caixas'], mg._id(p)
    assert empates

    def resumo(vs):
        return [(v['id'], sorted(x['codigo'] for x in v['falhas_obrigatorias'] + v['avisos'])) for v in vs]
    agora = resumo(mg.variantes(ctx, kv, fs['v'], **KW))
    contexto = mg._contexto_da_galeria

    def sem_respiro(*a, **k):
        c = contexto(*a, **k)
        return dict(c, quadro_do_fluxo=list(c['quadro']))
    monkeypatch.setattr(mg, '_contexto_da_galeria', sem_respiro)
    assert agora == resumo(mg.variantes(ctx, kv, fs['v'], **KW))


# ------------------------------------------------------------------ revisao 6: o companheiro da chamada
FORMATOS_DEITADOS = [('w970x250', 970, 250), ('q1080', 1080, 1080), ('h1200x628', 1200, 628)]
# o destaque a esquerda da chamada, em atomos separados (o vao entre eles e menor que o tipico do KV), com a mesma base
CAMADAS_MESMA_BASE = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                      (5, 'texto', [120, 450, 900, 520], 40), (4, 'texto', [120, 900, 400, 1030], 100),
                      (6, 'texto', [490, 900, 930, 1030], 60), (7, 'pixel', [1500, 80, 1800, 200], None)]
# o logo logo acima da chamada colada a base (o vizinho mais perto dela no KV)
CAMADAS_LOGO_ACIMA = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                      (4, 'texto', [120, 560, 300, 660], 100), (5, 'texto', [320, 580, 600, 640], 40),
                      (7, 'pixel', [120, 760, 420, 860], None), (6, 'texto', [120, 900, 560, 1030], 60)]
# o titulo logo acima da chamada colada a base
CAMADAS_TITULO_ACIMA = [(1, 'pixel', [0, 0, 1920, 1080], None), (7, 'pixel', [1500, 80, 1800, 200], None),
                        (4, 'texto', [120, 160, 300, 260], 100), (5, 'texto', [320, 180, 600, 240], 40),
                        (3, 'texto', [120, 560, 1100, 860], 120), (6, 'texto', [120, 900, 560, 1030], 60)]


def _base_em_todas(ctx, kv, f):
    cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
    at = cf['an']['atomos']
    return [[[el['id'] for el in at[i]['els']] for i in mg._blocos_da_base(cf, dict(p, base=True))]
            for p in mg._parametros(cf)]


def test_destaque_e_chamada_com_a_mesma_base_no_kv_descem_juntos():
    """O destaque a esquerda da chamada, em atomos separados e com a mesma base no KV (o numero e a CTA lado a lado):
    no empate da base fica o atomo com a chamada, e o destaque e o companheiro dela pela esquerda. Em toda candidata, a
    linha da base e [destaque, chamada], e a versao a mais entra em 2o lugar com a frase do destaque e da chamada.
    Antes, o empate ficava com o destaque (o 1o na ordem de leitura), que nao tem a chamada, e a versao sumia por 1 px."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_MESMA_BASE), FUNCOES_BASE, FORMATOS_DEITADOS)
    kv = r['kv']
    destaque, cta = _do_elemento(kv, 4), _do_elemento(kv, 6)
    for fid, f in fs.items():
        bases = _base_em_todas(ctx, kv, f)
        assert bases and all(b == [[destaque], [cta]] for b in bases), (fid, bases)
        vs = mg.variantes(ctx, kv, f, **KW)
        extra = _a_mais(vs)
        assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'chamada_na_base')], (fid, [v['id'] for v in vs])
        assert extra[0]['descricao'].endswith(', com o destaque e a chamada na base'), (fid, extra[0]['descricao'])


@pytest.mark.parametrize('camadas,lid', [(CAMADAS_LOGO_ACIMA, 7), (CAMADAS_TITULO_ACIMA, 3)], ids=['marca', 'titulo'])
def test_marca_e_titulo_nunca_sao_o_companheiro_da_chamada(camadas, lid):
    """O companheiro da chamada na linha da base nao e o titulo nem a marca (n 216, 3), mesmo quando e o vizinho mais
    perto dela no KV: a linha leva so a chamada, em toda candidata. Com a marca logo acima, a versao a mais diz so
    "com a chamada na base" (sem a regra, a marca descia com ela: "com a marca e a chamada na base")."""
    ancoras = dict(ANCORAS, logo_principal=('esquerda', 'topo'))
    ctx, r, fs = _job(_laudo(1920, 1080, camadas), FUNCOES_BASE, FORMATOS_DEITADOS, ancoras=ancoras)
    kv = r['kv']
    vizinho, cta = _do_elemento(kv, lid), _do_elemento(kv, 6)
    vistos = 0
    for fid, f in fs.items():
        bases = _base_em_todas(ctx, kv, f)
        assert bases and all(b == [[cta]] for b in bases), (fid, vizinho, bases)
        for v in _a_mais(mg.variantes(ctx, kv, f, **KW)):
            vistos += 1
            assert v['descricao'].endswith(', com a chamada na base'), (fid, v['descricao'])
            assert not v['descricao'].endswith(', com a marca e a chamada na base'), (fid, v['descricao'])
    if lid == 7:
        assert vistos


# ------------------------------------------------------------------ revisao 7 de 27/11
def test_versao_centralizada_so_sai_de_uma_regular_em_colunas():
    """n 216, 3 (spec A4): o centro so age nas colunas (colocar); numa regular em linhas, a gemea centralizada so
    levava a chamada da base ao meio, e o titulo, o destaque, o apoio e o logo ficavam onde estavam, com a frase "com o
    texto e a chamada centralizados". KV com o logo logo acima da chamada colada a base, no 1080 x 1350: a 1a regular
    corre em linhas, e a versao centralizada saia dela em 2o lugar. Em todo formato em pe daqui, a versao centralizada
    sai so de uma regular em colunas."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_LOGO_ACIMA), FUNCOES_BASE,
                      [('t1080x1350', 1080, 1350), ('a1080x1920', 1080, 1920), ('s600x900', 600, 900)])
    kv = r['kv']
    for fid, f in fs.items():
        vs = mg.variantes(ctx, kv, f, **KW)
        if fid == 't1080x1350':
            assert vs[0]['estrutura']['tipo'] == 'linhas', (vs[0]['id'], vs[0]['estrutura'])  # o caso
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        for v in _a_mais(vs):
            if v['a_mais'] != 'centralizado':
                continue
            origem = mg.gerar(cf, dict(mg.parametros_do_id(v['id']), centro=False))
            assert origem['tipo'] == 'colunas', (fid, v['id'], [x['id'] for x in vs])


def test_linha_da_base_fica_no_titulo_quando_ele_nao_cai_abaixo_dela():
    """A linha da base fica logo na escala do titulo quando, com ela ali, o titulo nao cai abaixo dela (o ramo de
    _gerar antes da bisseccao, o maior ponto fixo). KV com a arte a direita no 1200 x 600: o titulo, o destaque, o
    apoio e a chamada da versao a mais ficam a 1,044 da regra; sem o ramo, a bisseccao parava no ponto fixo de baixo, e
    o destaque, o apoio e a chamada caiam a 1,038, com o titulo em 1,044 (cerca de 5 vezes a tolerancia). Ate a
    revisao 7, o caso era o 1200 x 628 (1,104 contra 1,091); desde a n 217, 6, o fluxo dele ficou mais estreito, e a
    diferenca entre os dois ramos ali caiu a cerca de 0,002 da regra, perto da tolerancia."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_ARTE_A_DIREITA), FUNCOES_BASE, [('h1200x600', 1200, 600)])
    extra = _a_mais(mg.variantes(ctx, r['kv'], fs['h1200x600'], **KW))
    assert [v['a_mais'] for v in extra] == ['chamada_na_base'], [v['id'] for v in extra]
    rel = _sobre_a_regra(extra[0])
    for k in ('destaque_numerico', 'texto_de_apoio', 'cta'):
        assert abs(rel[k] - rel['titulo']) <= mg.FOLGA_PONTO_FIXO * rel['titulo'], (k, rel)


def test_linha_da_base_desce_abaixo_do_titulo_da_linha_na_regra_quando_ele_nao_e_ponto_fixo():
    """n 217, 1: no ramo de baixo (o titulo com a linha na regra abaixo dela, e o da regular de origem acima), a busca
    comecava no titulo que a linha na regra deixa sem conferir que ele e seguro. KV com o titulo logo acima da chamada
    colada a base, no 1200 x 628: o titulo salta quando a particao muda, e com a linha nesse titulo ele cai abaixo
    dela; nenhum meio acima e seguro, e a linha ficava ali, com a chamada cerca de 6% acima do titulo, numa versao em
    2o lugar. Agora a linha desce ao ponto fixo de baixo, e a chamada nao passa do titulo."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_TITULO_ACIMA), FUNCOES_BASE, [('h1200x628', 1200, 628)])
    kv, f = r['kv'], fs['h1200x628']
    cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
    vid = 'outra_estrutura__chamada_na_base'
    assert _titulo_da_regular(ctx, kv, f, vid) > 1.0  # o caso: a regular tem o titulo acima da regra
    v = mg.gerar(cf, mg.parametros_do_id(vid))
    assert v is not None, vid
    rel = _sobre_a_regra_em_gerar(cf, v)
    titulo, cta = rel[_do_elemento(kv, 3)], rel[_do_elemento(kv, 6)]
    assert cta < 1.0 and cta <= titulo * (1.0 + mg.FOLGA_PONTO_FIXO), (titulo, cta)
    for v in _a_mais(mg.variantes(ctx, kv, f, **KW)):
        rel = _sobre_a_regra(v)
        assert rel['cta'] <= rel['titulo'] * (1.0 + mg.FOLGA_PONTO_FIXO), (v['id'], rel)


# ------------------------------------------------------------------ n 217, 2: a nota contra a regular que sai
@pytest.mark.parametrize('fid, w, h', [('f1920x192', 1920, 192), ('f1920x100', 1920, 100)])
def test_versao_a_mais_com_nota_menor_que_a_regular_que_ela_tira_nao_entra(fid, w, h):
    """n 217, 2: a versao a mais so entra se a nota dela nao for menor que a da regular que ela tira pelo teto. KV com a
    chamada colada a base nas faixas muito alongadas: a linha da base come metade da altura e o texto fica pequeno, e
    toda versao com a chamada na base tem nota menor que a da ultima regular. A galeria fica com as regulares, as
    mesmas da galeria sem a versao a mais. Sem a regra, uma delas entrava em 2o lugar no lugar da ultima regular, de
    nota maior."""
    ctx, r, fs = _kv_base(((fid, w, h),))
    kv = r['kv']
    assert r['formatos'][fid]['situacao'] == 'devolvido', fid
    sem = _sem_a_versao_a_mais(ctx, kv, fs[fid])
    assert len(sem) == limites.valor('derivacao.galeria_variantes_max'), [v['id'] for v in sem]
    vs = mg.variantes(ctx, kv, fs[fid], **KW)
    assert not _a_mais(vs) and [v['id'] for v in vs] == [v['id'] for v in sem], [v['id'] for v in vs]
    extra = _a_mais(_sem_a_regra_da_nota(ctx, kv, fs[fid]))
    assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'chamada_na_base')], [v['id'] for v in extra]
    assert extra[0]['nota'] < sem[-1]['nota'], (extra[0]['nota'], sem[-1]['nota'])


@pytest.mark.parametrize('fid, w, h', [('q1080', 1080, 1080), ('b728x90', 728, 90)])
def test_versao_a_mais_com_nota_nao_menor_entra(so_no_respiro, fid, w, h):
    """n 217, 2: quando a nota da versao a mais da 1a regular nao e menor que a da regular que ela tira, ela entra como
    antes, em 2o lugar, e sai a ultima regular. O mesmo KV no 1080 x 1080 e no 728 x 90 (a faixa em que o texto ainda
    cabe na metade de cima)."""
    ctx, r, fs = _kv_base(((fid, w, h),))
    kv = r['kv']
    sem = _sem_a_versao_a_mais(ctx, kv, fs[fid])
    vs = mg.variantes(ctx, kv, fs[fid], **KW)
    extra = _a_mais(vs)
    assert [(v['id'], v['ordem']) for v in extra] == [(vs[0]['id'] + '__chamada_na_base', 2)], [v['id'] for v in vs]
    assert [v['id'] for v in vs if v['a_mais'] is None] == [v['id'] for v in sem[:-1]], [v['id'] for v in vs]
    assert extra[0]['nota'] >= sem[-1]['nota'], (extra[0]['nota'], sem[-1]['nota'])


def test_versao_a_mais_cuja_gemea_da_1a_perde_na_nota_sai_de_outra_regular(so_no_respiro):
    """n 217, 2 com a ordem da n 216, 3 (a 1a, depois a 2a, a 3a e a 4a regular): quando a versao a mais da 1a perde
    na nota para a regular que sairia, a da regular seguinte que nao perde entra no lugar dela. KV com a chamada
    colada a base no 970 x 250: a da 1a fica de fora, e a que entra, em 2o lugar, tem nota maior que a da regular que
    sai."""
    ctx, r, fs = _kv_base((('w970x250', 970, 250),))
    kv, f = r['kv'], fs['w970x250']
    sem = _sem_a_versao_a_mais(ctx, kv, f)
    sem_regra = _a_mais(_sem_a_regra_da_nota(ctx, kv, f))
    assert [v['id'] for v in sem_regra] == [sem[0]['id'] + '__chamada_na_base'], [v['id'] for v in sem_regra]
    assert sem_regra[0]['nota'] < sem[-1]['nota'], (sem_regra[0]['nota'], sem[-1]['nota'])
    vs = mg.variantes(ctx, kv, f, **KW)
    extra = _a_mais(vs)
    assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'chamada_na_base')], [v['id'] for v in vs]
    assert extra[0]['id'] != sem_regra[0]['id'] and extra[0]['id'].rsplit('__', 1)[0] in [v['id'] for v in sem]
    assert extra[0]['nota'] >= sem[-1]['nota'] and not extra[0]['falhas_obrigatorias'], extra[0]['nota']
    assert [v['id'] for v in vs if v['a_mais'] is None] == [v['id'] for v in sem[:-1]], [v['id'] for v in vs]


# ------------------------------------------------------------------ n 217, 3: a marca que o KV ja centrava
def _marcas_da_centralizada(cf, p):
    """[(caixa da marca, caixa do proximo atomo de texto da coluna, centro do texto da coluna)] da gemea centralizada da
    candidata p (None quando ela nao corre em colunas)."""
    v = mg.gerar(cf, dict(p, centro=True))
    if v is None or v['tipo'] != 'colunas':
        return None
    at, saida = v['an2']['atomos'], []
    for seq in v['part']:
        grupo = mg._lado_a_lado(at, seq, 1)
        marca = [i for i in seq if all(el['classe'] == 'marca' for el in at[i]['els'])]
        texto = [i for i in seq if i not in marca and grupo[i] is None]
        for n, i in enumerate(seq):
            viz = [j for j in seq[n + 1:] if j in texto] or [j for j in seq[:n][::-1] if j in texto]
            if i in marca and viz:
                c = _caixa_do_atomo(v, at[viz[0]])
                saida.append((_caixa_do_atomo(v, at[i]), c, (c[0] + c[2]) / 2.0))
    return saida


def test_versao_centralizada_guarda_no_centro_a_marca_que_o_kv_centrava_no_texto():
    """n 217, 3: na versao centralizada, a marca que o KV ja tinha centrada no texto (o grupo de mesmo centro da
    n 216, 2, na tolerancia da n 168) continua centrada. KV B sintetico, todo centrado: em todo formato em pe daqui, a
    marca da gemea centralizada de cada candidata em colunas fica no eixo do texto, e a versao centralizada sai igual a
    regular, entao a regra da repetida a tira e a galeria fica so com as regulares. Sem a regra, a marca ia para o
    comeco do titulo, e a versao centralizada entrava em 2o lugar com essa unica mudanca."""
    laudo, funcoes, ancoras, _f = tgg.kv_b()
    ctx, r, fs = _job(laudo, funcoes, [('v1080x1920', 1080, 1920), ('v300x600', 300, 600), ('s160x600', 160, 600),
                                       ('v300x1050', 300, 1050)], regras=tgg.REGRAS, ancoras=ancoras)
    kv = r['kv']
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        for p in mg._parametros(cf):
            for marca, _texto, eixo in _marcas_da_centralizada(cf, p) or []:
                vistos += 1
                assert abs((marca[0] + marca[2]) / 2.0 - eixo) <= TOL_PX, (fid, mg._id(p), marca, eixo)
        vs = mg.variantes(ctx, kv, f, **KW)
        assert not vs[0]['falhas_obrigatorias'], (fid, vs[0]['id'])  # o caso: sem falha, a versao a mais podia entrar
        assert not _a_mais(vs), (fid, [v['id'] for v in vs])
        assert [v['id'] for v in vs] == [v['id'] for v in _sem_a_versao_a_mais(ctx, kv, f)], fid
    assert vistos


def test_versao_centralizada_leva_ao_comeco_do_texto_a_marca_que_o_kv_alinhava_a_esquerda():
    """n 217, 3, o outro lado: no KV inventado todo alinhado a esquerda (o logo comeca junto com o titulo), a marca da
    versao centralizada continua no comeco do texto que vem depois dela, como antes, e a versao centralizada entra em
    2o lugar."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_ARTE_A_DIREITA), FUNCOES_BASE,
                      [('v1080x1920', 1080, 1920), ('v300x600', 300, 600)])
    kv = r['kv']
    for fid, f in fs.items():
        vs = mg.variantes(ctx, kv, f, **KW)
        extra = _a_mais(vs)
        assert [(v['id'], v['ordem'], v['a_mais']) for v in extra] == \
            [(vs[0]['id'] + '__centralizado', 2, 'centralizado')], (fid, [v['id'] for v in vs])
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        marcas = _marcas_da_centralizada(cf, dict(mg.parametros_do_id(extra[0]['id']), centro=False))
        assert marcas, fid
        for marca, texto, eixo in marcas:
            assert abs(marca[0] - texto[0]) <= TOL_PX, (fid, marca, texto)
            assert abs((marca[0] + marca[2]) / 2.0 - eixo) > TOL_PX, (fid, marca, eixo)  # o caso: fora do eixo


def test_versao_a_mais_com_a_mesma_nota_da_regular_que_ela_tira_entra():
    """n 217, 2: 'nao menor' inclui a nota igual (a folga numerica galeria.MESMA_NOTA). KV horizontal no 1080 x 1920
    com limite 2: a centralizada e a regular que ela tira (a 2a) tem a mesma nota, a menos do arredondamento do
    ponto flutuante, e ela entra."""
    ctx, r, fs = _kv_horizontal([('alto', 1080, 1920)])
    sem = _sem_a_versao_a_mais(ctx, r['kv'], fs['alto'], limite=2)
    vs = mg.variantes(ctx, r['kv'], fs['alto'], limite=2, **KW)
    assert [v['a_mais'] for v in vs] == [None, 'centralizado'], [v['id'] for v in vs]
    assert vs[1]['nota'] == sem[1]['nota'], (vs[1]['nota'], sem[1]['nota'])


# ------------------------------------------------------------------ rodada de 28/11
def test_versao_de_fundo_com_o_texto_de_uma_versao_com_banda_e_repetida(monkeypatch):
    """n 217, 7: a versao de figura de fundo (n 202) segue a regra das repetidas: so a foto muda e o texto fica igual
    ao de uma versao com a figura numa banda, entao ela sai. KV A sintetico no 1080 x 1080: a versao de fundo
    'reorganizado' com as caixas de texto da 'figura_dir' (so a foto fica onde a de fundo a pos). Com a foto na media,
    a distancia passava do limite e a de fundo continuava na galeria."""
    cap = {}
    real = mg._finais

    def finais(cf, prontas, limite, minimo):
        cap['cf'], cap['prontas'] = cf, list(prontas)
        return real(cf, prontas, limite, minimo)
    monkeypatch.setattr(mg, '_finais', finais)
    ctx, r, fs = _kv_a([('q1080', 1080, 1080)])
    kv = r['kv']
    mg.variantes(ctx, kv, fs['q1080'], **KW)
    cf = cap['cf']
    fig = cf['_figura']['id']
    por_id = {v['id']: (v, o) for v, o in cap['prontas']}
    (banda, ob), (fundo, of) = por_id['figura_dir'], por_id['reorganizado']
    assert not mg._fundo_de(cf, banda['p']) and mg._fundo_de(cf, fundo['p'])
    gemea = dict(fundo, caixas=dict(fundo['caixas']), nota=banda['nota'] + 1.0)
    for e in kv['elementos']:
        if ms.conteudo(e) and e['id'] != fig:
            gemea['caixas'][e['id']] = list(banda['caixas'][e['id']])
    duplicada = limites.valor('derivacao.galeria_duplicada_distancia_max')
    diag = math.hypot(cf['W'], cf['H'])
    ca, cb = gemea['caixas'][fig], banda['caixas'][fig]
    so_a_foto = math.hypot((ca[0] + ca[2] - cb[0] - cb[2]) / 2.0, (ca[1] + ca[3] - cb[1] - cb[3]) / 2.0) / diag
    n = sum(1 for e in kv['elementos'] if ms.conteudo(e))
    assert so_a_foto / n >= duplicada, so_a_foto / n  # o caso: com a foto na media, a de fundo nao era repetida
    assert mg.distancia(cf, gemea, banda) < duplicada
    fin = real(cf, [(gemea, dict(of, descricao='outra frase')), (banda, ob)], 4, 3)
    assert [v['id'] for v, _o in fin] == ['figura_dir']


def test_versao_de_fundo_de_nota_melhor_sai_para_a_gemea_com_banda():
    """n 217, 7, a outra ordem: a versao de fundo sai para a gemea com a figura numa banda tambem quando chega antes
    dela (n 202: a de fundo nunca toma o lugar das versoes com banda). KV inventado com a foto a direita, em pe: a de
    fundo 'espelhado' tem o texto quase igual ao da 'figura_base__espelhado' (a foto na banda de baixo) e a nota melhor.
    Antes, ela ia primeiro ao solver e cortava a gemea, e a galeria ficava com ela."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_BASE + [SUJEITO_DIR]), {**FUNCOES_BASE, 2: 'sujeito'},
                      [('s160x600', 160, 600), ('v300x1050', 300, 1050), ('s120x600', 120, 600)])
    kv = r['kv']
    duplicada = limites.valor('derivacao.galeria_duplicada_distancia_max')
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        fundo, banda = (mg.gerar(cf, mg.parametros_do_id(i)) for i in ('espelhado', 'figura_base__espelhado'))
        assert mg._fundo_de(cf, fundo['p']) and not mg._fundo_de(cf, banda['p']), fid
        previas = [mg.nota(cf, v, mg.falhas_previstas(cf, v['caixas'], v['sangra'], mg._fundo_de(cf, v['p'])))
                   for v in (fundo, banda)]
        # o caso: o texto quase igual, e a de fundo com a nota melhor (chega antes ao solver e a galeria)
        assert mg.distancia(cf, fundo, banda) < duplicada and previas[0] > previas[1], (fid, previas)
        ids = [v['id'] for v in mg.variantes(ctx, kv, f, **KW)]
        assert 'figura_base__espelhado' in ids and 'espelhado' not in ids, (fid, ids)


# o KV em pe com o texto alinhado a esquerda e o logo centrado no titulo (o centro dos dois em 540)
CAMADAS_LOGO_NO_CENTRO_DO_TITULO = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [400, 100, 680, 200], None),
                                    (3, 'texto', [100, 300, 980, 700], 150), (4, 'texto', [100, 760, 700, 880], 44),
                                    (5, 'texto', [100, 1620, 580, 1720], 50)]


def test_versao_centralizada_guarda_no_centro_a_marca_centrada_no_titulo_com_o_texto_a_esquerda():
    """n 217, 3, com o texto que comeca junto: o titulo, o apoio e a chamada comecam no mesmo x e entram no grupo que
    comeca junto (n 216, 2), e o logo, centrado no titulo, fica sem grupo de mesmo centro. Na versao centralizada, ele
    continua centrado, no eixo do texto, e nao vai ao comeco do titulo."""
    ctx, r, fs = _job(_laudo(1080, 1920, CAMADAS_LOGO_NO_CENTRO_DO_TITULO), FUNCOES_CENTRO,
                      [('v1080x1920', 1080, 1920), ('v1080x1350', 1080, 1350), ('m300x600', 300, 600)])
    kv = r['kv']
    logo, titulo, apoio, cta = (_do_elemento(kv, k) for k in (2, 3, 4, 5))
    for fid, f in fs.items():
        vs = mg.variantes(ctx, kv, f, **KW)
        extra = _a_mais(vs)
        assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'centralizado')], (fid, [v['id'] for v in vs])
        cx = {e['id']: e['caixa'] for e in extra[0]['elementos']}
        eixo = (cx[titulo][0] + cx[titulo][2]) / 2.0
        for i in (apoio, cta, logo):
            assert abs((cx[i][0] + cx[i][2]) / 2.0 - eixo) <= TOL_PX, (fid, i, cx[i], eixo)


def test_linha_da_base_fica_na_regra_quando_descer_nao_tira_o_titulo_do_piso():
    """n 217, 1: com o titulo da regular ja abaixo do tamanho do KV, a chamada fica do tamanho do KV, mesmo maior que o
    titulo. Com o titulo abaixo do piso da guarda do A1, a linha descia sempre ao ponto fixo de baixo; quando o titulo
    fica no piso da 133 com a linha na regra e tambem com ela abaixo, a descida so derrubava a chamada ao piso, e agora
    a linha fica na regra (limitada pela largura e pela 133). KVs inventados, a versao com a imagem livre no fim e a
    outra estrutura."""
    vid = 'imagem_livre_fim__outra_estrutura__chamada_na_base'
    vistos = 0
    for camadas, fmts in ((CAMADAS_BASE, [('r300x250', 300, 250)]), (CAMADAS_LINHA_LARGA, [('q250', 250, 250)])):
        ctx, r, fs = _job(_laudo(1920, 1080, camadas), FUNCOES_BASE, fmts)
        kv = r['kv']
        titulo, cta = _do_elemento(kv, 3), _do_elemento(kv, 6)
        for fid, f in fs.items():
            assert _titulo_da_regular(ctx, kv, f, vid) < 1.0, fid  # o caso: a regular ja tem o titulo abaixo da regra
            cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
            v = mg.gerar(cf, mg.parametros_do_id(vid))
            assert v is not None and v['base_is'] and v['abaixo_do_piso'], fid  # o titulo no piso da 133
            rel = _sobre_a_regra_em_gerar(cf, v)
            assert rel[cta] > rel[titulo] * 1.1, (fid, rel)
            vistos += 1
    assert vistos


@pytest.mark.parametrize('fid, w, h', [('t480x160', 480, 160), ('j320x100', 320, 100)])
def test_linha_da_base_fica_na_regra_quando_o_titulo_sobe_mas_o_da_regular_fica_abaixo(so_no_respiro, fid, w, h):
    """n 217, 1: com o titulo da regular abaixo do tamanho do KV, a chamada fica do tamanho do KV. O titulo medido com a
    linha na regra sobe acima dela (a chamada e o destaque saem do fluxo), e antes a linha subia com ele ate o maior
    ponto fixo: a chamada saia maior que o KV, sem olhar o titulo da regular. KV com a linha larga: a versao com a
    chamada na base da regular espelhada entra na galeria, e a chamada dela fica na regra."""
    vid = 'espelhado__chamada_na_base'
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_LINHA_LARGA), FUNCOES_BASE, [(fid, w, h)])
    kv = r['kv']
    assert _titulo_da_regular(ctx, kv, fs[fid], vid) < 1.0 - mg.FOLGA_PONTO_FIXO, fid  # o caso
    vs = mg.variantes(ctx, kv, fs[fid], **KW)
    extra = [v for v in vs if v['id'] == vid]
    assert extra and not extra[0]['falhas_obrigatorias'] and vs.index(extra[0]) == 1, [v['id'] for v in vs]
    rel = _sobre_a_regra(extra[0])
    assert rel['titulo'] > 1.0 + mg.FOLGA_PONTO_FIXO, (fid, rel)  # o caso: o titulo com a linha fica acima da regra
    assert abs(rel['cta'] - 1.0) <= mg.FOLGA_PONTO_FIXO, (fid, rel)
    assert rel['titulo'] >= rel['cta'] - FOLGA, (fid, rel)


def test_respiro_lateral_do_deitado_sai_da_borda_mais_perto_no_kv_assimetrico():
    """n 217, 6: a margem lateral do fluxo no deitado sai da borda lateral MAIS perto da caixa do conteudo do KV, dos
    dois lados. KV inventado CAMADAS_LEGAL_DE_LADO: o conteudo comeca a 180 px da esquerda e o logo acaba a 120 px da
    direita, num KV de 1920; a margem e 120 / 1920 da largura do formato, nos dois lados (escrito a mao, sem
    _respiro_da_largura)."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_LEGAL_DE_LADO), FUNCOES_BASE,
                      [('w970x250', 970, 250), ('h1200x628', 1200, 628)])
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, r['kv'], f, **KW)
        W = cf['W']
        m = 120 / 1920.0 * W
        assert m > cf['quadro'][0] + TOL_PX, (fid, m, cf['quadro'])  # o caso: acima da margem de antes
        q = cf['quadro_do_fluxo']
        assert abs(q[0] - m) <= TOL_PX and abs(q[2] - (W - m)) <= TOL_PX, (fid, q, m)
        assert q[1] == cf['quadro'][1] and q[3] == cf['quadro'][3], (fid, q, cf['quadro'])


def test_respiro_do_deitado_nunca_fica_abaixo_da_margem_de_antes():
    """n 217, 6 com a 216, 1: o respiro lateral do deitado nunca fica abaixo da margem de antes. KV horizontal de
    test_derivacao_galeria no 300 x 250 e no 1280 x 720: o respiro do conteudo, medido na largura, da uma margem menor
    que a de antes, e o quadro do fluxo fica no quadro do membro."""
    ctx, r, fs = _kv_horizontal([('r300x250', 300, 250), ('h1280', 1280, 720)])
    teto = limites.valor('derivacao.galeria_margem_max_lado_curto')
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, r['kv'], f, **KW)
        an = cf['an']
        b = an['bbox']
        respiro = min(min(b[0], an['Wm'] - b[2]) / an['Wm'], teto) * cf['W']
        assert respiro < cf['quadro'][0] - TOL_PX / 2.0, (fid, respiro, cf['quadro'])  # o caso
        q = cf['quadro_do_fluxo']
        assert q[0] == cf['quadro'][0] and q[2] == cf['quadro'][2], (fid, q, cf['quadro'])


def test_grupo_alinhado_que_passa_da_coluna_para_antes_da_coluna_seguinte():
    """n 217, 5: o grupo que comeca junto pode passar da coluna dele, mas so ate o vao antes da coluna seguinte (a arte
    livre ate o quadro so na ultima). KV CAMADAS_RECUO no 728 x 90, com a imagem livre no fim, em duas colunas: o fim
    da 1a coluna fica pelo menos o vao do fluxo antes do comeco da 2a, na mesma faixa de y."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_RECUO), FUNCOES_RECUO, [('t728x90', 728, 90)],
                      regras=dict(REGRAS, imagem='contain'), ancoras=dict(ANCORAS, imagem=('direita', 'meio')))
    cf = mg._contexto_da_galeria(ctx, r['kv'], fs['t728x90'], **KW)
    v = mg.gerar(cf, mg.parametros_do_id('imagem_livre_fim'))
    assert v is not None and v['tipo'] == 'colunas' and len(v['part']) > 1, v and v['part']
    at = v['an2']['atomos']
    trilhas = sorted((mg._uniao([_caixa_do_atomo(v, at[i]) for i in seq]) for seq in v['part']), key=lambda c: c[0])
    vao = v['an2']['vao'] * v['s']
    assert vao > TOL_PX
    for a, b in zip(trilhas, trilhas[1:]):
        assert mg._sobra(a[1], a[3], b[1], b[3]) > 0, (a, b)  # o caso: as colunas dividem a faixa de y
        assert a[2] <= b[0] - vao + TOL_PX, (a, b, vao)


# o KV deitado com o destaque e a chamada lado a lado num atomo so, o destaque mais alto e com a base abaixo da dela
CAMADAS_DESTAQUE_ALTO_NO_ATOMO = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                                  (5, 'texto', [120, 450, 900, 520], 40), (4, 'texto', [120, 880, 400, 1050], 150),
                                  (6, 'texto', [440, 900, 880, 1030], 60), (7, 'pixel', [1500, 80, 1800, 200], None)]


def test_chamada_na_base_fica_na_distancia_propria_com_o_destaque_mais_alto_no_mesmo_atomo():
    """n 217, 4 no atomo misto: o destaque e a chamada lado a lado no KV, com sobreposicao em y, viram um atomo so, e o
    destaque e mais alto, com a base 20 px abaixo da dela. Na versao com a chamada na base, quem fica na distancia
    propria a base e a chamada, e o destaque se alinha pela base com ela, sem descer mais. Antes, a base do atomo (a do
    destaque) ficava na distancia propria e a chamada ficava acima dela."""
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_DESTAQUE_ALTO_NO_ATOMO), FUNCOES_BASE,
                      [('q1080', 1080, 1080), ('w970x250', 970, 250)])
    kv = r['kv']
    cta, destaque = _do_elemento(kv, 6), _do_elemento(kv, 4)
    margem_min = limites.valor('derivacao.galeria_margem_min_lado_curto')
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        assert any({cta, destaque} <= {el['id'] for el in a['els']} for a in cf['an']['atomos']), fid  # o caso
        extra = _a_mais(mg.variantes(ctx, kv, f, **KW))
        assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'chamada_na_base')], fid
        W, H = cf['W'], cf['H']
        y1 = H - max(margem_min, (1080 - 1030) / 1080.0) * min(W, H)
        saida = {e['id']: e['caixa'] for e in extra[0]['elementos']}
        for cx in (saida, mg.gerar(cf, mg.parametros_do_id(extra[0]['id']))['caixas']):
            assert abs(cx[cta][3] - y1) <= TOL_PX, (fid, cx[cta], y1)
            assert cx[destaque][3] <= cx[cta][3] + TOL_PX, (fid, cx[destaque], cx[cta])


# ------------------------------------------------------------------ revisao 8 de 28/11
# o KV deitado com o logo embaixo a direita, a base dele 2 px abaixo da base da chamada (a mesma linha de base a olho)
CAMADAS_LOGO_NA_BASE = [c for c in CAMADAS_BASE if c[0] != 7] + [(7, 'pixel', [1500, 940, 1800, 1032], None)]


def test_chamada_na_base_com_o_logo_poucos_px_abaixo_dela_no_kv():
    """n 216, 3: o KV tem a chamada colada a base e o logo na mesma linha de base, do outro lado, 2 px mais baixo
    (atomos separados). No empate da base pela tolerancia da n 168, fica o atomo com a chamada: em toda candidata, a
    linha da base e [destaque, chamada], e a versao a mais entra em 2o lugar. Antes, o empate so valia com a base igual
    ao pixel: o atomo mais baixo era o logo, sem a chamada, e a versao sumia em todo formato."""
    ancoras = dict(ANCORAS, logo_principal=('direita', 'base'))
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_LOGO_NA_BASE), FUNCOES_BASE,
                      [('q1080', 1080, 1080), ('h1200x628', 1200, 628), ('q300x250', 300, 250)], ancoras=ancoras)
    kv = r['kv']
    logo, cta = _do_elemento(kv, 7), _do_elemento(kv, 6)
    destaque = sorted([_do_elemento(kv, 4), _do_elemento(kv, 5)])
    caixa = {e['id']: e['caixa'] for e in kv['elementos']}
    assert caixa[logo][3] > caixa[cta][3]  # o caso: o logo e o mais baixo do KV
    for fid, f in fs.items():
        bases = _base_em_todas(ctx, kv, f)
        assert bases and all([sorted(x) for x in b] == [destaque, [cta]] for b in bases), (fid, bases)
        extra = _a_mais(mg.variantes(ctx, kv, f, **KW))
        assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'chamada_na_base')], fid


# o KV em pe com o texto centrado em 540, o logo a 17 px do eixo e o selo a 34 px do eixo, embaixo (a tolerancia da
# n 168 e 19,2 px): o selo entra no grupo de mesmo centro do texto so pela ligacao com o logo
CAMADAS_SELO_PELO_LOGO = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [417, 100, 697, 200], None),
                          (3, 'texto', [100, 300, 980, 700], 150), (4, 'texto', [150, 760, 930, 880], 44),
                          (5, 'texto', [300, 1500, 780, 1600], 50), (8, 'pixel', [494, 1700, 654, 1820], None)]
FUNCOES_SELO_PELO_LOGO = {**FUNCOES_CENTRO, 8: 'selo'}


def test_versao_centralizada_guarda_no_centro_a_marca_ligada_ao_texto_por_outra_marca():
    """n 217, 3, o grupo de mesmo centro (n 216, 2) que passa por outra marca: o selo fica a mais da tolerancia de todo
    texto, mas no grupo de mesmo centro dele pelo logo. Na gemea centralizada de cada candidata em colunas, as duas
    marcas ficam no eixo do texto, e a versao centralizada repete a regular e nao entra. Sem o ramo do grupo, o selo ia
    para o comeco do texto, e a versao centralizada entrava em 2o lugar com essa unica mudanca."""
    ctx, r, fs = _job(_laudo(1080, 1920, CAMADAS_SELO_PELO_LOGO), FUNCOES_SELO_PELO_LOGO,
                      [('v1080x1920', 1080, 1920), ('v300x600', 300, 600), ('v1080x1350', 1080, 1350)],
                      regras=dict(REGRAS, selo='altura'), ancoras=dict(ANCORAS, selo=('centro', 'base')))
    kv = r['kv']
    logo, selo = _do_elemento(kv, 2), _do_elemento(kv, 8)
    vistos = set()
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        for p in mg._parametros(cf):
            v = mg.gerar(cf, dict(p, centro=True))
            if v is None or v['tipo'] != 'colunas':
                continue
            for marca, _texto, eixo in _marcas_da_centralizada(cf, p):
                assert abs((marca[0] + marca[2]) / 2.0 - eixo) <= TOL_PX, (fid, mg._id(p), marca, eixo)
            vistos |= {logo, selo} & set(v['caixas'])
        vs = mg.variantes(ctx, kv, f, **KW)
        assert not vs[0]['falhas_obrigatorias'], (fid, vs[0]['id'])  # o caso: sem falha, a versao a mais podia entrar
        assert not _a_mais(vs), (fid, [v['id'] for v in vs])
    assert vistos == {logo, selo}


# o KV em pe todo a esquerda, com o logo largo em cima de um titulo estreito
CAMADAS_LOGO_LARGO = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [100, 100, 900, 220], None),
                      (3, 'texto', [100, 300, 600, 700], 150), (4, 'texto', [100, 760, 500, 880], 44),
                      (5, 'texto', [100, 1620, 400, 1720], 50)]


def test_versao_centralizada_nao_leva_a_marca_larga_alem_do_fim_da_coluna():
    """n 216, 3: na versao centralizada, a marca vai ao comeco do texto que vem depois dela, sem passar do fim da
    trilha. KV com o logo largo sobre o titulo estreito: a caixa do logo fica dentro do quadro do fluxo. Antes da
    regra, o logo ia ao comeco do titulo centrado e passava do fim da coluna ate a borda do formato, por cima da
    margem. A marca mais larga que a coluna: test_versao_centralizada_centra_na_coluna_a_marca_mais_larga_que_ela."""
    ctx, r, fs = _job(_laudo(1080, 1920, CAMADAS_LOGO_LARGO), FUNCOES_CENTRO,
                      [('v1080x1920', 1080, 1920), ('v300x600', 300, 600)])
    kv = r['kv']
    logo = _do_elemento(kv, 2)
    for fid, f in fs.items():
        vs = mg.variantes(ctx, kv, f, **KW)
        extra = _a_mais(vs)
        assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'centralizado')], (fid, [v['id'] for v in vs])
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        qf = cf['quadro_do_fluxo']
        cx = {e['id']: e['caixa'] for e in extra[0]['elementos']}[logo]
        assert cx[2] <= qf[2] + TOL_PX, (fid, cx, qf)
        marcas = _marcas_da_centralizada(cf, dict(mg.parametros_do_id(extra[0]['id']), centro=False))
        assert marcas, fid
        for marca, _texto, eixo in marcas:
            assert marca[2] <= qf[2] + TOL_PX, (fid, marca, qf)
            assert marca[0] >= qf[0] - TOL_PX or abs((marca[0] + marca[2]) / 2.0 - eixo) <= TOL_PX, (fid, marca, eixo)


# o KV em pe todo a esquerda, com o logo quase da largura do KV em cima de um titulo estreito (o centro do logo longe
# do centro do texto: ele nao e a marca que o KV centrava no texto, n 217, 3)
CAMADAS_LOGO_MAIS_LARGO = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [60, 100, 1020, 260], None),
                           (3, 'texto', [100, 300, 600, 700], 150), (4, 'texto', [100, 760, 500, 880], 44),
                           (5, 'texto', [100, 1620, 400, 1720], 50)]


def test_versao_centralizada_centra_na_coluna_a_marca_mais_larga_que_ela():
    """n 216, 3 (a marca acompanha o texto): na versao centralizada, a marca mais larga que a coluna fica centrada
    nela, com a sobra dividida pelos dois lados, no eixo do texto. Nas pecas estreitas daqui, o logo passa da coluna.
    Sem a regra, ele encostava no fim da coluna e ficava fora do eixo do texto, mais perto de uma borda."""
    ctx, r, fs = _job(_laudo(1080, 1920, CAMADAS_LOGO_MAIS_LARGO), FUNCOES_CENTRO,
                      [('s160x600', 160, 600), ('v300x1050', 300, 1050)])
    kv = r['kv']
    logo = _do_elemento(kv, 2)
    for fid, f in fs.items():
        vs = mg.variantes(ctx, kv, f, **KW)
        extra = _a_mais(vs)
        assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'centralizado')], (fid, [v['id'] for v in vs])
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        qf = cf['quadro_do_fluxo']
        marcas = _marcas_da_centralizada(cf, dict(mg.parametros_do_id(extra[0]['id']), centro=False))
        assert marcas, fid
        cx = {e['id']: e['caixa'] for e in extra[0]['elementos']}[logo]
        for marca, _texto, eixo in marcas:
            assert marca[2] - marca[0] > qf[2] - qf[0], (fid, marca, qf)  # o caso: a marca mais larga que a coluna
            assert abs((marca[0] + marca[2]) / 2.0 - eixo) <= TOL_PX, (fid, marca, eixo)
            assert abs((cx[0] + cx[2]) / 2.0 - eixo) <= TOL_PX, (fid, cx, eixo)


# ------------------------------------------------------------------ revisao 10 de 28/11
def test_membro_do_atomo_da_chamada_todo_abaixo_dela_fica_abaixo_dela_na_base():
    """n 217, 4, a excecao do atomo misto: o destaque alto liga a chamada e um texto pequeno (o contato) todo abaixo
    dela num atomo so. Na versao com a chamada na base, o atomo se alinha pela base do membro de baixo, e o contato
    continua abaixo da chamada, sem sobrepor e dentro do quadro. Sem a excecao, o atomo subia pela base da chamada, o
    contato ia por cima dela, e a versao a mais sumia nos dois formatos."""
    camadas = CAMADAS_DESTAQUE_ALTO_NO_ATOMO + [(9, 'texto', [440, 1036, 700, 1058], 20)]
    ctx, r, fs = _job(_laudo(1920, 1080, camadas), {**FUNCOES_BASE, 9: 'url_ou_contato'},
                      [('q1080', 1080, 1080), ('w970x250', 970, 250)], regras=dict(REGRAS, url_ou_contato='altura'),
                      ancoras=dict(ANCORAS, url_ou_contato=('esquerda', 'base')))
    kv = r['kv']
    cta, contato = _do_elemento(kv, 6), _do_elemento(kv, 9)
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        assert any({cta, contato} <= {el['id'] for el in a['els']} for a in cf['an']['atomos']), fid  # o caso
        extra = _a_mais(mg.variantes(ctx, kv, f, **KW))
        assert [(v['ordem'], v['a_mais']) for v in extra] == [(2, 'chamada_na_base')], fid
        saida = {e['id']: e['caixa'] for e in extra[0]['elementos']}
        for cx in (saida, mg.gerar(cf, mg.parametros_do_id(extra[0]['id']))['caixas']):
            assert cx[contato][1] >= cx[cta][3] - TOL_PX, (fid, cx[cta], cx[contato])
            assert cx[contato][3] <= cf['H'] + TOL_PX, (fid, cx[contato])


def _finais_do_kv_a():
    """O contexto e as versoes prontas (candidata, saida) que _finais recebe no 1080 x 1080 do KV A sintetico."""
    cap = {}
    real = mg._finais

    def finais(cf, prontas, limite, minimo):
        cap['cf'], cap['prontas'] = cf, list(prontas)
        return real(cf, prontas, limite, minimo)
    with pytest.MonkeyPatch.context() as m:
        m.setattr(mg, '_finais', finais)
        ctx, r, fs = _kv_a([('q1080', 1080, 1080)])
        mg.variantes(ctx, r['kv'], fs['q1080'], **KW)
    return cap['cf'], cap['prontas'], r['kv']


@pytest.mark.parametrize('caso', ['repetida', 'com_falha'])
def test_versao_de_fundo_fica_quando_a_gemea_com_banda_nao_entra(caso):
    """n 217, 7 (e a n 202): a versao de fundo sai para a gemea com a figura numa banda so quando essa gemea entra na
    galeria, na mesma passada. KV A sintetico no 1080 x 1080: A, com banda e a melhor nota; F, de fundo, com o texto da
    B; e B, com banda, a gemea de F. 'repetida': B tem a frase de A e sai como repetida dela, entao F fica (sem a regra,
    B tirava F e depois saia, e a galeria perdia uma versao sem ganhar nenhuma). 'com_falha': B tem falha obrigatoria e
    so entraria para chegar ao minimo, entao F, limpa, fica e B nao entra (sem a regra, B tirava F e entrava no lugar
    dela)."""
    cf, prontas, kv = _finais_do_kv_a()
    fig = cf['_figura']['id']
    duplicada = limites.valor('derivacao.galeria_duplicada_distancia_max')
    por_id = {v['id']: (v, o) for v, o in prontas}
    bandas = [k for k, (v, _o) in por_id.items() if not mg._fundo_de(cf, v['p'])]
    fundos = [k for k, (v, _o) in por_id.items() if mg._fundo_de(cf, v['p'])]
    assert bandas and fundos
    a, oa = por_id[bandas[0]]
    kb = next(k for k in bandas[1:] if mg.distancia(cf, a, por_id[k][0]) >= duplicada)
    b, ob = por_id[kb]
    fv, of = por_id[fundos[0]]
    f = dict(fv, caixas=dict(fv['caixas']), nota=a['nota'] - 0.5)
    for e in kv['elementos']:
        if ms.conteudo(e) and e['id'] != fig:
            f['caixas'][e['id']] = list(b['caixas'][e['id']])
    a = dict(a, nota=a['nota'] + 1.0)
    b = dict(b, nota=f['nota'] - 0.5)
    # o caso: F e gemea de B e nao repete A
    assert mg.distancia(cf, f, b) < duplicada <= mg.distancia(cf, f, a)
    of = dict(of, descricao='a de fundo')
    if caso == 'repetida':
        ob = dict(ob, descricao=oa['descricao'])
    else:
        ob = dict(ob, falhas_obrigatorias=[{'codigo': 'inventada'}], descricao='a com banda com falha')
    fin = mg._finais(cf, [(a, oa), (f, of), (b, ob)], 4, 3)  # numero-neutro: o limite e o minimo do caso
    assert [v['id'] for v, _o in fin] == [a['id'], f['id']], [v['id'] for v, _o in fin]


def test_versao_de_fundo_volta_quando_o_teto_tira_a_gemea_com_banda():
    """n 218, 3: a versao de fundo repetida sai so quando a gemea com banda esta na galeria. KV A sintetico no 1080 x
    1080, as prontas de verdade com as notas trocadas: A (10), F de fundo com o texto de B (9), C (8), D (7) e B (6),
    todas limpas. Em _finais, B tira F e entra no fim; com a versao a mais, o teto tira a ultima regular, B. Sem a
    regra, a galeria perdia F e B: [A, X, C, D]. Com ela, F volta: [A, F, X, C], e as regulares que saem (as que a nota
    da versao a mais enfrenta, n 217, 2) sao D e B. E variantes passa as prontas a _com_a_versao_a_mais."""
    cf, prontas, kv = _finais_do_kv_a()
    fig = cf['_figura']['id']
    duplicada = limites.valor('derivacao.galeria_duplicada_distancia_max')
    por_id = {v['id']: (v, o) for v, o in prontas}
    bandas = [k for k, (v, o) in por_id.items() if not mg._fundo_de(cf, v['p']) and not o['falhas_obrigatorias']]
    fundos = [k for k, (v, _o) in por_id.items() if mg._fundo_de(cf, v['p'])]
    escolhidas = bandas[:1]
    for k in bandas[1:]:
        if all(mg.distancia(cf, por_id[k][0], por_id[j][0]) >= duplicada for j in escolhidas):
            escolhidas.append(k)
    assert len(escolhidas) >= 4 and fundos, (escolhidas, fundos)
    (a, oa), (c, oc), (d, od), (b, ob) = (por_id[k] for k in escolhidas[:4])
    fv, of = por_id[fundos[0]]
    f = dict(fv, caixas=dict(fv['caixas']), nota=9.0)
    for e in kv['elementos']:
        if ms.conteudo(e) and e['id'] != fig:
            f['caixas'][e['id']] = list(b['caixas'][e['id']])
    A, C, D, B = ((dict(v, nota=n), o) for (v, o), n in (((a, oa), 10.0), ((c, oc), 8.0), ((d, od), 7.0),
                                                          ((b, ob), 6.0)))
    F = (f, dict(of, descricao='a de fundo', falhas_obrigatorias=[]))
    # o caso: F e gemea de B e nao repete A, C nem D
    assert mg.distancia(cf, F[0], B[0]) < duplicada
    assert all(mg.distancia(cf, F[0], x[0]) >= duplicada for x in (A, C, D))
    pr = [A, F, C, D, B]
    fin = mg._finais(cf, pr, 4, 3)  # numero-neutro: o limite e o minimo do caso
    assert [v['id'] for v, _o in fin] == [A[0]['id'], C[0]['id'], D[0]['id'], B[0]['id']]
    x = ({'id': 'x__chamada_na_base', 'nota': 9.5, 'p': {}},
         dict(oa, descricao='a versao a mais', falhas_obrigatorias=[], estrutura={'figura_de_fundo': None}))
    saida, tiradas = mg._com_a_de_fundo_de_volta(cf, fin, x, 4, pr, 3, *mg._galeria_com(fin, x, 4))
    assert [v['id'] for v, _o in saida] == [A[0]['id'], F[0]['id'], x[0]['id'], C[0]['id']], \
        [v['id'] for v, _o in saida]
    assert [v['id'] for v, _o in tiradas] == [D[0]['id'], B[0]['id']], [v['id'] for v, _o in tiradas]
    # o fio: a versao a mais de variantes passa por _com_a_de_fundo_de_volta, com as prontas e o minimo
    vistos = []
    real = mg._com_a_de_fundo_de_volta

    def volta(cf_, final, a_mais, limite, prontas_, minimo, saida_, tiradas_):
        vistos.append((prontas_, minimo))
        return real(cf_, final, a_mais, limite, prontas_, minimo, saida_, tiradas_)
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_BASE), FUNCOES_BASE, [('largo', 970, 250)])
    with pytest.MonkeyPatch.context() as m:
        m.setattr(mg, '_com_a_de_fundo_de_volta', volta)
        vs = mg.variantes(ctx, r['kv'], fs['largo'], **KW)
    assert _a_mais(vs) and vistos and all(p_ and mn for p_, mn in vistos), ([v['id'] for v in vs], vistos)


# o KV em pe com o texto alinhado a esquerda e o logo e o selo centrados um no outro (em x 840), longe do centro do
# texto (a mais da tolerancia da n 168): o grupo de mesmo centro so tem marcas
CAMADAS_MARCAS_CENTRADAS_ENTRE_SI = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [700, 100, 980, 200], None),
                                     (3, 'texto', [100, 300, 600, 700], 150), (4, 'texto', [100, 760, 500, 880], 44),
                                     (5, 'texto', [100, 1500, 400, 1600], 50),
                                     (8, 'pixel', [760, 1700, 920, 1820], None)]


def test_versao_centralizada_leva_ao_comeco_do_texto_as_marcas_centradas_so_uma_na_outra():
    """n 217, 3: so a marca que o KV centrava no texto continua centrada; o grupo de mesmo centro (n 216, 2) so conta
    quando tem um bloco que nao e marca. No KV com o logo e o selo centrados um no outro, longe do texto alinhado a
    esquerda, as duas marcas da gemea centralizada de cada candidata em colunas vao ao comeco do texto seguinte, e nao
    ao eixo. Sem a regra, elas ficavam no eixo, e a versao centralizada entrava em 2o lugar no 1080 x 1920."""
    ctx, r, fs = _job(_laudo(1080, 1920, CAMADAS_MARCAS_CENTRADAS_ENTRE_SI), FUNCOES_SELO_PELO_LOGO,
                      [('v1080x1920', 1080, 1920), ('v300x600', 300, 600), ('v1080x1350', 1080, 1350)],
                      regras=dict(REGRAS, selo='altura'), ancoras=dict(ANCORAS, selo=('centro', 'base')))
    kv = r['kv']
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        for p in mg._parametros(cf):
            for marca, texto, eixo in _marcas_da_centralizada(cf, p) or []:
                vistos += 1
                assert abs(marca[0] - texto[0]) <= TOL_PX, (fid, mg._id(p), marca, texto)
                assert abs((marca[0] + marca[2]) / 2.0 - eixo) > TOL_PX, (fid, mg._id(p), marca, eixo)
    assert vistos


@pytest.mark.parametrize('camadas, fid, w, h', [(CAMADAS_LEGAL_DE_LADO + [LEGAL_ESQ], 'f1920x100', 1920, 100),
                                                (CAMADAS_BASE, 'h300x150', 300, 150)], ids=['legal_esq', 'base'])
def test_versao_com_a_chamada_na_base_refeita_pelo_grupo_e_igual_a_da_galeria(camadas, fid, w, h):
    """n 217, 1 e o contrato de _com_a_versao_a_mais (variante_para_grupo refaz a versao a mais pelo id): com a
    estrutura dela forcada, a versao com a chamada na base sai igual a da galeria, tambem quando o titulo da regular de
    origem fica acima da regra e a linha desce. Antes, o fluxo da regular de origem (com os blocos da linha de volta)
    saia com a estrutura forcada da versao com a linha, que conta os atomos sem eles: nao havia particao, a linha ficava
    na regra e o titulo caia abaixo da chamada."""
    funcoes = {**FUNCOES_BASE, **({8: 'texto_legal'} if any(c[0] == 8 for c in camadas) else {})}
    ctx, r, fs = _job(_laudo(1920, 1080, camadas), funcoes, [(fid, w, h)],
                      regras=dict(REGRAS, texto_legal='altura'), ancoras=dict(ANCORAS, texto_legal=('esquerda', 'meio')))
    kv, f = r['kv'], fs[fid]
    cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
    vistos = 0
    for p in mg._parametros(cf):
        if p.get('centro'):
            continue
        livre = mg.gerar(cf, dict(p, base=True))
        if livre is None:
            continue
        forcada = mg.gerar(cf, dict(p, base=True), forcada=(livre['tipo'], tuple(len(t) for t in livre['part'])))
        assert forcada is not None, mg._id(p)
        for k, c in livre['caixas'].items():
            assert all(abs(x - y) <= TOL_PX for x, y in zip(c, forcada['caixas'][k])), (mg._id(p), k, c,
                                                                                       forcada['caixas'][k])
        vistos += 1
    assert vistos
    extra = _a_mais(_sem_a_regra_da_nota(ctx, kv, f))
    assert [v['a_mais'] for v in extra] == ['chamada_na_base'], fid
    grupo = mg.variante_para_grupo(ctx, kv, [f], extra[0]['id'], **KW)['membros'][fid]
    na_galeria = {e['id']: e['caixa'] for e in extra[0]['elementos']}
    for e in grupo['elementos']:
        assert all(abs(x - y) <= TOL_PX for x, y in zip(e['caixa'], na_galeria[e['id']])), (e['id'], e['caixa'])
    rel = _sobre_a_regra(grupo)
    assert rel['titulo'] >= rel['cta'] - FOLGA, rel


# o KV em pe com o titulo e o apoio no topo, o destaque logo acima da chamada colada a base e o legal colado embaixo
# dela (um KV inventado ao acaso)
CAMADAS_DESTAQUE_E_LEGAL_EM_PE = [(1, 'pixel', [0, 0, 1080, 1920], None), (3, 'texto', [40, 40, 904, 200], 72),
                                  (5, 'texto', [40, 240, 817.6, 300], 30), (4, 'texto', [40, 1590, 240, 1690], 100),
                                  (6, 'texto', [40, 1710, 540, 1840], 58.5), (8, 'texto', [40, 1886, 1040, 1906], 14)]
FUNCOES_DESTAQUE_E_LEGAL_EM_PE = {1: 'fundo', 3: 'titulo', 4: 'destaque_numerico', 5: 'texto_de_apoio', 6: 'cta',
                                  8: 'texto_legal'}


def test_versao_com_a_chamada_na_base_na_familia_de_dois_membros_e_a_da_galeria_do_membro():
    """n 216 (3) e n 217 (2), na familia com mais de um membro (proposta.galeria_da_familia troca cada cartao pelo de
    variante_para_grupo): a versao com a chamada na base refeita com a estrutura da propria versao sai igual a ela, e o
    cartao do 1o membro na galeria da familia e o mesmo da galeria dele sozinho, caixa a caixa e sem falha. Antes, a
    estrutura forcada valia em todo passo da busca da escala da linha, que terminava em outra escala: o cartao da
    familia saia ate 264 px longe do da galeria e com a falha distancia_menor_que_na_mestre."""
    fmts = [('h1280x720', 1280, 720), ('h1920x1080', 1920, 1080)]
    ctx, r, fs = _job(_laudo(1080, 1920, CAMADAS_DESTAQUE_E_LEGAL_EM_PE), FUNCOES_DESTAQUE_E_LEGAL_EM_PE, fmts,
                      ancoras=dict(ANCORAS, texto_legal=('esquerda', 'base')))
    kv = r['kv']
    vid = 'outra_estrutura__chamada_na_base'
    p = mg.parametros_do_id(vid)
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        livre = mg.gerar(cf, p)
        assert livre is not None, fid
        forcada = mg.gerar(cf, p, forcada=(livre['tipo'], tuple(len(t) for t in livre['part'])))
        assert forcada is not None, fid
        for k, c in livre['caixas'].items():
            assert all(abs(x - y) <= TOL_PX for x, y in zip(c, forcada['caixas'][k])), (fid, k, c, forcada['caixas'][k])
    f0 = fs['h1280x720']
    mestre = proposta.mestre_da_galeria(ctx, kv, list(fs.values()))[0]
    sozinho = {v['id']: v for v in mg.variantes(ctx, mestre, f0, **KW)}
    assert sozinho[vid]['a_mais'] == 'chamada_na_base' and not sozinho[vid]['falhas_obrigatorias']
    familia = proposta.galeria_da_familia(ctx, kv, list(fs.values()), **KW)
    cartoes = {v['id']: v for _n, v in familia['h1280x720']}
    assert vid in cartoes, sorted(cartoes)
    assert not cartoes[vid]['falhas_obrigatorias'], cartoes[vid]['falhas_obrigatorias']
    na_galeria = {e['id']: e['caixa'] for e in sozinho[vid]['elementos']}
    for e in cartoes[vid]['elementos']:
        assert all(abs(x - y) <= TOL_PX for x, y in zip(e['caixa'], na_galeria[e['id']])), (e['id'], e['caixa'],
                                                                                           na_galeria[e['id']])


# ------------------------------------------------------------------ n 218, 1
def test_versao_centralizada_leva_ao_eixo_a_marca_que_o_kv_alinhava_ao_fim_do_texto():
    """n 218, 1: na versao centralizada da peca em pe, o logo que o KV alinhava ao fim do texto (o logo, o titulo, o
    apoio e a chamada acabando no mesmo x) vai ao eixo central com as outras caixas, e nao troca de lado. Na gemea
    centralizada de cada candidata em colunas, a marca fica no eixo do texto; a versao centralizada entra em 2o lugar
    com o logo no eixo do titulo, e a 1a guarda o logo no fim do texto. Antes, o logo ia para o comeco do titulo, no
    lado oposto ao do KV."""
    ctx, r, fs = _job(_laudo(1080, 1920, CAMADAS_FIM), FUNCOES_CENTRO,
                      [('v1080x1920', 1080, 1920), ('v300x600', 300, 600), ('v300x1050', 300, 1050),
                       ('s160x600', 160, 600)])
    kv = r['kv']
    logo, titulo = _do_elemento(kv, 2), _do_elemento(kv, 3)
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        for p in mg._parametros(cf):
            for marca, _texto, eixo in _marcas_da_centralizada(cf, p) or []:
                vistos += 1
                assert abs((marca[0] + marca[2]) / 2.0 - eixo) <= TOL_PX, (fid, mg._id(p), marca, eixo)
        vs = mg.variantes(ctx, kv, f, **KW)
        extra = _a_mais(vs)
        assert [(v['id'], v['ordem'], v['a_mais']) for v in extra] == \
            [(vs[0]['id'] + '__centralizado', 2, 'centralizado')], (fid, [v['id'] for v in vs])
        cx = {e['id']: e['caixa'] for e in extra[0]['elementos']}
        eixo = (cx[titulo][0] + cx[titulo][2]) / 2.0
        assert abs((cx[logo][0] + cx[logo][2]) / 2.0 - eixo) <= TOL_PX, (fid, cx[logo], cx[titulo])
        c1 = {e['id']: e['caixa'] for e in vs[0]['elementos']}
        # o caso: na 1a, o logo acaba com o titulo, longe do comeco dele
        assert abs(c1[logo][2] - c1[titulo][2]) <= TOL_PX < abs(c1[logo][0] - c1[titulo][0]), (fid, c1[logo],
                                                                                                c1[titulo])
    assert vistos


# o KV em pe com o logo comecando com o titulo e acabando com a chamada (centros diferentes dos do texto)
CAMADAS_LOGO_NO_COMECO_E_NO_FIM = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [100, 100, 700, 200], None),
                                   (3, 'texto', [100, 300, 980, 700], 150), (4, 'texto', [200, 760, 800, 880], 44),
                                   (5, 'texto', [300, 1620, 700, 1720], 50)]


def test_versao_centralizada_guarda_no_comeco_do_texto_a_marca_que_o_kv_tambem_alinhava_ao_comeco():
    """n 218, 1, a ressalva da regra (fontes-de-limites.json, o quinto uso da tolerancia): so a marca que o KV alinhava
    ao fim do texto, e nao ao comeco dele, vai ao eixo central. No KV em que o logo comeca com o titulo e acaba com a
    chamada, a marca da gemea centralizada de cada candidata em colunas fica no comeco do texto seguinte, como antes da
    n 218, 1, e nao no eixo. Sem a ressalva, ela ia ao eixo, e no 1080 x 1920 a versao centralizada da galeria mudava de
    regular de origem; no 300 x 600, a galeria ganhava uma versao centralizada."""
    ctx, r, fs = _job(_laudo(1080, 1920, CAMADAS_LOGO_NO_COMECO_E_NO_FIM), FUNCOES_CENTRO,
                      [('v1080x1920', 1080, 1920), ('v300x600', 300, 600)])
    kv = r['kv']
    vistos = 0
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        for p in mg._parametros(cf):
            for marca, texto, eixo in _marcas_da_centralizada(cf, p) or []:
                vistos += 1
                assert abs(marca[0] - texto[0]) <= TOL_PX, (fid, mg._id(p), marca, texto)
                # o caso: o comeco do texto fica longe do eixo
                assert abs((marca[0] + marca[2]) / 2.0 - eixo) > TOL_PX, (fid, mg._id(p), marca, eixo)
    assert vistos


# ------------------------------------------------------------------ n 218, 2
# a foto da direita longe da borda direita no KV (220 px, mais que o respiro do conteudo, 120 px)
SUJEITO_LONGE_DA_BORDA = (2, 'pixel', [1250, 250, 1700, 1080], None)


@pytest.mark.parametrize('sujeito', [SUJEITO_DIR, SUJEITO_LONGE_DA_BORDA])
def test_foto_na_banda_de_lado_do_deitado_fica_na_margem_de_antes(sujeito):
    """n 218, 2: no formato deitado, a foto numa banda de lado fica na margem de antes (cf['quadro']), dos dois lados;
    o respiro do conteudo do KV (n 217, 6, o quadro do fluxo) vale so para o texto, que vem depois dela. KV deitado
    CAMADAS_BASE com a foto a direita: na banda da esquerda, a foto comeca na margem de antes, e nao no respiro; na da
    direita, ela nunca fica para dentro da margem de antes (com a foto longe da borda no KV, ela acaba na margem de
    antes, e nao a distancia do KV). O texto do fluxo continua no respiro. Antes, a foto da esquerda ia para o
    respiro, e a da direita longe da borda ficava a distancia do KV a borda."""
    camadas = CAMADAS_BASE[:1] + [sujeito] + CAMADAS_BASE[1:]
    funcoes = dict(FUNCOES_BASE)
    funcoes[2] = 'sujeito'
    ctx, r, fs = _job(_laudo(1920, 1080, camadas), funcoes,
                      [('f1920x192', 1920, 192), ('b728x90', 728, 90), ('h1200x628', 1200, 628),
                       ('w970x250', 970, 250), ('s300x150', 300, 150)],
                      ancoras=dict(ANCORAS, sujeito=('direita', 'base')))
    kv = r['kv']
    foto = _do_elemento(kv, 2)
    vistos = {'esq': 0, 'dir': 0}
    for fid, f in fs.items():
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        qm, qf = cf['quadro'], cf['quadro_do_fluxo']
        assert qf[0] > qm[0] + TOL_PX and qf[2] < qm[2] - TOL_PX, (fid, qf, qm)  # o caso: o respiro e mais largo
        for p in mg._parametros(cf):
            if p['fig'] is None or p['fig'][0] != 'x':
                continue
            v = mg.gerar(cf, p)
            if v is None:
                continue
            c = v['caixas'][foto]
            lado = p['fig'][1]
            if lado == 'esq':
                assert abs(c[0] - qm[0]) <= TOL_PX, (fid, mg._id(p), c, qm)
            else:
                assert c[2] >= qm[2] - TOL_PX, (fid, mg._id(p), c, qm)
                if sujeito is SUJEITO_LONGE_DA_BORDA:
                    assert abs(c[2] - qm[2]) <= TOL_PX, (fid, mg._id(p), c, qm)
            fluxo = [e for e in kv['elementos'] if mg.em_fluxo(e) and ms.conteudo(e) and e['id'] in v['caixas']]
            assert fluxo
            x0 = min(v['caixas'][e['id']][0] for e in fluxo)
            x1 = max(v['caixas'][e['id']][2] for e in fluxo)
            if x0 < qf[0] - TOL_PX or x1 > qf[2] + TOL_PX:
                # a versao que voltou inteira a margem de antes (o bloco pequeno demais no respiro, n 216, 1)
                assert v['caixas'] == mg._gerar_no_quadro(cf, p, None, qm)['caixas'], (fid, mg._id(p))
            vistos[lado] += 1
    assert vistos['esq'] and vistos['dir'], vistos


# o KV deitado com o titulo largo, o destaque e a chamada embaixo dele, a esquerda, e a foto sangrando a direita
CAMADAS_DIVISAO = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [80, 220, 1136, 480], 117),
                   (4, 'texto', [80, 600, 280, 700], 100), (6, 'texto', [80, 720, 440, 800], 36),
                   (2, 'pixel', [1190, 0, 1920, 1080], None)]
FUNCOES_DIVISAO = {1: 'fundo', 3: 'titulo', 4: 'destaque_numerico', 6: 'cta', 2: 'sujeito'}


def test_deitado_fica_com_a_margem_de_antes_quando_o_respiro_troca_a_divisao_e_a_nota_cai():
    """n 218, 5: no 970 x 250, o respiro do conteudo do KV (n 217, 6) tira poucos px de cada lado e troca a divisao do
    texto da versao com a foto a direita: o titulo deixa de ficar sozinho numa linha, encolhe, e a nota cai. A versao
    sai na margem de antes, a de nota melhor. Sem isso, a versao repetia a outra estrutura e saia da galeria, que ficava
    com uma versao limpa so; com isso, volta a ter as tres limpas da galeria de antes do respiro."""
    regras = dict(REGRAS, sujeito='altura')
    ctx, r, fs = _job(_laudo(1920, 1080, CAMADAS_DIVISAO), FUNCOES_DIVISAO, [('w', 970, 250)], regras=regras,
                      ancoras=dict(ANCORAS, sujeito=('direita', 'base')))
    kv = r['kv']
    cf = mg._contexto_da_galeria(ctx, kv, fs['w'], **KW)
    assert cf['quadro_do_fluxo'] != cf['quadro']  # o caso: o respiro e mais estreito que a margem de antes
    p = mg.parametros_do_id('figura_dir')
    com_respiro = mg._gerar_no_quadro(cf, p, None, cf['quadro_do_fluxo'])
    antes = mg._gerar_no_quadro(cf, p, None, cf['quadro'])

    def nota_previa(v):
        return mg.nota(cf, v, mg.falhas_previstas(cf, v['caixas'], v['sangra'], ()))
    # o caso: o respiro troca a divisao e a nota cai
    assert mg._divisao(com_respiro) != mg._divisao(antes)
    assert nota_previa(antes) > nota_previa(com_respiro)
    assert mg.gerar(cf, p)['caixas'] == antes['caixas']
    vs = mg.variantes(ctx, kv, fs['w'], **KW)
    limpas = [v for v in vs if not v['falhas_obrigatorias']]
    assert len(limpas) >= 3, [(v['id'], [f['codigo'] for f in v['falhas_obrigatorias']]) for v in vs]
    assert vs[0]['id'] == 'figura_dir', [v['id'] for v in vs]
    titulo = _do_elemento(kv, 3)
    c = next(e['caixa'] for e in vs[0]['elementos'] if e['id'] == titulo)
    m = next(e['caixa'] for e in kv['elementos'] if e['id'] == titulo)
    # o titulo sozinho na linha dele, como na margem de antes (no respiro, ele ficava a 1,86 da regra)
    assert (c[2] - c[0]) / (m[2] - m[0]) / cf['regras'][titulo] >= 2.2


# ------------------------------------------------------------------ n 218, 6
# o KV deitado de CAMADAS_BASE espelhado: o titulo, o destaque (o numero e o texto dele) e a chamada terminam juntos a
# direita, com comecos diferentes, e o logo fica em cima, a esquerda
CAMADAS_A_DIREITA = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [820, 120, 1800, 380], 120),
                     (5, 'texto', [1320, 720, 1600, 780], 40), (4, 'texto', [1620, 700, 1800, 800], 100),
                     (6, 'texto', [1360, 900, 1800, 1030], 60), (7, 'pixel', [120, 80, 420, 200], None)]
ANCORAS_A_DIREITA = dict(ANCORAS, titulo=('direita', 'topo'), destaque_numerico=('direita', 'meio'),
                         texto_de_apoio=('direita', 'meio'), cta=('direita', 'base'),
                         logo_principal=('esquerda', 'topo'))


# o KV deitado de CAMADAS_BASE com o titulo, o destaque (o numero e o texto dele) e a chamada de mesmo centro (x 960),
# com comecos e fins diferentes, e o logo em cima, no mesmo eixo
CAMADAS_CENTRADAS = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [470, 140, 1450, 400], 120),
                     (5, 'texto', [700, 720, 980, 780], 40), (4, 'texto', [1040, 700, 1220, 800], 100),
                     (6, 'texto', [740, 900, 1180, 1030], 60), (7, 'pixel', [810, 20, 1110, 120], None)]
ANCORAS_CENTRADAS = dict(ANCORAS, titulo=('centro', 'topo'), destaque_numerico=('centro', 'meio'),
                         texto_de_apoio=('centro', 'meio'), cta=('centro', 'base'), logo_principal=('centro', 'topo'))


def _linha_e_titulo(camadas, ancoras, formatos, modo):
    """[(formato, caixas da linha da base, caixa do titulo, q)] da versao a mais (a com a chamada na base) do KV, na
    saida da galeria (depois do solver) e na de gerar, conferindo que o destaque e a chamada ficam na linha e que o
    alinhamento da linha e o modo."""
    ctx, r, fs = _job(_laudo(1920, 1080, camadas), FUNCOES_BASE, formatos, ancoras=ancoras)
    kv = r['kv']
    titulo, numero, texto, cta = (_do_elemento(kv, k) for k in (3, 4, 5, 6))
    casos = []
    for fid, f in fs.items():
        vs = _sem_a_regra_da_nota(ctx, kv, f)
        extra = _a_mais(vs)
        assert [v['a_mais'] for v in extra] == ['chamada_na_base'], (fid, [v['id'] for v in vs])
        cf = mg._contexto_da_galeria(ctx, kv, f, **KW)
        v = mg.gerar(cf, mg.parametros_do_id(extra[0]['id']))
        assert mg._alinhamento_da_linha(cf['an'], v['base_is']) == modo, (fid, v['base_is'])
        na_linha = {el['id'] for i in v['base_is'] for el in cf['an']['atomos'][i]['els']}
        assert {numero, texto, cta} <= na_linha, (fid, v['base_is'])
        saida = {e['id']: e['caixa'] for e in extra[0]['elementos']}
        for cx in (saida, v['caixas']):
            casos.append((fid, mg._uniao([cx[i] for i in na_linha]), cx[titulo], v['q']))
    return casos


def test_linha_da_base_segue_o_kv_alinhado_a_direita():
    """n 218, 6: na versao com a chamada na base, quando o titulo, o destaque e a chamada terminam juntos a direita no
    KV, a linha da base tambem se alinha a direita: ela acaba onde o titulo que o fluxo pos acaba, e nao comeca no
    inicio do conteudo. No 1280 x 720 e no 300 x 150, o titulo acaba no fim do conteudo; no 970 x 250 e no 480 x 160,
    o fluxo poe o titulo antes dele (as colunas espalhadas), e a linha alinhada ao conteudo acabava ate 145 px depois do
    titulo. Confere a saida da galeria (depois do solver) e a de gerar."""
    for fid, linha, titulo, q in _linha_e_titulo(CAMADAS_A_DIREITA, ANCORAS_A_DIREITA,
                                                 [('w1280x720', 1280, 720), ('w300x150', 300, 150),
                                                  ('w970x250', 970, 250), ('w480x160', 480, 160)], 'fim'):
        assert abs(linha[2] - titulo[2]) <= TOL_PX, (fid, linha, titulo, q)
        # o caso: a linha nao comeca no inicio do conteudo, onde ela ficava antes
        assert linha[0] > q[0] + TOL_PX, (fid, linha, q)


def test_linha_da_base_segue_o_kv_centrado():
    """n 218, 6: no KV com o titulo, o destaque e a chamada de mesmo centro, a linha da base da versao com a chamada na
    base fica centrada no titulo que o fluxo pos, e nao no conteudo nem no inicio dele: o fluxo nem sempre centra o
    titulo no conteudo (no 1280 x 720, o centro da linha ficava 138 px fora do centro do titulo). Confere a saida da
    galeria (depois do solver) e a de gerar."""
    for fid, linha, titulo, q in _linha_e_titulo(CAMADAS_CENTRADAS, ANCORAS_CENTRADAS,
                                                 [('w1280x720', 1280, 720), ('w970x250', 970, 250),
                                                  ('h1200x628', 1200, 628)], 'centro'):
        assert abs((linha[0] + linha[2]) / 2 - (titulo[0] + titulo[2]) / 2) <= TOL_PX, (fid, linha, titulo, q)
        assert linha[0] > q[0] + TOL_PX, (fid, linha, q)
