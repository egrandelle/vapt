# -*- coding: utf-8 -*-
"""Os passos da tela: o bloqueio de fase leva a descricao da fase, a faixa do passo 1, as abas e a busca da arvore."""
import pytest

from apoio import jobs_da_tela as ajt
from apoio import pagina as apag
from vapt.tela import estado as te


@pytest.fixture(scope='module')
def base(base_da_tela):
    return base_da_tela


@pytest.mark.parametrize('fase', ['ler', 'ds', 'specs', 'laudo-fontes'])
def test_bloqueio_de_fase_nao_contradiz_a_tela(fase):
    """D1 da revisao de regressao: o texto do bloqueio nunca diz que a tela ainda nao traz o caminho. A fase das specs
    e a do laudo das fontes levam ao lugar da tela; as outras dizem que se resolvem com o Claude, como a frase de
    baixo."""
    texto = te.bloqueio_na_tela(fase, {})['texto']
    assert 'próxima versão' not in texto
    if fase == 'specs':
        assert 'Valores de spec' in texto
    elif fase == 'laudo-fontes':
        assert 'Fontes do job' in texto
    else:
        assert 'Claude' in texto


def test_faixa_abas_e_busca_da_arvore(base, pw, tmp_path):
    """D2 da revisao de regressao (melhorias sem teste): no job sem folha, a faixa do passo 1 diz que falta formato e
    a caixa dos formatos fica aberta e em destaque logo abaixo (F6, 1.3: sem o botao da faixa, que seria a terceira
    chamada para o mesmo lugar); o "Ir até lá" do rodape leva ao campo. As abas dizem o que falta, e a busca e o filtro
    "So as sem funcao" da arvore do passo 2 escondem e mostram camadas."""
    job, funcoes = ajt.copia(base, 'sem-folha', tmp_path)
    with apag.Tela(pw, job) as pg:
        faixa = pg.evaluate('() => { const f = document.getElementById("faixa-lido"); '
                            'return f.hidden ? "" : f.innerText; }')
        assert 'O job ainda não tem formato' in faixa, faixa
        assert pg.evaluate('() => document.querySelectorAll("#faixa-lido button").length') == 0
        caixa = pg.evaluate('''() => { const d = document.getElementById("digitados");
            return [d.hidden, d.classList.contains("em-destaque"), document.getElementById("digitados-abrir").hidden,
                    document.getElementById("digitados-fechar").hidden]; }''')
        assert caixa == [False, True, True, True], caixa
        pg.evaluate('() => document.getElementById("dica-ir").click()')
        assert pg.evaluate('() => document.activeElement && document.activeElement.id') == 'digitados-campo'
        assert pg.evaluate('() => document.querySelector("#passos [data-passo=funcoes]").dataset.estado') == 'falta'
        apag.passo(pg, 'funcoes')
        visiveis = ('() => Array.from(document.querySelectorAll("#arvore button[data-camada]"))'
                    '.filter(b => b.offsetParent).length')
        todas = pg.evaluate(visiveis)
        apag.valor(pg, '#arvore-busca', 'nenhuma-camada-com-este-nome')
        assert pg.evaluate(visiveis) == 0
        apag.valor(pg, '#arvore-busca', '')
        assert pg.evaluate(visiveis) == todas
        lid = next(iter(funcoes))
        pg.evaluate('s => document.querySelector(s).click()', '#arvore button[data-camada="%d"]' % lid)
        pg.evaluate('s => document.querySelector(s).click()', '#detalhe button[data-funcao="%s"]' % funcoes[lid])
        pg.evaluate('() => document.getElementById("arvore-so-falta").click()')
        assert pg.evaluate('() => document.getElementById("arvore-so-falta").getAttribute("aria-pressed")') == 'true'
        assert 0 < pg.evaluate(visiveis) < todas


def test_bloqueio_leva_a_descricao_da_fase():
    from vapt.job import fases
    from vapt.tela import estado
    assert estado.descricao_da_fase('ler') == next(f.descricao for f in fases.ESTEIRA if f.id == 'ler')
    assert estado.descricao_da_fase('nao_existe') == 'nao existe'
