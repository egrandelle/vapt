# -*- coding: utf-8 -*-
"""A previa igual ao salvar: o job do KV B e o salvar pelas rotas."""
import pytest

from apoio import servidor as asrv
from sinteticos import kv_a_b as kv
from vapt import contratos
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta
from vapt.derivacao import validacao as mv


TOL = 0.01  # numero-neutro: px, o arredondamento da caixa gravada


# o primeiro desenho do KV B do D6: o packshot maior e mais a esquerda; o 800x600 sai do motor reprovado pela
# validacao obrigatoria
CAIXAS_B_PRIMEIRO = {'titulo': [20, 26, 220, 58], 'linha': [22, 70, 142, 74], 'apoio': [20, 84, 220, 104],
                     'icone1': [22, 116, 42, 136], 'icone2': [50, 116, 70, 136], 'assinatura': [22, 168, 72, 188],
                     'circulo': [230, 50, 380, 200], 'garrafa': [254, 60, 290, 200], 'copo': [298, 126, 330, 200],
                     'lata': [338, 112, 368, 200]}


# o segundo desenho do KV A do D6: o apoio a 12 px dos icones; quebrado em duas linhas, ele cresce sobre eles
CAIXAS_A_SEGUNDO = {'titulo': [24, 40, 108, 72], 'linha': [26, 80, 106, 84], 'apoio': [24, 92, 118, 108],
                    'icone1': [26, 120, 46, 140], 'icone2': [54, 120, 74, 140], 'assinatura': [330, 166, 380, 186],
                    'circulo': [250, 40, 370, 160], 'garrafa': [270, 50, 300, 160], 'copo': [306, 100, 330, 160],
                    'lata': [336, 96, 360, 160]}


QUEBRA_APOIO = 6  # numero-neutro: a posicao do espaco entre 'VOX AH' e 'HOAX'


def job(tmp_path, monkeypatch, qual, caixas):
    monkeypatch.setitem(kv.CAIXAS, qual, caixas)
    return kv.criar_job(tmp_path, qual)


def quebra(ids):
    return {'elemento': 'el%d' % ids['apoio'], 'layer_id': ids['apoio'], 'manter': [], 'inseridas': [QUEBRA_APOIO],
            'origem': 'da', 'aprovada': True}


def ato(s, biscoito, nome, dados):
    codigo, p = asrv.pedir_ato(s, biscoito, nome=nome, dados=dados)
    assert codigo == 200, (nome, codigo)
    c2, _cab, _corpo = asrv.escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                                     cookie=biscoito)
    assert c2 == 200, (nome, c2)


def salvar(j, conteudo, escolhas):
    """Grava o rascunho com as escolhas de cada familia ({id: {'versao', 'edicoes', 'quebras'}}), confirma todas e
    clica "Salvar e seguir" pelas rotas da tela (modo de teste). Devolve {id do formato: derivacao gravada}."""
    import json

    from vapt.tela import rascunho as tr
    job = j['job']
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        familias = {gid: {'versao': e['versao'], 'confirmada': False, 'edicoes': e['edicoes'],
                          'quebras': e.get('quebras') or []} for gid, e in escolhas.items()}
        corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias},
                     **kv.passo_2(j['funcoes']))
        assert asrv.escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
        for gid, e in familias.items():
            ato(s, biscoito, 'familia', {'familia': gid, 'versao': e['versao'], 'edicoes': e['edicoes'],
                                          'quebras': e['quebras']})
        dados = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))
        vista = {k: dados[k] for k in ('job_id', 'laudo_sha256', 'familias', 'funcoes', 'cobertas', 'design',
                                       'design_camadas') if k in dados}
        ato(s, biscoito, 'salvar', {'rascunho': vista})
    finally:
        s.parar()
    return {fid: contratos.ler(job / nd.PASTA / ('%s.json' % fid), nd.ESQUEMA) for fid, _w, _h in kv.FORMATOS}


def escolhas(conteudo, gid, versao=None, quebras=()):
    esc = {g: {'versao': None, 'edicoes': []} for g in conteudo['familias']}
    esc[gid] = {'versao': versao, 'edicoes': [], 'quebras': list(quebras)}
    return esc


def previa(conteudo, gid, fid, escolha):
    r = conteudo['editar']({'familia': gid, 'versao': escolha['versao'], 'edicoes': escolha['edicoes'],
                            'quebras': escolha.get('quebras') or []}, 'fixture_de_teste')
    return next(m for m in r['membros'] if m['formato'] == fid)


def confere_igual(m, d):
    """O que a previa mostra do membro (caixas e falhas) e o que a derivacao gravou."""
    previa = {e['id']: [float(x) for x in e['caixa']] for e in m['palco']['elementos']}
    gravada = {e['id']: [float(x) for x in e['caixa']] for e in d['elementos']}
    assert sorted(previa) == sorted(gravada)
    for k, c in previa.items():
        assert gravada[k] == pytest.approx(c, abs=TOL), (k, c, gravada[k])
    registro = next((r for r in d['registros'] if r['codigo'] == 'proposta_com_falha'), None)
    gravadas = registro['medidas']['falhas'] if registro else []
    assert sorted({f['codigo'] for f in m['falhas']}) == gravadas, (m['falhas'], d['registros'])
    reprovadas = sorted({v['nome'] for v in mv.reprovadas(d['validacoes'])})
    assert sorted(m['validacoes_reprovadas']) == reprovadas, (m['validacoes_reprovadas'], reprovadas)
    # 0.9.6 (aprovacao soberana): a familia confirmada pelo DA fica derivada mesmo quando a validacao do motor
    # reprova; a reprovacao vai ao registro aprovado_pelo_da_com_aviso, com o nome da validacao. Antes, o formato
    # voltava devolvido (validacao_obrigatoria_reprovou) e o passo 5 o mostrava "Sem layout"
    assert d['situacao'] == 'derivado', d.get('devolucao')
    if reprovadas:
        assert [f for f in m['falhas'] if f['codigo'] == 'validacao_reprova'], m['falhas']
        aviso = next(r for r in d['registros'] if r['codigo'] == proposta.CODIGO_APROVADO_COM_AVISO)
        assert sorted({v['nome'] for v in aviso['medidas']['validacoes']}) == reprovadas


def escolhida_com_aviso(conteudo, gid):
    """As escolhas ({familia: {'versao', 'edicoes', 'quebras'}}) com o 800x600 em "Pede ajuste" (uma validacao do motor
    que reprova e falhas). Desde 23/11 (n 204) as versoes da galeria do KV B saem sem validacao reprovada; quando
    nenhuma reprova, o DA leva o titulo para cima da arte (cena_cobre_conteudo) na primeira versao."""
    versoes = conteudo['familias'][gid]['versoes']
    candidatas = [escolhas(conteudo, gid, v) for v in versoes]
    if versoes:
        m = previa(conteudo, gid, 'p800', candidatas[0][gid])
        titulo = next(e['id'] for e in m['palco']['elementos'] if e.get('funcao') == 'titulo')
        editada = escolhas(conteudo, gid, versoes[0])
        editada[gid]['edicoes'] = [{'elemento': titulo, 'acao': 'mover', 'dx': 0.3, 'dy': 0}]
        candidatas.append(editada)
    for esc in candidatas:
        m = previa(conteudo, gid, 'p800', esc[gid])
        if m['validacoes_reprovadas'] and m['falhas']:
            return esc
    return None
