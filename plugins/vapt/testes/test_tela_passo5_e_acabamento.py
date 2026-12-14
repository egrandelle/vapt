# -*- coding: utf-8 -*-
"""F8 (0.36.0, decisao 246), o passo 5 e o acabamento da tela, no Chromium sem janela (modo de teste).

Uma trava por decisao aprovada pelo Duda em 13/12 (so a pagina muda; nenhuma regra nem frase do servidor):
  - (1) o historico: "Histórico de salvamentos", a nota nova, "Salvamento N", "Salvamento N, data" no que mudou,
    "Nenhum salvamento ainda." e a linha dos formatos escondida quando o salvamento nao os registrou;
  - (2) a previa do passo 5 ocupa a altura util do painel (mais de 300 px a 1440 x 900), com "O que mudou" a vista,
    sem rolagem de lado nem para baixo nas janelas medidas, redesenhada quando a janela muda; o quadro vazio usa a
    mesma caixa;
  - (3) um chip por linha: o derivado diz "Pronto para render"; a cor diz a acao (ambar pede render, azul pode
    aprovar, verde aprovado, neutro so quando a falta do tipo e o que segura o formato e na familia sem confirmacao),
    com title e texto para o leitor de tela; os pontos de cor no resumo do topo; a falta do tipo vai ao motivo da
    linha, sem etiqueta separada; o chip da linha aberta sem contorno e com contraste de 4,5 ou mais nos dois temas;
  - (4) a falha de gravacao so no selo, cada uma com a sua frase (sem resposta, recusa sem motivo, recusa com motivo,
    leitura do rascunho, erro do Vapt depois das tentativas); o aviso acima dos botoes so na recusa com motivo do
    servidor e no clique recusado; a espera das Familias e a dica do rodape sem repetir a falha;
  - (5) o menor texto que o DA le tem 13 px em cada passo;
  - (6) as sobras: a medida do formato e o giro numa linha na tabela do passo 1 a 1000 px, com as Fontes do job
    embaixo; a frase da barra sai quando a escolha ou a familia muda; a Area segura diz para esperar a previa; a nota
    da oferta no singular com um elemento; o contraste dos chips no tema escuro.
Tudo sintetico: o KV da diagonal (apoio.estado_da_tela), o KV A nos sete formatos da F7 (sinteticos.kv_a_b), o job
da folha CSV (apoio.partida) e o job renderizado de apoio.aprovar. Nenhum job real.
"""
import contextlib
import json
import re
import sys
from pathlib import Path

import pytest

from apoio import aprovar as aapr
from apoio import copia_familias as acop
from apoio import estado_da_tela as aest
from apoio import job as ajob
from apoio import leitura as alei
from apoio import pagina as apag
from apoio import partida as apar
from apoio import servidor as asrv
from sinteticos import kv_a_b as KA
from vapt import humano, plataforma
from vapt.entrega import nucleo_aprovar
from vapt.job import nucleo
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import servidor as ts


PLAT = plataforma.obter()
TELA = Path(__file__).resolve().parents[1] / 'tela'
SO_WINDOWS = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')

# as frases da pagina aprovadas na maquete da F8 (tela.html e tela.js)
HISTORICO_TITULO = 'Histórico de salvamentos'
HISTORICO_NOTA = 'Só para consulta. São os salvamentos do briefing, o mais novo em cima. O rascunho não entra aqui.'
SEM_SALVAMENTOS = 'Nenhum salvamento ainda.'
PRONTO_PARA_RENDER = 'Pronto para render'
PEDE_RENDER, PODE_APROVAR = 'Pede render', 'Pode aprovar'
FALTA_TIPO_NO_MOTIVO = 'Falta o tipo de arquivo. Escolha JPEG ou PNG em O que eu li, nos valores de spec.'
SELO_ERRO = 'Não foi possível salvar a última escolha. Ela continua na tela, e o Vapt tenta de novo sozinho.'
SELO_ERRO_PARADO = ('Não foi possível salvar a última escolha. Ela continua na tela. '
                    'Faça uma mudança para tentar de novo.')
SELO_SEM_RESPOSTA = ('O Vapt não está respondendo. Confira se a janela do Vapt está aberta. A próxima escolha tenta de '
                     'novo.')
SE_A_FALHA_CONTINUAR = 'Se a falha continuar, feche esta janela e peça ao Claude para abrir a tela de novo.'
SELO_RECUSADA = 'O Vapt não aceitou a última escolha. Feche esta janela e peça ao Claude para abrir a tela de novo.'
SELO_COM_MOTIVO = 'A última escolha não foi salva. O motivo está no aviso, acima dos botões.'
SELO_LEITURA = 'A tela não conseguiu ler o rascunho. Feche esta janela e peça ao Claude para abrir a tela de novo.'
DICA_ESPERA_SALVAR = 'As famílias esperam a sua última escolha ser salva.'
SEGURA_ESPERA = 'Espere a prévia desta família chegar. Depois dela, a tela mostra se há área segura.'
SEGURA_SEM = 'Os arquivos desta família não têm área segura na folha.'
# 0.38.0 (n 248 (2)): sem a previa, a dica diz que ela nao veio
SEGURA_SEM_PREVIA = 'A prévia desta família não veio. Sem ela, a tela não sabe se há área segura.'
OFERTA_UM, OFERTA_VARIOS = 'Sai de todos os arquivos desta família.', 'Saem de todos os arquivos desta família.'
MOTIVO = 'O PSD foi lido de novo com esta janela aberta. Peça ao Claude para abrir a tela de novo.'
CLIQUE_SEM_GRAVAR = 'O clique não foi registrado porque a sua última escolha não foi salva.'  # tela.js, pedirAto

LETRA_MINIMA_PX = 13  # numero-neutro: decisao 246 (5)
PREVIA_ANTES_PX = 300  # numero-neutro: o teto da previa ate a 0.35.0
CONTRASTE_MINIMO = 4.5  # numero-neutro: WCAG AA, texto normal
JANELAS_5 = [(1280, 720), (1280, 800), (1440, 900), (1920, 1080)]

# os sete formatos da maquete da F7 (test_tela_barra_e_ajuda.py)
FORMATOS_F7 = [('v1080x1350', 1080, 1350), ('v1080x1920', 1080, 1920), ('v1080x2160', 1080, 2160),
               ('v300x600', 300, 600), ('q1080x1080', 1080, 1080), ('h2048x720', 2048, 720), ('f1920x192', 1920, 192)]
SEM_GALERIA, EM_PE = 'h2048x720', 'v1080x2160'


# ------------------------------------------------------------------ o que a pagina mede
# o menor texto lido: so o que tem texto proprio a vista; fora o texto da peca no palco e nas miniaturas, e os sinais
# dentro de circulo (::before e ::after nao entram, nao tem no proprio)
JS_MENOR_LETRA = r'''() => {
  const fora = n => n.closest(
    '.peca, .mini-palco, .ad-previa, .quadro-circulo, .especime-amostra, .amostra, svg, canvas');
  const lista = [];
  document.querySelectorAll('body *').forEach(n => {
    if (!Array.from(n.childNodes).some(c => c.nodeType === 3 && c.nodeValue.trim())) return;
    if (!n.getClientRects().length || n.closest('[hidden]')) return;
    const s = getComputedStyle(n);
    if (s.visibility === 'hidden' || s.display === 'none' || parseFloat(s.opacity) === 0) return;
    const r = n.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return;
    const f = parseFloat(s.fontSize); if (f === 0 || fora(n)) return;
    // o texto escondido da vista (o do leitor de tela) nao e lido na tela
    if (n.classList.contains('visualmente-oculto')) return;
    let k = 1; let p = n;
    while (p && p !== document.body) { const t = getComputedStyle(p).transform;
      if (t && t !== 'none') { const m = t.match(/matrix\(([^,]+),\s*([^,]+)/); if (m) k *= Math.hypot(+m[1], +m[2]); }
      p = p.parentElement; }
    lista.push([Math.round(f * k * 100) / 100, (n.id ? '#' + n.id : n.tagName.toLowerCase() + '.' +
      Array.from(n.classList).join('.')), n.textContent.trim().slice(0, 40)]);
  });
  lista.sort((a, b) => a[0] - b[0]);
  return lista.slice(0, 5);
}'''

