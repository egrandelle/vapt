# -*- coding: utf-8 -*-
"""A espera das Familias na tela: o motivo concreto da conferencia do motor, o botao que leva ao lugar e a frase do
rodape que diz o que falta."""
import json
import re

import pytest

from apoio import jobs_da_tela as ajt
from apoio import pagina as apag
from vapt.briefing import modelo as mb
from vapt.tela import estado as te
from sinteticos import kv_relato as kr


@pytest.fixture(scope='module')
def base(base_da_tela):
    return base_da_tela


def _codigos_da_conferencia():
    from vapt.briefing import modelo
    import inspect
    fonte = inspect.getsource(modelo)
    return set(mb.DESCRICOES) | set(re.findall(r"_erro\('([a-z_]+)'", fonte))


def test_espera_diz_o_motivo_e_tem_botao_quando_o_motor_recusa(base, pw, tmp_path):
    """D2, o caso do KV A: tudo feito na lista e o motor ainda recusa (aqui, todas as camadas fora da peca). O texto diz
    o motivo concreto, e o botao leva ao lugar dele."""
    job, funcoes = ajt.copia(base, 'novo', tmp_path)
    with apag.Tela(pw, job) as pg:
        apag.passo(pg, 'funcoes')
        for lid in funcoes:
            pg.evaluate('s => document.querySelector(s).click()', '#arvore button[data-camada="%d"]' % lid)
            pg.evaluate('s => document.querySelector(s).click()', '#detalhe button[data-funcao="fora_da_peca"]')
        # o rascunho grava e o passo 3 e refeito com o estado novo do servidor
        ajt.esperar_gravado(pg)
        apag.passo(pg, 'pecas')
        visivel = pg.evaluate('() => !document.getElementById("espera-familias").hidden')
        texto = pg.evaluate('() => document.getElementById("espera-texto").textContent')
        faltando = pg.evaluate('() => document.querySelectorAll("#espera-checklist .espera-item.falta").length')
        botao = pg.evaluate('() => { const b = document.getElementById("espera-ir"); '
                            'return !b.hidden && b.getClientRects().length > 0 ? b.textContent : ""; }')
    assert visivel
    assert botao, 'a espera ficou sem botao'
    assert faltando > 0 or texto != te.AGUARDA_CONFERENCIA, texto
    if not faltando:
        assert te.MOTIVOS_DA_CONFERENCIA['mestre_sem_elemento'] in texto, texto
        assert botao == 'Ir para Funções'


def test_motivo_da_conferencia_sem_comando_nem_codigo():
    for codigo, texto in te.MOTIVOS_DA_CONFERENCIA.items():
        assert codigo not in texto and chr(0x2014) not in texto and chr(0x2013) not in texto
    assert te.motivo_da_conferencia([{'codigo': 'desconhecido'}], {'camadas': []}) is None


def test_design_depois_das_funcoes_faz_as_familias_aparecerem(base, pw, tmp_path):
    """O cenario do Duda com a mesma regra no bloco: funcoes primeiro, Design system depois, nenhuma escolha a mais.
    As familias aparecem sem recarregar a pagina, e "Salvar e seguir" diz que falta confirmar as familias, com o "Ir
    até lá" que abre a primeira delas."""
    job, ids = ajt.copia(base, 'relato', tmp_path)
    with apag.Tela(pw, job, 1600, 900) as pg:
        ajt.escolhas_do_relato(pg, ids, kr.DESIGN_MESMA_REGRA)
        ajt.esperar_gravado(pg)
        apag.passo(pg, 'pecas')
        apag.esperar(pg, '() => document.querySelectorAll("#orientacoes [role=tab]").length ? "1" : ""', teto_s=40)
        p = pg.evaluate(apag.PAGINA)
        apag.passo(pg, 'design')
        apag.clicar(pg, '#dica-ir')
        apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""', teto_s=30)
        abriu = pg.evaluate('() => !document.getElementById("passo-pecas").hidden && '
                            '!!document.querySelector("#composicoes [aria-selected=true]")')
    assert not p['espera']['visivel'] and p['familias'] >= 1, p
    assert p['salvar']['desligado'] and re.search(r'Falta confirmar \d+ famílias? para salvar', p['salvar']['dica']), p
    assert p['salvar']['dica'] != ajt.DICA_PRONTA, p
    assert abriu


