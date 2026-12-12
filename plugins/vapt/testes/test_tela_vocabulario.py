# -*- coding: utf-8 -*-
"""0.25.0 (decisao 232): a tabela de vocabulario que a pagina le uma vez, na meta vapt-vocabulario.

Criterios cobertos aqui:
  - o servidor de teste serve '/' com a meta vapt-vocabulario, com e sem escrita; o content, desescapado e lido como
    JSON, e igual a vocabulario_da_pagina.da_pagina(); pedir a pagina nao conta pedido estatico a mais (o numero vai
    ao evento tela_fechada como pedidos_estatico) e nao ha rota nova;
  - da_pagina() bate com a foto da 0.24.0 (FOTO_0240, os textos, rotulos, listas e ordens que o tela.js tinha no
    commit 66b50ab), valor a valor e na mesma ordem; os 3 textos de atos.DICAS_DA_PAGINA tambem;
  - nenhum texto da tabela tem travessao, "nao e X, e Y", a palavra motor, composicao ou "volta ao DA";
  - a pagina com a meta vazia mostra o selo de erro e fica com pronto='erro', sem pedir o estado.
O contrato entre o tela.js e a tabela (os V.* citados, os codigos dos digitados, as acoes de edicao, a leitura da
meta) e varredura da fonte e mora em test_fonte_da_tela.py.
A foto fica escrita a mao (apoio/vocabulario.py) de proposito: comparar com a copia Python que agora deriva do
mesmo dono nunca falharia.
Tudo sintetico."""
import contextlib
import html
import json
import re
import time

import pytest

from apoio import job as ajob
from apoio import moldura as amol
from apoio import servidor as asrv
from apoio import vocabulario as avoc
from apoio import pagina as apag
from apoio.vocabulario import (FOTO_0240, META, TEXTO_DICA_SEM_FORMATOS, TEXTO_FAMILIA_SEM_SPEC,
                               TEXTO_FAMILIA_SEM_SPEC_DA_MESTRE)
from vapt.tela import atos as ta
from vapt.tela import estatico
from vapt.tela import servidor as ts
from vapt.tela import vocabulario_da_pagina as vp
from vapt.vocabulario import funcoes_de_camada as vf

META_VAZIA = '<meta name="vapt-vocabulario" content="">'
SELO_ERRO = 'A tela não conseguiu ler o estado do job.'

# ------------------------------------------------------------------ a foto da 0.24.0 (git show 66b50ab)
# o FUNCOES do tela.js, na ordem em que estava escrito
FUNCOES_DO_JS_0240 = {
    'fundo': 'fundo', 'imagem': 'imagem', 'sujeito': 'sujeito', 'veu_de_legibilidade': 'véu de legibilidade',
    'grafismo': 'grafismo', 'titulo': 'título', 'texto_de_apoio': 'texto de apoio', 'cta': 'CTA',
    'url_ou_contato': 'URL ou contato', 'texto_legal': 'texto legal', 'informacao_de_evento': 'informação de evento',
    'destaque_numerico': 'destaque numérico', 'icone_de_cta': 'ícone de CTA', 'logo_principal': 'logo principal',
    'assinatura_institucional': 'assinatura institucional', 'selo': 'selo', 'logo_de_parceiro': 'logo de parceiro',
    'ajuste_global': 'ajuste global', 'estrutura': 'estrutura', 'fora_da_peca': 'fora da peça',
    'indeterminado': 'indeterminado',
}
# os 3 textos que saem do tela.js (linhas 281, 282 e 289 da 0.24.0) e passam a viver em atos.DICAS_DA_PAGINA
DICAS_DA_PAGINA_0240 = (TEXTO_FAMILIA_SEM_SPEC, TEXTO_FAMILIA_SEM_SPEC_DA_MESTRE, TEXTO_DICA_SEM_FORMATOS)
# os objetos do tela.js que a pagina percorre ou mostra em ordem: a ordem das chaves tambem e a da foto
ORDEM_DAS_CHAVES = (('tipos_de_arquivo', 'na_tela'), ('marcas_da_galeria',), ('alinhamentos_do_texto',))


