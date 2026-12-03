# -*- coding: utf-8 -*-
"""A confirmacao da familia leva a versao da galeria que a gerou (decisoes-v1.md, n 218, 7, que revisa a n 216, 5).

Toda familia confirmada num job gravado antes da 0.19.4 (a confirmacao sem a chave 'galeria') pede a confirmacao de
novo uma vez, mexida ou nao. O Vapt nao tenta descobrir quais layouts o motor mexeu: a confirmacao de outra versao da
galeria vale como nao confirmada na tela, no "Salvar e seguir", no "vapt derivar", na trava do render e no portao da
entrega. A tela nao ganha frase nova: o botao "Confirmar familia" e o rodape "Falta confirmar..." de sempre. Depois de
confirmar de novo, o salvar seletivo refaz so o que mudou de fato (galeria e em sao carimbo da confirmacao).

O teste-guarda da constante (test_galeria_dos_kvs_sinteticos_e_a_da_versao_de_agora) guarda o sha da galeria dos KVs
sinteticos para cada valor de GALERIA_VERSAO: a galeria que muda sem a constante subir o faz falhar.

O job e o sintetico de test_tela_salvar; os KVs da galeria sao os inventados dos testes da galeria."""
import hashlib
import json

import pytest

import test_derivacao_apoio as ap
import test_derivacao_galeria as tg
import test_tela_salvar as tsv
import test_tela_servidor as tts
from test_tela_salvar import job, modelo  # noqa: F401  (as fixtures do job sintetico)
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import galeria as mg
from vapt.derivacao import impressao as mi
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta as pr
from vapt.entrega import portao
from vapt.render import derivado
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import rascunho as tr

IDS = [fid for fid, _w, _h in tsv.FORMATOS]
CAMPOS_DA_VISTA = ('job_id', 'laudo_sha256', 'familias', 'funcoes', 'cobertas', 'design', 'design_camadas')


def _salvo(job, modelo):
    """O DA confirma todas as familias na tela e salva. Devolve as escolhas."""
    conteudo = te.montar(job)
    s = tsv._servidor(job, conteudo)
    try:
        biscoito = tts._entrar(s)
        escolhas = tsv._preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert tsv._salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    return escolhas


def _sem_a_galeria(conf):
    return {k: v for k, v in conf.items() if k != 'galeria'} if isinstance(conf, dict) else conf


def _de_antes(job):
    """O job como um Vapt de antes da 0.19.4 o deixa: a confirmacao sem a versao da galeria no rascunho, no briefing e
    na proposta das derivacoes gravadas. O resto dos arquivos fica igual."""
    arq = job / tr.ARQUIVO
    dados = json.loads(arq.read_text(encoding='utf-8'))
    for f in dados['familias'].values():
        if isinstance(f.get('confirmacao'), dict):
            f['confirmacao'] = _sem_a_galeria(f['confirmacao'])
    contratos.gravar(arq, dados, tr.ESQUEMA)
    b = mb.ler(job)
    for c in b['composicoes']:
        c['confirmacao'] = _sem_a_galeria(c['confirmacao'])
    contratos.gravar(job / mb.ARQUIVO, b, mb.ESQUEMA)
    for fid in IDS:
        arq = job / nd.PASTA / ('%s.json' % fid)
        if not arq.is_file():
            continue
        d = contratos.ler(arq, nd.ESQUEMA)
        if isinstance(d.get('proposta'), dict):
            d['proposta']['confirmacao'] = _sem_a_galeria(d['proposta']['confirmacao'])
        contratos.gravar(arq, d, nd.ESQUEMA)


def _vista_da_pagina(s):
    """O rascunho como a pagina o recebe (/api/rascunho), no formato que ela manda com o "Salvar e seguir"."""
    pag = json.loads(s._rascunho_lido()[0].decode('utf-8'))['rascunho']
    return {k: pag[k] for k in CAMPOS_DA_VISTA if k in pag}


def _codigos(falhas):
    return [x['codigo'] for x in falhas]