def test_relato_mostra_o_motivo_do_bloco_em_todo_lugar(base, pw, tmp_path):
    """O relato como foi: Grafismo pela altura e Fundo pela area num bloco. A espera diz o motivo concreto com o nome
    das camadas, a lista marca o que falta, o botao leva ao Design system, o "Faltam" conta o motivo e "Salvar e
    seguir" fica desligado com o motivo ao lado."""
    job, ids = ajt.copia(base, 'relato', tmp_path)
    motivo = te.MOTIVOS_DA_CONFERENCIA['bloco_com_regras_diferentes'].split('{camadas}')[1][:30]
    with apag.Tela(pw, job, 1600, 900) as pg:
        ajt.escolhas_do_relato(pg, ids, kr.DESIGN)
        ajt.esperar_gravado(pg)
        apag.passo(pg, 'pecas')
        apag.esperar(pg, '() => document.getElementById("espera-texto").textContent.includes(%s) ? "1" : ""'
                    % json.dumps(motivo), teto_s=30)
        p = pg.evaluate(apag.PAGINA)
        titulo_da_dica = pg.evaluate('() => document.getElementById("dica-acoes").title')
        apag.passo(pg, 'design')
        no_design = pg.evaluate('() => { const n = document.getElementById("aviso-design"); '
                                'return n && !n.hidden ? n.textContent : ""; }')
        apag.passo(pg, 'pecas')
        apag.clicar(pg, '#espera-ir')
        foi = pg.evaluate('() => !document.getElementById("passo-design").hidden')
    assert p['espera']['visivel'] and kr.NOMES['retangulo'] in p['espera']['texto'], p
    assert kr.NOMES['grafismo'] in p['espera']['texto'], p
    assert p['espera']['faltando'], 'a lista ficou toda feita junto com a espera: %r' % p
    assert p['espera']['botao'] == 'Ir para o Design system', p
    assert p['faltam'] != 'Faltam 0', p
    # ao lado do botao, o nome curto do motivo (cabe no rodape); a frase inteira no title
    assert p['salvar']['desligado'] and p['salvar']['dica'] != ajt.DICA_PRONTA, p
    assert te.CURTO_DO_MOTIVO['bloco_com_regras_diferentes'] in p['salvar']['dica'], p
    assert motivo in titulo_da_dica, titulo_da_dica
    assert motivo in no_design
    assert foi


def test_todo_codigo_da_conferencia_tem_motivo_e_destino():
    codigos = _codigos_da_conferencia()
    assert len(codigos) >= 28
    sem = sorted(c for c in codigos if c not in te.MOTIVOS_DA_CONFERENCIA)
    assert sem == [], 'codigos da conferencia sem motivo para o DA: %s' % sem
    laudo = {'camadas': [{'identidade': {'layer_id': 7}, 'nome': 'camada-sete'}]}
    for c in sorted(codigos):
        # None: o motivo que a tela nao resolve (a regra de bloco), e a frase diz que o Claude ajuda
        assert te.DESTINO_DO_MOTIVO[c] in ('lido', 'funcoes', 'design', 'pecas', None), c
        assert te.CURTO_DO_MOTIVO[c], c
        m = te.motivo_da_conferencia([{'codigo': c, 'medidas': {'layer_id': 7, 'funcao': 'titulo'}}], laudo)
        assert m is not None and m['passo'] == te.DESTINO_DO_MOTIVO[c], c
        for texto in (m['texto'], m['curto']):
            assert c not in texto and '{' not in texto and chr(0x2014) not in texto and chr(0x2013) not in texto, c
            assert not re.search(r'\bdigit', texto, re.I) and 'Tente de novo' not in texto, c
            assert not re.search(r'\bnão é [^.;:]{1,60}, é\b', texto, re.I), c
        if '{camadas}' in te.MOTIVOS_DA_CONFERENCIA[c]:
            assert 'camada-sete' in m['texto'], c