JS_CONTRASTE = r'''(sels) => {
  const rgb = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (m) return m[1].split(',').map(x => parseFloat(x));
    const k = c.match(/color\(srgb ([^)]+)\)/); if (!k) return null;
    const p = k[1].replace('/', ' ').split(/\s+/).filter(Boolean).map(parseFloat);
    return [p[0] * 255, p[1] * 255, p[2] * 255].concat(p.length > 3 ? [p[3]] : []); };
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 :
    Math.pow((x + 0.055) / 1.055, 2.4); }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const fundo = n => { while (n) { const b = rgb(getComputedStyle(n).backgroundColor);
    if (b && (b.length < 4 || b[3] > 0.99)) return b;
    if (b && b[3] > 0) { const atras = fundo(n.parentElement) || [255, 255, 255];
      return b.slice(0, 3).map((x, i) => x * b[3] + atras[i] * (1 - b[3])); }
    n = n.parentElement; } return [255, 255, 255]; };
  const out = [];
  sels.forEach(sel => document.querySelectorAll(sel).forEach(n => { if (!n.getClientRects().length) return;
    const l1 = lum(rgb(getComputedStyle(n).color)), l2 = lum(fundo(n));
    out.push([sel, n.className, n.textContent.trim().slice(0, 30),
              Math.round(((Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05)) * 100) / 100]); }));
  return out;
}'''

JS_PREVIA = r'''() => { const q = document.querySelector('#formato-detalhe .ad-quadro');
  const a = document.getElementById('formato-detalhe'); if (!q) return null; const r = q.getBoundingClientRect();
  const mini = q.querySelector('.ad-previa'); const m = document.querySelector('#formato-detalhe .mudou');
  const ra = a.getBoundingClientRect();
  return {quadro: [r.width, r.height], painel: [a.clientWidth, a.clientHeight],
          rola_lado: a.scrollWidth > a.clientWidth + 1, rola_baixo: a.scrollHeight > a.clientHeight + 1,
          pagina_rola: document.documentElement.scrollWidth > innerWidth ||
            document.documentElement.scrollHeight > innerHeight,
          dentro: r.left >= ra.left - 0.5 && r.right <= ra.right + 0.5,
          mini: mini ? [mini.getBoundingClientRect().width, mini.getBoundingClientRect().height] : null,
          mudou_a_vista: m ? m.getBoundingClientRect().bottom <= ra.bottom + 0.5 : null,
          vazio: !q.querySelector('.ad-imagem, .ad-previa'), pronto: q.dataset.pronto || ''}; }'''

JS_LINHAS = r'''() => Array.from(document.querySelectorAll('#lista-formatos .linha-formato')).map(l => {
  const c = l.querySelector('.chip');
  return {id: l.dataset.formato, situacao: l.dataset.situacao, chips: l.querySelectorAll('.chip').length,
          texto: c.textContent, classe: c.className, title: c.title,
          leitor: Array.from(l.querySelectorAll('.visualmente-oculto')).map(n => n.textContent),
          etiquetas: l.querySelectorAll('.etiqueta-painel').length,
          motivo: l.querySelector('.linha-motivo').textContent,
          fundo: getComputedStyle(c).backgroundColor, cor: getComputedStyle(c).color,
          contorno: [getComputedStyle(c).boxShadow, getComputedStyle(c).outlineStyle,
                     getComputedStyle(c).borderTopColor]}; })'''

# as cores da pagina, pelo nome da variavel, no tema aberto
JS_COR = '''v => { const n = document.createElement("span"); n.style.color = "var(" + v + ")";
  document.body.appendChild(n);
  const c = getComputedStyle(n).color; n.remove(); return c; }'''
JS_FUNDO = '''v => { const n = document.createElement("span"); n.style.backgroundColor = "var(" + v + ")";
  document.body.appendChild(n); const c = getComputedStyle(n).backgroundColor; n.remove(); return c; }'''

JS_ABRIR = '''f => document.querySelector(
  '#lista-formatos .linha-formato[data-formato="' + f + '"] .linha-abrir').click()'''
JS_QUADRO_PRONTO = ('() => { const q = document.querySelector("#formato-detalhe .ad-quadro"); '
                    'return q && q.dataset.pronto ? "1" : ""; }')

JS_FALHA = '''() => ({selo: document.getElementById("selo").textContent, title: document.getElementById("selo").title,
  estado: document.getElementById("selo").dataset.estado,
  aviso: document.getElementById("aviso-acoes").hidden ? null : document.getElementById("aviso-acoes").textContent,
  dica: document.getElementById("dica-acoes").textContent,
  espera: (document.getElementById("espera-texto") || {}).textContent || null})'''
JS_SELO_ERRO = '() => document.getElementById("selo").dataset.estado === "erro" ? "1" : ""'

# revisao da F8: a previa do passo 5 muda de escala no lugar, sem montar as pecas de novo
JS_MARCAR_PREVIA = '''() => { const m = document.querySelector('#formato-detalhe .ad-previa .mundo');
  m.dataset.marca = '1'; return m.style.transform; }'''
JS_MESMA_PREVIA = '''() => { const p = document.querySelector('#formato-detalhe .ad-previa');
  const m = p.querySelector('.mundo');
  return {marca: m.dataset.marca || '', escondida: p.getAttribute('aria-hidden'), escala: m.style.transform}; }'''
# a faixa de avisos do topo, posta e tirada como mostrarAvisos a poe (tela.js); devolve a altura dela
JS_FAIXA = '''mostrar => { const n = document.getElementById('avisos-tela'); n.textContent = '';
  if (mostrar) { const a = document.createElement('p'); a.className = 'aviso-tela'; a.textContent = 'Aviso de teste.';
    n.appendChild(a); }
  n.hidden = !mostrar; return n.getBoundingClientRect().height; }'''
JS_PAINEL_SEM_ROLAGEM = ('() => { const a = document.getElementById("formato-detalhe"); '
                         'return a.scrollHeight > a.clientHeight + 1 ? "" : "1"; }')
JS_ROLAR_E_FOCAR = '''() => { const a = document.getElementById('formato-detalhe');
  a.scrollTop = a.scrollHeight;
  const f = Array.from(a.querySelectorAll('button, a[href], [tabindex]')).filter(n => n.getClientRects().length).pop();
  if (f) { f.dataset.marca = '1'; f.focus({preventScroll: true}); }
  a.lastElementChild.dataset.marca = '1';
  return {topo: a.scrollTop, foco: !!f}; }'''
JS_ROLAGEM = '''() => { const a = document.getElementById('formato-detalhe'); const f = document.activeElement;
  return {topo: a.scrollTop, foco: !!(f && f.dataset && f.dataset.marca === '1' && a.contains(f)),
          ultimo: a.lastElementChild.dataset.marca || ''}; }'''
# o botao de um ato, como test_tela_ato_espera_o_rascunho (o ato nunca chega ao servidor aqui)
JS_BOTAO_DO_ATO = '''() => { const b = document.createElement("button"); b.type = "button"; b.id = "ato-de-teste";
    b.className = "botao"; b.textContent = "Confirmar família"; b.dataset.ato = "familia";
    b.dataset.dados = JSON.stringify({familia: "teste"}); document.body.appendChild(b); b.click(); }'''
JS_ATO_LIVRE = '() => document.getElementById("ato-de-teste").getAttribute("aria-busy") === "true" ? "" : "1"'
# a reserva da explicacao da regra no passo 3, em linhas, no cartao aberto
JS_RESERVA_DA_REGRA = '''() => { const e = Array.from(document.querySelectorAll('#resumo-design .explica-regra'))
  .find(n => n.getClientRects().length);
  if (!e) return null; const cs = getComputedStyle(e);
  return [parseFloat(cs.minHeight) / parseFloat(cs.lineHeight), e.getBoundingClientRect().width]; }'''
