# -*- coding: utf-8 -*-
"""O texto editado na borda: a tinta alem da caixa medida, a folga, o registro do corte e o render cortado na borda."""
import pytest

from apoio import relato as arel
from apoio import texto_editado as atex
from vapt import humano
from vapt.derivacao import medida_quebras
from vapt.derivacao import proposta
from vapt.render import derivado as rd
from vapt.render import execucao
from vapt.tela import ato_render
from vapt.tela import estado as te
from vapt.tela import tarefas
from vapt.texto import desenho as rt


def test_render_nunca_quebra_o_texto_editado_na_largura():
    par = {'texto': {'tipo_caixa': 'paragrafo', 'box_bounds': [0, 0, 100, 50]}}
    assert rt.largura_da_quebra(par) == 100.0
    assert rt.largura_da_quebra(dict(par, linhas_do_da=True)) is None
    assert rt.largura_da_quebra({'texto': {}, 'linhas_do_da': True, 'largura_quebra': 30}) is None
    entrada = {'texto': {'runs': [{'inicio': 0, 'texto': 'AB', 'tem_tinta': True, 'fonte_ps': 'X'}],
                         'paragrafos': [{'inicio': 0, 'fim': 3, 'justificacao': 'LEFT'}], 'matriz': [1, 0, 0, 1, 0, 0]},
               'cores_por_trecho': {'0': 'c0'}, 'valores_cor': {'c0': {'rgb': [0, 0, 0], 'alfa': 1}},
               'faces': {'X': 'f1'}, 'largura_quebra': 5.0}
    novo = rd.texto_editado_na_entrada(entrada, 'HAX O HOAXAV\nH HOXAV')
    assert 'largura_quebra' not in novo and novo['linhas_do_da'] is True and novo['texto_editado'] is True


def test_tinta_do_texto_editado_alem_da_caixa_medida_reprova():
    # com a caixa medida, o excesso alem da tolerancia tambem reprova, mesmo sem tocar a borda
    e = {'id': 'e01', 'tipo': 'texto', 'layer_id': 7, 'regiao': [0, 0, 400, 300],
         'caixa_validada': [100, 100, 200, 150], 'texto_editado': True}
    st = {'id': 'e01', 'tipo': 'texto', 'tinta': [100, 100, 260, 150], 'toca_regiao': []}
    [x] = rd.tinta_fora_da_caixa([e], [st], 400, 300)
    assert x['excesso_px'] == 60 and x['cortada_na_regiao'] == []
    assert rd.tinta_fora_da_caixa([e], [dict(st, tinta=[100, 100, 200, 150])], 400, 300) == []


def test_texto_longo_cresce_com_o_mesmo_corpo_e_renderiza_nas_linhas_do_da(relato, tmp_path, pessoa):
    job = arel.copia(relato, tmp_path)
    arel.gravar(job, None)
    sem = {fid: arel.editado(arel.deriv(job, fid), relato['layer_id']) for fid, _w, _h in arel.FORMATOS}
    arel.gravar(job, atex.LONGO)
    for fid, _w, _h in arel.FORMATOS:
        x = arel.editado(arel.deriv(job, fid), relato['layer_id'])
        # o mesmo corpo: a escala do elemento e a do texto do KV no formato
        assert x['transformacao']['s'] == pytest.approx(sem[fid]['transformacao']['s'], rel=1e-4), fid
        assert len(x['caixa_texto_editado']) == 4 and x['quebras'] == 'do_texto_editado', fid
    contrato, bloqueios, conf = execucao.montar_contrato(job, 'f1080x1080')
    assert bloqueios == [], bloqueios
    e = next(y for y in contrato['entradas'] if y['tipo'] == 'texto' and y['layer_id'] == relato['layer_id'])
    assert e['linhas_do_da'] is True and 'largura_quebra' not in e
    rel = execucao.renderizar(job, disparo=humano.exigir('render'), formato='f1080x1080',
                              aceites=sorted({c['codigo'] for c in conf}))
    assert [x['linhas'] for x in rel['textos']['editados']] == [atex.LONGO.split('\n')]
    # a tinta do render cabe na caixa medida (tinta_fora_da_caixa nao reprovou) e nao encosta na borda
    st = next(s for s in rel['entradas'] if s['id'] == e['id'])
    assert st['toca_regiao'] == []
    tol = rd._tolerancia_tinta(e['caixa_validada'])
    assert st['tinta'] == pytest.approx(e['caixa_validada'], abs=tol), (st['tinta'], e['caixa_validada'])


