# -*- coding: utf-8 -*-
"""A foto por sha das redes de caracterizacao: o repr de cada valor com o tipo dele.

int, float, bool e None nunca se confundem: 5 e 5.0 dao textos diferentes, entao um lugar que passe a converter um
numero muda o sha. O array do numpy entra pelo tipo, pela forma e pelo sha dos bytes. Um erro vira valor tambem
(ou_erro): a foto guarda o tipo e o texto dele."""
import hashlib


def rep(v):
    """O valor em texto com o tipo de cada numero."""
    if v is None or isinstance(v, bool):
        return repr(v)
    if isinstance(v, int):
        return 'i%r' % v
    if isinstance(v, float):
        return 'f%r' % v
    if isinstance(v, str):
        return 's%r' % v
    if isinstance(v, (list, tuple)):
        a, b = ('[', ']') if isinstance(v, list) else ('(', ')')
        return a + ','.join(rep(x) for x in v) + b
    if isinstance(v, (set, frozenset)):
        return '{' + ','.join(sorted(rep(x) for x in v)) + '}'
    if isinstance(v, dict):
        return '{' + ','.join('%s:%s' % (rep(k), rep(v[k])) for k in sorted(v, key=repr)) + '}'
    if hasattr(v, 'tobytes') and hasattr(v, 'dtype'):
        return 'nd(%s,%r,%s)' % (v.dtype, tuple(getattr(v, 'shape', ())), hashlib.sha256(v.tobytes()).hexdigest())
    return '%s%r' % (type(v).__name__, v)


def sha(v):
    return hashlib.sha256(rep(v).encode('utf-8')).hexdigest()


def sha_das_saidas(saidas):
    """O sha de uma sequencia de saidas, uma por linha."""
    h = hashlib.sha256()
    for s in saidas:
        h.update(rep(s).encode('utf-8'))
        h.update(b'\n')
    return h.hexdigest()


def ou_erro(f, *a, **k):
    """A saida de f, ou ('erro', tipo, texto) quando ela levanta."""
    try:
        return f(*a, **k)
    except Exception as e:  # noqa: BLE001  a foto guarda o erro como guarda a saida
        return ('erro', type(e).__name__, str(e))