def _do_da(b):
    """O briefing b com a confirmacao de cada familia como a da janela do DA (o job sintetico confirma no modo de
    teste, que o portao recusa por si): so a versao da galeria decide no portao."""
    b = json.loads(json.dumps(b))
    for c in b['composicoes']:
        if isinstance(c.get('confirmacao'), dict):
            c['confirmacao'].update(origem=mb.ORIGEM_DA, meio='tela')
    return b


# ------------------------------------------------------------------ a escrita e a regra
def test_confirmar_familia_grava_a_versao_da_galeria_e_o_salvar_a_leva_ao_briefing_e_a_derivacao(job, modelo):
    _salvo(job, modelo)
    dados = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))
    assert {f['confirmacao']['galeria'] for f in dados['familias'].values() if f.get('confirmada')} == \
        {mg.GALERIA_VERSAO}
    assert {c['confirmacao']['galeria'] for c in mb.ler(job)['composicoes']} == {mg.GALERIA_VERSAO}
    propostas = [tsv._deriv(job, fid).get('proposta') for fid in IDS]
    assert propostas and all(p['confirmada'] and p['confirmacao']['galeria'] == mg.GALERIA_VERSAO
                             for p in propostas if p is not None), propostas


def test_confirmacao_sem_a_galeria_ou_de_outra_versao_nao_vale_na_tela():
    base = {'versao': 'r1', 'confirmada': True, 'edicoes': [],
            'confirmacao': {'origem': 'da', 'meio': 'tela', 'em': '2026-11-29T10:00:00', 'formatos': ['a']}}
    outra = dict(base, confirmacao=dict(base['confirmacao'], galeria='0.0.0'))
    agora = dict(base, confirmacao=dict(base['confirmacao'], galeria=mg.GALERIA_VERSAO))
    assert [tr.confirmada_para(f, ['a']) for f in (base, outra, agora)] == [False, False, True]
    assert not mg.confirmacao_da_galeria_de_agora(None) and not mg.confirmacao_da_galeria_de_agora({})
    vista = tr.sem_confirmacao_velha({'familias': {'B': base, 'O': outra, 'G': agora}},
                                     {'B': ['a'], 'O': ['a'], 'G': ['a']})
    assert {g: f['confirmada'] for g, f in vista['familias'].items()} == {'B': False, 'O': False, 'G': True}
    assert 'confirmacao' not in vista['familias']['B'] and 'confirmacao' not in vista['familias']['O']
    # a versao que saiu da galeria volta a partida tambem na confirmada de antes (n 216, 4)
    assert tr.versao_na_pagina(dict(base, versao='r4'), ['r1', 'r2'], 'r1') == 'r1'
    assert tr.versao_na_pagina(dict(agora, versao='r4'), ['r1', 'r2'], 'r1') == 'r4'


def test_a_versao_da_galeria_e_carimbo_da_confirmacao_na_impressao():
    """A versao da galeria nao muda o desenho: o layout ja entra pelas caixas. Ela fica fora da impressao e da trava do
    render, como a hora; o "Salvar e seguir" ainda ve a confirmacao nova (salvar._decisoes tira so a hora)."""
    p = {'familia': 'g', 'versao': 'r1', 'edicoes': 0, 'confirmada': True,
         'confirmacao': {'origem': 'da', 'meio': 'tela', 'em': 'x', 'galeria': mg.GALERIA_VERSAO}}
    assert mi.sem_carimbo(p) == mi.sem_carimbo(dict(p, confirmacao=_sem_a_galeria(p['confirmacao'])))