# a folga de Margem e Area segura e o miolo da barra (o tamanho que as @container barra leem)
JS_FOLGA_DA_BARRA = '''() => { const b = document.getElementById('barra-edicao'); const cs = getComputedStyle(b);
  const blocos = Array.from(document.querySelectorAll('#barra-alinhar .barra-bloco'))
    .filter(n => n.getClientRects().length).map(n => Math.round(n.getBoundingClientRect().top));
  return {miolo: b.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight),
          folga: ['ed-ref-margem', 'ed-ref-segura'].map(i => getComputedStyle(document.getElementById(i)).paddingLeft),
          uma_linha: blocos.length > 0 && new Set(blocos).size === 1}; }'''


# ------------------------------------------------------------------ os jobs e a pagina
@pytest.fixture(scope='module')
def modelo_salvo(tmp_path_factory):
    return aest.modelo_salvo(tmp_path_factory.mktemp('f8-salvo'))


@pytest.fixture(scope='module')
def modelo_derivado(tmp_path_factory):
    return aest.modelo_derivado(tmp_path_factory.mktemp('f8-derivado'))


@pytest.fixture(scope='module')
def job_csv(tmp_path_factory):
    """O job da folha CSV, sem briefing salvo: a tabela do passo 1 e o historico vazio."""
    job, _f = apar.criar(tmp_path_factory.mktemp('f8-csv'),
                         folhas={'portal/folha.csv': 'Formato\n1080x1920\n300x600\n'})
    return job


@pytest.fixture(scope='module')
def job_f7(tmp_path_factory):
    if PLAT.nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    antes = KA.FORMATOS
    KA.FORMATOS = FORMATOS_F7
    try:
        j = KA.criar_job(tmp_path_factory.mktemp('f8-f7'), 'a')
    finally:
        KA.FORMATOS = antes
    j['el'] = {papel: 'el%d' % lid for papel, lid in j['ids'].items()}
    return j


@pytest.fixture(scope='module')
def job_renderizado(tmp_path_factory):
    """Os tres formatos renderizados (pode aprovar) e o mesma aprovado pelo nucleo, com o selo de teste da tela."""
    if sys.platform != 'win32':
        pytest.skip('o isolador dos filhos roda no Windows')
    job = aapr.renderizado(tmp_path_factory)
    sessao = humano.abrir_sessao_tela(teste=True)
    try:
        with nucleo.Trava(job):
            conf = nucleo_aprovar.conferir(job, ['mesma'])
            d = humano.exigir_tela('aprovar', sessao, confirmado=True)
            nucleo_aprovar.confirmar(job, ['mesma'], nucleo_aprovar.vista(conf), d)
    finally:
        humano.fechar_sessao_tela(sessao)
    return job


def _rascunho_f7(j):
    """O rascunho do job da F7 com o passo 2 feito e as familias sem nada; devolve o conteudo da tela."""
    job = j['job']
    ajob.limpar_rascunho(job)
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        fams = {gid: {'versao': None, 'confirmada': False, 'edicoes': [], 'quebras': []}
                for gid in conteudo['familias']}
        corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': fams}, **KA.passo_2(j['funcoes']))
        assert asrv.escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
    finally:
        s.parar()
    return te.montar(job)


