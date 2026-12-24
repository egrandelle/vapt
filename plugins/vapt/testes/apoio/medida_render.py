# -*- coding: utf-8 -*-
"""Os KVs da medida das quebras igual ao render (decisao 279): o texto de duas linhas (HH e HHH, na fonte de autoteste
do motor) com paragrafos de alinhamentos misturados ou com kerning manual, e a medida pelo texto inteiro, para
comparar.

A tinta de cada KV e a do render (texto/desenho.py): o kerning manual e o dx no inicio do tspan do trecho; no meio
da linha ele entra no avanco que a ancora conta, e no inicio da linha so desloca a linha inteira (o Chromium nao o
conta na extensao ancorada)."""
import json

from apoio import derivacao as ap
from apoio import job as ajob
from apoio import material as amat
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import medida_quebras
from vapt.fontes import medicao

C = amat.CORPO_DUAS * amat.ESCALA_DUAS  # o em no documento
ESQ, DIR, AV, ALT = amat.H_ESQ, amat.H_DIR, amat.H_AVANCO, amat.H_ALTURA
KERNING = 200  # numero-neutro: milesimos de em, o dx de 0,2 em (10 px no documento)
DX = KERNING / 1000.0  # numero-neutro: milesimos em em
# o psd-tools grava a justificacao como 0 (esquerda), 1 (direita) e 2 (centro)
JUST = {'LEFT': 0, 'RIGHT': 1, 'CENTER': 2}
FRACAO = {'LEFT': 0.0, 'CENTER': 0.5, 'RIGHT': 1.0}  # numero-neutro: o lugar da ancora na linha


def _tinta(origem, linhas):
    """A tinta no documento das linhas [(n de H, dx no inicio da linha, dx entre o penultimo e o ultimo H,
    justificacao)] pelas regras do render: a ancora em origem x, a primeira base em origem y e a segunda uma
    entrelinha abaixo."""
    x, y = origem
    esq, dir_ = [], []
    for n, dx_inicio, dx_meio, just in linhas:
        avanco = n * AV + dx_meio
        x0 = -FRACAO[just] * avanco + dx_inicio
        esq.append(x0 + ESQ)
        dir_.append(x0 + avanco - AV + DIR)
    return [x + min(esq) * C, y - ALT * C, x + max(dir_) * C,
            y + amat.ENTRELINHA_DUAS * amat.ESCALA_DUAS * (len(linhas) - 1)]


# nome: (paragrafos, trechos, origem, tinta). Os textos dao 'HH\rHHH'
KVS = {
    # HH ao centro e HHH a esquerda: a linha juntada fica ao centro (o paragrafo dela), e a mestre mistura os dois
    'misto': ([(3, JUST['CENTER']), (4, JUST['LEFT'])], None, (110.0, 60.0),
              _tinta((110.0, 60.0), [(2, 0.0, 0.0, 'CENTER'), (3, 0.0, 0.0, 'LEFT')])),
    # o kerning no meio da primeira linha (o segundo H): a juntada leva o dx no meio, a mestre so na linha curta
    'kerning_meio': (None, [('H', 0, amat.CORPO_DUAS, 0), ('H', 0, amat.CORPO_DUAS, 0, KERNING),
                            ('\rHHH', 0, amat.CORPO_DUAS, 0)], amat.ORIGEM_DUAS,
                     _tinta(amat.ORIGEM_DUAS, [(2, 0.0, DX, 'LEFT'), (3, 0.0, 0.0, 'LEFT')])),
}
# a ancora com lugar para a linha juntada dentro do KV de 320 px
ORIGENS = {'LEFT': amat.ORIGEM_DUAS, 'CENTER': (120.0, 60.0), 'RIGHT': (220.0, 60.0)}  # numero-neutro: px do KV
# a esquerda, o kerning positivo leva a HHH para a direita na mestre e no juntado, e a caixa nao muda: o negativo
# leva a borda esquerda da mestre, que o juntado nao leva
SINAIS = {'LEFT': -1, 'CENTER': 1, 'RIGHT': 1}
for _j in ('LEFT', 'CENTER', 'RIGHT'):
    # o kerning no inicio da segunda linha: na mestre o dx so desloca a linha, na juntada ele vai ao meio
    KVS['kerning_inicio_' + _j.lower()] = (
        [(7, JUST[_j])], [('HH\r', 0, amat.CORPO_DUAS, 0), ('H', 0, amat.CORPO_DUAS, 0, SINAIS[_j] * KERNING),  # numero-neutro: o paragrafo inteiro
                          ('HH', 0, amat.CORPO_DUAS, 0)], ORIGENS[_j],
        _tinta(ORIGENS[_j], [(2, 0.0, 0.0, _j), (3, SINAIS[_j] * DX, 0.0, _j)]))


def modelo(tmp_path_factory, nome):
    """O job do KV nome, com o briefing de duas linhas (fundo, titulo e logo nos tres formatos)."""
    from vapt.job import nucleo
    from vapt.render import autoteste
    paragrafos, trechos, origem, tinta = KVS[nome]
    base = tmp_path_factory.mktemp('medida-' + nome.replace('_', '-'))
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    psd = amat.psd_duas_linhas(base / 'origem' / 'kv.psd', autoteste.NOME_PS, paragrafos=paragrafos, origem=origem,
                              tinta=tinta, trechos=trechos)
    nucleo.criar(job, psd, fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids['fundo-sintetico']: 'fundo', ids['duas-linhas']: 'titulo', ids['quadrado-sintetico']: 'logo_principal'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h, rotacao=ap.ROT0) for i, w, h in amat.FORMATOS_DUAS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    return {'job': job, 'layer_id': ids['duas-linhas'], 'laudo': laudo, 'nome': nome, 'tinta': tinta}


def medida_pelo_texto_inteiro(monkeypatch):
    """A medida que o render nao desenha: a pagina sem o kerning manual e a tinta de todas as linhas na justificacao
    do texto (a do primeiro paragrafo). So para os testes que comparam as duas, sem o alinhamento do DA (medir_alinhados
    tambem le justificacoes_das_linhas); esquece o cache, cuja chave nao muda com a regra."""
    real = medicao.montar

    def montar(textos, pares, faces, prefixo, kerning_manual=False):
        return real(textos, pares, faces, prefixo)

    def justificacoes(camada, item):
        just = ((camada or {}).get('texto') or {}).get('justificacao')
        return {ln['id']: just for ln in item['linhas']}
    monkeypatch.setattr(medida_quebras.medicao, 'montar', montar)
    monkeypatch.setattr(medida_quebras.mq, 'justificacoes_das_linhas', justificacoes)
    medida_quebras.limpar_cache()
