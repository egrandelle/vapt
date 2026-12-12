# -*- coding: utf-8 -*-
"""A foto do que a pagina mostra do passo 2, do Design system e das Familias (C3, passo 1: a rede antes de mexer).

A pagina refaz no tela.js a heranca e a lista do que falta. Estas leituras guardam o texto que o DA ve, item a item,
para os passos seguintes do C3 trocarem a origem da lista sem mudar o que aparece:
  - o "Faltam": o texto do botao e cada item, com o passo, o texto e o detalhe;
  - a arvore do passo 2: o nome, o rotulo da funcao e se falta, camada a camada, e a contagem;
  - as Familias: a espera (o texto, a lista e o botao) ou as abas das familias.
O PSD daqui e o KV hostil com duas camadas cobertas no KV (embaixo do quadrado), para a decisao 10 aparecer."""
from PIL import Image
from psd_tools import PSDImage

from apoio import fontes as fap
from apoio import material as amat
from apoio import pagina as apag
from apoio import render as rap
from vapt.tela import funcoes as tf
from vapt.vocabulario import funcoes_de_camada as vf


# as duas camadas cobertas: o quadrado opaco de 40 px por cima esconde as duas inteiras
COBERTA_ACEITA = 'coberta-aceita'
COBERTA_INVERTIDA = 'coberta-invertida'


def psd_com_cobertas(destino, ps):
    """O PSD do KV hostil (apoio.material.psd_hostil) com duas camadas pequenas embaixo do quadrado. O resto e igual,
    com os mesmos nomes: apoio.partida.criar acha as camadas pelo nome."""
    p = PSDImage.new('RGB', (320, 160), color=(255, 255, 255))
    p.create_pixel_layer(Image.new('RGBA', (320, 160), (240, 236, 220, 255)), name='fundo-sintetico')
    g = p.create_group(name=amat.NOME_FORM)
    t1 = g.create_pixel_layer(Image.new('RGBA', (200, 30), (20, 20, 20, 255)), name=amat.NOME_IMG, top=20, left=10)
    fap.virar_texto(t1, [('HOAX', 0, 28.0, 0)], [ps], fap.largura('HOAX', 28.0, avancos=amat.AVANCOS), x=12.0,
                    y=44.0)
    g.create_pixel_layer(Image.new('RGBA', (100, 4), (30, 30, 120, 255)), name='linha-sintetica', top=56, left=12)
    p.create_pixel_layer(Image.new('RGBA', (10, 10), (200, 40, 40, 255)), name=COBERTA_ACEITA, top=104, left=264)
    p.create_pixel_layer(Image.new('RGBA', (10, 10), (40, 40, 200, 255)), name=COBERTA_INVERTIDA, top=124, left=284)
    p.create_pixel_layer(Image.new('RGBA', (40, 40), (0, 120, 60, 255)), name='quadrado-sintetico', top=100, left=260)
    t2 = p.create_pixel_layer(Image.new('RGBA', (200, 30), (20, 20, 20, 255)), name=amat.NOME_APOIO, top=110,
                              left=10)
    fap.virar_texto(t2, [('VOX AH', 0, 20.0, 0)], [ps], fap.largura('VOX AH', 20.0, avancos=amat.AVANCOS), x=20.0,
                    y=130.0)
    p.create_pixel_layer(Image.new('RGBA', (20, 20), (220, 0, 0, 255)), name='solto-sintetico', top=70, left=200)
    return rap.salvar_psd(p, destino)


