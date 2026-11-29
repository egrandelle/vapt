# -*- coding: utf-8 -*-
"""A familia cuja versao escolhida saiu da galeria (decisoes-v1.md, n 216, 4: a 4a regular sai quando a versao a mais
entra). A nao confirmada perde a escolha e volta a 1a (a partida); antes (revisao 4 de 27/11), ela guardava o id que
saiu, a pagina o mandava no "Confirmar familia" e o servidor recusava sem motivo. O "Confirmar familia" grava o id de
onde a previa partiu (revisao 7: a galeria da previa leva as quebras do rascunho, e os cartoes as do briefing gravado),
e a janela cita esse id. A familia confirmada num job gravado antes da 0.19.4 pede a confirmacao de novo uma vez, mexida
ou nao (n 218, 7, que revisa a n 216, 5): os testes dela estao em test_confirmacao_da_galeria.
O job e o sintetico de test_tela_salvar; as versoes de mentira dos testes de unidade sao so nomes."""
import json

import pytest

import test_tela_servidor as tts
from vapt.briefing import salvar as bs
from vapt.derivacao import galeria as mg
from vapt.tela import atos as ta
from vapt.tela import edicao
from vapt.tela import estado as te
from vapt.tela import rascunho as tr

# a galeria de agora: a 4a regular (r4) saiu pelo teto de 4 quando a versao a mais entrou
GALERIA = ['r1', 'r1__centralizado', 'r2', 'r3']


def test_familia_nao_confirmada_perde_a_versao_que_saiu_da_galeria_e_volta_a_1a():
    """n 216 (4): a familia nao confirmada cuja versao saiu da galeria "perde a escolha e volta a 1a": a pagina a
    recebe com a partida (a 1a sem falha) e confirma sem clique na galeria. Sem a partida na galeria, ela vem sem
    versao (e a pagina pede um clique, como sem escolha); a versao que a galeria tem fica; sem a galeria (na espera
    do motor), a versao gravada fica. Nao grava. Antes, a nao confirmada vinha sempre sem versao e pedia o clique."""
    dados = {'familias': {'F': {'versao': 'r4', 'confirmada': False, 'edicoes': []},
                          'G': {'versao': 'r2', 'confirmada': False, 'edicoes': []},
                          'E': {'versao': 'r4', 'confirmada': False, 'edicoes': []},
                          'N': {'versao': 'r4', 'confirmada': False, 'edicoes': []}}}
    vista = tr.sem_confirmacao_velha(dados, {'F': ['a'], 'G': ['b'], 'E': ['c'], 'N': ['d']},
                                     versoes={'F': GALERIA, 'G': GALERIA, 'E': [], 'N': GALERIA},
                                     partidas={'F': 'r1', 'G': 'r1', 'E': 'r1', 'N': None})
    assert [vista['familias'][g]['versao'] for g in 'FGEN'] == ['r1', 'r2', 'r4', None]
    assert dados['familias']['F']['versao'] == 'r4'
    assert tr.versao_na_pagina(dados['familias']['F'], GALERIA, 'r1') == 'r1'
    assert tr.versao_na_pagina(dados['familias']['F'], GALERIA, 'r9') is None  # a partida que a galeria nao tem


def test_familia_com_a_copia_valendo_recebe_a_partida_no_lugar_da_versao_que_saiu():
    """Com a copia de outra familia valendo (decisao 215: o copiado_de e as caixas dele), a galeria fica travada e a
    versao gravada so e a partida da copia: a pagina recebe a partida (a 1a sem falha), e o "Salvar e seguir" confere
    a vista da pagina pela mesma regra. A confirmada (na galeria de agora, n 218, 7) guarda a dela; o copiado_de sem as
    caixas (a copia que ja saiu) volta a 1a como a familia sem copia (n 216, 4)."""
    caixa = {'elemento': 'el1', 'acao': 'caixa', 'caixa': [0.1, 0.1, 0.5, 0.5]}
    cop = {'familia': 'G', 'arquivo': 'g1', 'para': 'a', 's': 1.0, 'situacao': 'igual', 'em': 'x'}
    dados = {'familias': {'F': {'versao': 'r4', 'confirmada': False, 'edicoes': [caixa], 'copiado_de': cop},
                          'C': {'versao': 'r4', 'confirmada': True, 'edicoes': [caixa], 'copiado_de': cop,
                                'confirmacao': {'formatos': ['b'], 'galeria': mg.GALERIA_VERSAO}},
                          'S': {'versao': 'r4', 'confirmada': False, 'edicoes': [], 'copiado_de': cop}}}
    vista = tr.sem_confirmacao_velha(dados, {'F': ['a'], 'C': ['b'], 'S': ['c']},
                                     versoes={g: GALERIA for g in 'FCS'}, partidas={g: 'r1' for g in 'FCS'})
    assert [vista['familias'][g]['versao'] for g in 'FCS'] == ['r1', 'r4', 'r1']
    assert dados['familias']['F']['versao'] == 'r4'


