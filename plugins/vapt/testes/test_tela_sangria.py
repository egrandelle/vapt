# -*- coding: utf-8 -*-
"""M7b, D4: o elemento, ou o grupo, que o DA mexeu no palco pode passar da borda do quadro (sangria por decisao do
DA; decisoes-v1.md, 167; pergunta 5 do plano do M7b, respondida pelo Duda em 10/11: "So o DA ajusta"), escrito antes
do codigo.

Criterios de pronto cobertos aqui:
  - o lado em que a caixa que o DA mexeu ou escalou passa da borda do formato vira sangria por decisao do DA
    (sangria_do_da), em qualquer lado; o texto e a marca nunca sangram (continuam dentro do quadro, como antes);
  - a derivacao da familia confirmada honra a caixa do DA: nada puxa o elemento de volta para dentro nem separa o
    grupo (0.9.5: nada refaz o encaixe depois da edicao), e a validacao obrigatoria (enquadramento) e a conferencia (fora do quadro) nao
    marcam a sangria do DA como defeito;
  - o caso do packshot (Duda, 10/11): o grupo (circulo, garrafa, copo e lata) escalado a 85% e movido para os tres
    produtos ficarem inteiros na largura, sangrando na base; o circulo pode sangrar na direita;
  - a previa da tela leva o mesmo layout, sem "Pede ajuste";
  - o render corta no quadro o que passa dele, exatamente na caixa da derivacao;
  - revisao 1 da fase D: o elemento cortado na borda do KV que o DA tira dela fica onde o DA o pos, com o mesmo
    tamanho em todo membro e o grupo junto, e pede ajuste pelo corte a vista; o grupo alinhado na base vai pela linha
    dos produtos, e o circulo continua passando da borda.
Tudo sintetico: laudo montado a mao, PSD sintetico gerado na hora e a fonte de autoteste do motor."""
import json
import sys

import pytest

from apoio import leitura as alei
from apoio import pagina as apag
from apoio import sangria as asan
from apoio import disparo as adis
from vapt import contratos, humano, limites
from vapt.briefing import modelo as mb
from vapt.derivacao import galeria as mg
from vapt.derivacao import nucleo as nd
from vapt.tela import edicao as ed

# o "antes" do Duda: o grupo grande, a lata cortada pela borda direita e o packshot sangrando na base
ANTES = [{'elemento': asan.GRUPO[0], 'elementos': asan.GRUPO, 'acao': 'mover', 'dx': 0.12, 'dy': 0.06}]
# o "depois": o grupo a 85% em volta do meio da base e para a esquerda, ate a lata caber inteira
DEPOIS = ANTES + [{'elemento': asan.GRUPO[0], 'elementos': asan.GRUPO, 'acao': 'escalar', 'fator': 0.85, 'fx': 0.5,
                   'fy': 1.0},
                  {'elemento': asan.GRUPO[0], 'elementos': asan.GRUPO, 'acao': 'mover', 'dx': -0.04, 'dy': 0.0}]


def _lados(c, W, H, tol):
    return [lado for lado, fora in (('esq', c[0] < -tol), ('topo', c[1] < -tol), ('dir', c[2] > W + tol),
                                    ('base', c[3] > H + tol)) if fora]


# ------------------------------------------------------------------ a sangria do DA, sem job
def test_sangria_do_da_marca_os_lados_que_passam_do_quadro():
    caixas = {'a': [-30.0, 10.0, 50.0, 90.0], 'b': [700.0, 300.0, 830.0, 420.0], 'c': [-30.0, 0.0, 10.0, 10.0],
              'd': [-0.2, 0.0, 10.0, 400.2], 't': [-40.0, 10.0, 60.0, 30.0]}
    sangra = ed.sangria_do_da(caixas, ['a', 'b', 'd', 't'], 800, 400, 0.5, sem_sangria=('t',))
    # c passa da borda, mas o DA nao o mexeu; d fica dentro da tolerancia; o texto t nunca sangra
    assert sangra == {'a': ['esq'], 'b': ['dir', 'base']}
    assert ed.sangria_do_da(caixas, [], 800, 400, 0.5) == {}


# ------------------------------------------------------------------ a derivacao da familia confirmada