def test_texto_que_passa_da_borda_vai_ao_render_cortado_na_borda(relato, tmp_path, monkeypatch):
    # 0.9.6 (aprovacao soberana; revisa a 196 neste ponto): o DA confirmou a familia vendo o texto na borda. A derivacao
    # registra, o contrato sai sem bloqueio com o registro do corte e o preparo do render segue (antes: recusa
    # texto_editado_passa_do_formato e motivo texto_passa_da_borda)
    job = arel.copia(relato, tmp_path)
    arel.gravar(job, arel.ALTO)
    d = arel.deriv(job, 'f970x250')
    x = arel.editado(d, relato['layer_id'])
    assert x['caixa_texto_editado'][3] > 250
    assert any(r['codigo'] == 'texto_editado_passa_da_borda' and r['medidas']['elemento'] == x['id'] and
               'base' in r['medidas']['lados'] for r in d['registros'])
    contrato, bloqueios, _c = rd.montar(job, 'f970x250')
    assert contrato is not None and bloqueios == [], bloqueios
    corte = next(r for r in contrato['registros'] if r['codigo'] == rd.CORTADO_PELO_DA)
    assert corte['medidas']['textos'][0]['lados'] == ['base']
    # o formato alto continua sem bloqueio
    assert rd.montar(job, 'f1080x1920')[1] == []

    class Tarefa:
        def parar(self):
            return False

        def progresso(self, *a):
            return None
    preparado = ato_render.ato_de_render(job).preparar({'formatos': ['f1080x1920', 'f970x250']}, Tarefa())
    assert [f['id'] for f in preparado['vista']['formatos']] == ['f1080x1920', 'f970x250']


def test_sem_a_medida_o_corte_na_borda_fica_registrado(relato, tmp_path, pessoa, monkeypatch):
    # a rede de seguranca: sem a medida do texto editado (o Chromium que nao mediu), a pagina e o formato inteiro e o
    # corte na borda e conferido depois de compor. 0.9.6 (aprovacao soberana): o texto editado na familia que o DA
    # confirmou nunca para o render; o corte fica registrado no render.json com os lados (antes: ErroRender
    # texto_editado_cortado). O texto do motivo continua para o render de antes que parou assim
    monkeypatch.setattr(medida_quebras, 'medir_editados', lambda *a, **k: {})
    job = arel.copia(relato, tmp_path)
    arel.gravar(job, arel.ALTO)
    d = arel.deriv(job, 'f970x250')
    assert 'caixa_texto_editado' not in arel.editado(d, relato['layer_id'])
    assert any(r['codigo'] == 'texto_editado_sem_medida' for r in d['registros'])
    contrato, bloqueios, conf = execucao.montar_contrato(job, 'f970x250')
    assert bloqueios == [], bloqueios
    rel = execucao.renderizar(job, disparo=humano.exigir('render'), formato='f970x250',
                              aceites=sorted({c['codigo'] for c in conf}))
    reg = next(r for r in rel['registros'] if r['codigo'] == 'texto_editado_cortado_registrado')
    assert 'base' in reg['medidas']['textos'][0]['cortada_na_regiao']
    r = {'pararam': {'f970x250': 'texto_editado_cortado'}, 'nomes': {'f970x250': '970x250'}}
    assert tarefas.texto_do_motivo('texto_editado_cortado', r).startswith(
        'O render do formato 970x250 parou porque um texto')


def test_tinta_do_texto_editado_na_borda_dentro_da_folga_nao_e_corte():
    # a caixa medida chega a borda do formato dentro de derivacao.enquadramento_tolerancia_px: a tela, a derivacao e o
    # preparo deixaram passar, e a tinta na ultima linha de pixel da pagina nao para o render
    W, H = 970, 250
    st = {'id': 'e01', 'tipo': 'texto', 'tinta': [12, 0, 514, 28], 'toca_regiao': ['topo']}
    for topo in (0.4, -0.5):
        e = {'id': 'e01', 'tipo': 'texto', 'layer_id': 2, 'regiao': [0, 0, 600, 60],
             'caixa_validada': [12.12, topo, 514.27, 27.71], 'texto_editado': True}
        assert rd.tinta_fora_da_caixa([e], [st], W, H) == [], topo
    # a caixa longe da borda e a tinta cortada nela: corte
    e = {'id': 'e01', 'tipo': 'texto', 'layer_id': 2, 'regiao': [0, 0, 600, 60],
         'caixa_validada': [12.12, 3.0, 514.27, 27.71], 'texto_editado': True}
    [x] = rd.tinta_fora_da_caixa([e], [st], W, H)
    assert x['cortada_na_regiao'] == ['topo']
    # sem a medida (a caixa e o formato inteiro), toda tinta na borda e corte
    sem = dict(e, caixa_validada=[0, 0, W, H], regiao=[0, 0, W, H])
    [x] = rd.tinta_fora_da_caixa([sem], [st], W, H)
    assert x['cortada_na_regiao'] == ['topo']


