# -*- coding: utf-8 -*-
"""O servidor da tela pelo HTTP: entrar, pedir, escrever, pedir e confirmar um ato."""
import json
import socket
from pathlib import Path

from apoio import derivacao as ap
from apoio import fontes as fap
from vapt import humano
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts


CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' blob:; font-src 'self'; "
       "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")


PNG = bytes([137, 80, 78, 71, 13, 10, 26, 10]) + b'png-sintetico'


def conteudo(fonte=None):
    fonte = fonte if fonte is not None else fap.fonte(ps='Inventada-Tela')
    return {'estado': {'esquema': te.ESQUEMA, 'job_id': ap.JOB, 'somente_leitura': True, 'orientacoes': []},
            'previas': {'mesmo': {'formato': {'id': 'mesmo'}, 'elementos': []}},
            'assets': {'a001': (PNG, 'image/png')},
            'fontes': {'f01': (fonte, 'font/ttf')}}


# teto de cada pedido, em s: os atos 'salvar' e 'familia' rodam inteiros dentro do pedido, e o primeiro ato de
# familia com quebras levou 19,8 s com a maquina carregada (relato esperas_1 do C4); o teto de 10 s derrubava o teste
TETO_PEDIDO_S = 180


def pedir(s, caminho, metodo='GET', host=None, extra=(), cookie=None, corpo=b''):
    """Pedido HTTP cru por socket (o http.client recusa alguns caminhos da matriz). Devolve (codigo, cabecalhos,
    corpo)."""
    linhas = ['%s %s HTTP/1.1' % (metodo, caminho)]
    if host is not False:
        linhas.append('Host: %s' % (host or '127.0.0.1:%d' % s.porta))
    if cookie:
        linhas.append('Cookie: %s' % cookie)
    linhas += ['%s: %s' % kv for kv in extra]
    if corpo:
        linhas.append('Content-Length: %d' % len(corpo))
    linhas.append('Connection: close')
    bruto = ('\r\n'.join(linhas) + '\r\n\r\n').encode('latin-1') + corpo
    with socket.create_connection(('127.0.0.1', s.porta), timeout=TETO_PEDIDO_S) as c:
        c.sendall(bruto)
        resposta = b''
        while True:
            parte = c.recv(65536)
            if not parte:
                break
            resposta += parte
    cabeca, _, resto = resposta.partition(b'\r\n\r\n')
    linhas_c = cabeca.decode('latin-1').split('\r\n')
    codigo = int(linhas_c[0].split()[1])
    cab = {}
    for ln in linhas_c[1:]:
        k, _, v = ln.partition(':')
        cab.setdefault(k.strip().lower(), []).append(v.strip())
    return codigo, cab, resto


def entrar(s):
    codigo, cab, _ = pedir(s, '/entrar/%s' % s.token)
    assert codigo == 204, codigo
    biscoito = cab['set-cookie'][0]
    return biscoito.split(';', 1)[0]


def pasta_com_janela():
    from vapt import chromium
    revisao, _v = chromium.revisao_fixada(navegador=chromium.NAVEGADOR_JANELA)
    for c in (chromium.pasta_navegadores(),
              Path.home() / '.claude' / 'plugins' / 'data' / 'vapt-vapt' / chromium.PASTA_NAVEGADORES,
              chromium.pasta_padrao_do_playwright()):
        if c is not None and chromium.executavel_fixado(c, revisao, navegador=chromium.NAVEGADOR_JANELA):
            return c
    return None


COMANDO = 'briefing confirmar'


def atos(chamadas):
    def executar(disparo, dados):
        humano.conferir(disparo, COMANDO, consumir=True)
        chamadas.append((disparo, dados))
        return {'feito': True}
    return {'teste': ts.Ato(comando=COMANDO, titulo='Confirmar o teste', texto='Este é um ato de teste.',
                            sim='Confirmar', nao='Cancelar', executar=executar)}


def escrever(s, rota, dados=None, *, cookie, csrf=True, origem=True, site='same-origin', tipo='application/json',
              corpo=None, host=None, extra=()):
    corpo = corpo if corpo is not None else json.dumps(dados if dados is not None else {}).encode('utf-8')
    cab = []
    if origem:
        cab.append(('Origin', s.origem if origem is True else origem))
    if site:
        cab.append(('Sec-Fetch-Site', site))
    if tipo:
        cab.append(('Content-Type', tipo))
    if csrf:
        cab.append(('X-Vapt-CSRF', s.csrf if csrf is True else csrf))
    cab += list(extra)
    return pedir(s, rota, metodo='POST', cookie=cookie, extra=cab, corpo=corpo, host=host)


def rascunho(s, **familias):
    return {'job_id': ap.JOB, 'laudo_sha256': s.laudo_sha256,
            'familias': familias or {'vertical-1': {'versao': 'espelhado', 'confirmada': False, 'edicoes': []}}}