# ------------------------------------------------------------------ o job gravado antes da 0.19.4
def test_job_de_antes_vale_como_nao_confirmado_no_derivar_no_render_e_na_entrega(job, modelo):
    """Sem abrir a tela: a trava do render recusa a derivacao gravada (a de agora sai sem a confirmacao), o portao
    recusa a familia, e o "vapt derivar" grava a proposta sem a confirmacao, que o portao tambem recusa."""
    _salvo(job, modelo)
    _de_antes(job)
    b = mb.ler(job)
    comps = {fid: c for c in b['composicoes'] for fid in c['formatos']}
    for fid in IDS:
        assert 'familia_sem_confirmacao' in _codigos(portao.conferir_familia(job, _do_da(b), fid)), fid
        bloqueios = derivado.montar(job, fid)[1]
        assert 'derivacao_desatualizada' in _codigos(bloqueios), (fid, bloqueios)
    # a derivacao em memoria do briefing de antes: a proposta sem a confirmacao
    from vapt.derivacao import formatos as mf
    specs, arquivo_specs = mf.specs_do_job(job)
    r = nd.derivar_em_memoria(nd.preparar(job), specs=specs, arquivo_specs=arquivo_specs,
                              params=mf.parametros(job, b))
    for fid in IDS:
        p = r['formatos'][fid].get('proposta')
        assert p is not None and p['confirmada'] is False and p['confirmacao'] is None, (fid, p)
        assert comps[fid]['confirmada'] is True
    nd.derivar(job)
    for fid in IDS:
        assert tsv._deriv(job, fid)['proposta']['confirmada'] is False
        d = tsv._deriv(job, fid)
        if d.get('caminho') in ('galeria', 'familia'):
            assert 'proposta_sem_confirmacao' in _codigos(portao.conferir_familia(job, _do_da(mb.ler(job)), fid)), fid


def test_job_de_antes_sem_layout_no_passo_5_espera_a_decisao_em_familias(job, modelo):
    """O passo 5 do job de antes: o formato sem layout gravado da familia confirmada antes da 0.19.4 diz que espera
    uma decisao em Familias, como a familia sem confirmacao, e nao que a familia esta confirmada e o layout nao foi
    gravado (que manda clicar em Salvar e seguir de novo)."""
    _salvo(job, modelo)
    fid = IDS[0]
    (job / nd.PASTA / ('%s.json' % fid)).unlink()
    linha = next(x for x in te.painel_dos_formatos(job)['formatos'] if x['id'] == fid)
    # o caso: com a confirmacao de agora, o motivo e o da familia confirmada
    assert linha['situacao'] == 'sem_derivacao' and linha['motivo'] == te.SEM_LAYOUT_GRAVADO, linha
    _de_antes(job)
    linha = next(x for x in te.painel_dos_formatos(job)['formatos'] if x['id'] == fid)
    assert linha['situacao'] == 'sem_derivacao', linha
    assert linha['motivo'] == te.MOTIVOS_DO_PAINEL['sem_derivacao'], linha


def test_job_de_antes_pede_a_confirmacao_de_novo_e_o_salvar_nao_refaz_o_que_nao_mudou(job, modelo):
    """O DA abre a tela do job de antes, sem layout mexido pelo motor: o briefing nao esta salvo, toda familia pede a
    confirmacao com o item e o rodape de sempre (nem a frase da 0.10.0), a pagina a recebe sem a confirmacao, e o
    "Salvar e seguir" com a vista da pagina recusa com a frase de sempre, sem gravar nada. O DA confirma (um clique
    por familia) e salva: o briefing e o rascunho levam a galeria de agora, as derivacoes ficam com os mesmos shas (a
    versao da galeria e a hora sao carimbo), e o render e a entrega seguem."""
    _salvo(job, modelo)
    _de_antes(job)
    shas = tsv._shas_da_derivacao(job)
    rascunho_antes = (job / tr.ARQUIVO).read_bytes()
    c2 = te.montar(job)
    fams = sorted(c2['familias'])
    assert len(fams) > 1
    assert c2['estado']['briefing']['salvo'] is False
    pedem = [x for x in c2['estado']['faltam'] if x['texto'] == te.FAMILIA_SEM_CONFIRMACAO]
    assert len(pedem) == len(fams), c2['estado']['faltam']
    assert te.RECONFIRMAR_0100 not in json.dumps(c2, ensure_ascii=False, default=str)
    s2 = tsv._servidor(job, c2)
    try:
        biscoito = tts._entrar(s2)
        vista = _vista_da_pagina(s2)
        assert {g: vista['familias'][g]['confirmada'] for g in fams} == {g: False for g in fams}
        r = ta.atos_do_job(job, conteudo=c2)['salvar'].validar({'rascunho': vista})
        assert getattr(r, 'motivo', None) == 'Falta confirmar %d famílias para salvar.' % len(fams), r
        assert (job / tr.ARQUIVO).read_bytes() == rascunho_antes and tsv._shas_da_derivacao(job) == shas
        for g in fams:
            f = vista['familias'][g]
            assert tsv._ato(s2, biscoito, 'familia', {'familia': g, 'versao': f['versao'],
                                                       'edicoes': f['edicoes']})[1] == 200, g
        assert tsv._salvar(s2, biscoito, job)[1] == 200
    finally:
        s2.parar()
    assert {c['confirmacao']['galeria'] for c in mb.ler(job)['composicoes']} == {mg.GALERIA_VERSAO}
    assert tsv._shas_da_derivacao(job) == shas
    assert te.montar(job)['estado']['briefing']['salvo'] is True
    b = _do_da(mb.ler(job))
    for fid in IDS:
        assert portao.conferir_familia(job, b, fid) == [], fid
        assert derivado.montar(job, fid)[1] == [], fid


