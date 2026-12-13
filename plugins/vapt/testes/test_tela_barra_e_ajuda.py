# -*- coding: utf-8 -*-
"""F7 (0.35.0, decisao 245), a barra de edicao e a ajuda do passo 4, no Chromium sem janela (modo de teste).

Criterios cobertos aqui, um por decisao aprovada pelo Duda em 12/12 (a forma das nº210, nº162 e nº164, sem regra nova):
  - 4.8: a barra mostra so o que vale para o escolhido. O bloco Texto aparece com o texto e com o texto como imagem, e
    sai da vista com a imagem, o logo e o grupo (tambem o grupo misto); no grupo, o Apagar sai da vista e a mensagem
    diz "Para apagar ou mexer no texto, escolha um elemento só."; sem escolha, os blocos guardam o lugar como antes;
    a barra tem a mesma altura em todo estado, as linhas 1 e 2 numa linha so; os nomes Tamanho, Texto, Posição e o
    "pela" ficam a vista em 1440 com a galeria aberta; Diminuir e Aumentar mostram os sinais, com o nome falado;
    a linha do escolhido diz "tamanho pela área", e a medida do palco mostra "exibição em N%, ajustada";
  - 4.9: o title de cada botao, ligado e desligado (a lista aprovada); o painel Como editar com 4 dicas a vista e
    "Mais dicas" fechado, dentro do painel e antes do Fechar, acima da barra e sem passar do alto do palco;
  - 4.10: os tres selos novos com o title, "Família confirmada" ja ao abrir a familia confirmada (antes da previa) e
    os selos curtos do cartao iguais;
  - 4.11: a galeria em duas colunas, a frase em ate duas linhas com o title, a miniatura maior que a de 88 x 64, as
    quatro versoes inteiras a vista em 1440 x 900 com e sem a oferta, e a janela baixa sem corte.
Tudo sintetico: o KV A de sinteticos.kv_a_b nos sete formatos da maquete da F7, numa pasta temporaria; o texto como
imagem e o KV A sem o arquivo da fonte, declarado pela tela como em test_texto_como_imagem.py. Nenhum job real.
"""
import contextlib
import json
import re
from pathlib import Path

import pytest

from apoio import derivacao as ap
from apoio import job as ajob
from apoio import leitura as alei
from apoio import pagina as apag
from apoio import servidor as asrv
from sinteticos import kv_a_b as KA
from vapt import contratos, humano, plataforma
from vapt.briefing import modelo as mb
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import servidor as ts


PLAT = plataforma.obter()
TELA = Path(__file__).resolve().parents[1] / 'tela'
# os sete formatos da maquete da F7: o 2048x720 sem galeria (o arquivo sai direto do KV), o 1080x2160 em pe e o
# quadrado com galeria, e a faixa 1920x192 deitada
FORMATOS_F7 = [('v1080x1350', 1080, 1350), ('v1080x1920', 1080, 1920), ('v1080x2160', 1080, 2160),
               ('v300x600', 300, 600), ('q1080x1080', 1080, 1080), ('h2048x720', 2048, 720), ('f1920x192', 1920, 192)]
SEM_GALERIA, EM_PE, QUADRADO, DEITADA = 'h2048x720', 'v1080x2160', 'q1080x1080', 'f1920x192'
ALTURA_DO_CONTROLE_PX = 28  # numero-neutro: a altura de todo controle da barra (tela.css, .botao-vista)

GRUPO_SO_UM = 'Para apagar ou mexer no texto, escolha um elemento só.'
TEXTO_COMO_IMAGEM = 'Texto como imagem: o texto e a quebra não se mexem aqui.'
SELO_PROPOSTA = 'Proposta do Vapt, ainda sem a sua confirmação'
SELO_EDITADO = 'Com as suas edições, ainda sem a sua confirmação'
SELO_VERSAO = re.compile(r'^Versão 1 de [34], ainda sem a sua confirmação$')
DICAS_A_VISTA = [
    'Clique num elemento para escolher. Arraste para mover.',
    'Para escolher vários, segure Shift e clique em cada um. Ou arraste um retângulo em volta deles, começando num '
    'espaço livre do palco.',
    'Ctrl+Z desfaz a última edição.',
    'Puxe a barrinha no meio de uma borda para achatar ou esticar imagem, grafismo ou fundo.']
# as nove de "Mais dicas", na ordem da barra (revisao da F7: palavra por palavra; a 3, a 6 e a 8 mudaram na F7)
MAIS_DICAS = [
    'Puxe um canto para mudar o tamanho. Para um tamanho exato, digite a porcentagem em Tamanho e aperte Enter.',
    'Voltar à proporção, na linha do Escolhido, desfaz o achatado. Na família que recebeu uma cópia de layout, o '
    'tamanho copiado é o novo 100%.',
    'Texto, marca e ícone de CTA não têm barrinha. O elemento sem função ganha a dele quando, no passo 2, você escolhe '
    'uma função de imagem, grafismo ou fundo. Num elemento pequeno, aproxime o palco.',
    'Clique duas vezes num texto para escrever nele no palco. Enter quebra a linha. Ctrl+Enter ou um clique fora '
    'aplica, e Esc desiste.',
    'Para alinhar as linhas de um texto à esquerda, ao centro ou à direita, use os três botões depois de Quebrar '
    'linha. A linha mais longa fica no lugar.',
    'Para encostar ou centralizar, use os botões de Posição. Alinhar pela Margem ou pela Área segura muda a linha onde '
    'o elemento encosta.',
    'Pelo teclado, as setas movem, + e - mudam o tamanho, F2 abre o texto escolhido e Delete apaga.',
    'O botão Escolher vários faz o mesmo que o Shift+clique. Esc tira a escolha.',
    'Você edita este arquivo. Os outros arquivos da família seguem o layout dele.']
