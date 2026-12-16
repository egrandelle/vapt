# -*- coding: utf-8 -*-
"""A caixa do texto editado segue as linhas do DA: texto de ponto e de paragrafo, a medida com cache e a previa no
970x250."""
import pytest

from apoio import relato as arel
from apoio import texto_editado as atex
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import medida_quebras
from vapt.derivacao import proposta
from vapt.derivacao import quebras as mq
from vapt.tela import estado as te


TINTA = {'esq': 1.0, 'dir': 41.0, 'sobe': 7.0, 'desce': 2.0}
FACES = {'X': {'metricas': {'ascender': 800, 'unidades_por_em': 1000}}}


W970, H970 = 970, 250  # numero-neutro: o formato do relato


def _previa_970(conteudo, edicoes):
    gid = next(g for g, f in conteudo['familias'].items() if 'f970x250' in f['formatos'])
    r = conteudo['editar']({'familia': gid, 'versao': None, 'edicoes': edicoes})
    return next(m for m in r['membros'] if m['formato'] == 'f970x250')


def _caixa(m, eid):
    return next(e['caixa'] for e in m['palco']['elementos'] if e['id'] == eid)


def test_caixa_do_editado_no_texto_de_ponto_soma_uma_entrelinha_por_linha():
    # texto de ponto: a ancora e a origem da matriz; duas linhas, entrelinha automatica 1,2 x 10 = 12
    c = mq.camada_do_editado(atex.camada(), ['AB', 'CD'])
    assert mq.caixa_do_editado(c, TINTA, {}) == pytest.approx([102.0, 36.0, 182.0, 78.0])
    # tres linhas, a do meio vazia (dois Enter): a base da ultima desce duas entrelinhas
    c3 = mq.camada_do_editado(atex.camada(), ['AB', '', 'CD'])
    assert mq.caixa_do_editado(c3, TINTA, {}) == pytest.approx([102.0, 36.0, 182.0, 102.0])
    # a matriz com escala leva a caixa ao documento
    c2 = mq.camada_do_editado(atex.camada(matriz=(1.0, 0.0, 0.0, 1.0, 0.0, 0.0)), ['AB'])
    assert mq.caixa_do_editado(c2, TINTA, {}) == pytest.approx([1.0, -7.0, 41.0, 2.0])


@pytest.mark.parametrize('just,x', [('LEFT', 10.0), ('CENTER', 60.0), ('RIGHT', 110.0)])
def test_caixa_do_editado_na_caixa_de_paragrafo_ancora_na_caixa(just, x):
    # caixa de paragrafo: a ancora e a borda ou o meio da caixa, e a primeira linha de base fica no topo mais a
    # ascendente (0,8 x 10 = 8), como o render (texto.desenho.origem_das_linhas)
    c = mq.camada_do_editado(atex.camada(just=just, paragrafo=True, matriz=(1.0, 0.0, 0.0, 1.0, 0.0, 0.0)), ['AB'])
    assert mq.caixa_do_editado(c, TINTA, FACES) == pytest.approx([x + 1.0, 1.0, x + 41.0, 10.0])


def test_linhas_editadas_sao_as_do_da_com_a_quebra_da_familia():
    assert mq.linhas_editadas('HAX O HOAXAV\r\nH HOXAV') == ['HAX O HOAXAV', 'H HOXAV']
    assert mq.linhas_editadas('HAX O\nHOAXAV', {'aprovadas': [], 'inseridas': [3]}) == ['HAX', 'O HOAXAV']
    assert mq.chave_editado(7, ['A']) != mq.chave_editado(7, ['B']) and mq.chave_editado(7, ['A']).startswith('ed:7:')


def test_medida_do_texto_editado_usa_o_cache(relato, tmp_path, monkeypatch):
    job = arel.copia(relato, tmp_path)
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    estado = contratos.ler(job / 'estado.json', 'estado/1')
    medida_quebras.limpar_cache()
    chamadas = []
    original = medida_quebras._conferir
    monkeypatch.setattr(medida_quebras, '_conferir', lambda *a, **k: chamadas.append(1) or original(*a, **k))
    pedido = [(relato['layer_id'], atex.LONGO.split('\n'))]
    um = medida_quebras.medir_editados(job, laudo, estado, pedido)
    dois = medida_quebras.medir_editados(job, laudo, estado, pedido)
    assert um == dois and len(chamadas) == 1
    [m] = um.values()
    assert m['linhas'] == 2 and len(m['caixa_doc']) == 4
    medida_quebras.medir_editados(job, laudo, estado, [(relato['layer_id'], ['HAX O'])])
    assert len(chamadas) == 2  # numero-neutro: o texto novo vai ao Chromium
    medida_quebras.limpar_cache()