def test_job_de_antes_com_a_galeria_movida_confirma_o_layout_novo(job, modelo):
    """O mesmo job de antes, agora com o motor movendo os blocos da versao escolhida da familia vertical: a confirmacao
    de novo e do layout que a tela mostra agora, o "Salvar e seguir" refaz os arquivos dessa familia (so eles), e a
    tela diz "Salvo"."""
    escolhas = _salvo(job, modelo)
    _de_antes(job)
    gv = tsv._familia_de(te.montar(job), 'v1')
    shas = tsv._shas_da_derivacao(job)
    with pytest.MonkeyPatch.context() as m:
        m.setattr(pr, 'galeria_dos_devolvidos', _galeria_movida(escolhas[gv]['versao']))
        c2 = te.montar(job)
        assert escolhas[gv]['versao'] in c2['familias'][gv]['versoes']
        assert c2['estado']['briefing']['salvo'] is False
        s2 = tsv._servidor(job, c2)
        try:
            biscoito = tts._entrar(s2)
            vista = _vista_da_pagina(s2)
            for g in sorted(c2['familias']):
                f = vista['familias'][g]
                assert tsv._ato(s2, biscoito, 'familia', {'familia': g, 'versao': f['versao'],
                                                           'edicoes': f['edicoes']})[1] == 200, g
            assert tsv._salvar(s2, biscoito, job)[1] == 200
        finally:
            s2.parar()
        depois = tsv._shas_da_derivacao(job)
        refeitos = sorted(fid for fid in IDS if depois[fid] != shas[fid])
        assert refeitos == sorted(c2['familias'][gv]['formatos']), refeitos
        assert tsv._deriv(job, tsv.REF_VERTICAL)['proposta']['confirmada'] is True
        assert te.montar(job)['estado']['briefing']['salvo'] is True


def _galeria_movida(escolhida):
    """galeria_dos_devolvidos com as caixas da versao escolhida 3 px adiante (o motor moveu os blocos dela)."""
    orig = pr.galeria_dos_devolvidos
    passo = 3.0  # numero-neutro: o deslocamento do caso, em px

    def movida(*a, **k):
        g, kv, sm = orig(*a, **k)
        novo = {}
        for fid, pares in g.items():
            lst = []
            for n, v in pares:
                if v['id'] == escolhida:
                    v = json.loads(json.dumps(v))
                    for e in v['elementos']:
                        cx = e.get('caixa')
                        if isinstance(cx, list) and len(cx) == 4:  # numero-neutro: x0, y0, x1, y1
                            e['caixa'] = [cx[0] + passo, cx[1], cx[2] + passo, cx[3]]
                lst.append((n, v))
            novo[fid] = lst
        return novo, kv, sm
    return movida