@contextlib.contextmanager
def _pagina(job, janela, passo=None, *, tema=None, rotas=(), conteudo=None, erros_aceitos=False):
    """O servidor da tela no modo de teste e a pagina; os erros de script da pagina fazem o teste falhar."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    conteudo = conteudo or te.montar(job)
    navegador.apontar_playwright()
    erros = []
    srv = asrv.servidor_tela(job, conteudo)
    try:
        with sync_playwright() as pw:
            nav = apag.lancar(pw)
            try:
                p = apag.Pagina.abrir(nav, srv, janela=janela, passo=None, tema=tema, rotas=list(rotas))
                p.pg.on('pageerror', lambda e: erros.append(str(e)))
                p.conteudo = conteudo
                if passo:
                    p.passo(passo)
                yield p
            finally:
                nav.close()
    finally:
        srv.parar()
    assert erros_aceitos or not erros, erros


def _abrir_formato(pg, fid):
    pg.evaluate(JS_ABRIR, fid)
    apag.esperar(pg, JS_QUADRO_PRONTO)
    apag.quadros(pg, 3)


def _estado_mexido(mexer):
    """A rota do estado com o painel mexido como o servidor o mandaria (mexer(formatos) muda a lista)."""
    def tratar(route):
        r = route.fetch()
        dados = json.loads(r.text())
        mexer((dados.get('painel') or {}).get('formatos') or [])
        route.fulfill(response=r, body=json.dumps(dados).encode('utf-8'))
    return ('**/api/estado', tratar)


def _menor_letra(pg):
    menor = pg.evaluate(JS_MENOR_LETRA)
    return menor[0][0] if menor else None, menor


# ------------------------------------------------------------------ na fonte da pagina
def test_frases_e_letra_minima_na_fonte_da_pagina():
    js = (TELA / 'tela.js').read_text(encoding='utf-8')
    html = (TELA / 'tela.html').read_text(encoding='utf-8')
    css = (TELA / 'tela.css').read_text(encoding='utf-8')
    # (1) o titulo e a nota do historico
    assert '<h2 id="t-historico">%s</h2>' % HISTORICO_TITULO in html
    assert '<p class="nota historico-nota">%s</p>' % HISTORICO_NOTA in html
    for velho in ('Versões do briefing', 'Nenhuma versão salva ainda.', 'Cada versão diz quando foi salva'):
        assert velho not in html and velho not in js, velho
    # (3) a etiqueta separada da falta do tipo saiu
    assert "'Falta o tipo de arquivo'" not in js and 'etiqueta-painel' not in js
    # (4) as frases do selo e a do aviso que saiu
    for frase in (SELO_SEM_RESPOSTA, SELO_RECUSADA, SELO_COM_MOTIVO, SELO_LEITURA, SE_A_FALHA_CONTINUAR,
                  DICA_ESPERA_SALVAR, SEGURA_ESPERA, OFERTA_UM, FALTA_TIPO_NO_MOTIVO, PRONTO_PARA_RENDER):
        assert frase in js, frase
    for velho in ('A tela perdeu a conexão', 'o Vapt tenta salvar de novo sozinho',
                  'Faça uma mudança para salvar de novo'):
        assert velho not in js, velho
    # (5) nenhum tamanho de letra abaixo de 13 px fora dos sinais dentro de circulo
    sem_coment = re.sub(r'/\*.*?\*/', lambda m: '\n' * m.group(0).count('\n'), css, flags=re.S)
    pequenos = []
    for bloco in re.finditer(r'([^{}]+)\{([^{}]*)\}', sem_coment):
        seletor = ' '.join(bloco.group(1).split())
        for d in re.finditer(r'font(?:-size)?\s*:\s*([^;]*)', bloco.group(2)):
            if any(float(n) < LETRA_MINIMA_PX for n in re.findall(r'(\d+(?:\.\d+)?)px', d.group(1))):
                pequenos.append(seletor)
    assert sorted(pequenos) == sorted(['.passos button::before', '.aviso-acoes::before', '.quadro-circulo',
                                       '.variante::after']), pequenos
    assert re.search(r'--t-12:\s*13px;', css)


# ------------------------------------------------------------------ (1) o historico de salvamentos
def test_historico_de_salvamentos_e_a_linha_sem_registro_escondida(modelo_salvo, tmp_path):
    job, _f = aest.salvo(modelo_salvo, tmp_path)
    conteudo = te.montar(job)
    servido = conteudo['estado']['painel']['historico']
    assert [h['formatos'] is None for h in servido] == [False, True], servido  # o salvamento 1 nao registrou
    with _pagina(job, (1440, 900), 'formatos', conteudo=conteudo) as p:
        pg = p.pg
        h = pg.evaluate('''() => ({titulo: document.getElementById("t-historico").textContent,
          nota: document.querySelector(".historico-nota").textContent,
          itens: Array.from(document.querySelectorAll("#historico-versoes li")).map(l => ({
            numero: l.querySelector(".versao-numero").textContent,
            formatos: l.querySelector(".versao-formatos") ? l.querySelector(".versao-formatos").textContent : null,
            texto: l.innerText}))})''')
        assert h['titulo'] == HISTORICO_TITULO and h['nota'] == HISTORICO_NOTA, h
        assert [x['numero'] for x in h['itens']] == ['Salvamento %d' % x['versao'] for x in servido], h
        assert h['itens'][0]['formatos'] == servido[0]['formatos_texto'], h
        # o salvamento sem os formatos registrados nao diz nada sobre eles
        assert h['itens'][1]['formatos'] is None and te.SEM_AFETADOS_REGISTRADOS not in h['itens'][1]['texto'], h
        assert 'Versão' not in ' '.join(x['numero'] for x in h['itens'])
        # o que mudou diz o salvamento e a data
        fid = next(f['id'] for f in conteudo['estado']['painel']['formatos'] if f.get('mudou'))
        _abrir_formato(pg, fid)
        mudou = pg.evaluate('() => document.querySelector("#formato-detalhe .mudou-versao").textContent')
        assert re.match(r'^Salvamento \d+, \d{2}/\d{2}/\d{4}, \d{2}:\d{2}$', mudou), mudou


def test_historico_vazio_diz_nenhum_salvamento(job_csv):
    with _pagina(job_csv, (1440, 900)) as p:
        pg = p.pg
        # o passo 5 sem layout nenhum nao da o sinal do painel pronto do apoio: a aba e clicada direto
        pg.evaluate('() => document.querySelector("#passos [data-passo=formatos]").click()')
        apag.esperar(pg, '() => document.querySelector("#historico-versoes") && '
                         'document.querySelector("#historico-versoes").textContent ? "1" : ""')
        assert pg.evaluate('() => document.getElementById("historico-versoes").textContent') == SEM_SALVAMENTOS


# ------------------------------------------------------------------ (2) a previa do passo 5
def test_previa_ocupa_o_painel_e_acompanha_a_janela(modelo_salvo, tmp_path):
    job, _f = aest.salvo(modelo_salvo, tmp_path)
    with _pagina(job, (1440, 900), 'formatos') as p:
        pg = p.pg
        fid = pg.evaluate('() => document.querySelector("#lista-formatos .linha-formato[data-situacao=derivado]")'
                          '.dataset.formato')
        _abrir_formato(pg, fid)
        medidas = {}
        for w, h in JANELAS_5:
            apag.redimensionar(pg, w, h)
            apag.quadros(pg, 3)
            m = medidas[(w, h)] = pg.evaluate(JS_PREVIA)
            assert m['pronto'] and m['mini'], (w, h, m)
            # sem rolagem de lado nem para baixo, o quadro dentro do painel e o que mudou a vista
            assert not m['rola_lado'] and not m['rola_baixo'] and not m['pagina_rola'] and m['dentro'], (w, h, m)
            assert m['mudou_a_vista'] in (True, None), (w, h, m)
            # a previa se desenha na caixa do quadro
            assert abs(m['mini'][0] - m['quadro'][0]) < 1 and abs(m['mini'][1] - m['quadro'][1]) < 1, (w, h, m)
        # a 1440 x 900 a previa passa dos 300 px de antes
        assert medidas[(1440, 900)]['quadro'][1] > PREVIA_ANTES_PX + 100, medidas[(1440, 900)]
        # a janela que muda de tamanho: a caixa acompanha, e a previa muda de escala nela. Revisao da F8: as pecas
        # nao sao montadas de novo (o painel tem aria-live, e a previa e so desenho para o leitor de tela)
        escala = pg.evaluate(JS_MARCAR_PREVIA)
        apag.redimensionar(pg, 1440, 700)
        apag.quadros(pg, 4)
        baixa = pg.evaluate(JS_PREVIA)
        assert baixa['quadro'][1] < medidas[(1440, 900)]['quadro'][1] - 50, (baixa, medidas[(1440, 900)])
        assert not baixa['rola_lado'] and not baixa['rola_baixo'], baixa
        assert abs(baixa['mini'][1] - baixa['quadro'][1]) < 1, baixa
        mesma = pg.evaluate(JS_MESMA_PREVIA)
        assert mesma['marca'] == '1' and mesma['escondida'] == 'true' and mesma['escala'] != escala, (mesma, escala)
        apag.redimensionar(pg, 1440, 900)
        apag.quadros(pg, 4)
        de_volta = pg.evaluate(JS_PREVIA)
        assert abs(de_volta['quadro'][1] - medidas[(1440, 900)]['quadro'][1]) < 2, (de_volta, medidas[(1440, 900)])
        menor, lista = _menor_letra(pg)
        assert menor >= LETRA_MINIMA_PX, lista
        # o formato deitado: a largura limita a previa, com 24 px de folga de cada lado do painel
        _abrir_formato(pg, 'f1920x1080')
        apag.quadros(pg, 3)
        d = pg.evaluate(JS_PREVIA)
        assert d['pronto'] and d['mini'] and not d['rola_lado'] and d['dentro'], d
        assert abs(d['quadro'][0] - (d['painel'][0] - 48)) < 2, d  # numero-neutro: 24 px de cada lado


def _derivado(pg):
    return pg.evaluate('() => document.querySelector("#lista-formatos .linha-formato[data-situacao=derivado]")'
                       '.dataset.formato')


def test_previa_acompanha_o_painel_com_a_janela_parada(modelo_salvo, tmp_path):
    """Revisao da F8 (5.5): a faixa de avisos do topo entra e sai com a janela parada (depois de um render, pelo
    mostrarAvisos). A previa acompanha a altura nova do painel, sem rolagem para baixo. A faixa e posta aqui como o
    mostrarAvisos a poe."""
    job, _f = aest.salvo(modelo_salvo, tmp_path)
    with _pagina(job, (1440, 900), 'formatos') as p:
        pg = p.pg
        _abrir_formato(pg, _derivado(pg))
        antes = pg.evaluate(JS_PREVIA)
        assert not antes['rola_baixo'], antes
        faixa = pg.evaluate(JS_FAIXA, True)
        assert faixa > 10, faixa  # numero-neutro: px, uma linha de aviso
        apag.esperar(pg, JS_PAINEL_SEM_ROLAGEM, teto_s=5)
        apag.quadros(pg, 3)
        com = pg.evaluate(JS_PREVIA)
        assert com['quadro'][1] < antes['quadro'][1] - faixa / 2, (com, antes, faixa)
        assert abs(com['mini'][1] - com['quadro'][1]) < 1 and not com['rola_lado'], com
        pg.evaluate(JS_FAIXA, False)
        apag.esperar(pg, '() => Math.abs(document.querySelector("#formato-detalhe .ad-quadro")'
                         '.getBoundingClientRect().height - %f) < 2 ? "1" : ""' % antes['quadro'][1], teto_s=5)


def test_previa_guarda_a_rolagem_e_o_foco_do_painel(modelo_salvo, tmp_path):
    """Revisao da F8 (5.5): na janela baixa os 300 px de minimo da previa fazem o painel rolar. O DA rola ate o fim
    e deixa o foco no painel; a janela muda: a rolagem, o foco e o resto do detalhe ficam."""
    job, _f = aest.salvo(modelo_salvo, tmp_path)
    with _pagina(job, (1280, 560), 'formatos') as p:
        pg = p.pg
        _abrir_formato(pg, _derivado(pg))
        assert pg.evaluate(JS_PREVIA)['rola_baixo']
        antes = pg.evaluate(JS_ROLAR_E_FOCAR)
        assert antes['topo'] > 0, antes
        apag.redimensionar(pg, 1280, 540)
        apag.quadros(pg, 4)
        depois = pg.evaluate(JS_ROLAGEM)
        assert abs(depois['topo'] - antes['topo']) < 2 and depois['ultimo'] == '1', (antes, depois)
        assert depois['foco'] or not antes['foco'], (antes, depois)


def test_quadro_vazio_usa_a_mesma_caixa(modelo_derivado, tmp_path):
    job = aest.derivado(modelo_derivado, tmp_path)
    with _pagina(job, (1440, 900), 'formatos') as p:
        pg = p.pg
        for fid in pg.evaluate('() => Array.from(document.querySelectorAll("#lista-formatos .linha-formato"))'
                               '.map(l => l.dataset.formato)'):
            _abrir_formato(pg, fid)
            m = pg.evaluate(JS_PREVIA)
            assert m['vazio'] and not m['rola_lado'] and not m['rola_baixo'], (fid, m)
            # o formato em pe ocupa a altura util, como a previa (antes o vazio tinha 300 px)
            if fid == 'f1080x1920':
                assert m['quadro'][1] > PREVIA_ANTES_PX + 100, (fid, m)


# ------------------------------------------------------------------ (3) um chip por linha
def test_um_chip_por_linha_com_pronto_para_render_e_a_cor_da_acao(modelo_salvo, tmp_path):
    job, _f = aest.salvo(modelo_salvo, tmp_path)
    with _pagina(job, (1440, 900), 'formatos') as p:
        pg = p.pg
        ambar_fundo, ambar = pg.evaluate(JS_FUNDO, '--warn-bg'), pg.evaluate(JS_COR, '--warn')
        linhas = pg.evaluate(JS_LINHAS)
        assert linhas and all(x['situacao'] == 'derivado' for x in linhas), linhas
        for x in linhas:
            assert x['chips'] == 1 and x['etiquetas'] == 0, x
            assert x['texto'] == PRONTO_PARA_RENDER and 'chip-pede' in x['classe'].split(), x
            assert x['title'] == PEDE_RENDER and x['leitor'] == [PEDE_RENDER], x
            assert (x['fundo'], x['cor']) == (ambar_fundo, ambar), x
        # o detalhe repete o mesmo chip
        _abrir_formato(pg, linhas[0]['id'])
        d = pg.evaluate('() => { const c = document.querySelector("#formato-detalhe .chip"); return [c.textContent, '
                        'c.className, c.title, document.querySelectorAll("#formato-detalhe .chip").length]; }')
        assert d[0] == PRONTO_PARA_RENDER and 'chip-pede' in d[1] and d[2] == PEDE_RENDER and d[3] == 1, d
        # o resumo do topo: cada parte numa peca so, e o ponto ambar antes do que pede render
        r = pg.evaluate('''() => Array.from(document.querySelectorAll("#painel-resumo .resumo-parte")).map(n => [
          n.className, n.textContent, getComputedStyle(n).whiteSpace, getComputedStyle(n, "::before").backgroundColor,
          getComputedStyle(n, "::before").content])''')
        assert all(x[2] == 'nowrap' for x in r), r
        pede = [x for x in r if 'resumo-pede' in x[0]]
        assert len(pede) == 1 and pede[0][1].startswith('%d ' % len(linhas)) and pede[0][3] == ambar, r
        assert all(x[4] in ('none', 'normal') for x in r if 'resumo-pede' not in x[0] and 'resumo-pode' not in x[0]), r


def test_falta_do_tipo_vai_ao_motivo_e_o_neutro_so_onde_ela_segura(modelo_salvo, tmp_path):
    job, _f = aest.salvo(modelo_salvo, tmp_path)
    ids = [f['id'] for f in te.montar(job)['estado']['painel']['formatos']]
    assert len(ids) >= 3, ids

    def mexer(formatos):
        por_id = {f['id']: f for f in formatos}
        # o primeiro pede render e falta o tipo: a pagina junta a falta ao motivo
        por_id[ids[0]]['falta_tipo'] = True
        # o segundo so a falta do tipo segura (render em dia, poderia ser aprovado): o servidor troca o motivo
        por_id[ids[1]].update(situacao='renderizado', rotulo=te.ROTULOS_DA_SITUACAO['renderizado'], falta_tipo=True,
                              render_em_dia=True, pede_render=False, pode_aprovar=False,
                              motivo=te.FALTA_TIPO_DE_ARQUIVO)
        # o terceiro aprovado sem o tipo: a cor dele fica a do aprovado
        por_id[ids[2]].update(situacao=te.SITUACAO_APROVADO, rotulo=te.ROTULOS_DA_SITUACAO[te.SITUACAO_APROVADO],
                              falta_tipo=True, render_em_dia=True, pede_render=False, pode_aprovar=False,
                              motivo=te.MOTIVOS_DO_PAINEL[te.SITUACAO_APROVADO])
    with _pagina(job, (1440, 900), 'formatos', rotas=[_estado_mexido(mexer)]) as p:
        pg = p.pg
        neutro = pg.evaluate(JS_FUNDO, '--chip')
        linhas = {x['id']: x for x in pg.evaluate(JS_LINHAS)}
        assert all(x['chips'] == 1 and x['etiquetas'] == 0 for x in linhas.values()), linhas
        assert not pg.evaluate('() => Array.from(document.querySelectorAll("#lista-formatos .chip"))'
                               '.some(c => c.textContent.indexOf("Falta o tipo") >= 0)')
        a, b, c = linhas[ids[0]], linhas[ids[1]], linhas[ids[2]]
        assert a['texto'] == PRONTO_PARA_RENDER and 'chip-pede' in a['classe'], a
        assert a['motivo'] == te.MOTIVOS_DO_PAINEL['derivado'] + ' ' + FALTA_TIPO_NO_MOTIVO, a
        assert 'chip-sem-acao' in b['classe'].split() and b['fundo'] == neutro and b['title'] == '', b
        assert b['motivo'] == te.FALTA_TIPO_DE_ARQUIVO and b['leitor'] == [], b
        assert 'chip-sem-acao' not in c['classe'].split() and 'chip-aprovado' in c['classe'].split(), c
        assert c['fundo'] != neutro and c['motivo'].endswith(FALTA_TIPO_NO_MOTIVO), c


def test_familia_sem_confirmacao_fica_neutra_no_passo_5(modelo_salvo, tmp_path):
    job, _f = aest.salvo(modelo_salvo, tmp_path)
    ids = [f['id'] for f in te.montar(job)['estado']['painel']['formatos']]
    sem = te.vmot.FAMILIA_SEM_CONFIRMACAO

    def mexer(formatos):
        f = next(x for x in formatos if x['id'] == ids[0])
        f.update(situacao=sem, rotulo=te.ROTULOS_DA_SITUACAO[sem], pede_render=False, pode_aprovar=False)
    with _pagina(job, (1440, 900), 'formatos', rotas=[_estado_mexido(mexer)]) as p:
        pg = p.pg
        neutro, ambar_fundo = pg.evaluate(JS_FUNDO, '--chip'), pg.evaluate(JS_FUNDO, '--warn-bg')
        x = next(x for x in pg.evaluate(JS_LINHAS) if x['id'] == ids[0])
        assert x['texto'] == te.ROTULOS_DA_SITUACAO[sem] and x['fundo'] == neutro != ambar_fundo, x


@SO_WINDOWS
def test_chips_de_pode_aprovar_e_aprovado_nos_dois_temas(job_renderizado):
    for tema in ('light', 'dark'):
        with _pagina(job_renderizado, (1440, 900), 'formatos', tema=tema) as p:
            pg = p.pg
            linhas = {x['id']: x for x in pg.evaluate(JS_LINHAS)}
            azul = pg.evaluate(JS_COR, '--link')
            assert linhas['mesma']['texto'] == te.ROTULOS_DA_SITUACAO[te.SITUACAO_APROVADO], linhas
            assert 'chip-aprovado' in linhas['mesma']['classe'] and linhas['mesma']['title'] == '', linhas
            assert linhas['mesma']['leitor'] == [], linhas
            for fid in ('perto', 'giro'):
                x = linhas[fid]
                assert x['chips'] == 1 and 'chip-pode' in x['classe'].split(), x
                assert x['title'] == PODE_APROVAR and x['leitor'] == [PODE_APROVAR], x
            r = pg.evaluate('''() => Array.from(document.querySelectorAll("#painel-resumo .resumo-pode")).map(n =>
              getComputedStyle(n, "::before").backgroundColor)''')
            assert r == [azul], r
            # a linha aberta: o mesmo chip, sem contorno, e o contraste de 4,5 ou mais nos chips e no resumo
            _abrir_formato(pg, 'giro')
            aberta = next(x for x in pg.evaluate(JS_LINHAS) if x['id'] == 'giro')
            # o contorno do chip e transparente como o de toda linha (o chip nao parece botao)
            assert aberta['contorno'] == ['none', 'none', 'rgba(0, 0, 0, 0)'], aberta
            contrastes = pg.evaluate(JS_CONTRASTE, ['#lista-formatos .chip', '#formato-detalhe .chip',
                                                    '#painel-resumo .resumo-parte'])
            assert len(contrastes) >= 4 and all(c[3] >= CONTRASTE_MINIMO for c in contrastes), (tema, contrastes)


def test_contraste_dos_chips_neutros_no_escuro(modelo_derivado, modelo_salvo, tmp_path):
    job = aest.derivado(modelo_derivado, tmp_path / 'derivado')
    with _pagina(job, (1440, 900), 'formatos', tema='dark') as p:
        c = p.pg.evaluate(JS_CONTRASTE, ['#lista-formatos .chip', '#formato-detalhe .chip'])
        assert c and all(x[3] >= CONTRASTE_MINIMO for x in c), c
    job, _f = aest.salvo(modelo_salvo, tmp_path / 'salvo')
    with _pagina(job, (1440, 900), 'formatos', tema='dark') as p:
        c = p.pg.evaluate(JS_CONTRASTE, ['#lista-formatos .chip', '#formato-detalhe .chip',
                                         '#painel-resumo .resumo-parte'])
        assert c and all(x[3] >= CONTRASTE_MINIMO for x in c), c


# ------------------------------------------------------------------ (4) a falha de gravacao so no selo
def _rota_rascunho(modo):
    def tratar(route):
        if route.request.method == 'GET' or modo['modo'] == 'ok':
            return route.continue_()
        modo['gravacoes'] = modo.get('gravacoes', 0) + 1
        if modo['modo'] == 'preso':
            modo.setdefault('presos', []).append(route)
            return None
        if modo['modo'] == 'fora':
            return route.abort('connectionrefused')
        if modo['modo'] == '403':
            return route.fulfill(status=403, body='')
        if modo['modo'] == 'motivo':
            return route.fulfill(status=409, content_type='application/json; charset=utf-8',
                                 body=json.dumps({'motivo': MOTIVO}, ensure_ascii=False))
        return route.fulfill(status=500, body='')
    return tratar


def _mudar_funcao(pg, i):
    """Uma funcao trocada no passo 2: e uma escolha, que vai ao rascunho."""
    pg.evaluate('i => { const bs = document.querySelectorAll("#arvore button[data-camada]"); '
                'bs[i % bs.length].click(); }',
                i)
    apag.quadros(pg, 2)
    pg.evaluate('i => { const bs = Array.from(document.querySelectorAll("#detalhe button[data-funcao]"))'
                '.filter(b => b.getAttribute("aria-pressed") !== "true"); bs[i % bs.length].click(); }', i)


@pytest.mark.parametrize('modo,selo,aviso', [
    ('fora', SELO_SEM_RESPOSTA, False),
    ('403', SELO_RECUSADA, False),
    ('motivo', SELO_COM_MOTIVO, True)], ids=['sem-resposta', 'recusa-sem-motivo', 'recusa-com-motivo'])
def test_cada_falha_de_gravacao_tem_a_sua_frase_no_selo(modelo_derivado, tmp_path, modo, selo, aviso):
    job = aest.derivado(modelo_derivado, tmp_path)
    estado = {'modo': modo}
    with _pagina(job, (1440, 900), 'funcoes', erros_aceitos=True) as p:
        pg = p.pg
        pg.route(re.compile(r'.*/api/rascunho$'), _rota_rascunho(estado))
        _mudar_funcao(pg, 0)
        apag.esperar(pg, JS_SELO_ERRO, teto_s=20)
        apag.quadros(pg, 3)
        f = pg.evaluate(JS_FALHA)
        assert f['selo'] == selo, f
        if modo == 'fora':
            assert f['title'] == SELO_SEM_RESPOSTA + ' ' + SE_A_FALHA_CONTINUAR, f
        else:
            assert f['title'] == selo, f
        if aviso:
            assert f['aviso'] and MOTIVO in f['aviso'] and 'não foi salva' in f['aviso'], f
        else:
            assert f['aviso'] is None, f
        # a recusa sem motivo nao fica tentando: o selo nao volta a "Salvando" sozinho
        if modo == '403':
            gravacoes = estado['gravacoes']
            pg.wait_for_timeout(2500)  # numero-neutro: passa a primeira e a segunda tentativa (1 s e 2 s)
            assert pg.evaluate(JS_FALHA)['selo'] == SELO_RECUSADA
            assert estado['gravacoes'] == gravacoes, (gravacoes, estado)
        # a escolha seguinte grava, e a falha sai do selo e do aviso
        estado['modo'] = 'ok'
        _mudar_funcao(pg, 1)
        apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "salvo" ? "1" : ""', teto_s=20)
        f = pg.evaluate(JS_FALHA)
        assert f['selo'] == 'Salvo no rascunho' and f['aviso'] is None, f


def _clicar_num_ato(pg, estado):
    """Um ato clicado com a escolha sem salvar: ele grava de novo antes de ir, a gravacao falha, e ele nao vai."""
    gravacoes = estado['gravacoes']
    pg.evaluate(JS_BOTAO_DO_ATO)
    apag.ate_que(pg, lambda: estado['gravacoes'] > gravacoes)
    apag.esperar(pg, JS_ATO_LIVRE)
    apag.quadros(pg, 2)
    return pg.evaluate(JS_FALHA)


def test_clique_com_o_vapt_fora_deixa_a_frase_dele_no_selo(modelo_derivado, tmp_path):
    """Revisao da F8 (T4, achado 20 da maquete): o clique feito com a janela do Vapt fora. Nenhuma tentativa vem
    sozinha: o selo segue com o que fazer (a frase do Vapt fora), e o title junta a frase do clique."""
    job = aest.derivado(modelo_derivado, tmp_path)
    estado = {'modo': 'fora'}
    with _pagina(job, (1440, 900), 'funcoes', erros_aceitos=True) as p:
        pg = p.pg
        pg.route(re.compile(r'.*/api/rascunho$'), _rota_rascunho(estado))
        _mudar_funcao(pg, 0)
        apag.esperar(pg, JS_SELO_ERRO, teto_s=20)
        f = _clicar_num_ato(pg, estado)
        assert f['selo'] == SELO_SEM_RESPOSTA and f['aviso'] is None, f
        assert f['title'] == ' '.join((CLIQUE_SEM_GRAVAR, SELO_SEM_RESPOSTA, SE_A_FALHA_CONTINUAR)), f


def test_leitura_do_rascunho_que_falha_na_abertura(modelo_derivado, tmp_path):
    job = aest.derivado(modelo_derivado, tmp_path)

    def leitura(route):
        if route.request.method == 'GET':
            return route.fulfill(status=500, body='')
        return route.continue_()
    with _pagina(job, (1440, 900), rotas=[(re.compile(r'.*/api/rascunho$'), leitura)], erros_aceitos=True) as p:
        apag.esperar(p.pg, JS_SELO_ERRO, teto_s=20)
        f = p.pg.evaluate(JS_FALHA)
        assert f['selo'] == SELO_LEITURA and f['aviso'] is None, f


def test_erro_do_vapt_depois_das_tentativas_e_a_espera_sem_a_falha(modelo_derivado, tmp_path):
    """O 500 repetido: primeiro o selo diz que o Vapt tenta sozinho; depois das tentativas, "Faça uma mudança". O
    aviso nao abre, e a espera das Familias e a dica do rodape (o estado sem familias, simulado na resposta como o
    servidor o mandaria) dizem so o que a falha segura."""
    job = aest.derivado(modelo_derivado, tmp_path)

    def sem_familias(route):
        r = route.fetch()
        dados = json.loads(r.text())
        dados['orientacoes'] = []
        route.fulfill(response=r, body=json.dumps(dados).encode('utf-8'))
    estado = {'modo': '500'}
    with _pagina(job, (1440, 900), 'funcoes', rotas=[('**/api/estado', sem_familias)], erros_aceitos=True) as p:
        pg = p.pg
        pg.route(re.compile(r'.*/api/rascunho$'), _rota_rascunho(estado))
        _mudar_funcao(pg, 0)
        apag.esperar(pg, JS_SELO_ERRO, teto_s=20)
        primeira = pg.evaluate(JS_FALHA)
        assert primeira['selo'] == SELO_ERRO and primeira['aviso'] is None, primeira
        assert primeira['dica'] == DICA_ESPERA_SALVAR, primeira
        pg.evaluate('() => document.querySelector("#passos [data-passo=pecas]").click()')
        apag.esperar(pg, '() => (document.getElementById("espera-texto") || {}).textContent ? "1" : ""')
        espera = pg.evaluate(JS_FALHA)
        assert espera['espera'] == DICA_ESPERA_SALVAR and 'não foi salva' not in espera['espera'], espera
        # as tentativas acabam (1 + 2 + 4 + 8 + 8 s, tela.js REPETIR_RASCUNHO_MS)
        apag.esperar(pg, '() => document.getElementById("selo").textContent === %s ? "1" : ""'
                     % json.dumps(SELO_ERRO_PARADO), teto_s=60)
        depois = pg.evaluate(JS_FALHA)
        assert depois['aviso'] is None and depois['espera'] == DICA_ESPERA_SALVAR, depois
        assert depois['dica'] == DICA_ESPERA_SALVAR, depois
        # revisao da F8 (achado 20 da maquete): o clique num ato com as tentativas acabadas. O selo segue com
        # "Faça uma mudança", e o title junta a frase do clique
        f = _clicar_num_ato(pg, estado)
        assert f['selo'] == SELO_ERRO_PARADO and f['title'] == CLIQUE_SEM_GRAVAR + ' ' + SELO_ERRO_PARADO, f
        # revisao da F8 (achados 5, 21, 37 e 38 da maquete): a mudanca nova tira a falha velha da dica do rodape ja
        # enquanto grava (a gravacao fica presa aqui)
        estado['modo'] = 'preso'
        pg.evaluate('() => document.querySelector("#passos [data-passo=funcoes]").click()')
        _mudar_funcao(pg, 1)
        apag.quadros(pg, 2)
        gravando = pg.evaluate(JS_FALHA)
        assert gravando['estado'] in ('pendente', 'salvando') and gravando['dica'] != DICA_ESPERA_SALVAR, gravando
        apag.ate_que(pg, lambda: estado.get('presos'))
        gravando = pg.evaluate(JS_FALHA)
        assert gravando['estado'] == 'salvando' and gravando['dica'] != DICA_ESPERA_SALVAR, gravando
        for r in estado['presos']:
            r.abort()


def test_aviso_acima_dos_botoes_fica_para_o_clique_recusado(modelo_derivado, tmp_path):
    job = aest.derivado(modelo_derivado, tmp_path)
    horizontal = modelo_derivado['horizontal']

    def recusar(route):
        return route.fulfill(status=403, content_type='application/json; charset=utf-8',
                             body=json.dumps({'motivo': MOTIVO}, ensure_ascii=False))
    with _pagina(job, (1440, 900), 'pecas', rotas=[('**/api/ato/pedir', recusar)], erros_aceitos=True) as p:
        pg = p.pg
        gid = next(g['id'] for o in p.conteudo['estado']['orientacoes'] for g in o['grupos'] if g['id'] != horizontal)
        apag.abrir_familia(pg, p.conteudo['estado'], gid)
        apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""')
        apag.esperar(pg, '() => document.getElementById("confirmar-familia").disabled ? "" : "1"')
        pg.evaluate('() => document.getElementById("confirmar-familia").click()')
        apag.esperar(pg, '() => document.getElementById("aviso-acoes").hidden ? "" : "1"', teto_s=20)
        f = pg.evaluate(JS_FALHA)
        assert MOTIVO in f['aviso'], f


# ------------------------------------------------------------------ (5) o menor texto lido em cada passo
def test_menor_texto_lido_tem_13_px_em_cada_passo(job_f7):
    conteudo = _rascunho_f7(job_f7)
    el = job_f7['el']
    try:
        for janela in ((1440, 900), (1280, 800)):
            with _pagina(job_f7['job'], janela, conteudo=conteudo) as p:
                pg = p.pg
                for passo in ('lido', 'funcoes', 'design', 'pecas'):
                    p.passo(passo)
                    apag.rede_ociosa(pg)
                    if passo == 'funcoes':
                        pg.evaluate('() => document.querySelector("#arvore button[data-camada]").click()')
                    if passo == 'design':
                        pg.evaluate('() => { const b = document.querySelector('
                                    '"#resumo-design article .funcao-ds-topo"); b && b.click(); }')
                        # revisao da F8: a explicacao da regra guarda 3 linhas no cartao largo (1440) e 4 no estreito
                        # (1280, 359 px), onde a mais longa pede 4
                        apag.quadros(pg, 2)
                        reserva = pg.evaluate(JS_RESERVA_DA_REGRA)
                        assert reserva and abs(reserva[0] - (3 if janela[0] > 1280 else 4)) < 0.05, (janela, reserva)
                    if passo == 'pecas':
                        apag.abrir_familia(pg, conteudo['estado'], alei.familia_de(conteudo, EM_PE))
                        apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
                        x, y = apag.ponto(pg, el['apoio'])
                        pg.mouse.click(x, y)
                    apag.quadros(pg, 4)
                    menor, lista = _menor_letra(pg)
                    assert menor >= LETRA_MINIMA_PX, (janela, passo, lista)
    finally:
        ajob.limpar_rascunho(job_f7['job'])


# ------------------------------------------------------------------ (6) as sobras
# o Desfazer da copia que falha uma vez (test_copia_entre_familias_pagina)
JS_RASCUNHO_FALHA_UMA = '''() => { const f = window.fetch; let uma = true;
  window.fetch = function (u, o) {
    if (!uma || String(u).indexOf("/api/rascunho") < 0 || !o || o.method !== "POST") return f(u, o);
    uma = false;
    return Promise.resolve(new Response("", {status: 500})); }; }'''
JS_SEM_A_COPIA = acop.JS_COM_A_COPIA.replace('>= 0 ? "1"', '< 0 ? "1"')
JS_SEGURA = '() => { const b = document.getElementById("ed-ref-segura"); return [b.title, b.disabled]; }'


def test_desfazer_da_copia_que_nao_gravou_pede_a_previa_depois(tmp_path):
    """Revisao da F8 (sobra c): o Desfazer da copia cuja gravacao falha deixa a familia sem previa, e a Area segura
    diz para esperar por ela. A tentativa sozinha que grava pede a previa: o palco volta sem a copia, e a Area segura
    deixa de esperar."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    j = acop.job_deitado(tmp_path)
    job, conteudo, el = j['job'], j['conteudo'], j['el']
    destino = j['gid']['v1080x1350']
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav, pg = apag.pagina(pw, srv)
        try:
            apag.abrir_familia(pg, conteudo['estado'], destino)
            apag.focar(pg, el['assinatura'])
            pg.keyboard.press('ArrowRight')
            apag.esperar_salvo(pg)
            acop.abrir_copiar(pg)
            acop.responder(pg, 'sim')
            apag.esperar(pg, acop.JS_COM_A_COPIA)
            pg.evaluate(JS_RASCUNHO_FALHA_UMA)
            pg.evaluate('() => document.getElementById("ed-desfazer").click()')
            apag.esperar(pg, '() => document.documentElement.dataset.rascunho', 'erro')
            assert pg.evaluate(JS_SEGURA) == [SEGURA_ESPERA, True]
            # a tentativa sozinha (1 s depois) grava o Desfazer e pede a previa
            apag.esperar(pg, JS_SEM_A_COPIA, teto_s=20)
            apag.esperar_salvo(pg)
            assert pg.evaluate(JS_SEGURA)[0] != SEGURA_ESPERA
            assert 'copiado_de' not in acop.familia(job, destino)
        finally:
            nav.close()