QUEBRA = 'Abre as quebras deste texto, para você escolher onde cada linha termina, só nesta família.'

# os title aprovados (o relato da maquete, "Todas as frases novas ou mudadas da página")
TITLE_FIXO = {
    'ed-varios': 'Com este botão ligado, cada clique põe ou tira um elemento do grupo. Shift+clique faz o mesmo.',
    'ed-ajuda': 'Mostra como editar no palco, a começar pelos gestos que não têm botão. Esc fecha.',
    'ed-proporcao': 'Desfaz o achatado ou o esticado. O elemento volta à proporção dele.',
    'ed-tamanho-aplicar': 'Aplica o tamanho digitado. Enter no campo faz o mesmo.',
    'ed-ref-margem': 'Os botões de Posição usam a margem de cada arquivo da família.',
    'ed-ref-segura': 'Os arquivos desta família não têm área segura na folha.'}
TITLE_UM = dict(TITLE_FIXO, **{
    'ed-desfazer': 'Não há edição para desfazer nesta família.',
    'ed-diminuir': 'Diminui um pouco o tamanho. No palco, a tecla - faz o mesmo.',
    'ed-aumentar': 'Aumenta um pouco o tamanho. No palco, a tecla + faz o mesmo.',
    'ed-texto': 'Abre um campo para você escrever o texto, só nesta família. No palco, clique duas vezes no texto ou '
                'aperte F2.',
    'ed-quebra': QUEBRA,
    'ed-apagar': 'Tira o elemento de todos os arquivos desta família. No palco, a tecla Delete faz o mesmo.',
    'ed-al-esquerda': 'Encosta o escolhido à esquerda, em cada arquivo da família.',
    'ed-al-centro': 'Põe o escolhido no centro da largura, em cada arquivo da família.',
    'ed-al-direita': 'Encosta o escolhido à direita, em cada arquivo da família.',
    'ed-al-topo': 'Encosta o escolhido no topo, em cada arquivo da família.',
    'ed-al-meio': 'Põe o escolhido no meio da altura, em cada arquivo da família.',
    'ed-al-base': 'Encosta o escolhido na base, em cada arquivo da família.'})
TITLE_GRUPO = dict(TITLE_UM, **{k: v.replace('o escolhido', 'os escolhidos juntos') for k, v in TITLE_UM.items()
                                if k.startswith('ed-al-')})
TITLE_GRUPO['ed-apagar'] = 'Para apagar, escolha um elemento só. Com vários escolhidos, nenhum é apagado.'
DESFAZER_LIGADO = 'Desfaz a última edição. Ctrl+Z faz o mesmo.'
IDS_DA_BARRA = ['ed-desfazer', 'ed-varios', 'ed-diminuir', 'ed-aumentar', 'ed-tamanho', 'ed-tamanho-aplicar',
                'ed-texto', 'ed-quebra', 'ed-alinhar-texto', 'ed-tx-esquerda', 'ed-tx-centro', 'ed-tx-direita',
                'ed-apagar', 'ed-ref-margem', 'ed-ref-segura', 'ed-al-esquerda', 'ed-al-centro', 'ed-al-direita',
                'ed-al-topo', 'ed-al-meio', 'ed-al-base', 'ed-ajuda', 'ed-ajuda-painel', 'ed-ajuda-fechar',
                'ed-proporcao', 'ed-mensagem', 'elemento-escolhido', 'barra-alinhar', 't-tamanho', 't-alinhar']

# o estado da barra: o bloco que tem caixa (display) e o que se ve (visibility), a altura e as linhas
JS_BARRA = '''() => { const q = s => document.querySelector(s);
  const vista = n => n.getClientRects().length > 0 && getComputedStyle(n).visibility !== 'hidden';
  const alt = s => Math.round(q(s).getBoundingClientRect().height);
  return {altura: Math.round(q('#barra-edicao').getBoundingClientRect().height * 10) / 10,
    linha1: alt('.barra-grupo'), linha2: alt('.barra-alinhar'),
    textoCaixa: q('.bloco-texto').getClientRects().length > 0, textoVista: vista(q('#ed-texto')),
    apagarCaixa: q('#ed-apagar').getClientRects().length > 0, apagarVista: vista(q('#ed-apagar')),
    mensagem: q('#ed-mensagem').textContent, escolhido: q('#elemento-escolhido').textContent,
    segura: [q('#ed-ref-segura').disabled, getComputedStyle(q('#ed-ref-segura')).borderTopStyle],
    medida: q('#medida-palco').innerText.trim(), medidaInteira: q('#medida-palco').textContent}; }'''
# um nome de bloco a vista: com largura e sem o recorte do leitor de tela
JS_NOME = '''s => { const n = document.querySelector(s); const b = n.getBoundingClientRect();
  return [n.textContent.trim(), b.width > 10 && getComputedStyle(n).clipPath === 'none'
    && getComputedStyle(n).visibility !== 'hidden']; }'''
