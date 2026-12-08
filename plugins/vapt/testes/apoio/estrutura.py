# -*- coding: utf-8 -*-
"""A estrutura/1 montada a mao (a entrada do laudo.montar) e o laudo que o motor monta dela, validado."""
from vapt import contratos, laudo

SHA = 'a' * 64


def camada(layer_id, kind='pixel', **extra):
    base = {'layer_id': layer_id, 'indice': layer_id, 'nome': 'camada %d' % layer_id, 'kind': kind, 'pai_id': None,
            'caminho_ids': [], 'visivel_propria': True, 'visivel_efetiva': True, 'opacidade': 255, 'preenchimento': 255,
            'blend': 'NORMAL', 'clipping': False, 'caixa': [0, 0, 10, 10], 'caixa_tinta': [0, 0, 10, 10],
            'mascara': {'raster': False, 'vetorial': False}, 'efeitos': [], 'ajuste': None, 'smart_object': None,
            'texto': None, 'medidas_regras': {}, 'alertas': [],
            'pixels': {'erro': None, 'fracao_coberta': 0.0, 'fracao_canvas': 0.01}}
    base.update(extra)
    return base


def estrutura(camadas, largura=100, altura=50, pranchetas=()):
    return {'esquema': 'estrutura/1',
            'leitor': {'motor': '0.1.0', 'psd_tools': '1.26.0', 'python': '3.14.2', 'pacotes': {'aggdraw': True, 'scipy': True}},
            'origem': {'nome': 'kv.psd', 'sha256': SHA, 'bytes': 10, 'profundidade': 0, 'recorte': None, 'pai': None},
            'documento': {'largura': largura, 'altura': altura, 'formato': 'PSD', 'versao': 1, 'modo': 'RGB', 'bits': 8,
                          'canais': 3, 'icc': {'presente': False}, 'gravado_por': {'writer': 'Programa', 'file_version': 1},
                          'tem_previa': True, 'pranchetas': list(pranchetas), 'layer_comps': [], 'n_camadas': len(camadas)},
            'indice_smart': [], 'camadas': camadas, 'prova_pixel': {'feita': False, 'motivo': 'sem_merged'},
            'recursos': {'tempo_s': 0.1, 'orcamento_bytes': 1}, 'erros': [], 'arquivos': {}}


def montar(est, **kw):
    out = laudo.montar(est, origem={'arquivo': 'kv.psd', 'sha256': SHA, 'bytes': 10},
                       recursos={'tempo_s': 0.1, 'pico_bytes': None, 'orcamento_bytes': 1, 'filhos': 1}, **kw)
    contratos.validar(out, 'laudo/1')
    return out