@pytest.mark.parametrize('edicoes', [ANTES, DEPOIS], ids=['lata_cortada', 'packshot_menor'])
def test_derivacao_honra_a_caixa_que_o_da_deixou_sangrar(edicoes):
    tol = limites.valor('derivacao.enquadramento_tolerancia_px')
    antes = asan.derivar([])
    depois = asan.derivar(edicoes)
    for fid, w, h in asan.HORIZONTAIS:
        d = depois[fid]
        assert d['situacao'] == 'derivado', (fid, d.get('devolucao'))
        assert [v['nome'] for v in d['validacoes'] if v['situacao'] == 'reprova'] == []
        assert not [r for r in d['registros'] if r['codigo'] == 'proposta_com_falha'], d['registros']
        caixas = alei.caixas(d)
        por_id = {e['id']: e for e in d['elementos']}
        if fid != asan.REF:
            # decisao 199: o outro arquivo copia o layout aprovado no arquivo de edicao: o grupo junto, na escala s, e
            # o lado que passa da borda continua sangrando
            asan.junto_como_no_arquivo_de_edicao(depois[asan.REF], d, asan.GRUPO)
            for i in asan.GRUPO:
                e = por_id[i]
                assert e['origem_geometria'] == 'familia'
                assert all(e['transformacao']['sangra'][x] for x in _lados(caixas[i], w, h, tol)), (fid, i)
            contratos.validar(d, nd.ESQUEMA)
            continue
        # a caixa de cada elemento do grupo e a que o DA deu: nada puxa o elemento para dentro nem separa o grupo
        esperado = ed.aplicar(alei.caixas(antes[fid]), edicoes, w, h)[0]
        for i in asan.GRUPO:
            assert caixas[i] == pytest.approx(esperado[i], abs=asan.TOL), (fid, i, caixas[i], esperado[i])
            e = por_id[i]
            assert e['origem_geometria'] == 'da'
            lados = _lados(esperado[i], w, h, tol)
            # o lado que passa da borda sangra por decisao do DA; o lado que ja sangrava no KV continua sangrando
            # (sem entrar na sangria do DA)
            do_kv = next(x for x in antes[fid]['elementos'] if x['id'] == i)['transformacao']['sangra']
            assert e.get('sangria_do_da', []) == [x for x in lados if not do_kv[x]], (fid, i, e.get('sangria_do_da'))
            assert all(e['transformacao']['sangra'][x] for x in lados), (fid, i, e['transformacao']['sangra'], lados)
        contratos.validar(d, nd.ESQUEMA)


def test_packshot_menor_fica_inteiro_na_largura_e_sangra_na_base():
    antes = asan.derivar(ANTES)
    depois = asan.derivar(DEPOIS)
    for fid, w, h in asan.HORIZONTAIS:
        a, d = alei.caixas(antes[fid]), alei.caixas(depois[fid])
        por_id = {e['id']: e for e in depois[fid]['elementos']}
        # no "antes", a lata e cortada pela borda direita
        assert a[asan.PRODUTOS[-1]][2] > w + 1, (fid, a[asan.PRODUTOS[-1]])
        for i in asan.PRODUTOS:
            # os tres produtos inteiros na largura, sangrando na base
            assert d[i][0] >= 0 and d[i][2] <= w, (fid, i, d[i])
            assert d[i][3] > h + 1, (fid, i, d[i])
            assert 'base' in por_id[i]['sangria_do_da'] and 'dir' not in por_id[i].get('sangria_do_da', [])
            # 85% do tamanho do "antes", o enquadramento interno da imagem igual (so escala)
            assert d[i][2] - d[i][0] == pytest.approx(0.85 * (a[i][2] - a[i][0]), abs=asan.TOL)
            assert d[i][3] - d[i][1] == pytest.approx(0.85 * (a[i][3] - a[i][1]), abs=asan.TOL)
            assert por_id[i]['transformacao']['recorte_doc'] == [asan.CAIXAS_KV[int(i[2:])][k] for k in range(4)]
        # o circulo continua sangrando na base (do KV) e pode sangrar na direita (do DA)
        c = d['el%d' % asan.CIRCULO]
        assert c[3] > h and por_id['el%d' % asan.CIRCULO]['transformacao']['sangra']['base'] is True
        if c[2] > w + 1:
            assert por_id['el%d' % asan.CIRCULO]['sangria_do_da'] == ['dir']