def test_codigo_desconhecido_fica_sem_motivo():
    assert te.motivo_da_conferencia([{'codigo': 'codigo_que_nao_existe'}], {'camadas': []}) is None


@pytest.mark.parametrize('largura,altura', [(1600, 900), (1024, 768)])
def test_ir_para_o_design_mostra_o_cartao_e_o_aviso(base, pw, tmp_path, largura, altura):
    job, ids = ajt.copia(base, 'relato', tmp_path)
    with apag.Tela(pw, job, largura, altura) as pg:
        ajt.escolhas_do_relato(pg, ids, kr.DESIGN)
        ajt.esperar_gravado(pg)
        apag.passo(pg, 'pecas')
        apag.esperar(pg, '() => document.getElementById("espera-ir").hidden ? "" : "1"', teto_s=30)
        # irParaDesign rola e foca na hora; com o movimento reduzido a rolagem e direta
        apag.clicar(pg, '#espera-ir')
        m = pg.evaluate('''() => { const vis = n => { if (!n || n.hidden) return false; const r = n.getBoundingClientRect();
                return r.height > 0 && r.top >= 40 && r.bottom <= innerHeight - 40; };
            const conf = Array.from(document.querySelectorAll("#resumo-design article.funcao-ds.em-conflito"));
            const aberto = document.querySelector('#resumo-design .funcao-ds-topo[aria-expanded="true"]');
            const art = aberto && aberto.closest("article");
            return {conflitos: conf.map(a => a.dataset.chave),
                    algum_visivel: conf.some(a => vis(a.querySelector(".funcao-ds-topo") || a)),
                    aviso_visivel: vis(document.getElementById("aviso-design")),
                    aberto: art ? art.dataset.chave : null,
                    corpo_aberto: !!art && !art.querySelector(".funcao-ds-corpo").hidden,
                    aviso_junto: !!art && document.getElementById("aviso-design").nextElementSibling === art,
                    estados: conf.filter(a => a !== art).map(a => a.querySelector(".decisao-estado").textContent)}; }''')
    assert m['conflitos'], m
    assert m['algum_visivel'] and m['aviso_visivel'], m
    # 0.32.0: o cartao do motivo abre, com o aviso logo acima; o outro cartao em conflito, fechado, pede para conferir
    # o aviso e nao diz "pronta"
    assert m['aberto'] == m['conflitos'][0] and m['corpo_aberto'] and m['aviso_junto'], m
    assert all(e.endswith(', confira o aviso') for e in m['estados']), m


def test_lista_de_camadas_e_funcoes_do_motivo_usa_e_no_fim():
    laudo = {'camadas': [{'identidade': {'layer_id': 1}, 'nome': 'Rectangle 1'},
                         {'identidade': {'layer_id': 2}, 'nome': 'brasil'},
                         {'identidade': {'layer_id': 3}, 'nome': 'BG'}]}
    dois = te.motivo_da_conferencia([{'codigo': 'bloco_com_regras_diferentes', 'medidas': {'camadas': [1, 2]}}],
                                    laudo, {1: {'funcao': 'fundo'}, 2: {'funcao': 'grafismo'}})
    tres = te.motivo_da_conferencia([{'codigo': 'bloco_com_regras_diferentes', 'medidas': {'camadas': [1, 2, 3]}}],
                                    laudo, {1: {'funcao': 'fundo'}, 2: {'funcao': 'grafismo'}, 3: {'funcao': 'fundo'}})
    assert 'Rectangle 1 e brasil' in dois['texto'] and 'fundo e grafismo' in dois['texto'], dois['texto']
    assert 'Rectangle 1, brasil e BG' in tres['texto'], tres['texto']