JS_TITLES = 'ids => Object.fromEntries(ids.map(i => [i, document.getElementById(i).title]))'
JS_PAINEL = '''() => { const p = document.getElementById("ed-ajuda-painel"); const b = p.getBoundingClientRect();
  const palco = document.getElementById("palco").getBoundingClientRect();
  const barra = document.getElementById("barra-edicao").getBoundingClientRect();
  const d = p.querySelector(":scope > details.ajuda-mais");
  const fechar = document.getElementById("ed-ajuda-fechar");
  const vista = Array.from(p.querySelectorAll(":scope > .ajuda-lista > li")).filter(li => li.getClientRects().length)
    .map(li => li.textContent.trim());
  return {dentro: b.top >= 0 && b.bottom <= innerHeight + 0.5 && b.left >= 0 && b.right <= innerWidth + 0.5,
    abaixoDoPalco: b.top >= palco.top - 0.5, acimaDaBarra: b.bottom <= barra.top + 0.5, vista: vista,
    mais: d ? {aberto: d.open, nome: d.querySelector("summary").textContent.trim(),
      antesDoFechar: !!(d.compareDocumentPosition(fechar) & Node.DOCUMENT_POSITION_FOLLOWING),
      textos: Array.from(d.querySelectorAll("li")).map(li => li.textContent.trim())} : null}; }'''
JS_GALERIA = '''() => { const v = document.getElementById('variantes'); const vb = v.getBoundingClientRect();
  const cs = Array.from(v.querySelectorAll('.variante')).map(c => { const b = c.getBoundingClientRect();
    const m = c.querySelector('.mini-palco').getBoundingClientRect();
    const q = c.querySelector('.var-quadro').getBoundingClientRect();
    const d = c.querySelector('.var-descricao'); const lh = parseFloat(getComputedStyle(d).lineHeight);
    const depois = getComputedStyle(c, '::after');
    return {x: Math.round(b.left), y: Math.round(b.top), mini: [m.width, m.height],
      dentro: m.left >= q.left - 0.5 && m.right <= q.right + 0.5 && m.top >= q.top - 0.5 && m.bottom <= q.bottom + 0.5,
      linhas: d.getBoundingClientRect().height / lh, title: d.title, nome: c.getAttribute('aria-label'),
      ordem: Array.from(c.children).map(f => f.className),
      circulo: depois.width === '20px' && depois.content !== 'none',
      inteiro: b.top >= vb.top - 0.5 && b.bottom <= vb.bottom + 0.5 && b.left >= vb.left - 0.5 &&
        b.right <= vb.right + 0.5}; });
  const om = document.querySelector('#ofertas:not([hidden]) .mini-palco');
  return {cartoes: cs, largura: Math.round(document.getElementById('galeria').getBoundingClientRect().width),
    oferta: om ? [om.getBoundingClientRect().width, om.getBoundingClientRect().height] : null}; }'''


# a aba e o cartao da familia, sem esperar o palco (a previa fica presa pela rota)
JS_ABRIR_SEM_ESPERA = '''([t, g]) => { Array.from(document.querySelectorAll("#orientacoes [role=tab]"))
  .find(b => b.textContent.startsWith(t)).click();
  document.querySelector('#composicoes [data-grupo="' + g + '"]').click(); }'''


# ------------------------------------------------------------------ o job e a pagina
@pytest.fixture(scope='module')
def job_f7(tmp_path_factory):
    if PLAT.nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    antes = KA.FORMATOS
    KA.FORMATOS = FORMATOS_F7
    try:
        j = KA.criar_job(tmp_path_factory.mktemp('f7'), 'a')
    finally:
        KA.FORMATOS = antes
    j['el'] = {papel: 'el%d' % lid for papel, lid in j['ids'].items()}
    return j


def _servidor(job, conteudo):
    return ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo))


def _rascunho_limpo(j):
    """O rascunho com o passo 2 feito e as familias sem nada, como na maquete; devolve o conteudo da tela."""
    job = j['job']
    ajob.limpar_rascunho(job)
    conteudo = te.montar(job)
    with _servidor(job, conteudo) as s:
        biscoito = asrv.entrar(s)
        fams = {gid: {'versao': None, 'confirmada': False, 'edicoes': [], 'quebras': []}
                for gid in conteudo['familias']}
        corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': fams}, **KA.passo_2(j['funcoes']))
        assert asrv.escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
    return te.montar(job)


@contextlib.contextmanager
def _pagina(j, janela):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    conteudo = _rascunho_limpo(j)
    navegador.apontar_playwright()
    erros = []
    with _servidor(j['job'], conteudo) as srv, sync_playwright() as pw:
        nav = apag.lancar(pw)
        try:
            with apag.Pagina.abrir(nav, srv, janela=janela) as p:
                p.pg.on('pageerror', lambda e: erros.append(str(e)))
                p.conteudo = conteudo
                yield p
        finally:
            nav.close()
        c = srv.contagem
        assert c['proibido'] == 0 and c['csrf_recusado'] == 0 and c['dado_recusado'] == 0, dict(c)
    assert not erros, erros
    ajob.limpar_rascunho(j['job'])


def _abrir(p, fid):
    apag.abrir_familia(p.pg, p.conteudo['estado'], alei.familia_de(p.conteudo, fid))
    apag.quadros(p.pg, 3)


def _clicar(pg, eid, shift=False):
    x, y = apag.ponto(pg, eid)
    if shift:
        pg.keyboard.down('Shift')
    pg.mouse.click(x, y)
    if shift:
        pg.keyboard.up('Shift')
    apag.quadros(pg, 3)


def _sem_escolha(pg):
    pg.mouse.move(2, 2)
    pg.keyboard.press('Escape')
    apag.esperar(pg, '() => document.querySelector(".barra-edicao.sem-escolha") ? "1" : ""')
    apag.quadros(pg, 2)


def _apagar_o_apoio(p, el):
    apag.focar(p.pg, el['apoio'])
    p.pg.keyboard.press('Delete')
    apag.esperar_salvo(p.pg)
    apag.quadros(p.pg, 3)


