# -*- coding: utf-8 -*-
"""A familia depois do Desfazer da copia do layout, e o autosave com tres copias encadeadas.

O Desfazer da copia e conta do servidor (rascunho._com_a_copia): a pagina manda so as escolhas do DA, sem os campos
que so o servidor grava, e mostra a copia e os avisos que voltam na resposta do autosave (tela.js,
aplicarCamposDoServidor). Aqui fica guardado, no Chromium, o que o DA le da familia depois do Desfazer gravado
(cabecalho, avisos, selo do palco, mensagem, nota da galeria e rodape), em tres casos:
  - a copia simples, com os avisos de layout mudado e de arquivo trocado que a familia tinha antes dela;
  - a copia de copia: o primeiro Desfazer volta a primeira copia, o segundo tira a copia;
  - o Desfazer feito enquanto a janela de outra copia estava aberta, com o aviso de layout mudado.
E o corpo do autosave com tres copias encadeadas, contra o teto do pedido que sobrevive ao fechamento (KEEPALIVE_MAX).
E a hipotese 6b: a confirmacao que a leitura do rascunho tirou depois de um ato da estrutura nao volta na pagina
(devolverPendentes).
Tudo sintetico: o KV A deitado (apoio.copia_familias.job_deitado), com a hora do Vapt parada.
"""
import re

from apoio import copia_familias as acop
from apoio import foto_da_copia as afc
from apoio import pagina as apag
from apoio.job import RAIZ_PLUGIN
from vapt.chromium import navegador
from vapt.tela import rascunho as tr


# os textos que se repetem na foto; de e para sao os arquivos da copia (o destino recebe o layout da origem)
def cabecalho(para, de=None):
    return 'Você edita o %s.\n\n%sCopiar layout de outra família' % (
        para, 'O layout deste arquivo veio do %s.\n' % de if de else '')


def copiado(de, para):
    return 'O layout do %s foi copiado para o %s. Ajuste no palco o que precisar e confirme a família.' % (de, para)


def nota_da_copia(de):
    return ('Este arquivo segue o layout copiado do %s. Para voltar às versões do Vapt, use Desfazer até a cópia '
            'sair: ela sai inteira, num clique só.' % de)


def selo_da_copia(de):
    return 'O layout deste arquivo veio do %s.' % de


CABECALHO_COM_COPIA = cabecalho('1080x1350', '1080x1920')
CABECALHO_SEM_COPIA = cabecalho('1080x1350')
COPIADO = copiado('1080x1920', '1080x1350')
SAIU = 'A cópia do layout do 1080x1920 saiu. A família voltou a ser como era antes dela.'
NOTA_DA_COPIA = nota_da_copia('1080x1920')
NOTA_DA_GALERIA = 'Escolha uma versão para começar. A escolha fica salva no rascunho.'
SELO_DA_COPIA = selo_da_copia('1080x1920')
SELO_EDITADO = 'Com as suas edições, ainda sem a sua confirmação'  # F7 (4.10)
AVISO_TROCADO = ('O arquivo em que você editava esta família, o 1080x1920, saiu dela. As suas edições passam a valer '
                 'no 1080x1350, o maior arquivo que ficou. Confira a família e confirme de novo.')
AVISO_LAYOUT_MUDOU = ('O layout do 1080x1350 ficou diferente do que você confirmou. Confira os arquivos e confirme a '
                      'família de novo.')


# as frases dos avisos que so o servidor grava: a do arquivo trocado (vapt.tela.estado) e a do layout mudado (tela.js)
JS_COM_O_ARQUIVO_TROCADO = ('() => document.getElementById("aviso-familia").textContent.indexOf("saiu dela") >= 0 '
                            '? "1" : ""')
JS_COM_O_LAYOUT_MUDOU = ('() => document.getElementById("aviso-familia").textContent'
                         '.indexOf("ficou diferente do que você confirmou") >= 0 ? "1" : ""')