def test_texto_e_marca_nunca_sangram():
    # a marca que o DA arrasta para fora nunca sangra. Antes da 0.9.5, o encaixe refeito a trazia de volta para dentro
    # do quadro; agora ela fica onde o DA a pos (o que o DA mexeu fica onde ele deixou), e a derivacao avisa que ela
    # passou da borda, para o DA decidir
    antes = asan.derivar([])
    depois = asan.derivar([{'elemento': 'el%d' % asan.LOGO, 'acao': 'mover', 'dx': -0.1, 'dy': 0.0}])
    for fid, w, h in asan.HORIZONTAIS:
        d = depois[fid]
        e = next(x for x in d['elementos'] if x['id'] == 'el%d' % asan.LOGO)
        assert 'sangria_do_da' not in e and not any(e['transformacao']['sangra'].values())
        x0 = next(x for x in antes[fid]['elementos'] if x['id'] == e['id'])['caixa'][0]
        assert e['caixa'][0] == pytest.approx(x0 - 0.1 * w, abs=asan.TOL)
        assert e['caixa'][0] < -asan.TOL
        da_marca = [v['nome'] for v in d['validacoes'] if v['situacao'] == 'reprova' and e['id'] in v['elementos']]
        falha = [c for r in d['registros'] if r['codigo'] == 'proposta_com_falha' for c in r['medidas']['falhas']]
        # o aviso e o da marca fora da peca: o enquadramento dela reprova, ou a conferencia diz fora do quadro
        assert 'enquadramento' in da_marca or 'fora_do_quadro' in falha, (fid, d['validacoes'], d['registros'])


def test_derivacao_com_sangria_do_da_e_deterministica():
    um, dois = asan.derivar(DEPOIS), asan.derivar(json.loads(json.dumps(DEPOIS)))
    sem = lambda x: json.dumps({k: v for k, v in x.items() if k != 'gerado_em'}, sort_keys=True)  # noqa: E731
    assert all(sem(um[f]) == sem(dois[f]) for f, _w, _h in asan.HORIZONTAIS)


# ------------------------------------------------------------------ o elemento cortado na borda do KV, mexido pelo DA


def _layout(edicoes, fid):
    """O layout do membro fid com as edicoes, como a previa e a derivacao o montam (proposta.layout_do_membro)."""
    from vapt.derivacao import proposta
    from vapt.derivacao import solver as mod_solver
    b = asan.briefing([])
    ctx = nd.contexto(asan.laudo(), b)
    antes = nd.derivar_em_memoria(ctx, specs={})['formatos']
    kv = nd.mestre_do_kv(ctx)
    f = next(x for x in ctx['briefing']['formatos'] if x['id'] == fid)
    cf = mg.contexto_do_formato(ctx, proposta.mestre_do_membro(ctx, kv, f, antes[fid]), f, specs={})
    extra = {'kv_por_id': {e['id']: e for e in kv['elementos']},
             'conteudo': [e['id'] for e in kv['elementos'] if mod_solver.conteudo_da_derivacao(e)],
             'kv_caixas': {e['id']: [float(x) for x in e['caixa']] for e in kv['elementos']},
             'kv_tamanho': (float(kv['largura']), float(kv['altura']))}
    return proposta.layout_do_membro(cf, antes[fid]['elementos'], edicoes, **extra)


FRASE_CORTE = 'O grafismo acaba na base do KV, onde a imagem foi cortada. Nesta posição, esse corte aparece na peça.'


@pytest.mark.parametrize('fator', [0.7, 0.5])
def test_tamanho_no_elemento_cortado_no_kv_vale_igual_em_todo_membro(fator):
    # o campo Tamanho sem ponto fixo (o meio): o circulo sobe da base, com o mesmo tamanho em todo membro
    eds = [{'elemento': asan.C, 'acao': 'escalar', 'fator': fator}]
    antes, depois = asan.derivar([]), asan.derivar(eds)
    situacoes = set()
    for fid, w, h in asan.HORIZONTAIS:
        if fid == asan.REF:
            esperado = ed.aplicar(alei.caixas(antes[fid]), eds, w, h)[0][asan.C]
            assert alei.caixas(depois[fid])[asan.C] == pytest.approx(esperado, abs=asan.TOL), fid
        else:
            # decisao 199: o tamanho do arquivo de edicao, na escala s da copia
            s = next(r for r in depois[fid]['registros'] if r['codigo'] == 'transferencia')['medidas']['s']
            c, cr = alei.caixas(depois[fid])[asan.C], alei.caixas(depois[asan.REF])[asan.C]
            assert c[2] - c[0] == pytest.approx((cr[2] - cr[0]) * s, abs=asan.TOL), fid
        situacoes.add((depois[fid]['situacao'], (depois[fid].get('devolucao') or {}).get('motivo')))
        lay = _layout(eds, fid)
        corte = [f for f in lay['falhas'] if f['codigo'] == 'corte_a_mostra']
        assert [(f['elementos'], f['texto']) for f in corte] == [([asan.C], FRASE_CORTE)], (fid, lay['falhas'])
        # a frase do corte fica no lugar da conferencia generica do motor
        assert not [f for f in lay['falhas'] if f['codigo'] == 'validacao_reprova' and f['elementos'] == [asan.C]]
    # o mesmo resultado em todo membro. 0.9.6 (aprovacao soberana): na familia confirmada, o corte a vista fica como
    # aviso aceito pelo DA (registro aprovado_pelo_da_com_aviso); antes, a validacao obrigatoria devolvia o formato
    assert situacoes == {('derivado', None)}, situacoes
    for fid, _w, _h in asan.HORIZONTAIS:
        aviso = next(r for r in depois[fid]['registros'] if r['codigo'] == 'aprovado_pelo_da_com_aviso')
        assert 'corte_a_mostra' in {f['codigo'] for f in aviso['medidas']['falhas']}, aviso


