# -*- coding: utf-8 -*-
"""As regras do texto num lugar so: a caixa alta, a ancora pela justificacao, as quebras de linha, o espacamento entre
letras, o nome da familia com o @font-face de cada face, e o vizinho com face de um trecho sem tinta.

Cada regra tem uma funcao, ou uma tabela, e quem a usa chama esta. As copias que dao outro resultado ficam onde estao,
e o teste test_regras_do_texto_no_nucleo.py lista cada uma.

Funcoes puras. Este modulo so importa a biblioteca padrao."""
import unicodedata

# ------------------------------------------------------------------ a caixa alta
CAIXAS_ALTAS = ('ALL_CAPS', 'SMALL_CAPS')


def pede_caixa_alta(run):
    """True quando o trecho do laudo pede caixa alta (font_caps ALL_CAPS ou SMALL_CAPS)."""
    return run.get('font_caps') in CAIXAS_ALTAS


def caixa_alta(s):
    """Caixa alta caractere a caractere, sem mudar o tamanho do texto (o mapa de posicoes depende disso)."""
    return ''.join(c.upper() if len(c.upper()) == 1 else c for c in s)


# ------------------------------------------------------------------ a ancora pela justificacao
# o text-anchor do SVG pela justificacao do paragrafo; a que falta fica no inicio
ANCORA = {'LEFT': 'start', 'RIGHT': 'end', 'CENTER': 'middle'}
# a fracao do avanco da linha que fica a esquerda da ancora: o inicio, o meio e o fim da linha (ANCORA; a
# justificacao JUSTIFY_* o render desenha pelo inicio)
FRACAO_DA_JUSTIFICACAO = {'LEFT': 0.0, 'CENTER': 0.5, 'RIGHT': 1.0}  # numero-neutro: inicio, meio e fim da linha
ALINHAMENTO_PARA_JUSTIFICACAO = {'esquerda': 'LEFT', 'centro': 'CENTER', 'direita': 'RIGHT'}
JUSTIFICACAO_PARA_ALINHAMENTO = {j: a for a, j in ALINHAMENTO_PARA_JUSTIFICACAO.items()}


def fracao_da_justificacao(justificacao):
    """A fracao do avanco da linha a esquerda da ancora (FRACAO_DA_JUSTIFICACAO), em maiusculas; a que falta e a
    JUSTIFY_* ficam no inicio."""
    return FRACAO_DA_JUSTIFICACAO.get(str(justificacao or 'LEFT').upper(), 0.0)


def alinhamento_da_justificacao(justificacao):
    """O alinhamento como a tela o diz (esquerda, centro ou direita) da justificacao do paragrafo: a justificacao
    JUSTIFY_* e a que falta ficam a esquerda, como o render as desenha."""
    return JUSTIFICACAO_PARA_ALINHAMENTO.get(str(justificacao or 'LEFT').upper(), 'esquerda')


# ------------------------------------------------------------------ as quebras de linha
# os caracteres que abrem linha no texto do Photoshop
CONTROLES_DE_QUEBRA = ('\r', '\n', '\x03')


def normalizar_quebras(texto):
    """O texto com CR LF e CR trocados por LF."""
    return texto.replace('\r\n', '\n').replace('\r', '\n')


# ------------------------------------------------------------------ o espacamento entre letras
MILESIMOS = 1000.0  # numero-neutro: tracking e kerning do Photoshop em milesimos de em


def milesimos_em_px(milesimos, corpo):
    """O tracking ou o kerning do Photoshop (milesimos de em) em px no corpo dado. O que falta conta 0."""
    return float(milesimos or 0) / MILESIMOS * float(corpo)


# ------------------------------------------------------------------ o kerning manual
# decisao 279: o render (texto.desenho.montar_svg) e a pagina das quebras (fontes.medicao.montar com kerning_manual)
# cortam e deslocam o trecho pelo kerning manual com estas tres funcoes, para a caixa medida ser a do desenho


def kerning_manual(run):
    """O kerning manual do trecho (milesimos de em) no corte dos pedacos: 0 e None sao o mesmo (o laudo grava 0 no
    trecho sem kerning)."""
    return run.get('kerning') or 0


