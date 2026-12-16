# -*- coding: utf-8 -*-
"""As regras do texto num lugar so: a caixa alta, a ancora pela justificacao, as quebras de linha, o espacamento entre
letras e o nome da familia com o @font-face de cada face.

Cada regra tem uma funcao, ou uma tabela, e quem a usa chama esta. As copias que dao outro resultado ficam onde estao,
e o teste test_regras_do_texto_no_nucleo.py lista cada uma.

Funcoes puras. Este modulo so importa a biblioteca padrao."""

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


# ------------------------------------------------------------------ a familia e a face
def familia_css(prefixo, face_id):
    """O nome de familia proprio do job de cada face: uma face instalada com o mesmo nome nunca entra no lugar."""
    return '%s-%s' % (prefixo, face_id)


def css_face(prefixo, face_id, peso):
    """O @font-face da face pela rota local do servidor, com a familia propria do job e o peso dado."""
    return ("@font-face{font-family:'%s';src:url('/fonte/%s');font-weight:%d;font-style:normal;"
            "font-display:block}" % (familia_css(prefixo, face_id), face_id, peso))