# ------------------------------------------------------------------ o teste-guarda de GALERIA_VERSAO
# o sha da galeria dos KVs sinteticos (_galeria_dos_sinteticos) com cada valor de GALERIA_VERSAO. A galeria que muda
# (ids, ordem ou caixas das versoes de algum KV) pede GALERIA_VERSAO nova e o sha dela aqui (n 218, 7)
SHAS_DA_GALERIA = {
    '0.19.4': '8c90d1c7a95a27e815872323d72fd83e21044e311e78ec9124b4c13e0a3e992b',
    '0.20.3': '02021c69bd6d5950ffe28f5bb7c22234fb706bf65fe9fd3aaec65d99300c116b',
}
ARREDONDA = 2  # numero-neutro: casas decimais da caixa, em px (0,01 px)
# os KVs inventados da guarda, copiados de test_galeria_versao_a_mais (o KV deitado com a chamada colada a base e o
# destaque ao lado dela; o KV em pe com o texto de centros quase iguais) e fixos aqui: mudar os testes da galeria nao
# muda a galeria que a guarda mede
CAMADAS_BASE = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                (4, 'texto', [120, 700, 300, 800], 100), (5, 'texto', [320, 720, 600, 780], 40),
                (6, 'texto', [120, 900, 560, 1030], 60), (7, 'pixel', [1500, 80, 1800, 200], None)]
FUNCOES_BASE = {1: 'fundo', 3: 'titulo', 4: 'destaque_numerico', 5: 'texto_de_apoio', 6: 'cta', 7: 'logo_principal'}
CAMADAS_CENTRO = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [400, 100, 680, 200], None),
                  (3, 'texto', [100, 300, 980, 700], 150), (4, 'texto', [150, 760, 946, 880], 44),
                  (5, 'texto', [296, 1620, 776, 1720], 50)]
FUNCOES_CENTRO = {1: 'fundo', 2: 'logo_principal', 3: 'titulo', 4: 'texto_de_apoio', 5: 'cta'}
# o KV em pe com o logo, o titulo, o apoio e a chamada acabando no mesmo x (980), de comecos diferentes (copiado de
# test_galeria_versao_a_mais): o logo que o KV alinhava ao fim do texto. No 1080 x 1920 e no 300 x 600, a versao
# centralizada entra na galeria com o logo no fim do titulo (n 225; antes, no eixo, n 218, 1)
CAMADAS_FIM = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [700, 100, 980, 200], None),
               (3, 'texto', [100, 300, 980, 700], 150), (4, 'texto', [300, 760, 980, 880], 44),
               (5, 'texto', [500, 1620, 980, 1720], 50)]
REGRAS = {'fundo': 'raiz_area', 'sujeito': 'altura', 'titulo': 'altura', 'texto_de_apoio': 'altura', 'cta': 'altura',
          'grafismo': 'altura', 'logo_principal': 'altura', 'texto_legal': 'altura', 'destaque_numerico': 'altura'}
ANCORAS = {'fundo': ('centro', 'meio'), 'titulo': ('esquerda', 'topo'), 'destaque_numerico': ('esquerda', 'meio'),
           'texto_de_apoio': ('esquerda', 'meio'), 'cta': ('esquerda', 'base'), 'logo_principal': ('direita', 'topo')}
# o KV deitado com o titulo, o destaque e a chamada de mesmo centro: no 1200 x 628, a versao com a chamada na base tem
# nota melhor na margem de antes, mas la a linha da base sai do centro do titulo, e ela fica no respiro (n 225); na
# familia com o 1280 x 720 tambem
CAMADAS_CENTRADAS = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [470, 140, 1450, 400], 120),
                     (5, 'texto', [700, 720, 980, 780], 40), (4, 'texto', [1040, 700, 1220, 800], 100),
                     (6, 'texto', [740, 900, 1180, 1030], 60), (7, 'pixel', [810, 20, 1110, 120], None)]
ANCORAS_CENTRADAS = dict(ANCORAS, titulo=('centro', 'topo'), destaque_numerico=('centro', 'meio'),
                         texto_de_apoio=('centro', 'meio'), cta=('centro', 'base'), logo_principal=('centro', 'topo'))
# o KV em pe com o texto a esquerda e a fileira de tres logos de parceiro lado a lado embaixo, sem alinhamento com texto
# nenhum, com a uniao no meio da caixa do conteudo (copiado de test_galeria_versao_a_mais, FILEIRAS['eixo']; o caso da
# revisao de 03/12): no 1080 x 1920, no 300 x 600 e na familia dos dois, a versao centralizada entra na galeria com a
# fileira junta no eixo (n 225, 2a leva de 03/12). Cada logo pelo proprio centro, a fileira virava escada; antes da
# 0.20.3, ia toda ao comeco do texto
CAMADAS_FILEIRA = [(1, 'pixel', [0, 0, 1080, 1920], None), (3, 'texto', [100, 200, 900, 600], 150),
                   (4, 'texto', [100, 660, 800, 780], 44), (5, 'texto', [100, 1400, 600, 1500], 50),
                   (21, 'pixel', [130, 1700, 250, 1800], None), (22, 'pixel', [560, 1700, 700, 1800], None),
                   (23, 'pixel', [820, 1700, 960, 1800], None)]
