# -*- coding: utf-8 -*-
"""As regras que dizem se a derivacao de um formato saiu de familia confirmada pelo DA.

Tres perguntas, lidas do briefing (composicoes e a confirmacao de cada familia) e de derivacao/<formato>.json
(caminho e proposta.confirmada, que vapt.derivacao.proposta grava):
  - familia_sem_confirmacao: o formato fora de uma familia confirmada na galeria de agora;
  - proposta_sem_confirmacao: a versao da galeria ou a copia da familia gravada sem a confirmacao;
  - derivacao_sem_confirmacao: a mesma regra sobre a derivacao ja lida.
Quem pergunta: a entrega (vapt.entrega.portao.conferir_familia, so com a confirmacao do DA na tela), o render
(vapt.render.execucao.sem_familia_confirmada, com as excecoes dele) e, pelo render, o painel e o Renderizar da tela.
Ficam na derivacao, e num modulo pequeno, porque so leem o que a derivacao e a galeria gravam: o render pergunta sem
carregar a entrega, e quem pergunta nao carrega o resto da derivacao.

Nao grava nada.
"""
from vapt import arquivos_do_job, contratos
from vapt.vocabulario import origem_do_disparo as vori


def familia_sem_confirmacao(briefing, formato, *, so_do_da=True):
    """True quando o formato nao esta numa familia confirmada nas composicoes do briefing (a metade do briefing de
    vapt.entrega.portao.conferir_familia). so_do_da falso e o render (decisao 225: o render nao faz arte
    de familia nao confirmada), com as excecoes dele: a confirmacao do modo de teste vale, e o briefing sem as
    familias da tela (sem composicoes) nao tem familia a confirmar."""
    from vapt.derivacao import galeria as mg
    comps = briefing.get('composicoes')
    if comps is None:
        return so_do_da
    comp = next((c for c in comps if formato in c['formatos']), None)
    # so a dada na galeria de agora (decisoes-v1.md, n 218, 7: a dada noutra galeria ou sem a chave dela pede outra)
    conf = (comp or {}).get('confirmacao') or {}
    if comp is None or not comp['confirmada'] or not mg.confirmacao_da_galeria_de_agora(conf):
        return True
    # para a entrega, so a confirmacao do DA na janela da tela vale (a do modo de teste, fixture_de_teste e medicao,
    # nao)
    return so_do_da and (vori.de_teste(conf) or conf.get('meio') != vori.MEIO_TELA)


def proposta_sem_confirmacao(pasta, formato):
    """True quando derivacao/<formato>.json e a versao da galeria ou a copia do arquivo de edicao (decisao 199) de uma
    familia sem confirmacao (proposta.confirmada falso). A entrega (vapt.entrega.portao.conferir_familia) e o render
    (vapt.render.execucao e vapt.tela.ato_render; decisao 225, o render nao faz arte de familia nao confirmada) usam a
    mesma regra, com a de familia_sem_confirmacao. Sem derivacao legivel, ou na derivacao que nao e proposta (o briefing
    sem as familias da tela), False. A confirmacao do modo de teste conta aqui (a proposta a leva): a entrega a recusa a
    parte, pela origem gravada no briefing."""
    try:
        d = arquivos_do_job.ler_derivacao(pasta, formato)
    except contratos.ErroContrato:
        d = None
    return derivacao_sem_confirmacao(d)


def derivacao_sem_confirmacao(d):
    """A regra de proposta_sem_confirmacao sobre a derivacao ja lida (d: o conteudo de derivacao/<formato>.json, ou
    None sem derivacao legivel). O painel da tela (vapt.tela.estado) le a derivacao uma vez por montagem e passa por
    aqui, sem ler o arquivo de novo."""
    # a versao da galeria e a copia do arquivo de edicao (decisao 199) so saem com a familia confirmada pelo DA
    return d is not None and d.get('caminho') in ('galeria', 'familia') and \
        not (d.get('proposta') or {}).get('confirmada')