@pytest.mark.parametrize('eds', [
    [{'elemento': asan.GRUPO[0], 'elementos': asan.GRUPO, 'acao': 'escalar', 'fator': 0.85}],
    [{'elemento': asan.GRUPO[0], 'elementos': asan.GRUPO, 'acao': 'mover', 'dx': 0.0, 'dy': -0.05}],
], ids=['diminuir_85_no_meio', 'subir_o_grupo'])
def test_grupo_com_o_elemento_cortado_no_kv_fica_junto(eds):
    antes, depois = asan.derivar([]), asan.derivar(eds)
    for fid, w, h in asan.HORIZONTAIS:
        if fid == asan.REF:
            esperado = ed.aplicar(alei.caixas(antes[fid]), eds, w, h)[0]
            caixas = alei.caixas(depois[fid])
            for i in asan.GRUPO:
                assert caixas[i] == pytest.approx(esperado[i], abs=asan.TOL), (fid, i, caixas[i], esperado[i])
        else:
            # decisao 199: a copia leva o grupo junto, como no arquivo de edicao
            asan.junto_como_no_arquivo_de_edicao(depois[asan.REF], depois[fid], asan.GRUPO)
        lay = _layout(eds, fid)
        assert [f['elementos'] for f in lay['falhas'] if f['codigo'] == 'corte_a_mostra'] == [[asan.C]], lay['falhas']


def test_grupo_alinhado_na_base_fica_na_margem_e_o_cortado_continua_na_borda():
    # o grupo sobe (o corte do circulo aparece) e o DA o poe de volta na base pela margem: a linha do grupo e a dos
    # produtos, que acabam dentro do quadro; o circulo anda junto e continua passando da base
    eds =[{'elemento': asan.GRUPO[0], 'elementos': asan.GRUPO, 'acao': 'mover', 'dx': 0.0, 'dy': -0.05},
           {'elemento': asan.GRUPO[0], 'elementos': asan.GRUPO, 'acao': 'alinhar', 'alvo': 'base',
            'referencia': 'margem'}]
    depois = asan.derivar(eds)
    for fid, w, h in asan.HORIZONTAIS:
        d = depois[fid]
        assert d['situacao'] == 'derivado', (fid, d.get('devolucao'))
        assert not [r for r in d['registros'] if r['codigo'] == 'proposta_com_falha'], d['registros']
        caixas = alei.caixas(d)
        lay = _layout(eds, fid)
        margem = lay['quadros']['margem']
        assert max(caixas[i][3] for i in asan.PRODUTOS) == pytest.approx(margem[3], abs=asan.TOL), (fid, caixas, margem)
        assert caixas[asan.C][3] >= h - asan.TOL, (fid, caixas[asan.C])


# ------------------------------------------------------------------ o job sintetico com o packshot


def _edicoes_do_job(grupo, edicoes):
    return [dict(e, elemento=grupo[0], elementos=list(grupo)) for e in edicoes]