# o que o DA le no "Faltam" e na arvore. O passo de cada item e o do titulo do grupo de cima (a pagina so poe o
# titulo no primeiro item de cada passo). A observacao e o texto do campo do indeterminado no painel, ou null sem ele
# na tela. F2 (11/12): a linha que junta o mesmo pedido de varias camadas ("6 camadas sem função") entra item a item,
# um por nome da lista dela, com o texto do pedido (PEDIDO_DO_TITULO); o titulo da linha fica em 'linhas'
JS_FALTAM_E_ARVORE = '''() => {
  const t = n => n ? n.textContent : '';
  let grupo = '';
  const itens = [], linhas = [];
  document.querySelectorAll('#itens-faltam > li').forEach(li => {
    if (li.classList.contains('vazio')) { itens.push(['', li.textContent, '']); return; }
    if (li.querySelector('.grupo-item')) grupo = t(li.querySelector('.grupo-item'));
    if (li.classList.contains('varios')) {
      const titulo = t(li.querySelector('.texto-item'));
      const nomes = Array.from(li.querySelectorAll('.sub-faltam .ir-um')).map(b => b.textContent);
      linhas.push([grupo, titulo, nomes]);
      nomes.forEach(n => itens.push([grupo, '@' + titulo, n]));
      return;
    }
    itens.push([grupo, t(li.querySelector('.texto-item')), t(li.querySelector('.detalhe-item'))]);
  });
  const arvore = Array.from(document.querySelectorAll('#arvore button[data-camada]')).map(b =>
    [t(b.querySelector('.nome')), t(b.querySelector('.funcao')), b.classList.contains('falta')]);
  const obs = document.getElementById('observacao');
  return {faltam: t(document.getElementById('faltam')), itens: itens, linhas: linhas, arvore: arvore,
          conta: t(document.getElementById('arvore-conta')),
          observacao: obs && obs.getClientRects().length ? obs.value : null};
}'''


# as Familias com o passo aberto: a espera (sem familia) ou as abas
JS_FAMILIAS = '''() => {
  const t = id => (document.getElementById(id) || {}).textContent || '';
  const vis = id => { const n = document.getElementById(id); return !!n && !n.hidden; };
  return {
    espera: vis('espera-familias') ? {
      texto: t('espera-texto'),
      lista: Array.from(document.querySelectorAll('#espera-checklist .espera-item')).map(li =>
        [li.querySelector('.espera-item-nome').textContent, li.querySelector('.espera-item-estado').textContent]),
      botao: vis('espera-ir') ? t('espera-ir') : null} : null,
    abas: Array.from(document.querySelectorAll('#orientacoes [role=tab]')).map(b => b.getAttribute('aria-label')),
    dica: t('dica-acoes')};
}'''


def assentar(pg):
    """A pagina parada: a gravacao do rascunho saiu e voltou, e o estado que ela pede depois tambem."""
    apag.esperar(pg, apag.PARADO)
    apag.rede_ociosa(pg)
    apag.passar_a_espera(pg)
    apag.esperar(pg, apag.PARADO)
    apag.rede_ociosa(pg)


# F5 (11/12, S9): o texto do pedido da camada coberta no KV
TEXTO_COBERTA = 'Esta camada fica escondida atrás de outras no KV. Escolha o que fazer com ela.'
# F2 (11/12): o fim do titulo da linha que junta o mesmo pedido (tela.js, TITULOS_DO_GRUPO) e o texto do pedido de
# cada item dela (vapt.tela.funcoes.TEXTOS_DAS_PENDENCIAS), fixos aqui, fora do codigo servido
PEDIDO_DO_TITULO = (
    ('sem função', 'Escolha a função da camada.'),
    ('no KV sem decisão', TEXTO_COBERTA),
    ('a escrever', 'Escreva a observação.'),
    ('sem regra de escala', 'Escolha a regra de escala.'),
    ('sem âncora', 'Escolha a âncora.'))


def pedido_do_titulo(titulo):
    """O texto do pedido de cada item da linha que junta varias camadas, pelo fim do titulo dela."""
    return next(p for fim, p in PEDIDO_DO_TITULO if titulo.endswith(fim))


def ler_faltam(pg):
    """JS_FALTAM_E_ARVORE com os itens das linhas juntas pelo texto do pedido, como os itens soltos."""
    saida = pg.evaluate(JS_FALTAM_E_ARVORE)
    saida['itens'] = [[g, pedido_do_titulo(t[1:]) if t.startswith('@') else t, d] for g, t, d in saida['itens']]
    return saida


