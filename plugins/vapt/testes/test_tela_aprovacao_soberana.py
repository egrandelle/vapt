# -*- coding: utf-8 -*-
"""A aprovacao do DA vale: a familia confirmada com sobreposicao ou com o texto na borda chega ao passo 5, e o membro
sem layout mantem "Pede ajuste"."""
import sys

import pytest

from apoio import leitura as alei
from apoio import lido as alid
from apoio import pagina as apag
from apoio import previa as apre
from apoio import relato as arel
from apoio import servidor as asrv
from vapt.derivacao import proposta
from vapt.render import derivado as rd
from vapt.tela import estado as te


def test_familia_confirmada_com_sobreposicao_fica_derivada_e_chega_ao_passo_5(tmp_path, monkeypatch):
    # o 800x600 do KV B (primeiro desenho do D6): o motor o devolve pela validacao obrigatoria, e a versao da galeria
    # escolhida pelo DA tem "Pede ajuste" (distancia e a validacao do motor que reprova)
    j = apre.job(tmp_path, monkeypatch, 'b', apre.CAIXAS_B_PRIMEIRO)
    conteudo = te.montar(j['job'])
    gid = alei.familia_de(conteudo, 'p800')
    escolhida = apre.escolhida_com_aviso(conteudo, gid)
    assert escolhida is not None
    conteudo = te.montar(j['job'])
    gravadas = apre.salvar(j, conteudo, escolhida)
    d = gravadas['p800']
    assert d['situacao'] == 'derivado' and d['devolucao'] is None, d.get('devolucao')
    aviso = next(r for r in d['registros'] if r['codigo'] == proposta.CODIGO_APROVADO_COM_AVISO)
    assert aviso['medidas']['validacoes'] and aviso['medidas']['falhas']
    # o passo 5: "Layout pronto", com o aviso aceito; nunca "Sem layout"
    linha = next(x for x in te.painel_dos_formatos(j['job'])['formatos'] if x['id'] == 'p800')
    assert linha['situacao'] == 'derivado' and linha['rotulo'] == 'Layout pronto', linha
    assert linha['avisos_aceitos'] and not any(x in ' '.join(linha['avisos_aceitos']) for x in alid.PROIBIDOS), linha
    # o render monta o contrato sem bloqueio, e as outras familias seguem
    for fid in gravadas:
        assert rd.montar(j['job'], fid)[1] == [], fid


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_pagina_deixa_confirmar_com_o_texto_na_borda_e_a_marca_vira_aprovado_por_voce(relato, tmp_path):
    vista = {}

    def corpo(pg, job, gid, titulo, _logo):
        apag.focar(pg, titulo)
        pg.keyboard.press('Enter')
        pg.evaluate('() => document.getElementById("ed-texto").click()')
        pg.fill('#ed-campo-texto', arel.ALTO)
        pg.evaluate('() => document.getElementById("ed-texto-aplicar").click()')
        apag.esperar(pg, '() => document.getElementById("editor-texto").hidden ? "1" : ""')
        apag.esperar_salvo(pg)
        apag.esperar(pg, '() => document.getElementById("texto-borda").hidden ? "" : "1"')
        vista['antes'] = pg.evaluate('''() => ({
            faixa: document.getElementById("texto-borda-texto").textContent,
            confirmar: document.getElementById("confirmar-familia").disabled,
            resumo: document.getElementById("resumo-edicao").textContent,
            marcas: Array.from(document.querySelectorAll('#membros-lista .membro[data-formato="f970x250"] .marca-aviso'))
              .map(s => [s.textContent, s.className])})''')
        pg.evaluate('() => document.getElementById("confirmar-familia").click()')
        apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
        pg.evaluate('''() => Array.from(document.querySelectorAll("#confirmacao button"))
            .find(b => b.textContent === "Confirmar").click()''')
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')
        apag.esperar(pg,
                     '''() => document.querySelector('#membros-lista .membro[data-formato="f970x250"] .marca-aviso.aceito')
            ? "1" : ""''')
        vista['depois'] = pg.evaluate('''() => ({
            marcas: Array.from(document.querySelectorAll('#membros-lista .membro[data-formato="f970x250"] .marca-aviso'))
              .map(s => [s.textContent, s.className]),
            faixa: document.getElementById("texto-borda-texto").textContent})''')
        vista['gravada'] = alei.rascunho_gravado(job)['familias'][gid]

    arel.na_tela_do_relato(relato, tmp_path, corpo, formato='f970x250')
    antes, depois = vista['antes'], vista['depois']
    assert antes['confirmar'] is False, antes
    assert 'Você pode confirmar assim' in antes['faixa'] and 'Você pode confirmar assim' in antes['resumo'], antes
    assert any('forte' in c for _t, c in antes['marcas']), antes
    assert vista['gravada']['confirmada'] is True
    assert depois['marcas'] and all('aceito' in c and 'forte' not in c for _t, c in depois['marcas']), depois
    assert any(t == 'Aprovado por você' for t, _c in depois['marcas']), depois
    for texto in (antes['faixa'], antes['resumo'], depois['faixa']):
        assert not any(x in texto for x in alid.PROIBIDOS), texto


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_pagina_mantem_pede_ajuste_no_membro_sem_layout_da_familia(tmp_path, monkeypatch):
    # o membro que a previa traz devolvido (a quebra sem medida tira a galeria dele) nunca vira "Aprovado por você":
    # a confirmacao da familia nao monta o layout dele, e o resumo diz qual arquivo fica sem layout
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.derivacao import medida_quebras
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    from sinteticos import kv_a_b as kv
    monkeypatch.setattr(kv, 'FORMATOS', [('h1', 2048, 720), ('v1', 400, 800), ('v2', 440, 800)])

    def nao_mede(*_a, **_k):
        raise navegador.ErroNavegador('chromium que nao mede, simulado')
    medida_quebras.limpar_cache()
    monkeypatch.setattr(medida_quebras, '_conferir', nao_mede)
    try:
        j = kv.criar_job(tmp_path, 'a')
        conteudo = te.montar(j['job'])
        gid = alei.familia_de(conteudo, 'v1')
        versao = conteudo['familias'][gid]['versoes'][0]
        quebras = [apre.quebra(j['ids'])]
        r = conteudo['editar']({'familia': gid, 'versao': versao, 'edicoes': [], 'quebras': quebras},
                               'fixture_de_teste')
        devolvidos = sorted(m['formato'] for m in r['membros'] if m['situacao'] == 'devolvido')
        assert devolvidos, [(m['formato'], m['situacao']) for m in r['membros']]
        # o rascunho com a quebra da familia, como o DA o deixou
        s = ts.ServidorTela(conteudo, pasta=j['job'], modo_teste=True,
                            atos=ta.atos_do_job(j['job'], conteudo=conteudo)).iniciar()
        try:
            biscoito = asrv.entrar(s)
            familias = {gid: {'versao': versao, 'confirmada': False, 'edicoes': [], 'quebras': quebras}}
            corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias},
                         **kv.passo_2(j['funcoes']))
            assert asrv.escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
        finally:
            s.parar()
        navegador.apontar_playwright()
        marca = '#membros-lista .membro[data-formato="%s"] .marca-aviso' % devolvidos[0]
        with ts.ServidorTela(conteudo, pasta=j['job'], modo_teste=True,
                             atos=ta.atos_do_job(j['job'], conteudo=conteudo)) as srv, sync_playwright() as pw:
            nav, pg = apag.pagina_da_tela(pw, srv, 1600, 900)  # numero-neutro: janela do teste
            try:
                # 0.10.0 (decisao 199): a familia abre no arquivo de edicao; o membro sem layout fica na faixa
                ref = next(g['arquivo_de_edicao'] for o in conteudo['estado']['orientacoes'] for g in o['grupos']
                           if g['id'] == gid)
                apag.abrir(pg, conteudo['estado'], ref)
                apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
                apag.esperar(pg, '() => document.querySelector(\'%s\') ? "1" : ""' % marca)
                ler = '''s => ({marcas: Array.from(document.querySelectorAll(s)).map(x => [x.textContent, x.className]),
                    resumo: document.getElementById("resumo-edicao").textContent,
                    confirmar: document.getElementById("confirmar-familia").disabled})'''
                antes = pg.evaluate(ler, marca)
                # o membro sem layout nao desliga "Confirmar familia": os outros membros seguem
                assert antes['confirmar'] is False, antes
                pg.evaluate('() => document.getElementById("confirmar-familia").click()')
                apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
                pg.evaluate('''() => Array.from(document.querySelectorAll("#confirmacao button"))
                    .find(b => b.textContent === "Confirmar").click()''')
                apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')
                apag.esperar(pg, '''() => document.getElementById("confirmar-familia").textContent !==
                    "Confirmar família" ? "1" : ""''')
                depois = pg.evaluate(ler, marca)
            finally:
                nav.close()
    finally:
        medida_quebras.limpar_cache()
    assert any(t == 'Pede ajuste' and 'forte' in c for t, c in antes['marcas']), antes
    # revisao da 0.10.0: o resumo diz o arquivo pela medida, como o passo 5, e nunca pelo id interno
    nome = te.nomes_da_tela(conteudo)[devolvidos[0]]
    assert 'sem layout' in antes['resumo'] and nome in antes['resumo'], antes
    assert devolvidos[0] not in antes['resumo'], antes
    assert not any(x in antes['resumo'] for x in alid.PROIBIDOS), antes['resumo']
    assert all(t != 'Aprovado por você' and 'aceito' not in c for t, c in depois['marcas']), depois
    assert any('forte' in c for _t, c in depois['marcas']), depois
    assert 'sem layout' in depois['resumo'], depois
