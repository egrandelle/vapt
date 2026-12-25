# -*- coding: utf-8 -*-
"""CLI do motor: "vapt <comando> ...".

Cada componente registra os proprios subcomandos com uma funcao registrar(subparsers) no proprio modulo.
O handler recebe os argumentos e devolve um vapt.resultado.Resultado (nunca imprime direto quando o
comando pode ser chamado por skill). A CLI mostra o Resultado:
  - modo humano (padrao): linhas_humanas e "O QUE FAZER";
  - --envelope: so o envelope de saida (docs/m1-interfaces.md), filtrado pelo detector de segredos. O conteudo
    do job so sai quando o comando tem job. Nesse modo a CLI segura stdout e stderr do handler, e erro de
    argumento ou excecao viram envelope, sem eco dos argumentos nem traceback.

Componente que ainda nao existe neste build aparece com um subcomando que responde "nao disponivel".
"""
import argparse
import contextlib
import importlib
import io
import json
import sys

from vapt import __version__, caminhos_do_job, modo_envelope, rastro
from vapt.resultado import PEDIDOS, Codigo, Resultado

# modulo -> subcomandos que ele registra (usados so para o aviso de "nao disponivel" se o modulo faltar). A tela vem
# depois do briefing: ela pendura o "briefing confirmar" no grupo do briefing
COMPONENTES = (
    ('vapt.job', ('job',)),
    ('vapt.leitor', ('ler',)),
    ('vapt.regressao', ('regressao',)),
    ('vapt.doctor', ('doctor',)),
    ('vapt.limites', ('limites',)),
    ('vapt.fontes', ('fontes',)),
    ('vapt.ds', ('ds',)),
    ('vapt.specs', ('spec', 'validar')),
    ('vapt.render', ('render', 'linkado')),
    ('vapt.briefing', ('briefing',)),
    ('vapt.derivacao', ('derivar',)),
    ('vapt.entrega', ('aprovar', 'entregar', 'conferir-entrega', 'parametros-entrega')),
    ('vapt.tela', ('tela',)),
    ('vapt.sugestao', ('sugestao',)),
)
MODULO_ENVELOPE = 'vapt.sugestao.envelope'
# Comandos que conferem os pacotes do Claude antes e depois de rodar. Os pacotes sao refeitos quando o KV mudou ou
# quando o pacote no disco nao e o que o motor montaria agora. Nome do comando -> atributos de args com a pasta do
# job, em ordem. O ler (pela CLI, GRAVAM_O_PACOTE_DO_MODELO) e o spec importar gravam os pacotes; o job
# trocar-entrada troca o KV e deixa o pacote do KV antigo para tras. O sugestao importar e o sugestao acerto conferem
# antes de ler a sugestao.
CONFEREM_OS_PACOTES = {'tela abrir': ('job',), 'job proxima': ('pasta_job', 'pasta'), 'ler': ('job',),
                       'spec importar': ('job',), 'job trocar-entrada': ('pasta',), 'sugestao importar': ('job',),
                       'sugestao acerto': ('job',)}
# Comandos que, depois de ler o KV de um job, gravam o pacote do modelo (vapt.sugestao.pacote.gravar_pacote). A
# leitura do job sempre refaz o pacote e as miniaturas e registra o evento pacote_modelo_exposto, mesmo com o KV
# igual: a conferencia de CONFEREM_OS_PACOTES so refaz o que mudou. O passo fica na CLI, que esta acima do leitor e
# da sugestao, e o leitor so le o PSD e grava o laudo.
GRAVAM_O_PACOTE_DO_MODELO = ('ler',)


class _ErroArgumento(Exception):
    pass


class _Analisador(argparse.ArgumentParser):
    """No modo envelope, erro de argumento vira excecao (sem imprimir os argumentos no terminal)."""

    def error(self, message):
        if modo_envelope.ativo():
            raise _ErroArgumento(message)
        super().error(message)