# ------------------------------------------------------------------ 4.8, a barra por tipo
@pytest.mark.parametrize('janela', [(1280, 800), (1440, 900), (2048, 720)], ids=['1280x800', '1440x900', '2048x720'])
def test_barra_mostra_so_o_que_vale_para_o_escolhido(job_f7, janela):
    el = job_f7['el']
    with _pagina(job_f7, janela) as p:
        pg = p.pg
        _abrir(p, SEM_GALERIA)
        _sem_escolha(pg)
        estados = {'sem escolha': pg.evaluate(JS_BARRA)}
        # sem escolha, como antes: os blocos guardam o lugar (o bloco Texto com caixa, fora da vista)
        assert estados['sem escolha']['textoCaixa'] and not estados['sem escolha']['textoVista']
        assert not estados['sem escolha']['apagarVista']
        # a Area segura desligada (a familia sem area segura na folha), com a borda tracejada
        assert estados['sem escolha']['segura'] == [True, 'dashed'], estados['sem escolha']
        for papel in ('titulo', 'garrafa', 'assinatura'):
            _clicar(pg, el[papel])
            estados[papel] = pg.evaluate(JS_BARRA)
        # o texto: o bloco Texto e o Apagar a vista; a linha do escolhido diz que a regra e a do tamanho
        assert estados['titulo']['textoVista'] and estados['titulo']['apagarVista'], estados['titulo']
        assert estados['titulo']['escolhido'].endswith(' · tamanho pela área'), estados['titulo']
        # a imagem e o logo: o bloco Texto sai da vista e nao guarda lugar; o Apagar fica
        for papel in ('garrafa', 'assinatura'):
            assert not estados[papel]['textoCaixa'] and estados[papel]['apagarVista'], (papel, estados[papel])
        # o grupo misto (a garrafa e o titulo): sem o bloco Texto, o Apagar fora da vista guardando a ponta, e a frase
        _clicar(pg, el['garrafa'])
        _clicar(pg, el['titulo'], shift=True)
        g = estados['grupo misto'] = pg.evaluate(JS_BARRA)
        assert not g['textoCaixa'] and g['apagarCaixa'] and not g['apagarVista'], g
        assert g['mensagem'].endswith(' ' + GRUPO_SO_UM), g
        # a galeria aberta estreita a barra, e a altura continua a mesma
        _abrir(p, EM_PE)
        for papel in ('titulo', 'garrafa'):
            _clicar(pg, el[papel])
            estados['galeria ' + papel] = pg.evaluate(JS_BARRA)
        alturas = {k: v['altura'] for k, v in estados.items()}
        assert len(set(alturas.values())) == 1, alturas
        assert all(v['linha1'] == v['linha2'] == ALTURA_DO_CONTROLE_PX for v in estados.values()), estados
        # Diminuir e Aumentar: o sinal a vista, o nome falado de antes, 28 px
        sinais = pg.evaluate('''() => ["ed-diminuir", "ed-aumentar"].map(i => { const b = document.getElementById(i);
          return [b.getAttribute("aria-label"), b.textContent.trim(), !!b.querySelector("svg"),
                  Math.round(b.getBoundingClientRect().width)]; })''')
        assert sinais == [['Diminuir', '', True, 28], ['Aumentar', '', True, 28]], sinais
        # a medida do palco: a vista so a exibicao; o texto inteiro (o tamanho tambem) segue no elemento
        assert re.fullmatch(r'exibição em \d+%, ajustada', estados['titulo']['medida']), estados['titulo']
        assert re.fullmatch(r'\d+x\d+ px, exibição em \d+%, ajustada', estados['titulo']['medidaInteira'])
        assert pg.evaluate('ids => ids.filter(i => !document.getElementById(i))', IDS_DA_BARRA) == []


def test_nomes_dos_blocos_a_vista_com_a_galeria_em_1440(job_f7):
    el = job_f7['el']
    with _pagina(job_f7, (1440, 900)) as p:
        pg = p.pg
        _abrir(p, EM_PE)
        assert pg.evaluate('() => !document.getElementById("galeria").hidden')
        _clicar(pg, el['titulo'])
        nomes = [pg.evaluate(JS_NOME, s) for s in ('#t-tamanho', '.bloco-texto .bloco-nome', '#t-alinhar',
                                                    '.barra-pela')]
        assert nomes == [['Tamanho', True], ['Texto', True], ['Posição', True], ['pela', True]], nomes
        # os seis nomes de alinhar na peca seguem a vista
        larguras = pg.evaluate('() => Array.from(document.querySelectorAll(".botao-alinhar .rotulo-botao"))'
                               '.map(n => n.getBoundingClientRect().width)')
        assert len(larguras) == 6 and min(larguras) > 10, larguras  # numero-neutro: os seis nomes a vista
        _clicar(pg, el['garrafa'])
        nomes = [pg.evaluate(JS_NOME, s) for s in ('#t-tamanho', '#t-alinhar')]
        assert nomes == [['Tamanho', True], ['Posição', True]], nomes


