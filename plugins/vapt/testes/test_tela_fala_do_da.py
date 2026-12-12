# -*- coding: utf-8 -*-
"""F2 da critica da tela de 10/12 (0.30.0), "Fala do DA, sem codigos".

- O detalhe de cada item do "Faltam" diz a medida do formato, nunca o id do Vapt nem a chave da folha, e o numero
  solto diz o que conta ("6 valores"). O "Ir até aqui" de cada item leva ao mesmo lugar de antes.
- O mesmo pedido em varias camadas vira uma linha so ("6 camadas sem função"), com "Ir até a primeira" e "Ver as 6",
  que abre os nomes; cada nome leva a camada dele. O numero do botao "Faltam" segue contando cada pendencia.
- A dica do rodape diz quanto falta e onde; no passo 2 ou no Design system com pendencia ali, fala dele primeiro. O
  botao "Salvar e seguir" trava pelas mesmas razoes.
Tudo sintetico.
"""
import re

from apoio import foto_da_tela as afot
from apoio import material as amat
from apoio import pagina as apag
from apoio import partida as apar
from apoio import servidor as asrv
from vapt.chromium import navegador
from vapt.tela import atos
from vapt.tela import estado as te


# a dica do giro, a mesma frase da recusa do servidor (S5 fica como esta na F2)
DICA_GIRO = atos.MOTIVOS_DO_SALVAR['rotacao_sem_escolha']
# F6 (1.6): com o passo 1 aberto, a pagina tira " no passo 1" da mesma frase (o servidor nao muda)
DICA_GIRO_NO_PASSO_1 = 'Escolha o giro de cada formato.'


def _codigos(e):
    """Os ids dos formatos e as chaves da folha do job: o que nunca pode aparecer num detalhe do "Faltam"."""
    fs = e['lido']['specs']['formatos']
    return [f['id'] for f in fs] + [f['chave'] for f in fs if f.get('chave')]


def _com_codigo(e):
    return [(x['texto'], x['detalhe']) for x in e['faltam'] for c in _codigos(e)
            if x.get('detalhe') and re.search(r'(?<![\w-])%s(?![\w-])' % re.escape(c), x['detalhe'])]


def test_detalhe_do_faltam_no_job_novo_diz_medida_e_quantidade(tmp_path):
    job, _funcoes = apar.criar(tmp_path)
    _conteudo, s = apar.servidor(job)
    try:
        e = apar.estado(s, asrv.entrar(s))
    finally:
        s.parar()
    assert not _com_codigo(e), _com_codigo(e)
    giro = next(x for x in e['faltam'] if x['texto'] == te.GIRO_SEM_ESCOLHA)
    assert giro['detalhe'] == ', '.join(te.formato_no_lido(f) for f in e['lido']['specs']['formatos']
                                        if f.get('rotacao') is None)
    assert all(re.fullmatch(r'\d+ x \d+( \([^)]+\))?', d) for d in giro['detalhe'].split(', ')), giro
    specs = next(x for x in e['faltam'] if x['texto'].startswith('Há valores de spec'))
    n = e['lido']['specs']['pendentes']
    assert specs['detalhe'] == ('1 valor' if n == 1 else '%d valores' % n)
    # o destino do "Ir" vem do texto, e nao do detalhe: segue o mesmo bloco do passo 1
    assert giro['ir'] == {'passo': 'lido', 'alvo': 'lido-formatos'} and specs['ir']['alvo'] == 'bloco-specs'


def test_detalhe_do_faltam_no_passo_4_diz_a_medida(job_palco):
    _conteudo, s = apar.servidor(job_palco)
    try:
        e = apar.estado(s, asrv.entrar(s))
    finally:
        s.parar()
    assert not _com_codigo(e), _com_codigo(e)
    do_4 = [x for x in e['faltam'] if x['ir'].get('passo') == 'pecas']
    assert do_4, e['faltam']
    medidas = {f['id']: '%sx%s' % (f['largura'], f['altura']) for f in e['lido']['specs']['formatos']}
    for x in do_4:
        assert set(x['detalhe'].split(', ')) <= set(medidas.values()), x
        # o "Ir" leva ao formato, pelo id que so ele carrega
        assert x['ir']['formato'] in medidas and medidas[x['ir']['formato']] in x['detalhe'], x