def test_chave_da_medida_do_editado_fica_fora_da_chave_da_quebra():
    # a camada do KV com um trecho so e kerning None, e a camada sintetica do editado com as mesmas linhas: sem o
    # espaco, as chaves eram iguais e a medida de uma servia a outra
    c = atex.camada()
    c['texto']['runs'][0]['kerning'] = None
    faces = [('f1', 'a' * 64)]  # numero-neutro: sha de mentira
    sint = mq.camada_do_editado(c, ['AB', 'CD'])
    assert medida_quebras.chave_da_medida(sint, (), (), faces) == medida_quebras.chave_da_medida(c, [], [], faces)
    assert medida_quebras.chave_da_medida(sint, (), (), faces, espaco='editado') != \
        medida_quebras.chave_da_medida(c, [], [], faces)


def test_caixa_do_texto_editado_encolhe_com_as_linhas_do_da(relato, tmp_path):
    job = arel.copia(relato, tmp_path)
    conteudo = te.montar(job)
    gid = next(g for g, f in conteudo['familias'].items() if 'f970x250' in f['formatos'])
    el = arel.titulo(conteudo, gid)
    kv = _caixa(_previa_970(conteudo, []), el)
    duas = _previa_970(conteudo, [{'elemento': el, 'acao': 'texto', 'texto': 'HAX O\nHOAXAV'}])
    uma = _previa_970(conteudo, [{'elemento': el, 'acao': 'texto', 'texto': 'HAX O'}])
    c2, c1 = _caixa(duas, el), _caixa(uma, el)
    a_kv, a2, a1 = kv[3] - kv[1], c2[3] - c2[1], c1[3] - c1[1]
    # 4 linhas no KV, 2 e 1 do DA: a altura soma uma entrelinha por linha (decisao 196), em volta da ancora
    assert a2 < a_kv * 0.5 and a1 < a2 * 0.5, (a_kv, a2, a1)
    assert c2[1] == pytest.approx(c1[1], abs=1) and abs(c2[1] - kv[1]) < 2, (kv, c2, c1)
    # a escala do texto nao muda (a caixa de geometria continua dando a transformacao)
    esc = {m: next(e['escala'] for e in x['palco']['elementos'] if e['id'] == el)
           for m, x in (('kv', _previa_970(conteudo, [])), ('duas', duas))}
    assert esc['duas'] == pytest.approx(esc['kv'], rel=1e-4)
    assert not duas['falhas'] and not uma['falhas']


def test_texto_em_uma_linha_descido_nao_acusa_fora_do_formato_e_salva_derivado(relato, tmp_path):
    job = arel.copia(relato, tmp_path)
    conteudo = te.montar(job)
    gid = next(g for g, f in conteudo['familias'].items() if 'f970x250' in f['formatos'])
    el = arel.titulo(conteudo, gid)
    ed = [{'elemento': el, 'acao': 'texto', 'texto': 'HAX O'}, {'elemento': el, 'acao': 'mover', 'dx': 0.0, 'dy': 0.3}]
    m = _previa_970(conteudo, ed)
    # antes da 0.9.6: "O título sai do formato." e "A conferência do motor reprova esta versão." pela caixa de 4 linhas
    assert m['falhas'] == [] and m['validacoes_reprovadas'] == [], m['falhas']
    c = _caixa(m, el)
    assert c[3] < H970 and c[3] - c[1] < 40, c  # numero-neutro: uma linha em corpo de 970x250
    arel.gravar(job, 'HAX O', dy=0.3)
    d = arel.deriv(job, 'f970x250')
    x = arel.editado(d, relato['layer_id'])
    assert d['situacao'] == 'derivado'
    assert not [v for v in d['validacoes'] if v.get('resultado') == 'reprova'], d['validacoes']
    assert not any(r['codigo'] == proposta.CODIGO_APROVADO_COM_AVISO for r in d['registros'])
    # a caixa gravada e a das linhas do DA, a mesma da previa e a da tinta medida (caixa_texto_editado)
    assert x['caixa'] == pytest.approx(c, abs=0.05) and x['caixa'] == pytest.approx(x['caixa_texto_editado'], abs=0.05)


def test_alinhar_na_base_leva_a_ultima_linha_do_da_a_margem(relato, tmp_path):
    job = arel.copia(relato, tmp_path)
    conteudo = te.montar(job)
    gid = next(g for g, f in conteudo['familias'].items() if 'f970x250' in f['formatos'])
    el = arel.titulo(conteudo, gid)
    m = _previa_970(conteudo, [{'elemento': el, 'acao': 'texto', 'texto': 'HAX O\nHOAXAV'},
                               {'elemento': el, 'acao': 'alinhar', 'alvo': 'base', 'referencia': 'margem'}])
    assert _caixa(m, el)[3] == pytest.approx(m['quadro']['margem'][3], abs=0.05), (_caixa(m, el), m['quadro'])
    assert m['falhas'] == []