def test_margem_e_area_segura_com_a_folga_da_maquete_na_barra_estreita(job_f7):
    """Revisao da F8: os 4 px de folga em Margem e Area segura so valem de 835 a 860 px de barra (os nomes de
    Posicao a vista com a galeria em 1440, nº245). Na barra mais estreita (1024, sem a galeria), ficam os 6 px da
    maquete, e a linha de Posicao fica numa linha."""
    conteudo = _rascunho_f7(job_f7)
    el = job_f7['el']
    try:
        with _pagina(job_f7['job'], (1024, 768), 'pecas', conteudo=conteudo) as p:
            pg = p.pg
            apag.abrir_familia(pg, conteudo['estado'], alei.familia_de(conteudo, SEM_GALERIA))
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            x, y = apag.ponto(pg, el['titulo'])
            pg.mouse.click(x, y)
            apag.quadros(pg, 3)
            b = pg.evaluate(JS_FOLGA_DA_BARRA)
            assert 480 < b['miolo'] <= 834, b  # numero-neutro: px, as @container barra do tela.css
            assert b['folga'] == ['6px', '6px'] and b['uma_linha'], b
    finally:
        ajob.limpar_rascunho(job_f7['job'])


JS_TABELA = r'''() => { const lh = n => parseFloat(getComputedStyle(n).lineHeight);
  const linhas = b => { const w = document.createTreeWalker(b, NodeFilter.SHOW_TEXT), tops = new Set(); let n;
    while ((n = w.nextNode())) { if (!n.textContent.trim()) continue; const r = document.createRange();
      r.selectNodeContents(n); for (const q of r.getClientRects()) tops.add(Math.round(q.top)); }
    return tops.size; };
  const apertado = b => { const antes = b.getBoundingClientRect().width; b.style.flexShrink = "0";
    const livre = b.getBoundingClientRect().width; b.style.flexShrink = ""; return antes < livre - 0.5; };
  const t = document.getElementById("lido-formatos"), f = document.querySelector(".lido-fontes");
  return {
    medidas: Array.from(document.querySelectorAll("#lido-formatos .formato-nome.formato-medida")).map(n => {
      const r = n.getBoundingClientRect(), td = n.closest("td").getBoundingClientRect();
      return [n.textContent, r.height < 1.5 * lh(n), r.right <= td.right + 0.5,
              getComputedStyle(n).whiteSpace === "nowrap"]; }),
    giros: Array.from(document.querySelectorAll("#lido-formatos .giro-seg:not(.giro-sentido)")).map(g => {
      const tops = Array.from(g.querySelectorAll("button")).map(b => Math.round(b.getBoundingClientRect().top));
      const td = g.closest("td");
      const dentro = td.getBoundingClientRect().right - parseFloat(getComputedStyle(td).paddingRight);
      return Math.max(...tops) - Math.min(...tops) <= 1 && g.getBoundingClientRect().right <= dentro + 0.5 &&
        Array.from(g.querySelectorAll("button")).every(b => linhas(b) === 1 && !apertado(b)); }),
    sem_rolagem: t.scrollWidth <= t.clientWidth && document.documentElement.scrollWidth <= innerWidth,
    fontes_embaixo: f ? f.getBoundingClientRect().top >= t.getBoundingClientRect().bottom - 1 : null}; }'''