FUNCOES_FILEIRA = {1: 'fundo', 3: 'titulo', 4: 'texto_de_apoio', 5: 'cta', 21: 'logo_de_parceiro',
                   22: 'logo_de_parceiro', 23: 'logo_de_parceiro'}
REGRAS_FILEIRA = dict(REGRAS, logo_de_parceiro='altura')
ANCORAS_FILEIRA = dict(ANCORAS, logo_de_parceiro=('centro', 'base'))
# n 225 (2a e 3a leva de 03/12), os KVs em pe da versao centralizada no 1080 x 1920, copiados de
# test_galeria_versao_a_mais. O logo largo da metade do comeco, depois da chamada estreita, solto e comecando com a
# chamada: fica no eixo (o piso do lado do comeco; antes, ia ao comeco da chamada, ate 68 px na metade do fim)
CAMADAS_LOGO_LARGO_SOLTO = [(1, 'pixel', [0, 0, 1080, 1920], None), (3, 'texto', [100, 100, 980, 500], 150),
                            (4, 'texto', [100, 560, 900, 680], 44), (5, 'texto', [160, 1500, 420, 1600], 50),
                            (2, 'pixel', [130, 1700, 530, 1800], None)]
CAMADAS_LOGO_LARGO_NA_CHAMADA = [(1, 'pixel', [0, 0, 1080, 1920], None), (3, 'texto', [100, 100, 980, 500], 150),
                                 (4, 'texto', [100, 560, 900, 680], 44), (5, 'texto', [160, 1500, 420, 1600], 50),
                                 (2, 'pixel', [160, 1700, 560, 1800], None)]
# o logo da metade do fim que acaba com o titulo e comeca com o apoio: vai ao comeco do apoio, o texto com que comecava
# (antes, ao comeco do titulo, o texto vizinho)
CAMADAS_LOGO_NO_COMECO_DO_APOIO = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [600, 100, 800, 200], None),
                                   (3, 'texto', [100, 300, 800, 700], 150), (4, 'texto', [600, 760, 980, 880], 44),
                                   (5, 'texto', [100, 1620, 500, 1720], 50)]
# a fileira de dois logos de parceiro, o grande centrado no titulo e o pequeno acabando com ele: o grande sai da
# fileira e fica no eixo, o pequeno acaba com o titulo (3a leva, item A; com a fileira mandando sempre, o grande ia ao
# fim do titulo, 284,1 px do eixo)
CAMADAS_FILEIRA_COM_CENTRADO = [(1, 'pixel', [0, 0, 1080, 1920], None), (3, 'texto', [100, 200, 980, 600], 150),
                                (4, 'texto', [300, 660, 800, 780], 44), (5, 'texto', [100, 1400, 600, 1500], 50),
                                (21, 'pixel', [390, 1700, 690, 1800], None),
                                (22, 'pixel', [900, 1700, 980, 1780], None)]
# o KV deitado com o titulo, o destaque e a chamada acabando juntos a direita (copiado de test_galeria_versao_a_mais),
# no 300 x 250 sozinho e na familia com o 1080 x 1080, nas duas ordens: a versao com a chamada na base segue a linha da
# base com a mesma divisao nas duas margens (3a leva, item B), tambem com a estrutura de outro membro na familia, e,
# com a linha fora nas duas margens, fica na de menor desvio (2a leva, item 4; antes, no respiro)
CAMADAS_A_DIREITA = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [820, 120, 1800, 380], 120),
                     (5, 'texto', [1320, 720, 1600, 780], 40), (4, 'texto', [1620, 700, 1800, 800], 100),
                     (6, 'texto', [1360, 900, 1800, 1030], 60), (7, 'pixel', [120, 80, 420, 200], None)]