# ------------------------------------------------------------------ 4.9, os title e o painel
def test_title_de_cada_botao_ligado_e_desligado(job_f7):
    el = job_f7['el']
    with _pagina(job_f7, (1440, 900)) as p:
        pg = p.pg
        _abrir(p, SEM_GALERIA)
        _sem_escolha(pg)
        assert pg.evaluate(JS_TITLES, list(TITLE_UM)) == TITLE_UM
        _clicar(pg, el['titulo'])
        assert pg.evaluate(JS_TITLES, list(TITLE_UM)) == TITLE_UM
        # a imagem: o bloco Texto fora da vista fica com a dica; o motivo de antes no alinhar do texto
        _clicar(pg, el['garrafa'])
        assert pg.evaluate(JS_TITLES, list(TITLE_UM)) == TITLE_UM
        assert pg.evaluate(JS_TITLES, ['ed-tx-centro']) == {'ed-tx-centro': 'Este elemento não tem texto para alinhar.'}
        _clicar(pg, el['titulo'], shift=True)
        assert pg.evaluate(JS_TITLES, list(TITLE_GRUPO)) == TITLE_GRUPO
        # no limite do tamanho, o botao desligado diz o limite (a frase de antes)
        _clicar(pg, el['titulo'])
        apag.tamanho(pg, '25')
        apag.esperar_salvo(pg)
        apag.esperar(pg, '() => document.getElementById("ed-diminuir").disabled ? "1" : ""')
        t = pg.evaluate(JS_TITLES, ['ed-diminuir', 'ed-aumentar', 'ed-desfazer'])
        assert t['ed-diminuir'].startswith('Chegou ao menor tamanho. '), t
        assert t['ed-aumentar'] == TITLE_UM['ed-aumentar'] and t['ed-desfazer'] == DESFAZER_LIGADO, t


def test_title_do_texto_como_imagem(job_como_imagem):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    job = job_como_imagem
    conteudo = te.montar(job)
    gid = alei.familia_de(conteudo, KA.FORMATOS[0][0])
    titulo = alei.titulo(conteudo, gid)
    navegador.apontar_playwright()
    # o job tem a decisao do DA, e o modo de teste recusa: o servidor que grava, como o da declaracao na fixture, so
    # na pasta temporaria do job
    with pytest.MonkeyPatch.context() as mp, sync_playwright() as pw:
        _limpar_ambiente(mp)
        srv = ts.ServidorTela(conteudo, pasta=job, modo_teste=False, atos=ta.atos_do_job(job, conteudo=conteudo))
        srv.iniciar()
        nav, pg = apag.pagina_da_tela(pw, srv, 1440, 900)  # numero-neutro: janela do teste
        try:
            apag.abrir(pg, conteudo['estado'], KA.FORMATOS[0][0])
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            apag.escolher(pg, titulo)
            apag.esperar(pg, '() => document.querySelector(".barra-edicao.com-texto") ? "1" : ""')
            b = pg.evaluate(JS_BARRA)
            # o texto como imagem fica com o bloco Texto a vista, desligado, e diz por que
            assert b['textoVista'], b
            assert pg.evaluate('() => ["ed-texto", "ed-quebra"].map(i => [document.getElementById(i).disabled,'
                               ' document.getElementById(i).title])') == [[True, TEXTO_COMO_IMAGEM]] * 2
        finally:
            nav.close()
            srv.parar()


@pytest.mark.parametrize('janela', [(1280, 800), (1440, 900), (2048, 720)], ids=['1280x800', '1440x900', '2048x720'])
def test_como_editar_com_quatro_dicas_e_mais_dicas_dentro_do_painel(job_f7, janela):
    with _pagina(job_f7, janela) as p:
        pg = p.pg
        _abrir(p, SEM_GALERIA)
        _sem_escolha(pg)
        pg.click('#ed-ajuda')
        apag.quadros(pg, 2)
        a = pg.evaluate(JS_PAINEL)
        assert a['vista'] == DICAS_A_VISTA, a
        assert a['mais'] == {'aberto': False, 'nome': 'Mais dicas', 'antesDoFechar': True, 'textos': MAIS_DICAS}, a
        assert a['dentro'] and a['abaixoDoPalco'] and a['acimaDaBarra'], a
        pg.click('#ed-ajuda-painel .ajuda-mais > summary')
        apag.quadros(pg, 2)
        b = pg.evaluate(JS_PAINEL)
        assert b['mais']['aberto'] and b['dentro'] and b['abaixoDoPalco'] and b['acimaDaBarra'], b
        pg.keyboard.press('Escape')
        assert pg.evaluate('() => document.getElementById("ed-ajuda-painel").hidden') is True