def test_previa_da_tela_deixa_o_grupo_sangrar_sem_pedir_ajuste(job_sangria):
    from vapt.tela import estado as te
    conteudo = te.montar(job_sangria['job'])
    gid = next(g for g, f in conteudo['familias'].items() if 'h1' in f['formatos'])
    grupo, el = job_sangria['grupo'], job_sangria['el']
    r = conteudo['editar']({'familia': gid, 'versao': None, 'edicoes': _edicoes_do_job(grupo, DEPOIS)})
    assert r is not None and len(r['membros']) == len(asan.HORIZONTAIS)
    for m in r['membros']:
        W, H = m['palco']['largura'], m['palco']['altura']
        assert m['falhas'] == [] and m['validacoes_reprovadas'] == [], (m['formato'], m['falhas'])
        caixas = {e['id']: e['caixa'] for e in m['palco']['elementos']}
        for k in ('garrafa', 'copo', 'lata'):
            c = caixas[el[k]]
            assert c[0] >= 0 and c[2] <= W and c[3] > H + 1, (m['formato'], k, c)
            assert 'base' in m['sangria_do_da'][el[k]]
        # o palco mostra o que passa do quadro (a parte de fora fica esmaecida na pagina)
        assert m['palco']['fora_do_quadro'] is True


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_render_corta_no_quadro_o_que_o_da_deixou_sangrar(job_sangria, monkeypatch):
    import numpy as np
    from PIL import Image

    from vapt.render import execucao
    job, grupo, el = job_sangria['job'], job_sangria['grupo'], job_sangria['el']
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    b['composicoes'] = [{'familia': 'horizontal-1', 'formatos': [i for i, _w, _h in asan.HORIZONTAIS], 'versao': None,
                         'edicoes': _edicoes_do_job(grupo, DEPOIS), 'confirmada': True, 'confirmacao': dict(asan.CONF)}]
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
    nd.derivar(job)
    d = contratos.ler(job / nd.PASTA / 'h1.json', nd.ESQUEMA)
    assert d['situacao'] == 'derivado', d.get('devolucao')
    caixas = {e['id']: [float(x) for x in e['caixa']] for e in d['elementos']}
    adis.simular_console(monkeypatch)
    execucao.renderizar(job, disparo=humano.exigir('render'), formato='h1')
    img = np.asarray(Image.open(job / 'render' / 'h1' / 'master.png').convert('RGB')).astype(int)
    H, W = img.shape[:2]
    assert (W, H) == (800, 400)

    # cada pixel fica com a cor lisa mais perto dele, quando esta perto dela (a borda reamostrada entre duas cores fica
    # de fora); a caixa da cor sao as colunas e as linhas com uma faixa dela
    nomes = sorted(asan.CORES)
    dist = np.stack([np.abs(img - np.asarray(asan.CORES[n])).sum(axis=2) for n in nomes])
    perto = np.where(dist.min(axis=0) <= 40, np.argmin(dist, axis=0), -1)  # numero-neutro: folga da cor reamostrada
    faixa = 8  # numero-neutro: pixels da cor numa coluna ou linha para ela contar

    def onde(nome):
        m = perto == nomes.index(nome)
        xs, ys = np.nonzero(m.sum(axis=0) >= faixa)[0], np.nonzero(m.sum(axis=1) >= faixa)[0]
        return [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
    for k in ('garrafa', 'copo', 'lata'):
        c = caixas[el[k]]
        assert c[3] > H + 1
        x0, y0, x1, y1 = onde(k)
        # a caixa da derivacao cortada no quadro: inteira na largura, ate a ultima linha da imagem
        assert (x0, y0, x1) == pytest.approx((c[0], c[1], c[2]), abs=1.5), (k, (x0, y0, x1), c)
        assert y1 == H
    # o circulo vai ate a borda de baixo (e a direita, quando o DA o deixou passar)
    c = caixas[el['circulo']]
    _x0, _y0, x1, y1 = onde("circulo")
    assert y1 == H and (x1 == W) is (c[2] > W)


def test_tamanho_no_elemento_na_borda_fica_preso_a_ela(job_sangria):  # noqa: F811
    from vapt.tela import estado as te
    job, el = job_sangria['job'], job_sangria['el']
    conteudo = te.montar(job)
    with apag.tela(conteudo, job, 1600, 900) as (_srv, pg, gid):  # numero-neutro: janela do teste
        x, y = apag.ponto(pg, el['circulo'])
        pg.mouse.click(x, y)
        pg.fill('#ed-tamanho', '70')
        pg.press('#ed-tamanho', 'Enter')
        eds = apag.esperar_edicoes(pg, job, gid, 1, ao_menos=True)
        # o circulo chega a base da peca: o ponto fixo e o meio da base, e o corte do KV fica fora do quadro
        assert eds == [{'elemento': el['circulo'], 'acao': 'escalar', 'fator': 0.7, 'fx': 0.5, 'fy': 1}], eds
        r = conteudo['editar']({'familia': gid, 'versao': None, 'edicoes': eds})
        for m in r['membros']:
            assert not [f for f in m['falhas'] if f['codigo'] == 'corte_a_mostra'], (m['formato'], m['falhas'])
        # a garrafa, longe das bordas, muda em volta do meio (a edicao sem ponto fixo)
        pg.keyboard.press('Escape')
        x, y = apag.ponto(pg, el['garrafa'])
        pg.mouse.click(x, y)
        pg.evaluate('() => document.getElementById("ed-diminuir").click()')
        eds = apag.esperar_edicoes(pg, job, gid, 2, ao_menos=True)
        assert set(eds[1]) == {'elemento', 'acao', 'fator'}, eds[1]