def _registrar_indisponivel(subparsers, nome):
    # prefix_chars que nunca aparece: todo argumento (inclusive --job) cai no resto, sem erro de uso
    p = subparsers.add_parser(nome, help='(ainda não disponível neste build)', add_help=False, prefix_chars='\x01')
    p.add_argument('resto', nargs=argparse.REMAINDER)
    p.set_defaults(executar=_indisponivel, nome_comando=nome)


def _indisponivel(args):
    return Resultado(comando=args.nome_comando, codigo=int(Codigo.NAO_DISPONIVEL), situacao='nao_disponivel',
                     o_que_fazer='Este comando ainda não existe nesta versão do motor.',
                     linhas_humanas=['O comando %s ainda não está disponível.' % args.nome_comando])


def montar_analisador():
    p = _Analisador(prog='vapt', description='Motor do desdobramento de peças de mídia estática.')
    p.add_argument('--version', action='version', version='vapt %s' % __version__)
    p.add_argument('--envelope', action='store_true',
                   help='Imprime só o envelope de saída, filtrado pelo detector de segredos (uso pelas skills)')
    sub = p.add_subparsers(dest='comando', metavar='COMANDO', required=True, parser_class=_Analisador)
    for nome_modulo, nomes in COMPONENTES:
        try:
            modulo = importlib.import_module(nome_modulo)
        except ModuleNotFoundError as e:
            if e.name != nome_modulo:
                raise
            for nome in nomes:
                _registrar_indisponivel(sub, nome)
            continue
        modulo.registrar(sub)
    return p


def envelope_minimo(resultado):
    """Envelope sem conteudo. Usado quando o modulo de envelope nao esta instalado. Leva pede como
    sugestao.envelope.campos_fixos: depois de segredos_bloqueados e so com valor de PEDIDOS."""
    env = {'esquema': 'envelope/1', 'comando': resultado.comando, 'fase': resultado.fase,
           'situacao': resultado.situacao, 'codigo': int(resultado.codigo), 'o_que_fazer': resultado.o_que_fazer,
           'contagens': dict(resultado.contagens), 'ids': dict(resultado.ids), 'numeros': dict(resultado.numeros),
           'segredos_bloqueados': 0}
    pede = getattr(resultado, 'pede', None)
    if pede in PEDIDOS:
        env['pede'] = pede
    return env


def _modulo_envelope():
    try:
        return importlib.import_module(MODULO_ENVELOPE)
    except ModuleNotFoundError as e:
        if e.name not in (MODULO_ENVELOPE, 'vapt.sugestao'):
            raise
        return None


def montar_envelope(resultado):
    modulo = _modulo_envelope()
    if modulo is None:
        return envelope_minimo(resultado)
    return modulo.montar(resultado)


def imprimir_envelope(resultado):
    """A unica impressao do modo envelope: uma linha JSON, pelo modulo de envelope quando ele existe."""
    modulo = _modulo_envelope()
    if modulo is None:
        sys.stdout.write(json.dumps(envelope_minimo(resultado), ensure_ascii=False) + '\n')
        sys.stdout.flush()
        return
    modulo.imprimir(resultado, fluxo=sys.stdout)


def _imprimir_humano(resultado):
    for linha in resultado.linhas_humanas:
        print(linha)
    if resultado.contagens:
        print('Contagens: ' + ', '.join('%s=%s' % kv for kv in resultado.contagens.items()))
    modulo = _modulo_envelope()
    if modulo is not None:
        # o DA ve no terminal onde o detector achou segredo (padrao e camada, nunca o trecho)
        for linha in modulo.avisos_de_segredo(resultado):
            print(linha)
    if resultado.o_que_fazer:
        print('\nO QUE FAZER: %s' % resultado.o_que_fazer)


