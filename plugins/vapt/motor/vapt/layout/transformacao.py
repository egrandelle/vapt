# -*- coding: utf-8 -*-
"""A transformacao do elemento: leva um ponto ou uma caixa do documento ao formato.

A conta e p' = s . (p - origem) + destino, eixo a eixo. A transformacao tr e um dict com 's', 'origem_doc' e
'destino'. No elemento esticado (decisao 222) ela traz tambem 'sx' e 'sy': sx vale em x e sy em y. Sem eles, s vale
nos dois eixos.

O nucleo so converte quando quem chama pede. O parametro numero e o conversor das duas escalas, o mesmo que quem
chama usava antes (por exemplo float). Sem ele, a conta roda com os valores como chegam. A origem, o destino e os
pontos nunca sao convertidos aqui: quem precisa converte antes. Assim o tipo de cada saida fica igual ao de antes.

Aqui tambem fica a escala de uma caixa sobre outra: por igual (escala_da_caixa) e por eixo (eixos_da_caixa)."""


def escalas(tr, numero=None):
    """(sx, sy) da transformacao tr. Cada eixo usa a sua escala quando ela existe, e s quando falta. numero: a
    conversao das duas escalas; sem ela, os valores de tr."""
    sx, sy = tr.get('sx', tr['s']), tr.get('sy', tr['s'])
    if numero is None:
        return sx, sy
    return numero(sx), numero(sy)


def levar(sx, sy, origem, destino, x, y):
    """O ponto (x, y) levado pelas escalas sx e sy, da origem ao destino."""
    return sx * (x - origem[0]) + destino[0], sy * (y - origem[1]) + destino[1]


def levar_caixa(sx, sy, origem, destino, c):
    """A caixa c = [x0, y0, x1, y1] levada pelos dois cantos (levar)."""
    x0, y0 = levar(sx, sy, origem, destino, c[0], c[1])
    x1, y1 = levar(sx, sy, origem, destino, c[2], c[3])
    return [x0, y0, x1, y1]


def ponto(tr, x, y, numero=None):
    """O ponto (x, y) do documento no formato, pela transformacao tr. numero: como em escalas."""
    sx, sy = escalas(tr, numero)
    return levar(sx, sy, tr['origem_doc'], tr['destino'], x, y)


def caixa(tr, c, numero=None):
    """A caixa c = [x0, y0, x1, y1] do documento no formato, pela transformacao tr. numero: como em escalas."""
    sx, sy = escalas(tr, numero)
    return levar_caixa(sx, sy, tr['origem_doc'], tr['destino'], c)


def escala_da_caixa(c, m):
    """A escala por igual da caixa c sobre a caixa m: a largura sobre a largura. Com a largura de m zero, a altura
    sobre a altura. Sem as duas, 1."""
    if m[2] > m[0]:
        return (c[2] - c[0]) / (m[2] - m[0])
    return (c[3] - c[1]) / (m[3] - m[1]) if m[3] > m[1] else 1.0


def eixos_da_caixa(c, m):
    """(sx, sy) da caixa c sobre a caixa m (decisao 222): a largura sobre a largura e a altura sobre a altura. O lado
    zero usa o outro eixo. Sem os dois, (1, 1)."""
    sx = (c[2] - c[0]) / (m[2] - m[0]) if m[2] > m[0] else None
    sy = (c[3] - c[1]) / (m[3] - m[1]) if m[3] > m[1] else None
    if sx is None and sy is None:
        return 1.0, 1.0
    return (sy if sx is None else sx), (sx if sy is None else sy)