def _abrir_faltam(pg):
    if pg.evaluate('() => document.getElementById("lista-faltam").hidden'):
        apag.clicar(pg, '#faltam')


LINHAS = '''() => Array.from(document.querySelectorAll("#itens-faltam > li.varios")).map(li => ({
  titulo: li.querySelector(".texto-item").textContent,
  botoes: Array.from(li.querySelectorAll(":scope > button")).map(b => b.textContent),
  aberta: !li.querySelector(".sub-faltam").hidden,
  expandido: li.querySelector(".ver-grupo").getAttribute("aria-expanded"),
  nomes: Array.from(li.querySelectorAll(".sub-faltam .ir-um")).map(b => b.textContent)}))'''


def _dica(pg):
    return pg.evaluate(apag.PAGINA)['salvar']


def test_linha_que_junta_as_camadas_abre_e_leva_a_cada_uma(pw, tmp_path):
    job, _funcoes = apar.criar(tmp_path, psd=afot.psd_com_cobertas)
    navegador.apontar_playwright()
    with apag.Tela(pw, job) as pg:
        afot.assentar(pg)
        f = afot.ler_faltam(pg)
        sem_funcao = [d for g, t, d in f['itens'] if t == 'Escolha a função da camada.']
        assert len(sem_funcao) >= 2
        # o botao conta cada pendencia, e a lista aberta tem menos linhas que pendencias
        total = len(f['itens'])
        assert f['faltam'] == 'Faltam %d' % total
        assert pg.evaluate('() => document.querySelectorAll("#itens-faltam > li").length') < total
        _abrir_faltam(pg)
        linhas = pg.evaluate(LINHAS)
        linha = next(x for x in linhas if x['titulo'].endswith('camadas sem função'))
        assert linha['titulo'] == '%d camadas sem função' % len(sem_funcao)
        assert linha['botoes'] == ['Ir até a primeira', 'Ver as %d' % len(sem_funcao)]
        assert not linha['aberta'] and linha['expandido'] == 'false' and linha['nomes'] == sem_funcao
        # "Ver as N" abre os nomes e muda para "Esconder"; de novo, fecha
        pg.evaluate('() => document.querySelector("#itens-faltam li.varios .ver-grupo").click()')
        linha = pg.evaluate(LINHAS)[0]
        assert linha['aberta'] and linha['expandido'] == 'true'
        assert linha['botoes'][1] == 'Esconder as %d' % len(sem_funcao)
        pg.evaluate('() => document.querySelector("#itens-faltam li.varios .ver-grupo").click()')
        linha = pg.evaluate(LINHAS)[0]
        assert not linha['aberta'] and linha['expandido'] == 'false' and linha['botoes'][1] == 'Ver as %d' % len(sem_funcao)
        # a lista refeita depois da gravacao do rascunho deixa o grupo aberto aberto, agora com uma camada a menos
        pg.evaluate('() => document.querySelector("#itens-faltam li.varios .ver-grupo").click()')
        ids = pg.evaluate('() => Object.fromEntries(Array.from(document.querySelectorAll("#arvore button[data-camada]"))'
                          '.map(b => [b.querySelector(".nome").textContent, Number(b.dataset.camada)]))')
        afot.funcao(pg, ids[sem_funcao[-1]], 'fundo')
        afot.assentar(pg)
        linha = pg.evaluate(LINHAS)[0]
        assert linha['titulo'] == '%d camadas sem função' % (len(sem_funcao) - 1), linha
        assert linha['aberta'] and linha['expandido'] == 'true' and linha['nomes'] == sem_funcao[:-1], linha
        sem_funcao = sem_funcao[:-1]
        # o segundo nome leva a camada dele: a lista fecha e a camada fica escolhida no passo 2
        _abrir_faltam(pg)
        linha = pg.evaluate(LINHAS)[0]
        nome = linha['nomes'][1]
        pg.evaluate('() => document.querySelectorAll("#itens-faltam li.varios .ir-um")[1].click()')
        assert pg.evaluate('() => document.getElementById("lista-faltam").hidden')
        assert not pg.evaluate('() => document.getElementById("passo-funcoes").hidden')
        atual = pg.evaluate('() => { const b = document.querySelector("#arvore button[aria-current]");'
                            ' return b ? b.querySelector(".nome").textContent : null; }')
        assert atual == nome
        # "Ir até a primeira" leva a primeira camada da linha
        apag.passo(pg, 'lido')
        _abrir_faltam(pg)
        pg.evaluate('() => document.querySelector("#itens-faltam li.varios > .ir").click()')
        atual = pg.evaluate('() => document.querySelector("#arvore button[aria-current] .nome").textContent')
        assert atual == sem_funcao[0]


