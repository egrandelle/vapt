# -*- coding: utf-8 -*-
"""O rascunho e a confirmacao gravados numa versao de antes: o que cai, o que se confirma e o que volta a pedir
Salvar."""
import pytest

from apoio import kv_hostil as ahos
from apoio import leitura as alei
from apoio import previa as apre
from apoio import servidor as asrv
from vapt import humano
from vapt.derivacao import proposta
from vapt.tela import edicao as ed
from vapt.tela import estado as te
from vapt.tela import rascunho as tr


# o job de test_tela_salvar (o apoio 'VOX AH'), para o rascunho de antes da 0.9.4
@pytest.fixture(scope='module')
def modelo(modelo_hostil):
    return modelo_hostil


@pytest.fixture
def job(job_hostil):
    return job_hostil


def test_rascunho_velho_perde_a_proposta_no_texto_editado_so_na_familia_aberta():
    ed = [{'elemento': 'el2', 'acao': 'texto', 'texto': 'HAX O HOAXAV'}]
    prop = {'elemento': 'el2', 'layer_id': 2, 'manter': [], 'inseridas': [5], 'origem': 'proposta', 'aprovada': False}
    aprov = dict(prop, aprovada=True)
    do_da = {'elemento': 'el3', 'layer_id': 3, 'manter': [], 'inseridas': [2], 'origem': 'da', 'aprovada': True}
    no_kv = dict(prop, elemento='el4', layer_id=4)
    dados = {'familias': {
        'aberta': {'edicoes': ed, 'quebras': [prop, do_da, no_kv], 'confirmada': False},
        'aprovada': {'edicoes': ed, 'quebras': [aprov], 'confirmada': False},
        'confirmada': {'edicoes': ed, 'quebras': [aprov], 'confirmada': True}}}
    tr.sem_proposta_velha(dados)
    fs = dados['familias']
    # a proposta no texto editado sai (aprovada ou nao); a do DA e a do texto do KV ficam
    assert fs['aberta']['quebras'] == [do_da, no_kv] and fs['aprovada']['quebras'] == []
    # a familia confirmada fica como o DA a confirmou
    assert fs['confirmada']['quebras'] == [aprov]
    assert tr.por_aprovar(fs['aberta']) == [no_kv]


def test_rascunho_velho_com_proposta_no_texto_editado_confirma_a_familia(job, modelo):
    # o job de test_tela_salvar (o apoio 'VOX AH'): o rascunho gravado antes da 0.9.4 com a quebra proposta, sem
    # aprovacao, no apoio editado. A leitura tira a proposta, e "Confirmar familia" passa
    conteudo = te.montar(job)
    gm = alei.familia_de(conteudo, 'mesma')
    el, lid = ahos.apoio(modelo)
    s = asrv.servidor_tela(job, conteudo)
    try:
        escolhas = ahos.escolhas_do_da(conteudo)
        f = escolhas[gm]
        f['edicoes'] = [{'elemento': el, 'acao': 'texto', 'texto': 'VOX AH VOX'}]
        f['quebras'] = [{'elemento': el, 'layer_id': lid, 'manter': [], 'inseridas': [6], 'origem': 'proposta',
                         'aprovada': False}]
        corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': escolhas},
                     **ahos.passo_2_do_da(modelo['funcoes']))
        tr.gravar(job, corpo, job_id=s.job_id, laudo_atual=s.laudo_sha256, origem=s.origem_rascunho)
        lido = tr.ler(job, s.laudo_sha256)[0]['familias'][gm]
        assert lido['quebras'] == [] and tr.por_aprovar(lido) == []
        d = humano.exigir_tela(tr.COMANDO_FAMILIA, s._sessao_humana, confirmado=True)
        g = tr.confirmar_familia(job, gm, lido['versao'], disparo=d, job_id=s.job_id, laudo_atual=s.laudo_sha256,
                                 edicoes=lido['edicoes'], quebras=[], formatos=conteudo['familias'][gm]['formatos'])
        assert g['confirmada'] is True
    finally:
        s.parar()


