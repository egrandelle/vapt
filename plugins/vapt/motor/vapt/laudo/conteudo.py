# -*- coding: utf-8 -*-
"""A vista do laudo/1 que vai no Resultado.conteudo dos comandos que gravam o laudo (ler e fontes laudo).

Por camada: layer_id, nome, tipo, situacao e textos. O envelope (vapt.sugestao.envelope) filtra esse conteudo com o
detector de segredos antes de imprimir. Fica no pacote do laudo porque so le o laudo/1: quem grava o laudo monta a
vista sem depender do pacote para o modelo, e o pacote para o modelo le os textos da camada daqui.

Nao le disco: recebe dicionarios e devolve um dicionario.
"""


def textos_da_camada(camada):
    """Os textos de uma camada do laudo/1: o conteudo do texto ou, sem ele, o texto de cada trecho."""
    texto = camada.get('texto') or None
    if not isinstance(texto, dict):
        return []
    if isinstance(texto.get('conteudo'), str) and texto['conteudo']:
        return [texto['conteudo']]
    return [r['texto'] for r in texto.get('runs') or [] if isinstance(r, dict) and isinstance(r.get('texto'), str)]


def layer_id(camada):
    """O layer_id de uma camada do laudo/1: o da identidade ou, sem ela, o do topo da camada."""
    ident = camada.get('identidade') or {}
    return ident.get('layer_id', camada.get('layer_id'))


def conteudo_para_resultado(laudo):
    """Resultado.conteudo de um laudo/1: camadas com layer_id, nome, tipo, situacao e textos (o envelope filtra)."""
    camadas = []
    for c in laudo.get('camadas') or []:
        camadas.append({'layer_id': layer_id(c), 'nome': c.get('nome', ''), 'tipo': c.get('tipo'),
                        'situacao': c.get('situacao'), 'textos': textos_da_camada(c)})
    return {'camadas': camadas}