# ------------------------------------------------------------------ a meta na pagina
def test_pagina_do_servidor_so_de_leitura_leva_a_tabela_sem_pedido_estatico_a_mais():
    s = ts.ServidorTela(asrv.conteudo()).iniciar()
    try:
        antes = dict(s.contagem)
        assert avoc.meta_da_pagina(s) == avoc.tabela()
        depois = dict(s.contagem)
        assert depois['estatico'] == antes['estatico'] == 0
        assert {k for k in depois if depois[k] != antes[k]} == {'entrar', 'pagina'}
        assert (depois['entrar'], depois['pagina']) == (1, 1)
    finally:
        s.parar()


def test_pagina_do_servidor_com_escrita_leva_a_mesma_tabela(tmp_path):
    job = tmp_path / 'job'
    (job / 'laudo').mkdir(parents=True)
    (job / 'laudo' / 'laudo.json').write_text('{"laudo": "sintetico"}', encoding='utf-8')
    s = ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=True).iniciar()
    try:
        assert s.csrf
        antes = s.contagem['estatico']
        assert avoc.meta_da_pagina(s) == avoc.tabela()
        assert s.contagem['estatico'] == antes
    finally:
        s.parar()


def test_tabela_nao_tem_rota_e_o_tela_html_leva_a_meta_vazia():
    servidos = estatico.arquivos()
    assert not [r for r in servidos if 'vocabulario' in r]
    assert not [r for r in ts.ROTAS if 'vocabulario' in r]
    pagina = servidos['/'][0].decode('utf-8')
    assert pagina.count(META_VAZIA) == 1
    assert pagina.index('<meta name="dsd-csrf"') < pagina.index(META_VAZIA)
    # a meta pronta e ASCII, com o JSON escapado para atributo
    meta = vp.meta()
    assert isinstance(meta, bytes) and meta.decode('ascii').startswith('<meta name="vapt-vocabulario" content="')
    assert json.loads(html.unescape(META.search(meta.decode('ascii')).group(1))) == avoc.tabela()


# ------------------------------------------------------------------ a foto da 0.24.0
def test_tabela_bate_com_a_foto_da_0240_valor_a_valor_e_na_ordem():
    t = avoc.tabela()
    assert list(t) and set(t) == set(FOTO_0240), sorted(set(t) ^ set(FOTO_0240))
    for chave, foto in FOTO_0240.items():
        assert t[chave] == foto, chave
    for caminho in ORDEM_DAS_CHAVES:
        a, b = t, FOTO_0240
        for k in caminho:
            a, b = a[k], b[k]
        assert list(a.items()) == list(b.items()), caminho
    # 0.33.0 (F5 da critica da tela, S10): cada funcao leva tambem a linha que a explica
    assert all(set(f) == {'id', 'classe', 'rotulo', 'texto'} for f in t['funcoes'])
    assert all(set(r) == {'id', 'rotulo', 'texto'} for r in t['regras'])


def test_rotulos_das_funcoes_sao_os_do_tela_js_da_0240():
    rotulos = {f['id']: f['rotulo'] for f in avoc.tabela()['funcoes']}
    assert rotulos == FUNCOES_DO_JS_0240


def test_linha_de_cada_funcao_e_a_aprovada_e_fala_a_lingua_do_da():
    """F5 da critica da tela (S10, 0.33.0): a linha de cada funcao, que a tela mostra ao passar o mouse e com o
    foco, vem do dono (vapt.vocabulario.funcoes_de_camada.TEXTO) e e o texto aprovado, sem palavra de codigo."""
    textos = {f['id']: f['texto'] for f in avoc.tabela()['funcoes']}
    assert textos == avoc.TEXTOS_DAS_FUNCOES_0330 == vf.TEXTO
    assert list(textos) == list(vf.IDS)
    for i, t in textos.items():
        assert t.startswith(('Para ', 'Quando ')) and t.endswith('.'), i
        assert not apag.IDENTIFICADOR.search(t), (i, t)
        assert not re.search(r'\b(?:grupo|motor|composi[cç][aã]o)\b', t, re.I), (i, t)
        assert 'lockup' not in t and '—' not in t and '–' not in t, i


