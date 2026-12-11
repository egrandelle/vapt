# -*- coding: utf-8 -*-
"""F3 da critica da tela de 10/12 (0.31.0), "Confirmar e salvar com seguranca".

- A janela de confirmar a familia diz "o layout", cita "com as suas edicoes" so quando ha edicao e avisa que a
  confirmacao cai quando a familia muda (S6). A familia de 1 arquivo mostra o arquivo como vai sair, e o botao diz
  o que confirma ("Confirmar a família 1080x1920").
- No passo 5, o formato sem layout cuja familia esta confirmada no rascunho, ainda sem "Salvar e seguir", diz
  "Família confirmada" e que o layout sai ao salvar (S4). Sem confirmacao, a frase de sempre. A situacao, o render e
  a aprovacao seguem so o briefing salvo.
- Com briefing salvo e escolhas mudadas depois, o passo 5 mostra a faixa que diz que o render ainda usa o briefing
  salvo, com o caminho ao Salvar ou ao que falta antes dele.
- Com os botoes do passo 5 desligados, uma nota a vista diz por que.
Tudo sintetico: os jobs da diagonal de apoio.estado_da_tela (o derivado, com a familia horizontal confirmada no
rascunho e um briefing de teste sem confirmacao; o salvo, com o passo 2 mudado depois do salvar).
"""
from apoio import estado_da_tela as aest
from apoio import leitura as alei
from apoio import lido as alid
from apoio import pagina as apag
from vapt.chromium import navegador
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import rascunho as tr

JANELA = '''() => { const d = document.getElementById("confirmacao");
    return {aberta: d.open, texto: document.getElementById("confirmacao-texto").textContent,
            sim: d.querySelector("[data-resposta=sim]").textContent,
            um: !!d.querySelector("#confirmacao-extra .conferir-um .conferir-item"),
            desenho: !!d.querySelector("#confirmacao-extra .conferir-um .mini-palco .peca"),
            lado: (() => { const m = d.querySelector("#confirmacao-extra .conferir-um .mini-palco");
                           return m ? Math.max(m.offsetWidth, m.offsetHeight) : 0; })()}; }'''
PAINEL = '''() => ({linhas: Array.from(document.querySelectorAll("#lista-formatos .linha-formato")).map(l => ({
        id: l.dataset.formato, chip: l.querySelector(".chip").textContent,
        motivo: l.querySelector(".linha-motivo").textContent})),
    nota: document.getElementById("painel-motivo").hidden ? null : document.getElementById("painel-motivo").textContent,
    faixa: document.getElementById("faixa-salvo").hidden ? null : document.getElementById("faixa-salvo-texto").textContent,
    ir: document.getElementById("faixa-salvo-ir").hidden ? null : document.getElementById("faixa-salvo-ir").textContent})'''


def _versao_no_rascunho(job, gid):
    return tr.ler(job, tr.laudo_sha256(job))[0]['familias'][gid]['versao']


def test_frase_de_confirmar_diz_o_layout_e_cita_so_a_edicao_que_existe(job_estado_derivado):
    job = job_estado_derivado
    conteudo = te.montar(job)
    ato = ta.atos_do_job(job, conteudo=conteudo)['familia']
    gid = alei.familia_de(conteudo, 'f1080x1920')
    assert len(conteudo['familias'][gid]['formatos']) == 1
    d = {'familia': gid, 'versao': _versao_no_rascunho(job, gid), 'edicoes': [], 'quebras': []}
    texto = ato.texto(d)
    assert texto.startswith('O layout desta família fica confirmado'), texto
    # sem edicao nem quebra, nada de "com as suas edições" (antes ia sempre). A versao e a copia seguem ditas quando
    # existem (test_tela_edicao, test_tela_versao_que_saiu_da_galeria e test_copia_entre_familias_tela)
    assert texto == ('O layout desta família fica confirmado, como a tela mostra agora. ' + ta.CAI_A_CONFIRMACAO), texto
    assert texto.endswith(ta.CAI_A_CONFIRMACAO) and 'mexer' not in texto, texto
    assert '—' not in texto and '–' not in texto and not any(x in texto for x in alid.PROIBIDOS), texto
    assert ato.titulo(d) == 'Confirmar a família'