def test_tabela_do_passo_1_com_a_medida_e_o_giro_numa_linha(job_csv):
    for janela, embaixo in (((1000, 800), True), ((1100, 800), True), ((1280, 800), False), ((1440, 900), False)):
        with _pagina(job_csv, janela) as p:
            pg = p.pg
            pg.evaluate('() => document.getElementById("lido-formatos").scrollIntoView({block: "start"})')
            apag.quadros(pg, 3)
            t = pg.evaluate(JS_TABELA)
            # a medida numa linha e dentro da celula; a regra sem quebra vale tambem para a medida mais longa
            assert t['medidas'] and all(m[1] and m[2] and m[3] for m in t['medidas']), (janela, t)
            # os quatro botoes do giro numa linha e dentro da celula, e cada botao na largura dele,
            # sem apertar ("Sem giro" numa linha, com a folga do botao)
            assert t['giros'] and all(t['giros']), (janela, t)
            assert t['sem_rolagem'] and t['fontes_embaixo'] is embaixo, (janela, t)


def test_frase_da_barra_sai_quando_a_escolha_ou_a_familia_muda(job_f7):
    conteudo = _rascunho_f7(job_f7)
    el = job_f7['el']
    try:
        with _pagina(job_f7['job'], (1440, 900), 'pecas', conteudo=conteudo) as p:
            pg = p.pg
            apag.abrir_familia(pg, conteudo['estado'], alei.familia_de(conteudo, EM_PE))
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            apag.focar(pg, el['icone2'])
            pg.keyboard.press('Delete')
            apag.esperar_salvo(pg)
            assert pg.evaluate(apag.MSG), 'o Apagar escreve a frase dele'
            x, y = apag.ponto(pg, el['titulo'])
            pg.mouse.click(x, y)
            apag.quadros(pg, 3)
            assert pg.evaluate(apag.MSG) == ''
            # a frase de novo (o grupo com Shift) e a familia que muda
            apag.shift_clique(pg, el['apoio'])
            apag.quadros(pg, 3)
            assert pg.evaluate(apag.MSG)
            apag.abrir_familia(pg, conteudo['estado'], alei.familia_de(conteudo, SEM_GALERIA))
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            assert pg.evaluate(apag.MSG) == ''
    finally:
        ajob.limpar_rascunho(job_f7['job'])