def test_salvar_com_o_id_efetivo_fora_dos_cartoes_nao_derruba_a_confirmacao(monkeypatch):
    """O "Confirmar familia" grava o id de onde a previa partiu (versao_efetiva), que pode faltar nos cartoes da tela
    quando a quebra do rascunho muda a galeria da previa. No "Salvar e seguir", a previa vai sem versao (o id fora dos
    cartoes, que Editor.conferir recusaria) e so o hash do layout conta: com o hash igual, nada cai, de onde quer que a
    previa tenha partido, e nao ha versao_que_a_familia_nao_tem."""
    from vapt.tela import estado as mod_estado
    conf = {'origem': 'da', 'meio': 'tela', 'formatos': ['alto'], 'pecas': 'P', 'arquivo_de_edicao': 'alto',
            'layouts': {'alto': 'h'}}
    dados = {'familias': {'F': {'versao': 'q1', 'confirmada': True, 'edicoes': [], 'confirmacao': conf}}}
    monkeypatch.setattr(mod_estado, 'formatos_sem_medida', lambda p: [])
    monkeypatch.setattr(bs, '_rascunho', lambda p: (dados, False))
    monkeypatch.setattr(bs, '_modo', lambda p, o: 'c')
    monkeypatch.setattr(bs, 'montar', lambda *a, **k: (_ for _ in ()).throw(KeyError('so as familias')))
    monkeypatch.setattr(tr, 'confirmada_para', lambda *a, **k: True)
    monkeypatch.setattr(edicao, 'hash_dos_layouts', lambda r: {'alto': 'h'})
    conteudo = {'familias': {'F': {'formatos': ['alto'], 'versoes': list(GALERIA), 'pecas': 'P'}},
                'editar': lambda *a: None}
    pedidas = []
    for efetiva, cai in (('q1', False), ('r1', False)):
        monkeypatch.setattr(edicao, 'previa_gravada',
                            lambda _e, _g, f, efetiva=efetiva: pedidas.append(f['versao']) or
                            {'recusas': [], 'versao_efetiva': efetiva})
        pend = [p for p in bs.pendencias('x', conteudo, origem='da') if p.get('familia') == 'F']
        assert bool([p for p in pend if p['codigo'] == 'layout_diferente_do_confirmado']) is cai, (efetiva, pend)
        assert not [p for p in pend if p['codigo'] == 'versao_que_a_familia_nao_tem'], pend
    assert pedidas == [None, None]  # o id fora dos cartoes nao vai a previa (Editor.conferir o recusa)