def test_passo_5_diz_que_a_familia_confirmada_espera_o_salvar(job_estado_derivado):
    job = job_estado_derivado
    painel = {f['id']: f for f in te.montar(job)['estado']['painel']['formatos']}
    # a horizontal, confirmada no rascunho depois do briefing gravado: o layout sai ao salvar
    h = painel['f1920x1080']
    assert (h['situacao'], h['rotulo'], h['motivo']) == (te.SITUACAO_SEM_DERIVACAO, te.ROTULO_CONFIRMADA_SEM_SALVAR,
                                                         te.CONFIRMADA_SEM_SALVAR)
    assert h['pede_render'] is False and h['pode_aprovar'] is False
    # as outras, sem confirmacao, com a frase de sempre
    for fid in ('f1080x1920', 'f300x600'):
        assert painel[fid]['rotulo'] == 'Sem layout'
        assert painel[fid]['motivo'] == te.MOTIVOS_DO_PAINEL[te.SITUACAO_SEM_DERIVACAO]
    # o painel sem o rascunho (painel_dos_formatos) e o de antes; a confirmacao do briefing vale mais que a do rascunho
    assert {f['id']: f['motivo'] for f in te.painel_dos_formatos(job)['formatos']}['f1920x1080'] == \
        te.MOTIVOS_DO_PAINEL[te.SITUACAO_SEM_DERIVACAO]
    assert te.motivo_sem_layout(None, True, True) == te.SEM_LAYOUT_GRAVADO
    for frase in (te.CONFIRMADA_SEM_SALVAR, te.ROTULO_CONFIRMADA_SEM_SALVAR):
        assert '—' not in frase and not any(x in frase for x in alid.PROIBIDOS), frase