# ------------------------------------------------------------------ 4.10, os selos
def test_selos_dizem_o_que_falta_e_a_familia_confirmada_ja_ao_abrir(job_f7):
    el = job_f7['el']
    selo = '() => [document.getElementById("selo-palco").textContent, document.getElementById("selo-palco").title]'
    cartao = 'g => document.querySelector(\'#composicoes [data-grupo="\' + g + \'"] .mini-selo\').textContent'
    with _pagina(job_f7, (1440, 900)) as p:
        pg = p.pg
        gid = alei.familia_de(p.conteudo, SEM_GALERIA)
        _abrir(p, SEM_GALERIA)
        assert pg.evaluate(selo) == [SELO_PROPOSTA, SELO_PROPOSTA]
        assert pg.evaluate(cartao, gid) == 'Proposta'
        _abrir(p, EM_PE)
        texto, title = pg.evaluate(selo)
        assert SELO_VERSAO.match(texto) and title == texto, (texto, title)
        assert pg.evaluate(cartao, alei.familia_de(p.conteudo, EM_PE)) == 'Versões para escolher'
        _abrir(p, SEM_GALERIA)
        _apagar_o_apoio(p, el)
        apag.esperar(pg, '() => document.getElementById("selo-palco").textContent', SELO_EDITADO)
        assert pg.evaluate(selo) == [SELO_EDITADO, SELO_EDITADO]
        _sem_escolha(pg)
        apag.confirmar_na_pagina(pg, '#confirmar-familia')
        apag.esperar(pg, '() => document.getElementById("selo-palco").textContent', 'Família confirmada')
        assert pg.evaluate(cartao, gid) == 'Confirmada'
        # a familia confirmada abre com o selo dela antes da previa: os pedidos de previa ficam presos ate o selo
        # ser lido (antes da F7, o selo de proposta ficava ate a previa voltar)
        _abrir(p, DEITADA)
        presas = []
        pg.route('**/api/familia/previa', lambda r: presas.append(r))
        o = next(o for o in p.conteudo['estado']['orientacoes'] if any(g['id'] == gid for g in o['grupos']))
        pg.evaluate(JS_ABRIR_SEM_ESPERA, [o['rotulo'], gid])
        apag.esperar(pg, '() => document.getElementById("selo-palco").textContent', 'Família confirmada')
        assert pg.evaluate('() => document.documentElement.dataset.previa') != 'pronta'
        assert pg.evaluate(selo) == ['Família confirmada', 'Família confirmada']
        apag.ate_que(pg, lambda: presas)
        for r in presas:
            r.continue_()
        pg.unroute('**/api/familia/previa')
        apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
        assert pg.evaluate(selo) == ['Família confirmada', 'Família confirmada']
        # revisao da F7: a outra familia nunca fica com o selo da de antes. A previa do quadrado (nunca aberto aqui)
        # nao vem: o palco diz que nao veio, e o selo fica vazio, sem "Família confirmada"
        pg.route('**/api/previa/**', lambda r: r.abort())
        o = next(o for o in p.conteudo['estado']['orientacoes']
                 if any(g['id'] == alei.familia_de(p.conteudo, QUADRADO) for g in o['grupos']))
        pg.evaluate(JS_ABRIR_SEM_ESPERA, [o['rotulo'], alei.familia_de(p.conteudo, QUADRADO)])
        apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto', 'erro')
        assert pg.evaluate(selo) == ['', ''], pg.evaluate(selo)
        pg.unroute('**/api/previa/**')
        # a familia com galeria: a edicao desfeita volta ao selo da versao, e a confirmada abre com o selo dela antes
        # da previa (o caminho de escolherVariante)
        gpe = alei.familia_de(p.conteudo, EM_PE)
        _abrir(p, EM_PE)
        versao = pg.evaluate(selo)
        assert SELO_VERSAO.match(versao[0]), versao
        _apagar_o_apoio(p, el)
        apag.esperar(pg, '() => document.getElementById("selo-palco").textContent', SELO_EDITADO)
        pg.click('#ed-desfazer')
        apag.esperar(pg, '() => document.getElementById("selo-palco").textContent', versao[0])
        assert pg.evaluate(selo) == versao
        _sem_escolha(pg)
        apag.confirmar_na_pagina(pg, '#confirmar-familia')
        apag.esperar(pg, '() => document.getElementById("selo-palco").textContent', 'Família confirmada')
        _abrir(p, DEITADA)
        presas = []
        pg.route('**/api/familia/previa', lambda r: presas.append(r))
        o = next(o for o in p.conteudo['estado']['orientacoes'] if any(g['id'] == gpe for g in o['grupos']))
        pg.evaluate(JS_ABRIR_SEM_ESPERA, [o['rotulo'], gpe])
        apag.ate_que(pg, lambda: presas)
        assert pg.evaluate('() => document.getElementById("palco").dataset.variante')
        assert pg.evaluate(selo) == ['Família confirmada', 'Família confirmada']
        for r in presas:
            r.continue_()
        pg.unroute('**/api/familia/previa')
        apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
        # a familia sem galeria, confirmada com a edicao: o Desfazer tira a edicao e a confirmacao, e o selo volta ao
        # da proposta (antes, ficava "Família confirmada")
        _abrir(p, SEM_GALERIA)
        assert pg.evaluate(selo) == ['Família confirmada', 'Família confirmada']
        pg.click('#ed-desfazer')
        apag.esperar(pg, '() => document.getElementById("selo-palco").textContent', SELO_PROPOSTA)
        assert pg.evaluate(selo) == [SELO_PROPOSTA, SELO_PROPOSTA]
        assert pg.evaluate('() => document.getElementById("confirmar-familia").textContent') == 'Confirmar família'


# ------------------------------------------------------------------ 4.11, a galeria de duas por linha
# a miniatura (tela.js, MINI_VARIANTE): 96 px de altura, 1,5 vez a de antes (88 x 64), ou 72 na janela baixa, de ate
# 740 px de altura; a largura fica em ate 104 px, o que cabe na coluna do cartao (a peca deitada fica limitada por ela)
MINI_ALTA, MINI_BAIXA, MINI_LARGURA, JANELA_BAIXA = 96, 72, 104, 740
# as versoes inteiras a vista, medidas (em pe, quadrada, deitada), sem e com a oferta aberta. Com a oferta, a peca em
# pe ou quadrada mostra 2 de 4 em 1280 x 800 e em 1280 x 720: a lista tem 349 e 332 px (269 e 252), e duas linhas de
# cartoes pedem 358 (310); o Duda decide se a miniatura fica menor ali
INTEIROS = {(1440, 900): {False: (4, 4, 4), True: (4, 4, 4)},
            (1280, 800): {False: (4, 4, 4), True: (2, 2, 4)},
            (1280, 720): {False: (4, 4, 4), True: (2, 2, 4)}}
JS_FOCO = '''() => { const n = document.activeElement; const s = getComputedStyle(n);
  const fora = s.outlineStyle === 'none' ? 0 : parseFloat(s.outlineWidth) + parseFloat(s.outlineOffset);
  const b = n.getBoundingClientRect(); const v = document.getElementById('variantes').getBoundingClientRect();
  return [n.dataset.variante || null, n.matches(':focus-visible'), b.top - fora >= v.top - 0.5 &&
    b.left - fora >= v.left - 0.5 && b.right + fora <= v.right + 0.5]; }'''


