# -*- coding: utf-8 -*-
"""A acessibilidade da tela: a janela de confirmacao, o foco visivel, o movimento reduzido e os alvos de 24 px."""
import pytest

from apoio import jobs_da_tela as ajt
from apoio import pagina as apag


@pytest.fixture(scope='module')
def base(base_da_tela):
    return base_da_tela


def test_janela_de_confirmacao_destaca_a_acao_e_o_remover(base, pw, tmp_path):
    """D5: Confirmar e a acao primaria da janela; o remover usa a cor de aviso."""
    job, _f = ajt.copia(base, 'sem-folha', tmp_path)
    estilo = '''r => { const s = getComputedStyle(document.querySelector("#confirmacao [data-resposta=" + r + "]"));
        return s.backgroundColor + "|" + s.color + "|" + s.fontWeight; }'''
    with apag.Tela(pw, job) as pg:
        apag.valor(pg, '#digitados-campo', '640x320')
        pg.evaluate('() => document.getElementById("digitados-acrescentar").click()')
        pg.wait_for_selector('#confirmacao[open]')
        sim, nao = pg.evaluate(estilo, 'sim'), pg.evaluate(estilo, 'nao')
        pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=sim]").click()')
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')
        pg.evaluate('() => document.querySelector("#digitados-lista button[aria-label^=\'Remover\']").click()')
        pg.wait_for_selector('#confirmacao[open]')
        remover = pg.evaluate(estilo, 'sim')
    assert sim != nao, (sim, nao)
    assert remover != sim, (remover, sim)


def test_campo_tamanho_com_foco_visivel(base, pw, tmp_path):
    """D9: pelo Tab, o campo Tamanho mostra o anel de foco."""
    job, funcoes = ajt.copia(base, 'kva-specs-pendentes', tmp_path)
    with apag.Tela(pw, job, rascunho_kv=funcoes) as pg:
        apag.passo(pg, 'pecas')
        apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""', teto_s=20)
        pg.query_selector('#palco .peca').click(force=True)
        pg.focus('#ed-tamanho')
        pg.keyboard.press('Shift+Tab')
        pg.keyboard.press('Tab')
        anel = pg.evaluate('''() => { const s = getComputedStyle(document.activeElement);
            return [document.activeElement.id, s.outlineStyle, s.boxShadow]; }''')
    assert anel[0] == 'ed-tamanho' and (anel[1] != 'none' or anel[2] != 'none'), anel


def test_movimento_reduzido_ainda_marca_onde_chegou(base, pw, tmp_path):
    """D10: com prefers-reduced-motion, o Ir ate la marca o bloco de destino sem animacao. O job sem folha de specs
    leva o Ir ate la a um bloco do passo 1 (a escolha do modo de dados, que fazia isso no KV A, saiu na 0.23.0). Desde a
    0.30.0 (F2), com o passo 2 aberto a dica fala da camada sem funcao dele; por isso o teste abre o passo 4, onde a
    dica ainda leva ao bloco do passo 1."""
    job, funcoes = ajt.copia(base, 'sem-folha', tmp_path)
    with apag.Tela(pw, job, rascunho_kv=None, movimento='reduce') as pg:
        apag.passo(pg, 'pecas')
        # chegarEm marca o destino na hora (tela.js); com o movimento reduzido nada anima
        pg.evaluate('() => document.getElementById("dica-ir").click()')
        marca = pg.evaluate('''() => { const n = document.querySelector(".chegou-aqui");
            if (!n) return null; const s = getComputedStyle(n); return [n.id, s.boxShadow, s.outlineStyle]; }''')
    assert marca is not None and (marca[1] != 'none' or marca[2] != 'none'), marca


def test_alvos_de_clique_com_24px(base, pw, tmp_path):
    """D11: as caixas de marcar do passo 5 tem pelo menos 24 px. Os resumos de Como configurar sairam com a biblioteca
    da agencia na 0.19.0 (nº213)."""
    job, _f = ajt.copia(base, 'kva-specs-pendentes', tmp_path)
    with apag.Tela(pw, job) as pg:
        apag.passo(pg, 'formatos')
        pequenos = pg.evaluate('''() => Array.from(document.querySelectorAll("#lista-formatos input.linha-marca"))
            .filter(n => n.getBoundingClientRect().height < 24).length''')
    assert pequenos == 0