def test_area_segura_diz_para_esperar_a_previa(job_f7):
    conteudo = _rascunho_f7(job_f7)
    presos = []
    try:
        with _pagina(job_f7['job'], (1440, 900), 'pecas', conteudo=conteudo, erros_aceitos=True) as p:
            pg = p.pg
            pg.route('**/api/familia/previa', lambda r: presos.append(r))
            gid = alei.familia_de(conteudo, EM_PE)
            o = next(o for o in conteudo['estado']['orientacoes'] if any(g['id'] == gid for g in o['grupos']))
            pg.evaluate('t => Array.from(document.querySelectorAll("#orientacoes [role=tab]"))'
                        '.find(b => b.textContent.startsWith(t)).click()', o['rotulo'])
            apag.ate_que(pg, lambda: presos)
            apag.quadros(pg, 3)
            b = pg.evaluate('() => { const b = document.getElementById("ed-ref-segura"); '
                            'return [b.title, b.disabled]; }')
            assert b == [SEGURA_ESPERA, True], b
            # a previa que falha diz que nao veio (0.38.0, n 248 (2)); a frase de sempre fica para a previa sem area
            for r in presos:
                r.abort()
            presos.clear()
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "erro" ? "1" : ""')
            assert pg.evaluate('() => document.getElementById("ed-ref-segura").title') == SEGURA_SEM_PREVIA
            pg.unroute('**/api/familia/previa')
    finally:
        ajob.limpar_rascunho(job_f7['job'])


