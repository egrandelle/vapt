# -*- coding: utf-8 -*-
"""Material sintetico dos testes de sugestao e regressao (sem teste proprio).

Nada aqui vem do corpus: nomes, textos e numeros sao inventados. Os segredos falsos sao montados na hora, aos
pedacos, para que o codigo-fonte nunca contenha uma sequencia que pareca chave de verdade (o teste de pacote
varre o repositorio com o mesmo detector).
"""
import random
import string

from apoio import laudo as al
import os
import re
import unicodedata
from pathlib import Path

SHA_ARQUIVO = 'ab' * 32
ARQUIVO_CLIENTE = 'Peca Ficticia Lilas 1920x1080 FINAL.psd'
CAMINHO_CLIENTE = 'C:/Clientes/Agencia Ficticia/Campanha Azul/' + ARQUIVO_CLIENTE
FONTE_PS = 'FonteFicticiaPro-Bold'


def _aleatorio(n, alfabeto=string.ascii_letters + string.digits, semente=7):
    gerador = random.Random(semente + n)
    return ''.join(gerador.choice(alfabeto) for _ in range(n))


def segredos_falsos():
    """{nome do padrao no registro: segredo falso}. Montados aos pedacos."""
    maiusculas = string.ascii_uppercase + string.digits
    return {
        'chave de API do Google': 'AI' + 'za' + _aleatorio(35),
        'chave de acesso da AWS': 'AK' + 'IA' + _aleatorio(16, maiusculas),
        'token do GitHub': 'gh' + 'p_' + _aleatorio(36),
        'chave da Anthropic': 'sk' + '-ant-' + 'api03-' + _aleatorio(40),
        'chave da OpenAI': 'sk' + '-proj-' + _aleatorio(40),
        'token do Slack': 'xo' + 'xb-' + _aleatorio(12, string.digits) + '-' + _aleatorio(24),
        'chave do Stripe': 'sk' + '_live_' + _aleatorio(24),
        'chave privada': '-----BEG' + 'IN RSA PRIV' + 'ATE KEY-----',
        'token JWT': 'ey' + 'J' + _aleatorio(20) + '.ey' + 'J' + _aleatorio(20) + '.' + _aleatorio(30),
    }


def valor_rotulado():
    """Um 'senha: <valor>' com valor de alta entropia (letras e numeros)."""
    return 'se' + 'nha: ' + _aleatorio(24) + '7'


# ------------------------------------------------------------------ laudo/1 sintetico
def camada(lid, nome, tipo='pixel', texto=None, situacao='lida', regras=(), pai_id=None, caixa=(0, 0, 10, 10),
           visivel=True, coberta=None, validar=True):
    """Camada laudo/1 do cliente ficticio (apoio.laudo), com o sha e a grafia de blend de sempre deste apoio.
    validar=False so para o laudo fora do contrato de proposito."""
    return al.camada(lid, tipo, caixa, nome=nome, pais=() if pai_id is None else (pai_id,), visivel=visivel,
                     coberta=coberta, texto=texto, fonte_ps=FONTE_PS, situacao=situacao, regras=regras,
                     blend='normal', caixa_tinta=None, sha=SHA_ARQUIVO, validar=validar)


def laudo(camadas, pct=0.5, feita=True, psd_tools='1.26.0', tempo_s=1.5, limiar=None, validar=True):
    """laudo/1 do cliente ficticio 1920 x 1080 (apoio.laudo), com uma entrada so em fontes_usadas."""
    fontes = [{'fonte_ps': FONTE_PS, 'camadas': [c['identidade']['layer_id'] for c in camadas if c['texto']],
               'situacao': 'nao_conferida'}]
    return al.laudo(camadas, pct=pct, feita=feita, psd_tools=psd_tools, tempo_s=tempo_s, limiar=limiar,
                    sha=SHA_ARQUIVO, arquivo=ARQUIVO_CLIENTE, fontes=fontes, validar=validar)


def laudo_cheio_de_conteudo():
    """Laudo com nomes e textos distintos, mais camadas com segredo no nome e no texto.

    Devolve (laudo, textos_de_cliente, segredos): textos_de_cliente sao todos os nomes, textos, o nome do
    arquivo e o caminho, que nunca podem sair no modo c.
    """
    falsos = segredos_falsos()
    camadas = [
        camada(1, 'Fundo Gradiente Celeste Ficticio', tipo='preenchimento'),
        camada(2, 'Titulo Principal Ficticio', tipo='texto', texto='Promoção Fictícia Lilás'),
        camada(3, 'Selo Desconto Ficticio', tipo='texto', texto='Até 37% fictícios no app'),
        camada(4, 'Produto Recortado Ficticio', tipo='smart_embutido', situacao='degradada', regras=('D8',)),
        camada(5, 'Grupo Assinatura Ficticia', tipo='grupo'),
        camada(6, 'Logo Ficticio Vetor', tipo='forma', pai_id=5),
    ]
    lid = 10
    for nome_padrao, segredo in falsos.items():
        camadas.append(camada(lid, 'Camada com %s %s' % (nome_padrao, segredo), tipo='pixel'))
        camadas.append(camada(lid + 1, 'Texto com segredo %d' % lid, tipo='texto', texto='Use ' + segredo + ' agora'))
        lid += 2
    la = laudo(camadas)
    textos = [ARQUIVO_CLIENTE, CAMINHO_CLIENTE, FONTE_PS]
    for c in camadas:
        textos.append(c['nome'])
        if c['texto']:
            textos.append(c['texto']['conteudo'])
    return la, textos, list(falsos.values())