def _conferir_galeria(g, janela, fid):
    cs = g['cartoes']
    assert len(cs) == 4 and g['largura'] == 300, g  # numero-neutro: as quatro versoes e a galeria de 300 px
    # duas colunas e duas linhas, na ordem: 1 e 2 em cima, 3 e 4 embaixo
    assert cs[0]['y'] == cs[1]['y'] < cs[2]['y'] == cs[3]['y'], g
    assert cs[0]['x'] == cs[2]['x'] < cs[1]['x'] == cs[3]['x'], g
    for i, c in enumerate(cs):
        assert c['ordem'][:2] == ['var-quadro', 'var-texto'] and c['circulo'], c
        assert c['linhas'] <= 2.05 and c['nome'] == 'Versão %d: %s' % (i + 1, c['title']), c  # numero-neutro
        assert c['dentro'], c
        # a peca inteira na caixa: 96 px de altura (72 na janela baixa), ou a largura toda da coluna na deitada
        w, h = c['mini']
        if fid == DEITADA:
            assert w == pytest.approx(MINI_LARGURA, abs=0.5), (fid, janela, c)
        else:
            assert h == pytest.approx(MINI_BAIXA if janela[1] <= JANELA_BAIXA else MINI_ALTA, abs=0.5), (fid, janela, c)
        if fid != DEITADA and janela[1] > JANELA_BAIXA:
            assert h / 64 >= 1.4, (fid, janela, c)  # numero-neutro: cerca de 1,5 vez a altura de antes


def _inteiros(g):
    return sum(1 for c in g['cartoes'] if c['inteiro'])


@pytest.mark.parametrize('janela', [(1440, 900), (1280, 800), (1280, 720)], ids=['1440x900', '1280x800', '1280x720'])
def test_galeria_em_duas_colunas_com_as_quatro_versoes_a_vista(job_f7, janela):
    el = job_f7['el']
    with _pagina(job_f7, janela) as p:
        pg = p.pg
        for i, fid in enumerate((EM_PE, QUADRADO, DEITADA)):
            _abrir(p, fid)
            g = pg.evaluate(JS_GALERIA)
            _conferir_galeria(g, janela, fid)
            assert _inteiros(g) == INTEIROS[janela][False][i], (fid, g)
        # com a oferta "Do que você já confirmou" aberta: a oferta tem a miniatura na mesma medida do cartao
        _abrir(p, SEM_GALERIA)
        _apagar_o_apoio(p, el)
        _sem_escolha(pg)
        apag.confirmar_na_pagina(pg, '#confirmar-familia')
        apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
        for i, fid in enumerate((EM_PE, QUADRADO, DEITADA)):
            _abrir(p, fid)
            g = pg.evaluate(JS_GALERIA)
            assert g['oferta'], (fid, g)
            _conferir_galeria(g, janela, fid)
            assert _inteiros(g) == INTEIROS[janela][True][i], (fid, g)
            assert g['oferta'] == pytest.approx(g['cartoes'][0]['mini'], abs=0.5), (fid, g)
        if janela != (1440, 900):  # numero-neutro: a janela da meta
            return
        # a janela que desce dos 740 px de altura redesenha a miniatura do cartao e a da oferta, e volta ao subir
        _abrir(p, EM_PE)
        for altura, mini in ((720, MINI_BAIXA), (900, MINI_ALTA)):  # numero-neutro: abaixo e acima da janela baixa
            apag.redimensionar(pg, 1440, altura)
            apag.quadros(pg, 3)
            g = pg.evaluate(JS_GALERIA)
            assert [c['mini'][1] for c in g['cartoes']] == [pytest.approx(mini, abs=0.5)] * 4, (altura, g)
            assert g['oferta'][1] == pytest.approx(mini, abs=0.5), (altura, g)


def test_setas_andam_pela_grade_da_galeria_e_o_foco_fica_inteiro(job_f7):
    """Revisao da F7: na galeria de duas por linha, Cima e Baixo andam uma linha e Esquerda e Direita uma versao; a
    lista nao se diz vertical; o anel de foco das versoes de cima fica inteiro dentro da lista que rola."""
    with _pagina(job_f7, (1440, 900)) as p:
        pg = p.pg
        _abrir(p, EM_PE)
        assert pg.evaluate('() => document.getElementById("variantes").getAttribute("aria-orientation")') is None
        ids = pg.evaluate('() => Array.from(document.querySelectorAll("#variantes [role=tab]"))'
                          '.map(b => b.dataset.variante)')
        assert len(ids) == 4, ids  # numero-neutro: as quatro versoes
        pg.evaluate('() => document.querySelector("#variantes [aria-selected=true]").focus()')
        assert pg.evaluate('() => document.activeElement.dataset.variante') == ids[0]
        for tecla, alvo in (('ArrowDown', 2), ('ArrowRight', 3), ('ArrowUp', 1), ('ArrowUp', 1), ('ArrowLeft', 0),
                            ('ArrowRight', 1), ('ArrowLeft', 0)):
            pg.keyboard.press(tecla)
            apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""')
            apag.quadros(pg, 2)
            assert apag.variante_no_palco(pg) == ids[alvo], (tecla, alvo)
            foco = pg.evaluate(JS_FOCO)
            assert foco[0] == ids[alvo] and foco[1], (tecla, foco)
            # o anel de foco das versoes de cima (a lista rola) fica inteiro a vista
            assert foco[2], (tecla, foco)
        # Baixo na ultima linha nao troca nada
        pg.keyboard.press('ArrowDown')
        pg.keyboard.press('ArrowDown')
        apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""')
        assert apag.variante_no_palco(pg) == ids[2]
        pg.keyboard.press('ArrowDown')
        apag.quadros(pg, 3)
        assert apag.variante_no_palco(pg) == ids[2]
        assert pg.evaluate('() => document.activeElement.dataset.variante') == ids[2]


