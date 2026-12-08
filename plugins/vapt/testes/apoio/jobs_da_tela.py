# -*- coding: utf-8 -*-
"""Os jobs de partida das paginas da tela (o KV A, o relato, o job novo e o sem folha) e as escolhas do relato pela
pagina."""
import shutil

from apoio import pagina as apag
from apoio import partida as apar
from sinteticos import kv_a_b as kv
from sinteticos import kv_relato as kr


def _kva(pasta):
    a = kv.criar_job(pasta, 'a')
    apar.antes(a['job'])
    return a['job'], a['funcoes']


def _kva_specs_pendentes(pasta):
    a = kv.criar_job(pasta, 'a')
    return a['job'], a['funcoes']


def _relato(pasta):
    job, ids, _laudo = kr.criar(pasta)
    apar.antes(job)
    return job, ids


# cada job de partida: 'kva' e o KV A com os valores de spec confirmados; 'kva-specs-pendentes' e o mesmo KV sem eles
MONTAR = {'kva': _kva, 'kva-specs-pendentes': _kva_specs_pendentes, 'relato': _relato, 'novo': apar.criar,
          'sem-folha': lambda pasta: apar.criar(pasta, folhas=None)}


class Base:
    """Os jobs de partida de um modulo de teste. Cada um e montado na primeira vez que um teste o pede."""

    def __init__(self, raiz):
        self.raiz = raiz
        self.jobs = {}

    def __getitem__(self, nome):
        if nome not in self.jobs:
            pasta = self.raiz / nome
            pasta.mkdir()
            self.jobs[nome] = MONTAR[nome](pasta)
        return self.jobs[nome]


def base_da_tela(raiz):
    from vapt.chromium import navegador
    navegador.apontar_playwright()
    return Base(raiz)


def copia(base, nome, tmp_path):
    """Copia o job de partida para a pasta do teste. Devolve (job, extra): as funcoes do KV A ou os ids do relato."""
    job, extra = base[nome]
    destino = tmp_path / nome
    shutil.copytree(job.parent, destino)
    return destino / job.name, extra


DICA_PRONTA = 'Tudo confirmado. Pode salvar.'


def escolhas_do_relato(pg, ids, design):
    """As escolhas do Duda por cliques: a prancheta e o giro (passo 1), a funcao de cada camada (passo 2) e, depois, a
    regra e a ancora de cada funcao (Design system). Nenhuma funcao muda depois do Design system."""
    apag.passo(pg, 'lido')
    apag.clicar(pg, '[data-quadro=q1]')
    # a prancheta muda as camadas do passo 2: a arvore e montada de novo quando o estado volta do servidor
    gravado(pg)
    for g in pg.evaluate('() => Array.from(document.querySelectorAll("button[data-giro]")).map(b => b.dataset.giro)'
                         '.filter(g => g.endsWith("|0|"))'):
        pg.evaluate('g => Array.from(document.querySelectorAll("button[data-giro]")).find(b => b.dataset.giro === g)'
                    '.click()', g)
    apag.passo(pg, 'funcoes')
    for papel, f in kr.FUNCOES.items():
        if papel not in ids:
            continue
        apag.clicar(pg, '#arvore button[data-camada="%d"]' % ids[papel])
        apag.clicar(pg, '#detalhe button[data-funcao="%s"]' % f)
    apag.passo(pg, 'design')
    for f, (r, x, y) in design.items():
        art = "article[data-chave='f%s']" % f
        apag.clicar(pg, art + ' .funcao-ds-topo')
        apag.clicar(pg, art + " button[data-regra='%s']" % r)
        apag.clicar(pg, art + " button[data-x='%s'][data-y='%s']" % (x, y))


def esperar_gravado(pg):
    """O rascunho salvo e o que vem depois dele (o estado com o passo 3 refeito, tela.js gravarRascunho)."""
    apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "salvo" ? "1" : ""', teto_s=30)
    apag.rede_ociosa(pg)


def gravado(pg):
    """Espera a gravacao acabar, salva ou recusada, quando a ultima escolha mudou o rascunho."""
    if pg.evaluate('() => document.documentElement.dataset.rascunho') in ('pendente', 'salvando'):
        apag.esperar(pg, '() => ["salvo", "erro"].includes(document.documentElement.dataset.rascunho) ? "1" : ""',
                     teto_s=30)
        apag.rede_ociosa(pg)