def foto(pg, passo_de_volta='funcoes'):
    """{'faltam', 'itens', 'linhas', 'arvore', 'conta', 'observacao', 'familias'}: o que o DA ve agora. Abre as
    Familias para ler a lista delas e volta ao passo_de_volta."""
    assentar(pg)
    saida = ler_faltam(pg)
    apag.passo(pg, 'pecas')
    apag.rede_ociosa(pg)
    saida['familias'] = pg.evaluate(JS_FAMILIAS)
    apag.passo(pg, passo_de_volta)
    assentar(pg)
    return saida


# o titulo do grupo dos itens do passo 2 e do Design system no "Faltam" (tela.js, montarFaltam)
GRUPOS_DO_PASSO_2 = ('Passo 2, Funções', 'Passo 3, Design system')


def itens_do_passo_2(f):
    """Os itens do "Faltam" do passo 2 e do Design system, na ordem da pagina: [(texto, detalhe)]."""
    return [(texto, detalhe) for grupo, texto, detalhe in f['itens'] if grupo in GRUPOS_DO_PASSO_2]


def na_ordem_da_pagina(itens):
    """[(texto, detalhe)] na ordem em que o "Faltam" os mostra (F2, 11/12): os itens do mesmo pedido juntos, na
    posicao do primeiro deles, e cada pedido na ordem de dentro."""
    ordem = []
    for texto, _d in itens:
        if texto not in ordem:
            ordem.append(texto)
    return [x for t in ordem for x in itens if x[0] == t]


def _maiuscula(t):
    return t[:1].upper() + t[1:]


def pendencias_na_tela(laudo, dados):
    """tf.pendencias do rascunho, com o texto e o detalhe que a pagina escreve para cada item: [(texto, detalhe)]. Os
    textos ficam fixos aqui, fora do codigo servido (tf.pendencias_na_tela): a camada ou a pasta pelo nome do laudo, a
    funcao pelo rotulo, e o indeterminado como "Outra funcao"."""
    nomes = {c['identidade']['layer_id']: c.get('nome') or '' for c in laudo['camadas']}
    textos = {'funcao': 'Escolha a função da camada.', 'coberta': TEXTO_COBERTA,
              'observacao': 'Escreva a observação.', 'regra': 'Escolha a regra de escala.',
              'ancora': 'Escolha a âncora.'}
    saida = []
    for x in tf.pendencias(laudo, dados, (dados or {}).get('quadro')):
        if x['tipo'] in ('funcao', 'coberta', 'observacao'):
            detalhe = nomes[x['camada']]
        elif 'funcao' in x:
            detalhe = _maiuscula(vf.ROTULO[x['funcao']])
        else:
            detalhe = 'Outra função: ' + nomes[x['camada']]
        saida.append((textos[x['tipo']], detalhe))
    return saida


# os nomes hostis do PSD, trocados por marcas curtas na foto guardada no teste
NOMES = {'{FORM}': amat.NOME_FORM, '{IMG}': amat.NOME_IMG, '{APOIO}': amat.NOME_APOIO}


def com_nomes(x):
    """A foto guardada com as marcas trocadas pelos nomes de verdade das camadas."""
    if isinstance(x, str):
        for marca, nome in NOMES.items():
            x = x.replace(marca, nome)
        return x
    if isinstance(x, list):
        return [com_nomes(v) for v in x]
    if isinstance(x, tuple):
        return tuple(com_nomes(v) for v in x)
    if isinstance(x, dict):
        return {k: com_nomes(v) for k, v in x.items()}
    return x


def camada(pg, lid):
    apag.clicar(pg, '#arvore button[data-camada="%d"]' % lid)


def funcao(pg, lid, f):
    camada(pg, lid)
    apag.clicar(pg, '#detalhe button[data-funcao="%s"]' % f)


def coberta(pg, lid, decisao):
    camada(pg, lid)
    apag.clicar(pg, '#detalhe button[data-coberta="%s"]' % decisao)