@pytest.mark.parametrize('qual', ['b'])
def test_cartao_que_a_quebra_do_rascunho_tira_da_previa_fica_confirmado_no_derivar(tmp_path, monkeypatch, qual):
    """n 216 (4): os cartoes da tela saem da galeria com as quebras do briefing gravado, e a previa, da galeria com as
    do rascunho. O DA aprova uma quebra e clica num cartao que essa galeria nao tem: a previa parte da 1a dela, e o DA
    confirma esse layout. O "Confirmar familia" grava o id de onde a previa partiu, e o "Salvar e seguir" grava a
    derivacao confirmada, com o layout da previa; a tela reaberta diz "Salvo". Antes, a confirmacao gravava o cartao
    clicado, que a galeria da previa nao tem, e o "Salvar e seguir" seguinte recusava (versao_que_a_familia_nao_tem):
    o DA tinha de confirmar duas vezes sem layout nenhum ter mudado. KV B sintetico de kv_a_b, com a quebra do apoio
    no 3o caractere."""
    import test_tela_previa_igual_ao_salvar as tp
    from sinteticos import kv_a_b as kv
    monkeypatch.setattr(kv, 'FORMATOS', [('h1', 2048, 720), ('v1', 400, 800), ('v2', 440, 800)])  # numero-neutro: os formatos do caso
    monkeypatch.setattr(tp, 'QUEBRA_APOIO', 3)  # numero-neutro: a posicao da quebra do caso
    j = kv.criar_job(tmp_path, qual)
    conteudo = te.montar(j['job'])
    ed = conteudo['editar'].__self__
    q = tp._quebra(j['ids'])
    casos = 0
    for gid, fam in conteudo['familias'].items():
        if not fam['versoes']:
            continue
        ref = ed.arquivo_de_edicao(gid)
        viva = ed._viva(gid, [q], [], 'fixture_de_teste')
        cartoes = list((ed.brutos.get(ref) or {}))
        da_previa = list((viva['brutos'].get(ref) or {})) if viva else cartoes
        fora = [v for v in cartoes if v not in da_previa]
        if not fora:
            continue
        casos += 1
        r = conteudo['editar']({'familia': gid, 'versao': fora[0], 'edicoes': [], 'quebras': [q]}, 'fixture_de_teste')
        assert r['versao_efetiva'] in da_previa and r['versao_efetiva'] != fora[0], r['versao_efetiva']
        ds = tp._salvar(j, conteudo, tp._escolhas(conteudo, gid, fora[0], [q]))
        d = ds[ref]
        assert d['proposta']['confirmada'] is True and d['proposta']['versao'] == r['versao_efetiva'], d['proposta']
        tp._confere_igual(next(m for m in r['membros'] if m['formato'] == ref), d)
        assert te.montar(j['job'])['estado']['briefing']['salvo'] is True
        break
    assert casos


def _job_do_cartao_que_a_quebra_tira(tmp_path, monkeypatch):
    """O KV A sintetico de kv_a_b com a quebra do apoio no 3o caractere: a familia em pe tem um cartao que a galeria da
    previa, com essa quebra no rascunho, nao tem. Devolve (j, conteudo, gid, quebra, cartao, galeria da previa, cartoes
    da tela)."""
    import test_tela_previa_igual_ao_salvar as tp
    from sinteticos import kv_a_b as kv
    monkeypatch.setattr(kv, 'FORMATOS', [('h1', 2048, 720), ('v1', 400, 800), ('v2', 440, 800)])  # numero-neutro: os formatos do caso
    monkeypatch.setattr(tp, 'QUEBRA_APOIO', 3)  # numero-neutro: a posicao da quebra do caso
    monkeypatch.setitem(kv.CAIXAS, 'a', tp.CAIXAS_A_SEGUNDO)
    j = kv.criar_job(tmp_path, 'a')
    conteudo = te.montar(j['job'])
    ed = conteudo['editar'].__self__
    q = tp._quebra(j['ids'])
    for gid, fam in conteudo['familias'].items():
        if not fam['versoes']:
            continue
        ref = ed.arquivo_de_edicao(gid)
        cartoes = list(ed.brutos.get(ref) or {})
        viva = ed._viva(gid, [q], [], 'fixture_de_teste')
        da_previa = list(viva['brutos'].get(ref) or {}) if viva else cartoes
        fora = [v for v in cartoes if v not in da_previa]
        if fora:
            return j, conteudo, gid, q, fora[0], da_previa, cartoes
    raise AssertionError('nenhum cartao sai da previa com a quebra')


def _rascunho_com_a_quebra(s, j, conteudo, gid, q, versao):
    from sinteticos import kv_a_b as kv
    import test_tela_escrita as tte
    biscoito = tts._entrar(s)
    familias = {g: {'versao': None, 'confirmada': False, 'edicoes': [], 'quebras': []} for g in conteudo['familias']}
    familias[gid] = {'versao': versao, 'confirmada': False, 'edicoes': [], 'quebras': [q]}
    corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias}, **kv.passo_2(j['funcoes']))
    assert tte._escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
    return biscoito


def _ordens(conteudo, gid):
    return {v['id']: v['ordem'] for fid in conteudo['familias'][gid]['formatos']
            for v in ((conteudo['previas'].get(fid) or {}).get('galeria') or {}).get('variantes') or []}