def test_motivo_da_tinta_fora_so_diz_borda_quando_ha_corte():
    corte = {'layer_id': 2, 'excesso_px': 0.4, 'tolerancia_px': 25.0, 'cortada_na_regiao': ['topo']}
    excesso = {'layer_id': 2, 'excesso_px': 40.0, 'tolerancia_px': 25.0, 'cortada_na_regiao': []}
    assert execucao.motivo_da_tinta_fora([], {2}) is None
    assert execucao.motivo_da_tinta_fora([corte], {2}) == 'texto_editado_cortado'
    # a medida e o render divergem dentro do formato: o texto nao passou da borda
    assert execucao.motivo_da_tinta_fora([excesso], {2}) == 'tinta_fora_da_caixa_validada'
    assert execucao.motivo_da_tinta_fora([corte], {3}) == 'tinta_fora_da_caixa_validada'


@pytest.mark.parametrize('folga', [-0.4, 0.5])
def test_texto_editado_na_borda_dentro_da_folga_renderiza(relato, tmp_path, pessoa, folga):
    # o 970x250 do relato: o titulo editado numa linha so, levado ate a borda de cima (topo da caixa em -folga). O
    # preparo e a tela deixam passar, e o render tambem (antes parava com texto_editado_cortado)
    from vapt.derivacao import proposta as mp
    uma = 'HAX O HOAXAV H HOXAV'
    job = arel.copia(relato, tmp_path)
    arel.gravar(job, uma)
    c = arel.editado(arel.deriv(job, 'f970x250'), relato['layer_id'])['caixa_texto_editado']
    arel.gravar(job, uma, dy=(-folga - c[1]) / 250.0)  # numero-neutro: a altura do formato
    d = arel.deriv(job, 'f970x250')
    c2 = arel.editado(d, relato['layer_id'])['caixa_texto_editado']
    assert d['situacao'] == 'derivado'
    assert c2[1] == pytest.approx(-folga, abs=0.3), c2
    assert not mp.lados_fora(c2, 970, 250, 1.0)  # numero-neutro: o formato e a folga de 1 px
    contrato, bloqueios, conf = execucao.montar_contrato(job, 'f970x250')
    assert bloqueios == [], bloqueios
    rel = execucao.renderizar(job, disparo=humano.exigir('render'), formato='f970x250',
                              aceites=sorted({k['codigo'] for k in conf}))
    assert [x['linhas'] for x in rel['textos']['editados']] == [[uma]]


def test_texto_que_passa_da_borda_renderiza_cortado_com_registro(relato, tmp_path, pessoa):
    job = arel.copia(relato, tmp_path)
    arel.gravar(job, arel.ALTO)
    d = arel.deriv(job, 'f970x250')
    assert d['situacao'] == 'derivado'
    aviso = next(r for r in d['registros'] if r['codigo'] == proposta.CODIGO_APROVADO_COM_AVISO)
    assert aviso['medidas']['texto_na_borda'][0]['lados'] == ['base']
    contrato, bloqueios, conf = execucao.montar_contrato(job, 'f970x250')
    assert bloqueios == [] and contrato is not None, bloqueios
    assert any(r['codigo'] == rd.CORTADO_PELO_DA for r in contrato['registros'])
    rel = execucao.renderizar(job, disparo=pessoa.exigir('render'), formato='f970x250',
                              aceites=sorted({c['codigo'] for c in conf}))
    assert any(r['codigo'] == rd.CORTADO_PELO_DA for r in rel['registros'])
    linha = next(x for x in te.painel_dos_formatos(job)['formatos'] if x['id'] == 'f970x250')
    assert te.AVISO_TEXTO_CORTADO in linha['avisos_aceitos'], linha