def test_confirmacao_de_antes_da_096_cai_so_na_familia_com_texto_editado():
    from vapt.derivacao import galeria as mg
    from vapt.tela import rascunho
    formatos = {'f1': {'formato': {'composicao': 'c'}, 'situacao': 'derivado'}}
    agora = te.impressao_das_pecas(['f1'], formatos, [])
    antes = te.impressao_das_pecas(['f1'], formatos, [], regra=te.REGRA_SEM_TEXTO_EDITADO)
    sem = te.impressao_das_pecas(['f1'], formatos, [], regra=te.REGRA_SEM_EDICAO)
    assert len({agora, antes, sem}) == 3
    alt = {'sem_edicao': sem, 'sem_texto': antes}
    mover = {'elemento': 'a', 'acao': 'mover', 'dx': 0.1, 'dy': 0.0}
    texto = {'elemento': 'a', 'acao': 'texto', 'texto': 'X'}

    # 0.10.0 (decisao 199, resposta 3 do Duda): a confirmacao sem o arquivo de edicao (de antes da 0.10.0) cai uma
    # vez, tambem sem edicao; as regras de antes continuam conferidas na que leva o arquivo de edicao
    assert not rascunho.confirmada_para({'confirmada': True, 'edicoes': [], 'confirmacao': {
        'formatos': ['f1'], 'pecas': antes}}, ['f1'], agora, sem_edicao=alt)

    def fam(edicoes, pecas):
        # n 218 (7): a confirmacao leva a versao da galeria de agora (sem ela, a familia nao vale como confirmada)
        return {'confirmada': True, 'edicoes': edicoes,
                'confirmacao': {'formatos': ['f1'], 'pecas': pecas, 'arquivo_de_edicao': 'f1',
                                'galeria': mg.GALERIA_VERSAO}}
    # a familia sem texto editado confirmada na 0.9.5 continua confirmada: a previa dela nao mudou
    assert rascunho.confirmada_para(fam([mover], antes), ['f1'], agora, sem_edicao=alt)
    assert rascunho.confirmada_para(fam([], antes), ['f1'], agora, sem_edicao=alt)
    assert rascunho.confirmada_para(fam([], sem), ['f1'], agora, sem_edicao=alt)
    # a familia com texto editado confirmada antes cai uma vez: a caixa das linhas do DA muda o alinhar e o Tamanho
    assert not rascunho.confirmada_para(fam([mover, texto], antes), ['f1'], agora, sem_edicao=alt)
    assert not rascunho.confirmada_para(fam([mover], sem), ['f1'], agora, sem_edicao=alt)
    assert rascunho.confirmada_para(fam([mover, texto], agora), ['f1'], agora, sem_edicao=alt)
    # a impressao sem edicao sozinha (o valor de antes da 0.9.6) continua aceita
    assert rascunho.confirmada_para(fam([], sem), ['f1'], agora, sem_edicao=sem)
    assert rascunho.sem_confirmacao_velha({'familias': {'g': fam([texto], antes)}}, {'g': ['f1']}, {'g': agora},
                                          {'g': alt})['familias']['g']['confirmada'] is False


def test_job_salvo_numa_versao_de_antes_com_devolvido_volta_a_pedir_salvar(tmp_path, monkeypatch):
    # o job do Duda: salvo na 0.9.5 com o formato devolvido (validacao_obrigatoria_reprovou) numa familia confirmada.
    # Na 0.9.6 a tela abre com "Salvar e seguir" ligado e o motivo que leva a ele; o clique monta o layout
    from vapt.derivacao import nucleo as nd
    j = apre.job(tmp_path, monkeypatch, 'b', apre.CAIXAS_B_PRIMEIRO)
    conteudo = te.montar(j['job'])
    gid = alei.familia_de(conteudo, 'p800')
    escolhida = apre.escolhida_com_aviso(conteudo, gid)
    assert escolhida is not None
    real = proposta._derivacao

    def da_095(ctx, kv_, cf, d, lay, caminho, prop, origem):
        return real(ctx, kv_, cf, d, lay, caminho, dict(prop, confirmada=False), origem)
    with monkeypatch.context() as m:
        m.setattr(proposta, '_derivacao', da_095)
        m.setattr(nd, '__version__', '0.9.5')
        gravadas = apre.salvar(j, te.montar(j['job']), escolhida)
    assert gravadas['p800']['situacao'] == 'devolvido' and gravadas['p800']['motor_versao'] == '0.9.5'
    conteudo, briefing, linha = alei.briefing_e_linha(j['job'], 'p800')
    assert briefing['salvo'] is False and briefing['refazer_layout'] == ['p800'], briefing
    assert linha['situacao'] == 'sem_derivacao' and linha['motivo'] == te.SEM_LAYOUT_GRAVADO, linha
    gravadas = apre.salvar(j, conteudo, escolhida)
    assert gravadas['p800']['situacao'] == 'derivado', gravadas['p800'].get('devolucao')
    _c, briefing, linha = alei.briefing_e_linha(j['job'], 'p800')
    assert briefing['salvo'] is True and not briefing.get('refazer_layout'), briefing
    assert linha['rotulo'] == 'Layout pronto', linha


def test_rascunho_de_antes_dos_limites_salva_e_segue(job, modelo, monkeypatch):  # noqa: F811
    """O rascunho com o titulo a 20% (a tela de antes do D3) abre, a familia confirma, e as pendencias de "Salvar e
    seguir" nao o recusam: o job nunca trava."""
    from vapt.briefing import salvar as bs
    from vapt.tela import estado as te
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        gv = alei.familia_de(conteudo, 'v1')
        tit = alei.titulo(conteudo, gv)
        velhas = escolhas[gv]['edicoes'] + [{'elemento': tit, 'acao': 'escalar', 'fator': 0.45, 'fx': 0, 'fy': 0}] * 2
        escolhas = {g: dict(f, confirmada=False) for g, f in escolhas.items()}
        escolhas[gv]['edicoes'] = velhas
        with monkeypatch.context() as m:  # o arquivo como a tela de antes do D3 o gravou
            m.setattr(ed, 'escala_fora', lambda edicoes, antes=None: [])
            assert asrv.gravar_rascunho(s, biscoito, escolhas,
                                        ahos.passo_2_do_da(modelo['funcoes'])) == 200  # numero-neutro: HTTP
        for g, f in escolhas.items():
            assert asrv.ato(s, biscoito, 'familia', {'familia': g, 'versao': f['versao'],
                                                     'edicoes': f['edicoes']})[1] == 200, g  # numero-neutro: HTTP
        assert {'codigo': 'edicao_invalida', 'familia': gv} not in bs.pendencias(job, conteudo)
    finally:
        s.parar()
