# -*- coding: utf-8 -*-
"""A validacao da entrega: artes, contexto e itens."""
import numpy as np
from PIL import Image

from apoio import disparo as adis
from apoio.derivacao import ROT0
from vapt import cor as mod_cor
from vapt import humano
from vapt.entrega import codificar
from vapt.entrega import validar


JPEG, PNG = 'image/jpeg', 'image/png'


PAR = mod_cor.parametros()


QUEM = adis.registro()


SEGURA_PX = 250


def v(valor, **extra):
    return dict({'id': 'x', 'valor': valor, 'situacao': 'confirmado', 'fonte': {'folha': 'f', 'trecho': 't'}}, **extra)


def spec(alvo=10 ** 7, tipos=(PNG, JPEG), segura=False, borda=False, condicional=None, faixa=None, dimensao=None):
    """Folha confirmada sintetica. condicional: (alvo hospedado, alvo por tag) no lugar do peso unico."""
    campos = {'tipos_aceitos': v(list(tipos))}
    if condicional:
        campos['peso_max_hospedado'] = v({'alvo_bytes': condicional[0], 'reprova_acima_bytes': condicional[0] * 2},
                                          condicao='hospedado')
        campos['peso_max_tag'] = v({'alvo_bytes': condicional[1], 'reprova_acima_bytes': condicional[1] * 2},
                                    condicao='por_tag')
    elif alvo is not None:
        campos['peso_max'] = v({'alvo_bytes': alvo, 'reprova_acima_bytes': alvo * 2})
    if segura:
        campos['area_segura'] = v({'pct': 14, 'px': SEGURA_PX, 'lados': ['inferior', 'superior']})
    if borda:
        campos['borda_1px'] = v({'espessura_px': 1, 'cor': 'preta'}, condicao='fundo igual ao da página')
    if faixa:
        campos['faixas'] = v([{'lado': 'inferior', 'px': faixa}])
    if dimensao:
        campos['dimensao'] = v({'largura': dimensao[0], 'altura': dimensao[1]})
    return {'id': 'kv-a', 'chave': 'veiculo|circuito|kv-a', 'campos': campos}


def render_falso(textos=(), par=PAR, conversao=None):
    return {'parametros': {'cor': par.para_json()},
            'conversao_cor': conversao or {'feita': False, 'motivo': 'documento_sem_perfil'},
            'entradas': [{'id': 'e%d' % k, 'tipo': 'texto', 'tinta': list(t)} for k, t in enumerate(textos)]}


def arte(largura, altura, semente=0):
    """Arte chapada com blocos de cor (como um banner simples)."""
    a = np.full((altura, largura, 3), 235, np.uint8)
    rng = np.random.default_rng(semente)
    for _ in range(6):
        x, y = int(rng.integers(0, largura - 8)), int(rng.integers(0, altura - 8))
        a[y:y + altura // 6, x:x + largura // 5] = rng.integers(0, 256, 3, dtype=np.uint8)
    return Image.fromarray(a, 'RGB')


def contexto(master, spec, *, params=None, render=None, derivacao=None, par=PAR, fmt=None):
    fmt = fmt or {'id': 'kv-a', 'chave': spec['chave'] if spec else 'veiculo|circuito|kv-a', 'largura': master.width,
                  'altura': master.height, 'rotacao': ROT0}
    return {'formato': fmt, 'spec': spec, 'parametros': params or {}, 'master': master,
            'render': render or render_falso(),
            'cor': par, 'derivacao': derivacao, 'arquivo_specs': 'specs/formatos-do-job.json'}


def final(ctx, **troca):
    """O arquivo final do contexto, como o encoder do job faz (troca: argumentos do codificar trocados)."""
    p, spec = ctx['parametros'], ctx['spec']
    rot = ctx['formato']['rotacao']
    img = troca.pop('img', ctx['master'])
    k = {'tipos_aceitos': list(spec['campos']['tipos_aceitos']['valor']),
         'teto': codificar.teto_estrito(spec, (p.get('condicao') or {}).get('valor')),
         'graus': rot['graus'], 'sentido': (p.get('rotacao_sentido') or {}).get('valor'),
         'cor_de_achatamento': (p.get('cor_de_achatamento') or {}).get('valor'),
         'borda': codificar.borda_declarada(spec, p)}
    k.update(troca)
    return codificar.codificar(img, **k)


def byte_acima():
    ctx = contexto(arte(300, 600), spec())
    f = final(ctx)
    return f, dict(ctx, spec=spec(alvo=len(f.dados) - 1))


def item(fid, final, ctx):
    nome, extra = validar.nome_do_arquivo(fid, ctx['spec'], final.extensao)
    return {'formato': fid, 'nome': nome, 'final': final,
            'verificacoes': ([extra] if extra else []) + validar.validar(final, nome, ctx)}


def itens_de(casos):
    return [item('kv-a-%02d' % k, f, c) for k, (f, c) in enumerate(casos)]


def limpo(semente=0, jpeg=False):
    ctx = contexto(arte(96, 64, semente), spec(tipos=(JPEG,) if jpeg else (PNG, JPEG)))
    return final(ctx), ctx


def entregar(pasta, itens):
    return validar.gravar(pasta, itens, 'j' * 32, disparo=humano.exigir('entregar'))