# a foto de hoje de cada caso, etapa a etapa
FOTO_SIMPLES = {
    'antes da copia': {
        'cabecalho': CABECALHO_SEM_COPIA,
        'aviso': AVISO_TROCADO + ' ' + AVISO_LAYOUT_MUDOU,
        'selo_do_palco': SELO_EDITADO,
        'mensagem': '',
        'nota': NOTA_DA_GALERIA,
        'rodape': ''},
    'com a copia': {
        'cabecalho': CABECALHO_COM_COPIA,
        'aviso': '',
        'selo_do_palco': SELO_DA_COPIA,
        'mensagem': COPIADO,
        'nota': NOTA_DA_COPIA,
        'rodape': ''},
    'desfeita': {
        'cabecalho': CABECALHO_SEM_COPIA,
        'aviso': AVISO_TROCADO + ' ' + AVISO_LAYOUT_MUDOU,
        'selo_do_palco': SELO_EDITADO,
        'mensagem': SAIU,
        'nota': NOTA_DA_GALERIA,
        'rodape': ''}}
FOTO_COPIA_DE_COPIA = {
    'com a segunda copia': {
        'cabecalho': CABECALHO_COM_COPIA,
        'aviso': '',
        'selo_do_palco': SELO_DA_COPIA,
        'mensagem': COPIADO,
        'nota': NOTA_DA_COPIA,
        'rodape': ''},
    'de volta a primeira': {
        'cabecalho': CABECALHO_COM_COPIA,
        'aviso': '',
        'selo_do_palco': SELO_DA_COPIA,
        'mensagem': SAIU,
        'nota': NOTA_DA_COPIA,
        'rodape': ''},
    'desfeita': {
        'cabecalho': CABECALHO_SEM_COPIA,
        'aviso': '',
        'selo_do_palco': SELO_EDITADO,
        'mensagem': SAIU,
        'nota': NOTA_DA_GALERIA,
        'rodape': ''}}
FOTO_JANELA_ABERTA = {
    'origem depois do ato': {
        'cabecalho': cabecalho('1080x1920', '1080x1350'),
        'aviso': '',
        'selo_do_palco': selo_da_copia('1080x1350'),
        'mensagem': copiado('1080x1350', '1080x1920'),
        'nota': nota_da_copia('1080x1350'),
        'rodape': ''},
    'destino desfeito': {
        'cabecalho': CABECALHO_SEM_COPIA,
        'aviso': AVISO_LAYOUT_MUDOU,
        'selo_do_palco': SELO_EDITADO,
        # hoje a mensagem da edicao fica a da copia na origem, mesmo com o DA de volta ao destino
        'mensagem': copiado('1080x1350', '1080x1920'),
        'nota': NOTA_DA_GALERIA,
        'rodape': ''},
    'destino gravado': {
        'layout_mudou': ['v1080x1350'],
        'copia': False,
        'origem com a copia': True}}


def _conferir_servidor(srv):
    c = srv.contagem
    assert c['proibido'] == 0 and c['csrf_recusado'] == 0 and c['dado_recusado'] == 0, dict(c)


def caso_simples(pw, j):
    """A copia simples no destino, que tinha os dois avisos, e um Desfazer."""
    destino = j['gid']['v1080x1350']
    afc.com_avisos(pw, j, destino, layout_mudou=['v1080x1350'],
                   arquivo_trocado={'de': 'v1080x1920', 'para': 'v1080x1350'})
    fotos = {}
    with afc.servidor(j) as srv:
        nav, pg = apag.pagina(pw, srv)
        try:
            apag.abrir_familia(pg, j['conteudo']['estado'], destino)
            fotos['antes da copia'] = afc.foto_da_familia(pg)
            afc.copiar(pg)
            fotos['com a copia'] = afc.foto_da_familia(pg)
            afc.desfazer_e_gravar(pg, j['job'], destino, lambda f: 'copiado_de' not in f)
            # os avisos voltam do servidor depois da gravacao (tela.js, avisosDoServidor)
            apag.esperar(pg, JS_COM_O_ARQUIVO_TROCADO)
            apag.esperar(pg, JS_COM_O_LAYOUT_MUDOU)
            fotos['desfeita'] = afc.foto_da_familia(pg)
        finally:
            nav.close()
        _conferir_servidor(srv)
    return fotos


