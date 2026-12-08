# -*- coding: utf-8 -*-
"""KV sinteticos e o job da galeria de versoes."""
import json


from apoio import derivacao as ap
from apoio import job as ajob
from apoio import material as amat
from vapt.derivacao import nucleo as nd


# a nota da galeria na pagina (tela.html, #nota-galeria)
NOTA = 'Escolha uma versão para começar. Nada é gravado nesta versão da tela.'
# vertical e vertical2: proporcao 2,0 e 1,82, o mesmo grupo (derivacao.grupo_proporcao_dif_max); quadrado e faixa
# tambem voltam da derivacao (troca para o quadrado; proporcao longe da do KV)
FORMATOS = [('mesma', 640, 320), ('vertical', 160, 320), ('vertical2', 176, 320), ('quadrado', 320, 320),
            ('faixa', 1920, 192)]


def job_galeria(tmp_path_factory):
    from vapt import contratos
    from vapt.briefing import modelo as mb
    from vapt.job import nucleo
    from vapt.render import autoteste
    base = tmp_path_factory.mktemp('galeria')
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    nucleo.criar(job, amat.psd_hostil(base / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids['fundo-sintetico']: 'fundo', ids[amat.NOME_FORM]: 'titulo',
               ids['quadrado-sintetico']: 'logo_principal',
               ids[amat.NOME_APOIO]: 'texto_de_apoio', ids['solto-sintetico']: 'fora_da_peca'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h) for i, w, h in FORMATOS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    return job


REGRAS = {'fundo': 'raiz_area', 'sujeito': 'altura', 'titulo': 'altura', 'texto_de_apoio': 'altura', 'cta': 'altura',
          'grafismo': 'altura', 'logo_principal': 'altura', 'texto_legal': 'altura'}


def kv_a():
    cams = [ap.camada(1, 'pixel', [0, 0, 1920, 1080]), ap.camada(2, 'pixel', [1180, 140, 1820, 1080]),
            ap.camada(3, 'texto', [120, 160, 1020, 420], corpo=120), ap.camada(4, 'texto', [120, 470, 940, 560], corpo=40),
            ap.camada(5, 'pixel', [120, 620, 300, 760]), ap.camada(6, 'pixel', [340, 620, 520, 760]),
            ap.camada(7, 'pixel', [560, 620, 740, 760]), ap.camada(8, 'texto', [120, 820, 480, 900], corpo=44),
            ap.camada(9, 'pixel', [120, 940, 420, 1020])]
    funcoes = {1: 'fundo', 2: 'sujeito', 3: 'titulo', 4: 'texto_de_apoio', 5: 'grafismo', 6: 'grafismo', 7: 'grafismo',
               8: 'cta', 9: 'logo_principal'}
    ancoras = {'fundo': ('centro', 'meio'), 'sujeito': ('direita', 'base'), 'titulo': ('esquerda', 'topo'),
               'texto_de_apoio': ('esquerda', 'meio'), 'grafismo': ('esquerda', 'meio'), 'cta': ('esquerda', 'meio'),
               'logo_principal': ('esquerda', 'base')}
    formatos = [('v1080x1920', 1080, 1920), ('m300x600', 300, 600), ('s160x600', 160, 600), ('q1080', 1080, 1080),
                ('r300x250', 300, 250), ('w970x250', 970, 250), ('b728x90', 728, 90)]
    return ap.laudo(1920, 1080, cams), funcoes, ancoras, formatos


def kv_b():
    cams = [ap.camada(1, 'pixel', [0, 0, 1080, 1920]), ap.camada(2, 'pixel', [390, 100, 690, 200]),
            ap.camada(3, 'texto', [100, 300, 980, 700], corpo=150), ap.camada(4, 'texto', [140, 760, 940, 880], corpo=44),
            ap.camada(5, 'pixel', [240, 960, 840, 1080]), ap.camada(6, 'pixel', [240, 1110, 840, 1230]),
            ap.camada(7, 'pixel', [240, 1260, 840, 1380]), ap.camada(8, 'pixel', [240, 1410, 840, 1530]),
            ap.camada(9, 'texto', [300, 1620, 780, 1720], corpo=50), ap.camada(10, 'texto', [60, 1868, 1020, 1892], corpo=12)]
    funcoes = {1: 'fundo', 2: 'logo_principal', 3: 'titulo', 4: 'texto_de_apoio', 5: 'grafismo', 6: 'grafismo',
               7: 'grafismo', 8: 'grafismo', 9: 'cta', 10: 'texto_legal'}
    ancoras = {'fundo': ('centro', 'meio'), 'logo_principal': ('centro', 'topo'), 'titulo': ('centro', 'topo'),
               'texto_de_apoio': ('centro', 'meio'), 'grafismo': ('centro', 'meio'), 'cta': ('centro', 'meio'),
               'texto_legal': ('centro', 'base')}
    formatos = [('h1920', 1920, 1080), ('h1280', 1280, 720), ('w970x250', 970, 250), ('b728x90', 728, 90),
                ('q1080', 1080, 1080), ('r300x250', 300, 250)]
    return ap.laudo(1080, 1920, cams), funcoes, ancoras, formatos


def kv_horizontal():
    """O KV horizontal 400 x 200 de apoio.derivacao, com um grafismo fino que sangra em cima e embaixo e uma arte
    que sangra em tres lados (35% do canvas), os dois logo acima do fundo na pilha (embaixo do conteudo)."""
    base = ap.laudo()['camadas']
    cams = base[:1] + [ap.camada(70, 'pixel', [226, 0, 232, 200]), ap.camada(80, 'pixel', [260, 0, 400, 200])] + base[1:]
    return ap.laudo(camadas=cams), {**ap.FUNCOES, 70: 'grafismo', 80: 'imagem'}


def kv_a_derivado(formatos):
    laudo, funcoes, ancoras, _fmts = kv_a()
    b = ap.briefing(funcoes=funcoes, regras=REGRAS, ancoras=ancoras,
                    formatos=[ap.formato(i, w, h) for i, w, h in formatos])
    ctx = nd.contexto(laudo, b)
    r = nd.derivar_em_memoria(ctx, specs={})
    return ctx, r['kv'], {f['id']: f for f in b['formatos']}


def kv_horizontal_derivado(formatos):
    laudo, funcoes = kv_horizontal()
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h) for i, w, h in formatos])
    ctx = nd.contexto(laudo, b)
    r = nd.derivar_em_memoria(ctx, specs={})
    return ctx, r['kv'], {f['id']: f for f in b['formatos']}