# ------------------------------------------------------------------ as frases na fonte da pagina
def test_frases_aprovadas_na_fonte_da_pagina():
    js = (TELA / 'tela.js').read_text(encoding='utf-8')
    html = (TELA / 'tela.html').read_text(encoding='utf-8')
    for frase in ('Este elemento tem mais de um texto. A quebra muda aqui só no elemento com um texto.',
                  'A quebra depende da prévia, que ainda não está pronta.',
                  "'Este texto está numa caixa de texto do Photoshop. Por enquanto, a quebra muda aqui só no texto ' +",
                  "'Os botões de Posição usam a área segura de cada arquivo da família, pela folha.'",
                  "'Versão ' + v.ordem + ' de ' + total + ', ' + SELO_VARIANTE",
                  "'Com as suas edições, ' + SELO_VARIANTE",
                  "proposta: 'Proposta do Vapt, ainda sem a sua confirmação'",
                  "const SELO_VARIANTE = 'ainda sem a sua confirmação';",
                  "const SELOS_CURTOS = { proposta: 'Proposta', escala_pura: 'Escala pura', devolvido: 'Sem proposta "
                  "ainda',\n    galeria: 'Versões para escolher', confirmada: 'Confirmada' };"):
        assert frase in js, frase
    # revisao da F7: o motivo de Quebrar linha desligado, na ordem aprovada (mais de um texto, sem a previa, a caixa de
    # texto). Nenhum job da tela chega a essas tres: sem a previa o texto nao fica escolhido (a familia que abre tira a
    # escolha, e a versao trocada na galeria nao refaz a barra), e o KV sintetico nao tem caixa nem dois textos
    assert ("botaoQuebra.title = !botaoQuebra.disabled || !nTextos ? DICA.quebra : nTextos > 1 ? "
            "DICA.quebraVariosTextos :\n        !ed.previa ? DICA.quebraSemPrevia : DICA.quebraEmCaixa;") in js
    assert "botaoTexto.title = botaoTexto.disabled && nTextos > 1 ? TEXTO_VARIOS : DICA.texto;" in js
    painel = html[html.index('id="ed-ajuda-painel"'):html.index('id="ed-ajuda-fechar"')]
    assert '<details class="ajuda-mais">' in painel and '<summary>Mais dicas</summary>' in painel
    assert 'title="Não há edição para desfazer nesta família."' in html
    assert '>Posição</span>' in html and '"barra-pela" aria-hidden="true">pela</span>' in html


# ------------------------------------------------------------------ o texto como imagem (o KV A sem a fonte)
PS = 'FonteInventada-Bold'


def _limpar_ambiente(mp):
    for v in humano.VARIAVEIS_DO_CLAUDE + humano.VARIAVEIS_DO_PAINEL + tuple(humano.MARCAS_DO_PAINEL):
        mp.delenv(v, raising=False)
    from vapt import cli
    mp.setattr(cli._Analisador, 'modo_envelope', False, raising=False)


@pytest.fixture(scope='module')
def job_como_imagem(tmp_path_factory):
    """O KV A sem o arquivo da fonte: o DA declara o texto como imagem pela tela (o ato de verdade, fora do modo de
    teste), o briefing de teste com a origem do DA e a derivacao gravada (como test_texto_como_imagem.job_derivado)."""
    from vapt.derivacao import nucleo as nd
    from vapt.job import nucleo
    if PLAT.nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    base = tmp_path_factory.mktemp('f7-texto-imagem')
    job = base / 'job'
    nucleo.criar(job, KA.psd(base / 'origem' / 'kv-a.psd', 'a', PS))
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    with pytest.MonkeyPatch.context() as mp:
        _limpar_ambiente(mp)
        s = ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=False, atos=ta.atos_do_job(job)).iniciar()
        try:
            biscoito = asrv.entrar(s)
            codigo, pedido = asrv.pedir_ato(s, biscoito, nome='texto_como_imagem', dados={'nome_ps': PS,
                                                                                          'acao': 'declarar'})
            assert codigo == 200, codigo
            assert asrv.escrever(s, '/api/ato/confirmar', {'pedido': pedido['pedido'], 'resposta': 'confirmar'},
                                 cookie=biscoito)[0] == 200
        finally:
            s.parar()
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    por_nome = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {por_nome[KA.NOMES[papel]]: f for papel, f in KA.FUNCOES.items()}
    regras = dict(ap.REGRAS, **{f: r for f, (r, _x, _y) in KA.USADAS.items()})
    ancoras = dict(ap.ANCORAS, **{f: (x, y) for f, (_r, x, y) in KA.USADAS.items()})
    b = ap.briefing(funcoes=funcoes, regras=regras, ancoras=ancoras,
                    formatos=[ap.formato(i, w, h, rotacao={'graus': 0, 'sentido': None}) for i, w, h in KA.FORMATOS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture-texto-imagem.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    dados = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    dados['cabecalho'].update(origem='da', meio='terminal')
    contratos.gravar(job / mb.ARQUIVO, dados, 'briefing/1')
    nd.derivar(job)
    return job