def caso_copia_de_copia(pw, j):
    """Duas copias seguidas no destino (com uma edicao na origem no meio) e dois Desfazer."""
    destino = j['gid']['v1080x1350']
    fotos = {}
    with afc.servidor(j) as srv:
        nav, pg = apag.pagina(pw, srv)
        try:
            c1, _c2 = afc.copia_de_copia(pg, j)
            fotos['com a segunda copia'] = afc.foto_da_familia(pg)
            afc.desfazer_e_gravar(pg, j['job'], destino,
                                  lambda f: (f.get('copiado_de') or {}).get('em') == c1['em'])
            apag.esperar(pg, acop.JS_COM_A_COPIA)
            fotos['de volta a primeira'] = afc.foto_da_familia(pg)
            afc.desfazer_e_gravar(pg, j['job'], destino, lambda f: 'copiado_de' not in f)
            fotos['desfeita'] = afc.foto_da_familia(pg)
        finally:
            nav.close()
        _conferir_servidor(srv)
    return fotos


def caso_janela_aberta(pw, j):
    """O destino com o aviso de layout mudado ganha a copia; na origem, o DA pede a copia do destino e, enquanto o
    Vapt confere, desfaz a copia no destino; depois confirma a janela."""
    destino, origem = j['gid']['v1080x1350'], j['gid']['v1080x1920']
    afc.com_avisos(pw, j, destino, layout_mudou=['v1080x1350'])
    fotos = {}
    with afc.servidor(j) as srv:
        nav, pg = apag.pagina(pw, srv)
        try:
            apag.abrir_familia(pg, j['conteudo']['estado'], destino)
            afc.copiar(pg)
            afc.desfazer_com_a_janela_aberta(pg, j['conteudo'], origem, destino)
            apag.esperar_ate(lambda: 'copiado_de' not in acop.familia(j['job'], destino))
            apag.esperar_salvo(pg)
            fotos['origem depois do ato'] = afc.foto_da_familia(pg)
            apag.abrir_familia(pg, j['conteudo']['estado'], destino)
            apag.esperar(pg, JS_COM_O_LAYOUT_MUDOU)
            fotos['destino desfeito'] = afc.foto_da_familia(pg)
        finally:
            nav.close()
        _conferir_servidor(srv)
    gravada = acop.familia(j['job'], destino)
    fotos['destino gravado'] = {'layout_mudou': gravada.get('layout_mudou'), 'copia': 'copiado_de' in gravada,
                                'origem com a copia': 'copiado_de' in acop.familia(j['job'], origem)}
    return fotos


def caso_tres_copias(pw, j):
    """Tres copias encadeadas no destino e uma edicao depois: os corpos do autosave, a cadeia que o ultimo leva e o
    fechamento da janela com a gravacao pendente."""
    destino = j['gid']['v1080x1350']
    with afc.servidor(j) as srv:
        nav, pg = apag.pagina(pw, srv)
        try:
            corpos = afc.ouvir_rascunhos(pg)
            afc.copia_de_copia(pg, j, 3)
            afc.mover(pg, j['el']['assinatura'])
            ultimo = corpos[-1]
            # uma edicao pendente e o fechamento da janela: o beforeunload da pagina (gravarAoFechar) manda o corpo
            # no pedido que sobrevive ao fechamento, ou pergunta ao DA se ele passa do teto
            apag.focar(pg, j['el']['assinatura'])
            pg.keyboard.press('ArrowRight')
            antes_de_fechar = len(corpos)
            # a situacao antes e depois do beforeunload, num evaluate so: nenhum relogio da pagina anda no meio.
            # gravarAoFechar troca "pendente" por "salvando" na hora; sem ele, a situacao fica "pendente", e o POST
            # seguinte seria so o autosave comum, que ja estava agendado pela edicao
            fechar = pg.evaluate('() => { const raiz = document.documentElement; const antes = raiz.dataset.rascunho; '
                                 'const e = new Event("beforeunload", {cancelable: true}); dispatchEvent(e); '
                                 'return {antes: antes, depois: raiz.dataset.rascunho, '
                                 'perguntou: e.defaultPrevented}; }')
            apag.esperar_com_pagina(pg, lambda: len(corpos) > antes_de_fechar)
            ao_fechar = corpos[antes_de_fechar]
        finally:
            nav.close()
        _conferir_servidor(srv)
    tamanhos = [afc.tamanho(c)[0] for c in corpos[:antes_de_fechar]]
    n, corpo = afc.tamanho(ultimo)
    # os campos que so o servidor grava, em qualquer familia de qualquer corpo do autosave
    do_servidor = {k for c in corpos[:antes_de_fechar] + [ao_fechar] for f in afc.tamanho(c)[1]['familias'].values()
                   for k in f if k in tr.CAMPOS_DO_SERVIDOR}
    return {'tamanhos': tamanhos, 'ultimo': n, 'cadeia': afc.profundidade_da_copia(corpo['familias'][destino]),
            'do_servidor': sorted(do_servidor), 'fechar': fechar, 'ao_fechar': afc.tamanho(ao_fechar)[0]}


