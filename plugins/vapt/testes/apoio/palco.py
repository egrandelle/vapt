# -*- coding: utf-8 -*-
"""O job do KV hostil do palco (nomes de camada hostis e a fonte de autoteste)."""
import json


from apoio import derivacao as ap
from apoio import job as ajob
from apoio import material as amat


# largo: o 2048x720 dos KV do corpus (proposta do M7, secao 5; decisoes-v1.md, 157: o palco legivel no 2048x720)
FORMATOS = [('mesma', 640, 320), ('perto', 400, 240), ('vertical', 160, 320), ('largo', 2048, 720)]


def job_palco(tmp_path_factory):
    """Job sintetico com a fonte de autoteste do motor, nomes de camada hostis e o briefing de teste."""
    from vapt import contratos
    from vapt.briefing import modelo as mb
    from vapt.job import nucleo
    from vapt.render import autoteste
    base = tmp_path_factory.mktemp('palco')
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