def test_janela_de_um_arquivo_mostra_o_arquivo_e_o_passo_5_acompanha(pw, job_estado_derivado):
    job = job_estado_derivado
    conteudo = te.montar(job)
    navegador.apontar_playwright()
    with apag.Tela(pw, job, largura=1440, altura=900) as pg:
        apag.passo(pg, 'formatos')
        apag.esperar(pg, '() => document.querySelector("#lista-formatos .linha-formato") ? "1" : ""')
        p = pg.evaluate(PAINEL)
        chips = {x['id']: x['chip'] for x in p['linhas']}
        assert chips['f1920x1080'] == te.ROTULO_CONFIRMADA_SEM_SALVAR and chips['f1080x1920'] == 'Sem layout', p
        # nada a renderizar nem a aprovar: a nota a vista manda confirmar as familias que faltam (5.3)
        assert p['nota'] == te.FALTA_CONFIRMAR_A_FAMILIA, p
        # ha briefing gravado e o rascunho mudou depois: a faixa, com o caminho ao que falta (5.2)
        assert p['faixa'] and p['faixa'].startswith('A tela mudou depois do briefing salvo.'), p
        assert p['faixa'].endswith('Termine o que falta e salve de novo.') and p['ir'] == 'Ir até lá', p
        # a janela da familia de 1 arquivo: o arquivo desenhado, grande, e o botao diz o que confirma (4.5)
        apag.passo(pg, 'pecas')
        apag.abrir(pg, conteudo['estado'], 'f1080x1920')
        apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
        apag.esperar(pg, '() => document.getElementById("confirmar-familia").disabled ? "" : "1"')
        apag.clicar(pg, '#confirmar-familia')
        apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
        j = pg.evaluate(JANELA)
        assert j['sim'] == 'Confirmar a família 1080x1920', j
        assert j['um'] and j['desenho'] and j['lado'] >= 200, j
        assert j['texto'].startswith('O layout desta família fica confirmado') and 'mexer' not in j['texto'], j
        apag.confirmar_dialogo(pg)
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')
        # as outras familias pelo rodape; com tudo confirmado, o Salvar liga
        apag.confirmar_familias(pg)
        # o passo 5 pede o painel de agora: as tres dizem "Família confirmada", e a nota manda salvar
        apag.passo(pg, 'formatos')
        apag.esperar(pg, '() => Array.from(document.querySelectorAll("#lista-formatos .chip")).every('
                         'c => c.textContent === %r) ? "1" : ""' % te.ROTULO_CONFIRMADA_SEM_SALVAR)
        p = pg.evaluate(PAINEL)
        assert {x['motivo'] for x in p['linhas']} == {te.CONFIRMADA_SEM_SALVAR}, p
        assert p['nota'] == 'Salve o briefing para montar o layout.', p
        assert p['faixa'].endswith('Salve de novo para ele usar a mudança.') and p['ir'] == 'Ir até Salvar', p
        # "Ir até Salvar" leva o foco ao botao do rodape
        apag.clicar(pg, '#faixa-salvo-ir')
        assert pg.evaluate('() => document.activeElement.id') == 'salvar-seguir'
        # o botao desligado do passo 5 tem a cara de desligado: sem o fundo dos ligados
        fundo = pg.evaluate('() => getComputedStyle(document.getElementById("renderizar-afetados")).backgroundColor')
        assert fundo in ('rgba(0, 0, 0, 0)', 'transparent'), fundo
        # a nota a vista nao alarga o bloco dos botoes: o titulo do passo fica numa linha so a 1440
        assert pg.evaluate('() => { const h = document.querySelector("#passo-formatos h1"); '
                           'return h.getClientRects().length && h.offsetHeight < 2 * parseFloat(getComputedStyle(h).lineHeight); }')
        # mexer na familia depois de confirmar desfaz a confirmacao; o passo 5 acompanha sem estado novo do servidor
        apag.passo(pg, 'pecas')
        apag.abrir(pg, conteudo['estado'], 'f1080x1920')
        pg.evaluate('() => document.querySelector("#palco .rotulo[data-elemento]").focus()')
        pg.keyboard.press('ArrowRight')
        apag.esperar_salvo(pg)
        gid = alei.familia_de(conteudo, 'f1080x1920')
        assert alei.rascunho_gravado(job)['familias'][gid]['confirmada'] is False
        apag.passo(pg, 'formatos')
        p = pg.evaluate(PAINEL)
        linha = next(x for x in p['linhas'] if x['id'] == 'f1080x1920')
        assert (linha['chip'], linha['motivo']) == ('Sem layout', te.MOTIVOS_DO_PAINEL[te.SITUACAO_SEM_DERIVACAO]), p
        assert p['nota'] == te.FALTA_CONFIRMAR_A_FAMILIA, p
        # confirmar de novo e salvar: com o briefing salvo, a faixa some
        apag.confirmar_familias(pg)
        apag.passo(pg, 'formatos')
        apag.clicar(pg, '#faixa-salvo-ir')
        apag.clicar(pg, '#salvar-seguir')
        apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
        apag.confirmar_dialogo(pg)
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""', teto_s=300)
        apag.passo(pg, 'formatos')
        apag.esperar(pg, '() => document.getElementById("faixa-salvo").hidden ? "1" : ""')


def test_faixa_do_salvo_leva_ao_que_falta_no_passo_2(pw, job_estado_salvo):
    job, _funcoes = job_estado_salvo
    navegador.apontar_playwright()
    with apag.Tela(pw, job, largura=1440, altura=900) as pg:
        apag.passo(pg, 'formatos')
        apag.esperar(pg, '() => document.querySelector("#lista-formatos .linha-formato") ? "1" : ""')
        p = pg.evaluate(PAINEL)
        # o passo 2 mudou depois do salvar e ficou por fechar: o render ainda usa o briefing salvo
        assert p['faixa'] == ('A tela mudou depois do briefing salvo. O render ainda usa o briefing salvo. '
                              'Termine o que falta e salve de novo.'), p
        assert p['ir'] == 'Ir até lá', p
        # ha o que renderizar: os botoes ligados nao pedem nota
        assert p['nota'] is None, p
        apag.clicar(pg, '#faixa-salvo-ir')
        apag.esperar(pg, '() => document.getElementById("passo-funcoes").hidden ? "" : "1"')