RECUSAS = {
    'sem_csrf': dict(csrf=False),
    'csrf_errado': dict(csrf='0' * 32),
    'origin_errado': dict(origem='http://127.0.0.1:1'),
    'origin_de_fora': dict(origem='https://exemplo.test'),
    'sem_origin': dict(origem=False),
    'site_de_fora': dict(site='cross-site'),
    'site_irmao': dict(site='same-site'),
    'sem_site': dict(site=False),
    'host_errado': dict(host='localhost:1'),
    'formulario': dict(tipo='application/x-www-form-urlencoded', corpo=b'a=b', csrf=False),
    'formulario_com_csrf': dict(tipo='application/x-www-form-urlencoded', corpo=b'a=b'),
    'multipart': dict(tipo='multipart/form-data; boundary=x', corpo=b'--x--'),
    'texto': dict(tipo='text/plain', corpo=b'{}'),
    'sem_tipo': dict(tipo=False),
    'json_quebrado': dict(corpo=b'{"job_id": '),
    'nao_utf8': dict(corpo=bytes([255, 254, 0])),
    'sem_tamanho': dict(corpo=b''),
    'em_pedacos': dict(corpo=b'', extra=[('Transfer-Encoding', 'chunked')]),
}


def pedir_ato(s, biscoito, nome='teste', dados=None):
    codigo, _c, corpo = escrever(s, '/api/ato/pedir', {'ato': nome, 'dados': dados or {}}, cookie=biscoito)
    return codigo, (json.loads(corpo) if codigo == 200 else None)


def servidor_tela(job, conteudo, teste=True):
    return ts.ServidorTela(conteudo, pasta=job, modo_teste=teste,
                           atos=ta.atos_do_job(job, conteudo=conteudo)).iniciar()


def ato(s, biscoito, nome, dados):
    codigo, p = pedir_ato(s, biscoito, nome=nome, dados=dados)
    if codigo != 200:
        return codigo, None, None
    c2, _cab, corpo = escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                                    cookie=biscoito)
    return codigo, c2, p


def vista(job):
    """O rascunho gravado como a pagina o manda junto com "Salvar e seguir" (o que a janela mostra)."""
    dados = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))
    return {k: dados[k] for k in ('job_id', 'laudo_sha256', 'familias', 'funcoes', 'cobertas', 'design',
                                  'design_camadas') if k in dados}


def salvar(s, biscoito, job):
    return ato(s, biscoito, 'salvar', {'rascunho': vista(job)})


def gravar_rascunho(s, biscoito, familias, passo_2):
    corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias}, **passo_2)
    return escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0]


def confirmar_todas(s, biscoito, escolhas):
    for gid, f in escolhas.items():
        # o ato leva as quebras que a janela mostra, como as edicoes (revisao do C)
        assert ato(s, biscoito, 'familia', {'familia': gid, 'versao': f['versao'], 'edicoes': f['edicoes'],
                                             'quebras': f.get('quebras') or []})[1] == 200, gid


def trocar_para(srv, job, conteudo, gid, fid):
    """0.10.0 (decisao 199): o teste que edita um formato que nao e o arquivo de edicao da familia troca o arquivo de
    edicao para ele antes de abrir a pagina, como o ato "Trocar arquivo de edicao" da janela (so sem edicao)."""
    from vapt import humano
    from vapt.tela import rascunho as tr_
    fam = conteudo['familias'][gid]
    if fam.get('arquivo_de_edicao') == fid:
        return
    d = humano.exigir_tela(tr_.COMANDO_TROCAR_ARQUIVO, srv._sessao_humana, confirmado=True)
    tr_.trocar_arquivo(job, gid, fid, disparo=d, job_id=srv.job_id, laudo_atual=srv.laudo_sha256,
                       formatos=fam['formatos'])


def estado_servido(s, biscoito):
    codigo, _cab, corpo = pedir(s, '/api/estado', cookie=biscoito)
    assert codigo == 200
    return json.loads(corpo)


class HoraAdiantada:
    """A hora do Vapt (vapt.briefing.modelo.agora, com segundos) adiantada pelo teste: duas confirmacoes seguidas
    ficam em segundos diferentes sem esperar o relogio. Vale quando o servidor da tela roda no processo do teste."""

    def __init__(self):
        self.adiantado = 0

    def agora(self):
        from datetime import datetime, timedelta
        return (datetime.now().astimezone() + timedelta(seconds=self.adiantado)).isoformat(timespec='seconds')

    def segundo_seguinte(self):
        self.adiantado += 1


def hora_adiantada(monkeypatch):
    """Troca vapt.briefing.modelo.agora pela HoraAdiantada e a devolve."""
    from vapt.briefing import modelo
    r = HoraAdiantada()
    monkeypatch.setattr(modelo, 'agora', r.agora)
    return r