ANCORAS_A_DIREITA = dict(ANCORAS, titulo=('direita', 'topo'), destaque_numerico=('direita', 'meio'),
                         texto_de_apoio=('direita', 'meio'), cta=('direita', 'base'),
                         logo_principal=('esquerda', 'topo'))


def _laudo(largura, altura, camadas):
    return ap.laudo(largura, altura, [ap.camada(lid, tipo, c, corpo=corpo) for lid, tipo, c, corpo in camadas])


def _resumo(vs):
    return [[v['id'], v.get('ordem'), [[e.get('id'), [round(float(x), ARREDONDA) for x in e['caixa']]
                                        if isinstance(e.get('caixa'), list) else None]
                                       for e in v['elementos']]] for v in vs]


def _galeria_dos_sinteticos():
    """As galerias que a tela mostra antes de o DA editar, nos KVs inventados dos testes da galeria: de cada formato
    sozinho (galeria.variantes) e da familia com dois formatos em pe (proposta.galeria_da_familia, que usa
    variante_para_grupo). Entre eles, o KV em pe com o logo alinhado ao fim do texto (CAMADAS_FIM). E o KV deitado de
    mesmo centro, no 1200 x 628 sozinho e na familia com o 1280 x 720. E o KV em pe com a fileira de logos de
    parceiro (CAMADAS_FILEIRA), no 1080 x 1920 e no 300 x 600 sozinhos e na familia dos dois. E os KVs em pe do logo
    largo da metade do comeco, do logo que comeca com o apoio e da fileira com um logo centrado no titulo, no 1080 x
    1920. E o KV deitado alinhado a direita (CAMADAS_A_DIREITA), no 300 x 250 sozinho e na familia com o 1080 x 1080,
    nas duas ordens (o primeiro formato da a lista das versoes)."""
    kw = {'specs': {}, 'arquivo_specs': None, 'params': None}
    saida = []
    laudo, funcoes = tg._kv_horizontal()
    casos = [('horizontal', laudo, funcoes, None),
             ('base', _laudo(1920, 1080, CAMADAS_BASE), FUNCOES_BASE, REGRAS),
             ('centro', _laudo(1080, 1920, CAMADAS_CENTRO), FUNCOES_CENTRO, REGRAS),
             ('fim', _laudo(1080, 1920, CAMADAS_FIM), FUNCOES_CENTRO, REGRAS)]
    formatos = [('alto', 1080, 1920), ('alto2', 300, 600), ('largo', 970, 250), ('quadrado', 1080, 1080)]
    for nome, laudo, funcoes, regras in casos:
        b = ap.briefing(funcoes=funcoes, regras=regras, ancoras=None if regras is None else ANCORAS,
                        formatos=[ap.formato(i, w, h) for i, w, h in formatos])
        ctx = nd.contexto(laudo, b)
        r = nd.derivar_em_memoria(ctx, specs={})
        fs = {f['id']: f for f in b['formatos']}
        for fid in ('alto', 'largo', 'quadrado'):
            saida.append([nome, fid, _resumo(mg.variantes(ctx, r['kv'], fs[fid], **kw))])
        fam = pr.galeria_da_familia(ctx, r['kv'], [fs['alto'], fs['alto2']], **kw)
        saida.append([nome, 'familia', {fid: [[n, _resumo([v])[0]] for n, v in pares]
                                        for fid, pares in sorted(fam.items())}])
    b = ap.briefing(funcoes=FUNCOES_BASE, regras=REGRAS, ancoras=ANCORAS_CENTRADAS,
                    formatos=[ap.formato(i, w, h) for i, w, h in [('deitado', 1200, 628), ('deitado2', 1280, 720)]])
    ctx = nd.contexto(_laudo(1920, 1080, CAMADAS_CENTRADAS), b)
    r = nd.derivar_em_memoria(ctx, specs={})
    fs = {f['id']: f for f in b['formatos']}
    saida.append(['centradas', 'deitado', _resumo(mg.variantes(ctx, r['kv'], fs['deitado'], **kw))])
    fam = pr.galeria_da_familia(ctx, r['kv'], [fs['deitado'], fs['deitado2']], **kw)
    saida.append(['centradas', 'familia', {fid: [[n, _resumo([v])[0]] for n, v in pares]
                                           for fid, pares in sorted(fam.items())}])
    b = ap.briefing(funcoes=FUNCOES_FILEIRA, regras=REGRAS_FILEIRA, ancoras=ANCORAS_FILEIRA,
                    formatos=[ap.formato(i, w, h) for i, w, h in [('alto', 1080, 1920), ('alto2', 300, 600)]])
    ctx = nd.contexto(_laudo(1080, 1920, CAMADAS_FILEIRA), b)
    r = nd.derivar_em_memoria(ctx, specs={})
    fs = {f['id']: f for f in b['formatos']}
    for fid in ('alto', 'alto2'):
        saida.append(['fileira', fid, _resumo(mg.variantes(ctx, r['kv'], fs[fid], **kw))])
    fam = pr.galeria_da_familia(ctx, r['kv'], [fs['alto'], fs['alto2']], **kw)
    saida.append(['fileira', 'familia', {fid: [[n, _resumo([v])[0]] for n, v in pares]
                                         for fid, pares in sorted(fam.items())}])
    for nome, camadas, funcoes, regras, ancoras in [
            ('largo_solto', CAMADAS_LOGO_LARGO_SOLTO, FUNCOES_CENTRO, REGRAS, ANCORAS),
            ('largo_na_chamada', CAMADAS_LOGO_LARGO_NA_CHAMADA, FUNCOES_CENTRO, REGRAS, ANCORAS),
            ('comeco_do_apoio', CAMADAS_LOGO_NO_COMECO_DO_APOIO, FUNCOES_CENTRO, REGRAS, ANCORAS),
            ('fileira_com_centrado', CAMADAS_FILEIRA_COM_CENTRADO, FUNCOES_FILEIRA, REGRAS_FILEIRA, ANCORAS_FILEIRA)]:
        b = ap.briefing(funcoes=funcoes, regras=regras, ancoras=ancoras, formatos=[ap.formato('alto', 1080, 1920)])
        ctx = nd.contexto(_laudo(1080, 1920, camadas), b)
        r = nd.derivar_em_memoria(ctx, specs={})
        saida.append([nome, 'alto', _resumo(mg.variantes(ctx, r['kv'], b['formatos'][0], **kw))])
    b = ap.briefing(funcoes=FUNCOES_BASE, regras=REGRAS, ancoras=ANCORAS_A_DIREITA,
                    formatos=[ap.formato(i, w, h) for i, w, h in [('medio', 300, 250), ('quadrado', 1080, 1080)]])
    ctx = nd.contexto(_laudo(1920, 1080, CAMADAS_A_DIREITA), b)
    r = nd.derivar_em_memoria(ctx, specs={})
    fs = {f['id']: f for f in b['formatos']}
    saida.append(['a_direita', 'medio', _resumo(mg.variantes(ctx, r['kv'], fs['medio'], **kw))])
    for ordem in (['medio', 'quadrado'], ['quadrado', 'medio']):
        fam = pr.galeria_da_familia(ctx, r['kv'], [fs[fid] for fid in ordem], **kw)
        saida.append(['a_direita', 'familia_' + ordem[0], {fid: [[n, _resumo([v])[0]] for n, v in pares]
                                                            for fid, pares in sorted(fam.items())}])
    return hashlib.sha256(json.dumps(saida, sort_keys=True).encode('utf-8')).hexdigest()


def test_galeria_dos_kvs_sinteticos_e_a_da_versao_de_agora():
    sha = _galeria_dos_sinteticos()
    assert mg.GALERIA_VERSAO in SHAS_DA_GALERIA, 'a versao da galeria sem o sha dela aqui: %s' % sha
    assert SHAS_DA_GALERIA[mg.GALERIA_VERSAO] == sha, (
        'a galeria mudou (sha novo %s). Se a versao %s do plugin ja saiu, suba GALERIA_VERSAO e ponha o sha novo '
        'nela; se ainda nao saiu, troque so o sha dela aqui' % (sha, mg.GALERIA_VERSAO))