def test_frase_curta_do_rodape_diz_o_que_fazer():
    verbos = re.compile(r'\b(escolha|dê|confira|confirme|tire|aprove|mude|resolva|escreva|decida|peça|fique|abra|feche)'
                        r'\b', re.I)
    curtos = dict(te.CURTO_DO_MOTIVO, passo_2_incompleto=te.CURTO_PASSO_2, sem_formatos=te.CURTO_SEM_FORMATOS)
    sem_acao = sorted(c for c, t in curtos.items() if not verbos.search(t))
    assert not sem_acao, sem_acao
    # cabe no rodape a 1024 px depois de "As famílias ainda não foram montadas."
    longos = sorted(c for c, t in curtos.items() if len(t) > 60)
    assert not longos, longos


def test_motivo_sem_nome_nao_mostra_id_interno():
    laudo = {'camadas': [{'identidade': {'layer_id': 4711}, 'nome': ''}]}
    m = te.motivo_da_conferencia([{'codigo': 'camada_sem_funcao', 'medidas': {'layer_id': 4711}}], laudo)
    assert '4711' not in m['texto'] and 'sem nome' in m['texto'], m['texto']


def test_destino_pelo_texto_saiu():
    """destino_da_espera deduzia o passo pelo texto e errava com as frases novas; o passo vem do motivo."""
    assert not hasattr(te, 'destino_da_espera')


def test_motivo_de_regra_de_bloco_pede_ajuda_ao_claude():
    """A tela nao edita regras_bloco (o briefing que as tem veio de fora da tela): o motivo nao manda a um passo sem o
    controle e diz que o Claude resolve."""
    laudo = {'camadas': [{'identidade': {'layer_id': 7}, 'nome': 'camada-sete'}]}
    for c in ('regra_de_bloco_sem_bloco', 'regra_de_bloco_conflitante'):
        m = te.motivo_da_conferencia([{'codigo': c, 'medidas': {'layer_id': 7, 'camadas': [7]}}], laudo)
        assert m['passo'] is None and te.DESTINO_DO_MOTIVO[c] is None, c
        assert 'Claude' in m['texto'] and 'Claude' in m['curto'], m
        assert 'Design system' not in m['texto'], m


def test_espera_sem_passo_nao_mostra_botao_que_leva_ao_lugar_errado(base, pw, tmp_path):
    """O motivo sem passo na tela (a regra de bloco): a espera diz o motivo, a lista marca o que falta, e nenhum botao
    leva a Funcoes ou ao Design system."""
    job, ids = ajt.copia(base, 'relato', tmp_path)
    texto = te.MOTIVOS_DA_CONFERENCIA['regra_de_bloco_conflitante'].replace('{camadas}', 'a e b')

    def rota(r):
        resp = r.fetch()
        e = resp.json()
        if (e.get('passo_3') or {}).get('aguarda_passo_2') and e['passo_3'].get('motivo'):
            e['passo_3']['motivo'] = dict(e['passo_3']['motivo'], codigo='regra_de_bloco_conflitante', texto=texto,
                                          curto=te.CURTO_DO_MOTIVO['regra_de_bloco_conflitante'], passo=None,
                                          funcoes=[])
            e['passo_3']['ir'] = None
            e['passo_3']['texto'] = te.AGUARDA_CONFERENCIA_COM_MOTIVO % texto
        return r.fulfill(response=resp, json=e)
    with apag.Tela(pw, job, 1600, 900) as pg:
        pg.route(re.compile(r'.*/api/estado$'), rota)
        ajt.escolhas_do_relato(pg, ids, kr.DESIGN)
        ajt.esperar_gravado(pg)
        apag.passo(pg, 'pecas')
        apag.esperar(pg, '() => document.getElementById("espera-texto").textContent.includes("Claude") ? "1" : ""',
                    teto_s=30)
        p = pg.evaluate(apag.PAGINA)
        ir = pg.evaluate('() => document.getElementById("dica-ir").hidden')
    assert p['espera']['botao'] is None, p
    assert p['espera']['faltando'], p
    assert 'Claude' in p['salvar']['dica'] and ir, (p, ir)
