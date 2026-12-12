# -*- coding: utf-8 -*-
"""A foto do passo 1 quando o servidor recusa os formatos escritos na tela (C3, passo 1).

Hoje a pagina guarda as regras dos formatos escritos quando abre (digitadosRegras: as medidas da folha confirmadas,
a lista e o teto) e so sabe da recusa pelo 403 do servidor. O passo 2 do C3 troca de proposito o que a pagina diz
nesses dois casos; aqui fica so o jeito de chegar neles e de ler a pagina."""
from apoio import pagina as apag
from apoio import partida as apar
from apoio import servidor as asrv
from vapt import contratos
from vapt.specs import importar
from vapt.specs import modelo as sm
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import servidor as ts


# o que o DA le no passo 1 e no rodape depois do clique
JS_FOTO = '''() => {
  const t = id => (document.getElementById(id) || {}).innerText || '';
  const vis = id => { const n = document.getElementById(id); return !!n && !n.hidden; };
  return {erro: vis('digitados-erro') ? t('digitados-erro') : '', previa: t('digitados-previa'),
          campo: document.getElementById('digitados-campo').value,
          lista: Array.from(document.querySelectorAll('#digitados-lista li')).map(li => li.innerText),
          janela: document.getElementById('confirmacao').open,
          rodape: vis('aviso-acoes') ? t('aviso-acoes') : '', selo: t('selo'),
          ato: document.documentElement.dataset.estadoAto || ''};
}'''
FEITO_OU_ERRO = ('() => ["feito", "erro", "cancelado"].indexOf(document.documentElement.dataset.estadoAto) >= 0 '
                 '? document.documentElement.dataset.estadoAto : ""')
# o fim do ato ou a janela aberta, o que vier primeiro
JANELA_OU_FIM = ('() => document.getElementById("confirmacao").open ? "janela" : '
                 '(["feito", "erro", "cancelado"].indexOf(document.documentElement.dataset.estadoAto) >= 0 '
                 '? document.documentElement.dataset.estadoAto : "")')


def foto(pg):
    apag.rede_ociosa(pg)
    return pg.evaluate(JS_FOTO)


def confirmar_a_medida_da_folha(job, medida):
    """A medida da folha confirmada por outra tela do mesmo job (o ato spec_valor), com a pagina do teste aberta: um
    servidor a parte, para nao trocar o pedido que a pagina tem aberto."""
    doc = contratos.ler(job / importar.ARQUIVO_RASCUNHO, 'spec/1')
    f = next(f for f in doc['formatos'] if sm.medida_em_px(f) == medida and not sm.eh_digitado_na_tela(f))
    conteudo = te.montar(job)
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo)) as s:
        assert apar.ato(s, asrv.entrar(s), 'spec_valor', {'valor_id': f['campos']['dimensao']['id']}) == (200, 200)


def escrever(pg, texto):
    """O DA escreve os formatos no passo 1 e clica Acrescentar. F6 (1.3): o job ja tem os formatos da folha, entao a
    caixa fica fechada atras do link "Acrescentar formato sem folha de spec", e o DA a abre antes de escrever."""
    apag.passo(pg, 'lido')
    assert pg.evaluate('() => document.getElementById("digitados").hidden') is True
    pg.evaluate('() => document.getElementById("digitados-abrir").click()')
    assert pg.evaluate('() => document.getElementById("digitados").hidden') is False
    assert pg.evaluate('() => document.activeElement && document.activeElement.id') == 'digitados-campo'
    apag.valor(pg, '#digitados-campo', texto)
    pg.evaluate('() => document.getElementById("digitados-acrescentar").click()')


def responder_sim(pg):
    pg.wait_for_selector('#confirmacao[open]')
    pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=sim]").click()')