def test_dicas_da_pagina_sao_os_tres_textos_do_tela_js():
    d = ta.DICAS_DA_PAGINA
    valores = list(d.values()) if isinstance(d, dict) else list(d)
    assert sorted(valores) == sorted(DICAS_DA_PAGINA_0240)


# ------------------------------------------------------------------ as varreduras de texto
def test_textos_da_tabela_sem_travessao_motor_composicao_e_volta_ao_da():
    vistos = sorted(set(avoc.textos(vp.da_pagina())))
    assert vistos
    ruins = [t for t in vistos if '—' in t or '–' in t or re.search(r'não é [^,.]{1,40}, é ', t)
             or re.search(r'\bmotor\b', t, re.I) or re.search(r'composi[cç][aã]o\b|composi[cç][oõ]es\b', t, re.I)
             or re.search(r'volta ao DA', t, re.I)]
    assert not ruins, ruins


# ------------------------------------------------------------------ a pagina sem a tabela
def test_pagina_com_a_meta_vazia_mostra_o_selo_de_erro():
    from playwright.sync_api import Error as ErroPw
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    navegador.apontar_playwright()
    with ts.ServidorTela(asrv.conteudo()) as srv, sync_playwright() as pw:
        pagina, tipo = srv.estaticos['/']
        vazia = META.sub(lambda _m: META_VAZIA, pagina.decode('utf-8'), count=1).encode('utf-8')
        assert META_VAZIA.encode('ascii') in vazia
        srv.estaticos['/'] = (vazia, tipo)
        nav = pw.chromium.launch(headless=True, args=list(navegador.ARGUMENTOS))
        try:
            pg = nav.new_context().new_page()
            apag.entrar(pg.context, srv)
            pg.goto(srv.url_pagina, wait_until='load')
            fim = time.monotonic() + 20  # numero-neutro: teto da espera do teste
            while pg.evaluate('() => document.documentElement.dataset.pronto || ""') != 'erro':
                assert time.monotonic() < fim, pg.evaluate('() => document.body.innerText')
                # o selo de erro marca data-pronto="erro" (tela.js); sem ele ate o teto, o assert de cima diz o que
                # a pagina mostra
                with contextlib.suppress(ErroPw):
                    pg.wait_for_selector('html[data-pronto="erro"]', state='attached',
                                         timeout=max(1, (fim - time.monotonic()) * 1000))  # numero-neutro: ms
            assert pg.evaluate('() => document.getElementById("selo").textContent') == SELO_ERRO
            # sem a tabela, a pagina nao chega a pedir o estado
            assert srv.contagem['estado'] == 0
        finally:
            nav.close()


def test_cor_da_classe_cobre_as_classes_do_dono():
    """0.25.0 (decisao 232): as classes das funcoes tem dono em vapt.vocabulario.funcoes_de_camada. Toda classe do
    dono tem a cor dela no tela.css ([data-classe]), e o tela.css nao pinta classe que o dono nao tem."""
    classes = [c for c, _rotulo in vf.ROTULOS_DAS_CLASSES]
    assert set(classes) == set(vf.CLASSE.values())
    assert set(amol.COR_DA_CLASSE) == set(classes)
    css = (ajob.PASTA_TELA / 'tela.css').read_text(encoding='utf-8')
    no_css = {}
    regra = r'((?:\[data-classe="[a-z_]+"\](?:,\s*)?)+)\s*\{\s*--cor-classe:\s*var\((--[a-z-]+)\)'
    for seletores, cor in re.findall(regra, css):
        for classe in re.findall(r'\[data-classe="([a-z_]+)"\]', seletores):
            assert classe not in no_css, classe
            no_css[classe] = cor
    assert no_css == amol.COR_DA_CLASSE