def caso_seis_b(pw, j, na_segunda_leitura):
    with afc.servidor(j) as srv:
        nav, pg = apag.pagina(pw, srv)
        try:
            r = afc.seis_b(pg, srv, j, na_segunda_leitura)
        finally:
            nav.close()
        _conferir_servidor(srv)
    return r


# a hipotese 6b. A origem X confirmada perde a confirmacao na leitura (os cedidos no disco) enquanto a janela da
# copia para o destino espera, com uma mudanca do DA marcada no destino.
#  - perdida antes do Confirmar: a leitura do recarregarEstado (sincronizarConfirmacoes) ja tira a confirmacao da
#    pagina antes da foto que devolverPendentes guarda, e nada volta;
#  - perdida entre a leitura do recarregarEstado e a do depoisDaEstrutura: devolverPendentes so devolve a confirmacao
#    tirada, e X fica como a leitura a deixou. A pagina nada grava, mostra "Confirmar família" e concorda com o GET
#    /api/rascunho. A lista confirmadas do estado servido ainda tem X: o teste grava os cedidos no disco por fora do
#    servidor, depois da montagem que seguiu o ato, e o estado servido nao le o rascunho de novo ate outra montagem.
HOJE_6B_ANTES_DO_CONFIRMAR = {
    'antes': {'disco': True, 'rascunho_lido': True, 'estado': True},
    'gravou_depois_do_ato': False,
    'depois': {'disco': True, 'cedidos': True, 'rascunho_lido': False, 'estado': False},
    'pagina_em_x': {'botao': 'Confirmar família', 'desligado': False, 'selo_do_palco': SELO_EDITADO}}
SEIS_B_ENTRE_AS_LEITURAS = {
    'antes': {'disco': True, 'rascunho_lido': True, 'estado': True},
    'gravou_depois_do_ato': False,
    'depois': {'disco': True, 'cedidos': True, 'rascunho_lido': False, 'estado': True},
    'pagina_em_x': {'botao': 'Confirmar família', 'desligado': False, 'selo_do_palco': SELO_EDITADO}}


def _seis_b(r):
    return {'antes': r['antes'], 'gravou_depois_do_ato': r['gravou_depois_do_ato'], 'depois': r['depois'],
            'pagina_em_x': {k: r['pagina_em_x'][k] for k in ('botao', 'desligado', 'selo_do_palco')}}


def _keepalive_max():
    texto = (RAIZ_PLUGIN / 'tela' / 'tela.js').read_text(encoding='utf-8')
    return int(re.search(r'const KEEPALIVE_MAX = (\d+);', texto).group(1))


def _job(tmp_path):
    navegador.apontar_playwright()
    return acop.job_deitado(tmp_path)


def test_desfazer_da_copia_simples_devolve_o_cabecalho_e_os_avisos(pw, tmp_path):
    with afc.hora_parada():
        fotos = caso_simples(pw, _job(tmp_path))
    assert fotos == FOTO_SIMPLES


def test_desfazer_da_copia_de_copia_volta_a_primeira_e_depois_a_familia(pw, tmp_path):
    with afc.hora_parada():
        fotos = caso_copia_de_copia(pw, _job(tmp_path))
    assert fotos == FOTO_COPIA_DE_COPIA


def test_desfazer_da_copia_com_a_janela_do_ato_aberta(pw, tmp_path):
    with afc.hora_parada():
        fotos = caso_janela_aberta(pw, _job(tmp_path))
    assert fotos == FOTO_JANELA_ABERTA


def test_autosave_com_tres_copias_encadeadas_cabe_no_pedido_do_fechamento(pw, tmp_path):
    with afc.hora_parada():
        r = caso_tres_copias(pw, _job(tmp_path))
    teto = _keepalive_max()
    # a pagina nunca manda os campos que so o servidor grava: a cadeia das copias fica no servidor
    assert r['cadeia'] == 0 and r['do_servidor'] == [], r
    # o corpo nao cresce com a cadeia: com tres copias ele cabe no pedido que sobrevive ao fechamento
    t = r['tamanhos']
    assert r['ultimo'] == t[-1] and max(t) < teto, (t, teto)
    # o fechamento com a gravacao pendente manda o corpo pelo pedido do fechamento, sem perguntar ao DA
    assert r['fechar'] == {'antes': 'pendente', 'depois': 'salvando', 'perguntou': False}, r['fechar']
    assert r['ao_fechar'] < teto