def test_janela_do_cartao_que_a_quebra_tira_da_previa_cita_a_versao_que_a_confirmacao_grava(tmp_path, monkeypatch):
    """n 216 (4), revisao 8: o DA clica no cartao que a quebra do rascunho tira da previa. A previa parte de outra
    versao, e o "Confirmar familia" grava essa versao (revisao 7). A janela cita a mesma: o numero da versao que o
    rascunho grava, e nao o do cartao clicado. Antes, ela dizia "na versao 2" e o rascunho gravava a versao 1."""
    import test_tela_escrita as tte
    from vapt.tela import servidor as ts
    j, conteudo, gid, q, x, da_previa, _cartoes = _job_do_cartao_que_a_quebra_tira(tmp_path, monkeypatch)
    job = j['job']
    s = ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo)).iniciar()
    try:
        biscoito = _rascunho_com_a_quebra(s, j, conteudo, gid, q, x)
        codigo, p = tte._pedir_ato(s, biscoito, nome='familia',
                                   dados={'familia': gid, 'versao': x, 'edicoes': [], 'quebras': [q]})
        assert codigo == 200, p
        c2 = tte._escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                           cookie=biscoito)[0]
        assert c2 == 200
    finally:
        s.parar()
    f = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))['familias'][gid]
    assert f['confirmada'] is True and f['versao'] in da_previa and f['versao'] != x, f
    ordens = _ordens(conteudo, gid)
    assert ordens[x] != ordens.get(f['versao'])
    if ordens.get(f['versao']) is None:
        assert ' na versão ' not in p['texto'], p['texto']
    else:
        assert ' na versão %s' % ordens[f['versao']] in p['texto'], p['texto']
    assert ' na versão %s' % ordens[x] not in p['texto'], p['texto']


def test_clique_no_cartao_marcado_depois_de_confirmar_o_que_a_quebra_tira_nao_tira_a_confirmacao(tmp_path,
                                                                                                 monkeypatch):
    """n 216 (4), revisao 8, na pagina (Chromium sem janela): depois do "Confirmar familia" com o cartao que a quebra
    do rascunho tira da previa, o cartao marcado passa a ser o da versao gravada, como ao abrir a familia de novo. Um
    clique nele nao muda nada: a familia continua confirmada. Antes, o cartao clicado continuava marcado, e o clique
    nele gravava a versao clicada e tirava a confirmacao sem nada mudar no palco."""
    from playwright.sync_api import sync_playwright

    import test_tela_edicao as tted
    import test_tela_familia_0100 as tf
    import test_tela_familia_estavel as tfe
    import test_tela_palco as tp
    from vapt import plataforma
    from vapt.chromium import navegador
    from vapt.tela import servidor as ts
    if plataforma.obter().nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    j, conteudo, gid, q, x, _da_previa, _cartoes = _job_do_cartao_que_a_quebra_tira(tmp_path, monkeypatch)
    job = j['job']
    marcado = ('() => (document.querySelector("#variantes [role=tab][aria-selected=true]") || {dataset: {}})'
               '.dataset.variante || ""')
    # o rascunho com a quebra aprovada, gravado pelas rotas (a entrada vale uma vez: um servidor so para isto)
    s0 = ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo)).iniciar()
    try:
        _rascunho_com_a_quebra(s0, j, conteudo, gid, q, None)
    finally:
        s0.parar()
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav, pg = tf._pagina(pw, srv)
        try:
            tf._abrir_familia(pg, conteudo['estado'], gid)
            pg.evaluate('v => document.querySelector(\'#variantes [role=tab][data-variante="\' + v + \'"]\').click()',
                        x)
            tted._esperar_salvo(pg)
            assert pg.evaluate(marcado) == x
            tfe._confirmar_na_pagina(pg, '#confirmar-familia')
            f = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))['familias'][gid]
            assert f['confirmada'] is True and f['versao'] != x, f
            tp._esperar(pg, '() => document.getElementById("palco").dataset.pronto === "1" ? "1" : ""')
            fim = 60  # numero-neutro: tentativas, cerca de 30 s
            while pg.evaluate(marcado) != f['versao'] and fim:
                pg.wait_for_timeout(500)  # numero-neutro: ms entre as leituras
                fim -= 1
            assert pg.evaluate(marcado) == f['versao']
            pg.evaluate('() => document.querySelector("#variantes [role=tab][aria-selected=true]").click()')
            pg.wait_for_timeout(1500)  # numero-neutro: ms, mais que a espera do rascunho
            # o clique que grava espera a gravacao; o que nao grava nada nao muda a situacao do rascunho
            tp._esperar(pg, '() => ["pendente", "salvando"].indexOf(document.documentElement.dataset.rascunho) < 0 '
                            '&& document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            depois = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))['familias'][gid]
            assert depois['confirmada'] is True and depois['versao'] == f['versao'], depois
            assert pg.evaluate('() => document.getElementById("confirmar-familia").textContent') == \
                'Família confirmada'
        finally:
            nav.close()