def abre_pedaco(run):
    """True quando o pedaco do trecho nao se funde com o anterior na linha: o trecho com kerning manual abre o seu
    (o tspan do render, o span da pagina das quebras), com o AutoKerning ligado ou nao."""
    return bool(run.get('kerning'))


def deslocamento_do_kerning(run, corpo):
    """O deslocamento do kerning manual no inicio do pedaco do trecho em cada linha, em px no corpo dado (o dx do
    render), ou None: so com o AutoKerning desligado e o kerning diferente de zero."""
    if run.get('autokerning', True) or not run.get('kerning'):
        return None
    return milesimos_em_px(run['kerning'], corpo)


# ------------------------------------------------------------------ a familia e a face
def familia_css(prefixo, face_id):
    """O nome de familia proprio do job de cada face: uma face instalada com o mesmo nome nunca entra no lugar."""
    return '%s-%s' % (prefixo, face_id)


def css_face(prefixo, face_id, peso):
    """O @font-face da face pela rota local do servidor, com a familia propria do job e o peso dado."""
    return ("@font-face{font-family:'%s';src:url('/fonte/%s');font-weight:%d;font-style:normal;"
            "font-display:block}" % (familia_css(prefixo, face_id), face_id, peso))


# ------------------------------------------------------------------ a tinta e o vizinho com face
def tem_tinta(ch):
    return not (ch.isspace() or unicodedata.category(ch) in ('Cc', 'Cf', 'Zs', 'Zl', 'Zp'))


def vizinho_com_face(runs, i, tem_face):
    """Decisao 214: o run em que se desenha o run i sem tinta cuja fonte nao tem face no job (o espaco de outra fonte),
    para o espaco nao sumir do PNG nem da medida. Como na regra R3, o estilo de um run sem tinta nao vale fora do seu
    papel: o vizinho e o run com face e tinta na mesma linha, o da esquerda ou, no comeco da linha, o da direita.
    Sem nenhum na linha, o run com face e tinta mais perto antes, sem nenhum o depois; sem nenhum com tinta, o run com
    texto e face mais perto. O palco, a medida e o render usam o mesmo. None quando o run i tem face ou tinta, ou
    quando nenhum outro tem face."""
    r = runs[i]
    if tem_face(r) or any(tem_tinta(ch) for ch in r.get('texto') or ''):
        return None

    def com_tinta(s):
        return any(tem_tinta(ch) for ch in s)

    def quebra(s, ultima):
        ks = [k for k, ch in enumerate(s) if ch in CONTROLES_DE_QUEBRA]
        return (ks[-1] if ultima else ks[0]) if ks else None

    # a quebra dentro do proprio run i conta: '\r ' abre a linha de baixo (so a direita), ' \r' fecha a de cima (so a
    # esquerda); o run so de quebra fecha a linha de cima
    si = r.get('texto') or ''
    qi, qf = quebra(si, False), quebra(si, True)
    pela_esquerda = qi is None or bool(si[:qi]) or not si[qf + 1:]
    pela_direita = qi is None or bool(si[qf + 1:])
    for k in range(i - 1, -1, -1) if pela_esquerda else ():  # a esquerda na mesma linha: o trecho depois da ultima quebra do run
        s = runs[k].get('texto') or ''
        q = quebra(s, True)
        if tem_face(runs[k]) and com_tinta(s if q is None else s[q + 1:]):
            return runs[k]
        if q is not None:
            break
    for k in range(i + 1, len(runs)) if pela_direita else ():  # a direita na mesma linha: o trecho antes da primeira quebra do run
        s = runs[k].get('texto') or ''
        q = quebra(s, False)
        if tem_face(runs[k]) and com_tinta(s if q is None else s[:q]):
            return runs[k]
        if q is not None:
            break
    antes, depois = runs[i - 1::-1] if i else [], runs[i + 1:]
    for serve in (lambda x: tem_face(x) and com_tinta(x.get('texto') or ''),
                  lambda x: bool(x.get('texto')) and tem_face(x)):
        v = next((x for x in antes if serve(x)), None) or next((x for x in depois if serve(x)), None)
        if v is not None:
            return v
    return None