def test_dica_do_rodape_diz_quanto_falta_e_fala_do_passo_aberto(pw, tmp_path):
    job, _funcoes = apar.criar(tmp_path, psd=afot.psd_com_cobertas)
    navegador.apontar_playwright()
    with apag.Tela(pw, job) as pg:
        afot.assentar(pg)
        itens = afot.ler_faltam(pg)['itens']
        camadas = sum(1 for _g, t, _d in itens if t in ('Escolha a função da camada.', afot.TEXTO_COBERTA))
        # fora do passo 2, o giro do passo 1 vem primeiro, como antes
        apag.passo(pg, 'pecas')
        s = _dica(pg)
        assert s['dica'] == DICA_GIRO and s['desligado'], s
        # no passo 2, a dica fala dele, com o numero e sem "no passo 2"; o botao segue travado
        apag.passo(pg, 'funcoes')
        s = _dica(pg)
        assert s['dica'] == 'Faltam funções em %d camadas.' % camadas and s['desligado'], s
        # o "Ir até lá" leva a primeira camada que falta
        primeira = next(d for _g, t, d in itens if t in ('Escolha a função da camada.', afot.TEXTO_COBERTA))
        apag.clicar(pg, '#dica-ir')
        assert pg.evaluate('() => document.querySelector("#arvore button[aria-current] .nome").textContent') == primeira
        # no Design system sem pendencia dele, volta a ordem de antes
        apag.passo(pg, 'design')
        assert _dica(pg)['dica'] == DICA_GIRO
        # com as funcoes feitas, o Design system aberto fala das regras e ancoras que faltam
        ids = pg.evaluate('() => Object.fromEntries(Array.from(document.querySelectorAll("#arvore button[data-camada]"))'
                          '.map(b => [b.querySelector(".nome").textContent, Number(b.dataset.camada)]))')
        apag.passo(pg, 'funcoes')
        afot.funcao(pg, ids[amat.NOME_FORM], 'titulo')
        afot.coberta(pg, ids[afot.COBERTA_ACEITA], 'aceita')
        afot.coberta(pg, ids[afot.COBERTA_INVERTIDA], 'inverte')
        afot.indeterminado(pg, ids['quadrado-sintetico'], 'selo da campanha')
        afot.funcao(pg, ids['fundo-sintetico'], 'fundo')
        afot.funcao(pg, ids[amat.NOME_APOIO], 'texto_de_apoio')
        afot.funcao(pg, ids['solto-sintetico'], 'fora_da_peca')
        afot.assentar(pg)
        apag.passo(pg, 'design')
        afot.assentar(pg)
        # um cartao feito: a dica conta so as funcoes que ainda faltam
        chaves = afot.chaves_do_design(pg)
        afot.design(pg, chaves[0], *afot.DESIGN.get(chaves[0][1:], afot.OUTRA))
        afot.assentar(pg)
        n = len(chaves) - 1
        assert n >= 2
        s = _dica(pg)
        assert s['dica'] == 'Falta regra de escala ou âncora em %d funções.' % n and s['desligado'], s
        # no passo 1, o giro, que ainda falta, vem primeiro, sem mandar ir ao passo 1 (F6, 1.6)
        apag.passo(pg, 'lido')
        assert DICA_GIRO == DICA_GIRO_NO_PASSO_1[:-1] + ' no passo 1.'
        assert _dica(pg)['dica'] == DICA_GIRO_NO_PASSO_1