def _conferir_pacotes(args):
    """Para os comandos de CONFEREM_OS_PACOTES, refaz os pacotes do Claude quando o KV mudou ou o pacote nao e o do
    motor. Nunca derruba o comando: vapt.sugestao.pacote.conferir_pacotes fecha o que o Claude le quando nao consegue
    refazer."""
    from pathlib import Path
    campos = CONFEREM_OS_PACOTES.get(getattr(args, 'nome_comando', None))
    if not campos:
        return
    pasta = next((getattr(args, c, None) for c in campos if getattr(args, c, None)), None)
    if not pasta:
        return
    try:
        pasta = Path(pasta).resolve()
        if not caminhos_do_job.eh_job(pasta):
            return
        from vapt.sugestao import pacote
        pacote.conferir_pacotes(pasta)
    except Exception as e:  # noqa: BLE001 - a conferencia nunca derruba o comando
        rastro.registrar('conferencia_dos_pacotes_quebrou', e, pasta)


def _gravar_pacote_do_modelo(args, resultado):
    """Para os comandos de GRAVAM_O_PACOTE_DO_MODELO, grava o pacote do modelo do job que o comando leu: so quando o
    Resultado e da fase ler, que o leitor so marca com a pasta do job (a leitura avulsa, o erro de uso e a recusa da
    entrada ficam de fora). Sem try proprio: a falha ao gravar derruba o comando como qualquer erro da leitura (erro
    interno, com o rastro do principal)."""
    if getattr(args, 'nome_comando', None) not in GRAVAM_O_PACOTE_DO_MODELO:
        return
    if not isinstance(resultado, Resultado) or resultado.fase != 'ler' or resultado.pasta_job is None:
        return
    from vapt.sugestao import pacote
    pacote.gravar_pacote(resultado.pasta_job)


def _executar(args):
    _conferir_pacotes(args)
    try:
        resultado = args.executar(args)
        # dentro do try e nunca no finally: o ler que levanta nao grava o pacote
        _gravar_pacote_do_modelo(args, resultado)
    finally:
        _conferir_pacotes(args)
    if not isinstance(resultado, Resultado):
        raise TypeError('o comando %s não devolveu um Resultado' % getattr(args, 'nome_comando', '?'))
    return resultado


def _pasta_dos_args(args):
    """A pasta do job nos argumentos do comando, para o rastro; None sem args ou sem pasta."""
    if args is None:
        return None
    for campo in ('job', 'pasta_job', 'pasta'):
        valor = getattr(args, campo, None)
        if valor:
            return valor
    return None


def principal(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, 'reconfigure'):
            fluxo.reconfigure(encoding='utf-8', errors='backslashreplace')
    envelope = '--envelope' in argv
    modo_envelope.definir(envelope)
    if not envelope:
        args = montar_analisador().parse_args(argv)
        resultado = _executar(args)
        _imprimir_humano(resultado)
        return int(resultado.codigo)

    segurado = io.StringIO()
    args = None
    try:
        with contextlib.redirect_stdout(segurado), contextlib.redirect_stderr(segurado):
            args = montar_analisador().parse_args(argv)
            resultado = _executar(args)
    except _ErroArgumento:
        resultado = Resultado(comando='vapt', codigo=int(Codigo.USO), situacao='erro',
                              o_que_fazer='Os argumentos do comando estão errados. Confira a chamada na skill que '
                                          'a fez.')
    except SystemExit as e:
        codigo = e.code if isinstance(e.code, int) else int(Codigo.USO)
        resultado = Resultado(comando='vapt', codigo=codigo, situacao='ok' if codigo == 0 else 'erro')
    except Exception as e:  # noqa: BLE001 - qualquer excecao vira envelope de erro, sem traceback
        rastro.registrar('erro_interno_do_comando', e, _pasta_dos_args(args))
        resultado = Resultado(comando='vapt', codigo=int(Codigo.ERRO_INTERNO), situacao='erro',
                              o_que_fazer='Erro interno do motor (%s). Peça ao Claude para conferir a instalação '
                                          'do Vapt (/vapt:doctor); se o erro voltar, avise a Trezion.'
                                          % type(e).__name__, pede='doctor')
    imprimir_envelope(resultado)
    return int(resultado.codigo)


if __name__ == '__main__':
    sys.exit(principal())