def indeterminado(pg, lid, observacao):
    funcao(pg, lid, 'indeterminado')
    apag.valor(pg, '#observacao', observacao)
    # a camada escolhida de novo: o painel e desenhado outra vez com a observacao guardada, e nao com a digitada
    camada(pg, lid)


def design(pg, chave, regra, x, y):
    art = "#resumo-design article[data-chave='%s']" % chave
    apag.clicar(pg, art + ' .funcao-ds-topo')
    apag.clicar(pg, art + " button[data-regra='%s']" % regra)
    apag.clicar(pg, art + " button[data-x='%s'][data-y='%s']" % (x, y))


def chaves_do_design(pg):
    """As chaves dos cartoes do Design system, na ordem da pagina ('f' + funcao, 'c' + camada no indeterminado)."""
    return pg.evaluate('() => Array.from(document.querySelectorAll("#resumo-design article[data-chave]"))'
                       '.map(a => a.dataset.chave)')


# a regra e a ancora de cada funcao no Design system; a funcao fora da lista (e o indeterminado) leva OUTRA
DESIGN = {'fundo': ('cover', 'centro', 'meio'), 'titulo': ('raiz_area', 'esquerda', 'topo'),
          'texto_de_apoio': ('raiz_area', 'esquerda', 'meio')}
OUTRA = ('raiz_area', 'direita', 'base')


def roteiro_do_job_novo(pg, ids, rascunho):
    """O roteiro fixo no job novo sem briefing (o PSD com as cobertas): [(etapa, foto, rascunho gravado)], uma foto
    depois de cada etapa. ids: {nome da camada: layer_id}; rascunho: le o rascunho do disco ({} sem ele)."""
    fotos = []

    def tirar(etapa, passo='funcoes'):
        fotos.append((etapa, foto(pg, passo), rascunho()))
    tirar('aberta')
    funcao(pg, ids[amat.NOME_FORM], 'titulo')
    tirar('pasta com titulo')
    coberta(pg, ids[COBERTA_ACEITA], 'aceita')
    coberta(pg, ids[COBERTA_INVERTIDA], 'inverte')
    tirar('cobertas decididas')
    indeterminado(pg, ids['quadrado-sintetico'], 'selo da campanha')
    tirar('indeterminado com observacao')
    funcao(pg, ids['fundo-sintetico'], 'fundo')
    funcao(pg, ids[amat.NOME_APOIO], 'texto_de_apoio')
    funcao(pg, ids['solto-sintetico'], 'fora_da_peca')
    tirar('funcoes completas')
    apag.passo(pg, 'design')
    design(pg, 'ftitulo', *DESIGN['titulo'])
    tirar('design pela metade', 'design')
    for chave in chaves_do_design(pg):
        if chave != 'ftitulo':
            design(pg, chave, *DESIGN.get(chave[1:], OUTRA))
    tirar('design completo', 'design')
    return fotos


def roteiro_do_job_com_briefing(pg, ids, rascunho):
    """O roteiro fixo no job do palco (o briefing de teste importado, as familias na tela): [(etapa, foto, rascunho
    gravado)]."""
    fotos = []

    def tirar(etapa, passo='funcoes'):
        fotos.append((etapa, foto(pg, passo), rascunho()))
    tirar('aberta')
    funcao(pg, ids[amat.NOME_FORM], 'titulo')
    tirar('pasta com titulo')
    funcao(pg, ids[amat.NOME_IMG], 'cta')
    tirar('camada da pasta trocada')
    indeterminado(pg, ids['quadrado-sintetico'], 'selo da campanha')
    funcao(pg, ids['fundo-sintetico'], 'fundo')
    funcao(pg, ids[amat.NOME_APOIO], 'texto_de_apoio')
    funcao(pg, ids['solto-sintetico'], 'fora_da_peca')
    tirar('funcoes completas')
    apag.passo(pg, 'design')
    for chave in chaves_do_design(pg):
        design(pg, chave, *DESIGN.get(chave[1:], OUTRA))
    tirar('design completo', 'design')
    return fotos