@pytest.mark.parametrize('papeis,nota', [(['apoio'], OFERTA_UM), (['apoio', 'icone1'], OFERTA_VARIOS)],
                         ids=['um-elemento', 'varios-elementos'])
def test_nota_da_oferta_concorda_com_os_elementos(job_f7, papeis, nota):
    conteudo = _rascunho_f7(job_f7)
    el = job_f7['el']
    try:
        with _pagina(job_f7['job'], (1440, 900), 'pecas', conteudo=conteudo) as p:
            pg = p.pg
            apag.abrir_familia(pg, conteudo['estado'], alei.familia_de(conteudo, SEM_GALERIA))
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            for papel in papeis:
                apag.focar(pg, el[papel])
                pg.keyboard.press('Delete')
                apag.esperar_salvo(pg)
            pg.mouse.move(2, 2)
            pg.keyboard.press('Escape')
            apag.confirmar_na_pagina(pg, '#confirmar-familia')
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            apag.abrir_familia(pg, conteudo['estado'], alei.familia_de(conteudo, EM_PE))
            apag.esperar(pg, '() => document.querySelector("#ofertas .oferta-nota") ? "1" : ""')
            notas = pg.evaluate('() => Array.from(document.querySelectorAll("#ofertas .oferta")).map(o => '
                                '[o.dataset.elementos.split(" ").length, o.querySelector(".oferta-nota").textContent])')
            assert notas == [[len(papeis), nota]], notas
    finally:
        ajob.limpar_rascunho(job_f7['job'])