# ------------------------------------------------------------------ laudo da sonda sintetico (formato antigo)
def camada_sonda(lid, kind='pixel', status='lido', motivos=(), bbox=(0, 0, 10, 10), visivel=True, texto=None,
                 smart=None):
    t = None
    if texto is not None:
        t = {'conteudo': texto, 'runs': [{'inicio': 0, 'fim': len(texto), 'texto': texto, 'fonte_ps': FONTE_PS,
                                          'corpo_efetivo': 12.0}], 'paragrafos': []}
    return {'layer_id': lid, 'nome': 'Camada sintetica %d' % lid, 'kind': kind, 'classe': kind.title() + 'Layer',
            'visivel_propria': visivel, 'visivel_efetiva': visivel, 'bbox': list(bbox), 'texto': t,
            'smart_object': smart, 'laudo': {'status': status, 'motivos': list(motivos)}}


def laudo_sonda(camadas, pct=0.5, feita=True, status='ok', psd_tools='1.26.0', tempo_s=1.5):
    fid = {'feita': feita, 'motivo': None if feita else 'merged ou recomposicao indisponivel',
           'pct_px_acima_de_24_qualquer_canal': pct if feita else None}
    return {'versao_sonda': 'sintetica', 'psd_tools': psd_tools, 'tempo_s': tempo_s, 'camadas': camadas,
            'fidelidade': fid, 'erros': [],
            'resumo': {'fidelidade': {'pct_px_acima_de_24_qualquer_canal': pct} if feita else None,
                       'fidelidade_motivo': None},
            'status_execucao': {'status': status, 'motivo': None, 'tempo_s_externo': tempo_s + 1, 'returncode': 0}}


def laudo1_equivalente(sonda):
    """O laudo/1 que corresponde a um laudo da sonda sintetico (para testar o mapeamento nos dois sentidos)."""
    from vapt.regressao import mapeamento
    camadas = []
    for c in sonda['camadas']:
        n = mapeamento.camada_da_sonda(c)
        regras = [r for r in n['regras'] if r != 'D9']
        situacao = n['situacao']
        nova = camada(c['layer_id'], c['nome'], tipo=n['tipo'], texto=n['texto'], situacao=situacao, regras=regras,
                      caixa=n['caixa'], visivel=n['visivel'])
        if c.get('texto'):
            nova['texto'] = {'conteudo': c['texto']['conteudo'],
                             'runs': [{'inicio': r['inicio'], 'fim': r['fim'], 'texto': r['texto'],
                                       'fonte_ps': r['fonte_ps']} for r in c['texto']['runs']]}
        camadas.append(nova)
    fid = sonda['fidelidade']
    return laudo(camadas, pct=fid['pct_px_acima_de_24_qualquer_canal'], feita=fid['feita'],
                 psd_tools=sonda['psd_tools'], tempo_s=sonda['tempo_s'])


VARIAVEL_PALAVRAS = 'VAPT_PALAVRAS_PROIBIDAS'


def sem_acento(texto):
    return ''.join(c for c in unicodedata.normalize('NFKD', texto) if not unicodedata.combining(c)).casefold()


def ler_palavras(caminho):
    palavras, siglas = [], []
    for linha in Path(caminho).read_text(encoding='utf-8').splitlines():
        linha = linha.strip()
        if not linha or linha.startswith('#'):
            continue
        if linha.lower().startswith('sigla:'):
            siglas.append(linha.split(':', 1)[1].strip())
        else:
            palavras.append(linha)
    return palavras, siglas


def compilar_palavras(palavras, siglas):
    padroes = []
    for p in palavras:
        palavra = sem_acento(p)
        corpo = r'[\s_\-]*'.join(re.escape(parte) for parte in re.split(r'[\s_\-]+', palavra))
        padroes.append((palavra, re.compile(r'(?<![a-z0-9])' + corpo + r'(?![a-z0-9])')))
    padroes_siglas = [(s, re.compile(r'(?<![A-Za-z0-9])' + re.escape(s) + r'(?![A-Za-z0-9])')) for s in siglas if s]
    return padroes, padroes_siglas


def palavras_do_ambiente():
    caminho = os.environ.get(VARIAVEL_PALAVRAS)
    if not caminho or not Path(caminho).is_file():
        return None
    return compilar_palavras(*ler_palavras(caminho))


def palavras_de_cliente(texto, padroes):
    if not padroes:
        return []
    palavras, siglas = padroes
    normal = sem_acento(texto)
    achadas = [p for p, rx in palavras if rx.search(normal)]
    achadas += [s for s, rx in siglas if rx.search(texto)]
    return achadas