def test_confirmacao_perdida_antes_do_confirmar_da_copia_nao_volta(pw, tmp_path):
    with afc.hora_parada():
        r = caso_seis_b(pw, _job(tmp_path), na_segunda_leitura=False)
    assert _seis_b(r) == HOJE_6B_ANTES_DO_CONFIRMAR


def test_confirmacao_perdida_entre_as_leituras_nao_volta_na_pagina(pw, tmp_path):
    """A hipotese 6b, na janela entre as duas leituras do rascunho que seguem o Confirmar (simulada com a rota: os
    cedidos vao ao disco antes da segunda). A pagina nao mostra confirmada a familia que o servidor nao conta."""
    with afc.hora_parada():
        r = caso_seis_b(pw, _job(tmp_path), na_segunda_leitura=True)
    # numero-neutro: as duas leituras depois do Confirmar; nada fica por gravar
    assert r['leituras'] >= 2 and r['situacao'] == 'pronto', r
    assert _seis_b(r) == SEIS_B_ENTRE_AS_LEITURAS


def test_resposta_do_autosave_que_tira_a_confirmacao_vale_na_pagina(pw, tmp_path):
    """A resposta do autosave leva os campos do servidor de cada familia, lidos como o GET os le
    (aplicarCamposDoServidor). A familia que a leitura deixou de contar como confirmada pede o "Confirmar familia" na
    pagina, sem outra leitura do rascunho."""
    j = _job(tmp_path)
    with afc.hora_parada(), afc.servidor(j) as srv:
        nav, pg = apag.pagina(pw, srv)
        try:
            r = afc.tirada_no_autosave(pg, srv, j)
        finally:
            nav.close()
    assert r['antes'] == 'Família confirmada' and r['leituras'] == 0 and r['servidor'] is False, r
    assert {k: r['pagina_em_x'][k] for k in ('botao', 'desligado', 'selo_do_palco')} == \
        {'botao': 'Confirmar família', 'desligado': False, 'selo_do_palco': SELO_EDITADO}, r


def test_resposta_de_autosave_mais_velho_nao_volta_os_campos_velhos(pw, tmp_path):
    """A pagina so aplica a resposta do autosave mais novo que a ultima aplicada. A resposta do primeiro, segura na
    rota, volta depois da do segundo e nao poe de volta o aviso de layout mudado que o servidor ja tirou."""
    j = _job(tmp_path)
    destino = j['gid']['v1080x1350']
    with afc.hora_parada():
        afc.com_avisos(pw, j, destino, layout_mudou=['v1080x1350'])
        with afc.servidor(j) as srv:
            nav, pg = apag.pagina(pw, srv)
            try:
                r = afc.respostas_fora_de_ordem(pg, j, destino)
            finally:
                nav.close()
            _conferir_servidor(srv)
    assert r == {'aberta': AVISO_LAYOUT_MUDOU, 'segunda': '', 'primeira': '', 'disco': None}, r


def test_resposta_de_autosave_mais_velho_vale_quando_o_mais_novo_falha(pw, tmp_path):
    """O autosave mais novo falha (a rota responde 500 so para ele). A resposta do mais velho, que gravou, volta depois
    e e aplicada: o aviso de layout mudado que o servidor ja tirou sai da pagina."""
    j = _job(tmp_path)
    destino = j['gid']['v1080x1350']
    with afc.hora_parada():
        afc.com_avisos(pw, j, destino, layout_mudou=['v1080x1350'])
        with afc.servidor(j) as srv:
            nav, pg = apag.pagina(pw, srv)
            try:
                r = afc.mais_novo_falha(pg, j, destino)
            finally:
                nav.close()
            _conferir_servidor(srv)
    assert r == {'aberta': AVISO_LAYOUT_MUDOU, 'falhou': AVISO_LAYOUT_MUDOU, 'primeira': '', 'salvo': '',
                 'disco': None}, r
