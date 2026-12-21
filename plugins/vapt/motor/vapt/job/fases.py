# -*- coding: utf-8 -*-
"""Esteira de fases do job.

Uma Fase e um passo que o motor roda sozinho (tipo "fase") ou um portao humano (tipo "portao").
  - entradas: padroes glob relativos a pasta do job. O hash deles fica gravado quando a fase conclui; se um
    deles muda, a fase fica invalidada. As saidas das fases de que ela depende entram automaticamente.
  - depende_de: fases que precisam estar validas antes. Se uma delas fica invalida, esta tambem fica.
  - comando: devolve o argv que roda a fase num subprocesso. Codigo de retorno diferente de zero interrompe.
  - o_que_fazer: no portao, o que o humano precisa fazer; na fase, o que fazer quando ela falha.
  - cumprido: no portao, devolve True quando o humano ja fez a parte dele (por exemplo, gravou o briefing).
  - externas: entradas que ficam fora da pasta do job (a biblioteca de specs, os limites que a fase usa), cada uma com
    uma funcao que devolve o sha256; mudou, a fase fica invalidada como por uma entrada do job.
  - bloqueio_persiste: a fase que termina com bloqueio (envelope ok_com_bloqueio) grava o bloqueio no estado, e ele
    continua no job estado e em todo job proxima seguinte ate a fase rodar de novo sem bloqueio (o DA troca ou
    remove a entrada, ou libera pela entrada propria). Enquanto houver bloqueio, o job nao fica concluido.

As cadeias de entradas, saidas e refeitas vem de vapt.caminhos_do_job (0.24.0). O texto delas e chave do hash gravado
no estado.json, e por isso um teste prende a lista literal (test_arquivos_do_job.py).
"""
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from vapt import caminhos_do_job


@dataclass(frozen=True)
class Fase:
    id: str
    tipo: str
    descricao: str
    entradas: tuple = ()
    depende_de: tuple = ()
    saidas: tuple = ()
    comando: Callable[[Path], list] | None = None
    o_que_fazer: str = ''
    cumprido: Callable[[Path], bool] | None = None
    bloqueio_persiste: bool = False
    # entradas de fora da pasta do job (a biblioteca de specs do plugin, os limites): (nome, funcao sem argumento
    # que devolve o sha256). Entram no hash da fase como as outras entradas
    externas: tuple = ()
    # arquivos que a fase grava, mas que o motor refaz fora dela quando o PSD muda ou quando o pacote no disco nao e
    # o que o motor montaria agora (os pacotes do Claude, refeitos por vapt.sugestao.pacote.refazer_pacotes; M7c,
    # S2). Nao contam para a validade da fase nem entram no hash das fases que dependem dela: quem garante que batem
    # com o KV de agora e vapt.sugestao.pacote.conferir_pacotes, que refaz ou fecha. Contar com eles desatualizava a
    # esteira inteira a cada refacao dos pacotes (M7c, E1)
    refeitas: tuple = ()

    def __post_init__(self):
        if self.tipo not in ('fase', 'portao'):
            raise ValueError('tipo de fase inválido: %r' % self.tipo)
        if self.tipo == 'fase' and self.comando is None:
            raise ValueError('a fase %s precisa de comando' % self.id)
        if self.tipo == 'portao' and self.cumprido is None:
            raise ValueError('o portão %s precisa da funcao cumprido' % self.id)


def comando_motor(*argumentos):
    """argv que roda um subcomando do proprio motor sobre a pasta do job, com o Python do ambiente.

    O subcomando roda com --envelope: o job proxima le a linha do envelope (ja filtrada pelo detector de segredos) e
    repassa contagens, ids, numeros e conteudo da fase no proprio Resultado."""
    def montar(pasta):
        return [sys.executable, '-I', '-B', '-m', 'vapt', '--envelope', *argumentos, '--job', str(pasta)]
    return montar


# o que o DA le quando uma fase falha (M7c, K5): o Claude segue o job de novo; a falha que volta leva ao doctor, e o
# doctor diz quando avisar a Trezion (skill continuar). Nada de comando de terminal
SE_A_FASE_FALHA = ('Peça ao Claude para seguir o job; se a falha voltar, peça a ele para conferir a instalação do '
                   'Vapt (doctor).')

FASES_M1 = (
    Fase(id='ler', tipo='fase', descricao='Leitura isolada do PSD e laudo',
         # entrada/campanha: o laudo propoe o casamento de cada smart object linkado com os arquivos dela
         entradas=(caminhos_do_job.PADRAO_KV, caminhos_do_job.CAMPANHA), saidas=(caminhos_do_job.LAUDO.as_posix(),),
         refeitas=(caminhos_do_job.PACOTE_MODELO.as_posix(),),
         comando=comando_motor('ler'),
         o_que_fazer='A leitura do PSD falhou. ' + SE_A_FASE_FALHA + ' Se o arquivo foi recusado, salve o PSD de novo '
                     'no Photoshop e peça ao Claude para trocar a entrada do job.'),
)


def _silhueta():
    from vapt.ds import silhueta
    return silhueta


def _fase_ds(anteriores):
    """Fase ds (M2): design system da peca e limites do job. Vem depois de ler e, quando a esteira tem, da
    conferencia de fontes; sem fontes/conferencia.json, sai com a pendencia "fontes nao conferidas"."""
    return Fase(id='ds', tipo='fase', descricao='Design system da peça e limites do job',
                entradas=(caminhos_do_job.LAUDO.as_posix(), caminhos_do_job.PADRAO_ESTRUTURAS,
                          caminhos_do_job.CONFERENCIA_FONTES.as_posix(), caminhos_do_job.PARAMETROS_COR.as_posix()),
                depende_de=tuple(f.id for f in anteriores if f.id in ('ler', 'fontes')),
                saidas=(caminhos_do_job.DS.as_posix(), caminhos_do_job.LIMITES_DS.as_posix()),
                # o preparo das silhuetas (0.10.0, decisao 199): o job de antes nunca as gravou, e a fase so roda de
                # novo quando o hash dela muda (vapt.ds.silhueta.hash_do_preparo)
                externas=(('externa:preparo-silhueta', lambda: _silhueta().hash_do_preparo()),),
                comando=comando_motor('ds', 'montar'),
                o_que_fazer='A montagem do design system falhou. ' + SE_A_FASE_FALHA)


# M2, fontes (arquitetura-v1.md, 4.4 e 4.5): a conferencia contra o arquivo enviado em entrada/fontes/ e a
# segunda passada do laudo. A troca de um arquivo de fonte invalida so estas duas
# fases (e as que dependem delas); a leitura do PSD fica como esta.
FASE_FONTES = Fase(
    id='fontes', tipo='fase', descricao='Conferência das fontes contra os arquivos enviados',
    # a declaracao do DA de texto como imagem (0.9.1) tambem e entrada: a conferencia a aplica. Sem o arquivo, o hash e
    # None nos dois lados, e o job de antes nao fica desatualizado
    entradas=(caminhos_do_job.ENTRADA_FONTES, caminhos_do_job.TEXTO_COMO_IMAGEM.as_posix()), depende_de=('ler',),
    saidas=(caminhos_do_job.CONFERENCIA_FONTES.as_posix(),),
    comando=comando_motor('fontes', 'conferir'),
    # arquivo faltando, nome sem par, glifo faltando e fallback param o job (arquitetura-v1.md, 4.5); divergencia
    # de largura pede decisao do DA. Os dois casos ficam no estado ate a fase rodar sem bloqueio. Licenca nao entra
    # no portao (decisoes-v1.md, n. 19)
    bloqueio_persiste=True,
    o_que_fazer='A conferência de fontes falhou. ' + SE_A_FASE_FALHA)
FASE_LAUDO_FONTES = Fase(
    id='laudo-fontes', tipo='fase', descricao='Segunda passada do laudo com a conferência de fontes (regra B3)',
    depende_de=('ler', 'fontes'), saidas=(caminhos_do_job.LAUDO_FONTES.as_posix(),),
    comando=comando_motor('fontes', 'laudo'),
    o_que_fazer='A segunda passada do laudo falhou. ' + SE_A_FASE_FALHA)

_FASES_FONTES = FASES_M1 + (FASE_FONTES, FASE_LAUDO_FONTES)
FASES_M2 = _FASES_FONTES + (_fase_ds(_FASES_FONTES),)

def _specs_importar():
    from vapt.specs import importar
    return importar


# M3, specs (arquitetura-v1.md, 4.8): as folhas de entrada/specs/ viram o rascunho em 4 niveis. Nao depende do PSD:
# trocar a folha invalida so esta fase. As acoes do DA (specs/confirmacoes.json, gravado pelos atos do passo 1 da
# tela e pelo "spec confirmar" no terminal) e as propostas de mapeamento do Claude (sugestoes/mapeamento-specs.json)
# tambem sao entradas: a fase refaz o rascunho e os formatos do job com elas. A confirmacao em si nao e portao da
# esteira: ela e do DA, e quem precisa dos formatos confirmados (derivacao e entrega) confere
# specs/formatos-do-job.json.
FASE_SPECS = Fase(
    id='specs', tipo='fase', descricao='Rascunho das specs do veiculador a partir das folhas',
    # 0.9.2: os formatos que o DA digita na tela, sem folha de spec (vapt.specs.digitados), tambem sao entrada. Sem o
    # arquivo, o hash e None nos dois lados, e o job de antes nao fica desatualizado
    entradas=(caminhos_do_job.ENTRADA_SPECS, caminhos_do_job.CONFIRMACOES_SPECS.as_posix(),
              caminhos_do_job.MAPEAMENTO_SPECS.as_posix(), caminhos_do_job.FORMATOS_DIGITADOS.as_posix()),
    saidas=(caminhos_do_job.RASCUNHO_SPECS.as_posix(), caminhos_do_job.FORMATOS_DO_JOB.as_posix()),
    refeitas=(caminhos_do_job.PACOTE_SPECS.as_posix(),),
    comando=comando_motor('spec', 'importar'),
    externas=(('externa:biblioteca-specs', lambda: _specs_importar().hash_da_biblioteca()),
              ('externa:limites-specs', lambda: _specs_importar().hash_dos_limites())),
    o_que_fazer='A importação das specs falhou. ' + SE_A_FASE_FALHA)
FASES_M3 = FASES_M2 + (FASE_SPECS,)
# a esteira que job criar e job proxima usam
ESTEIRA = FASES_M3

# o que o DA le quando a esteira termina (M7c, K5; decisoes-v1.md, 159): o resto do job e clique do DA na tela, nunca
# comando de terminal. Os FIM dos marcos M1 a M6 citavam comandos e sairam
FIM = ('O laudo, a conferência de fontes, o design system e o rascunho das specs estão prontos. O resto do job é '
       'clique seu na tela do Vapt, cada um com a confirmação na própria janela: os valores de spec, o briefing, o '
       'render e a aprovação de cada formato. Peça ao Claude para abrir a tela do job. A entrega '
       'dos arquivos finais chega no próximo marco do Vapt; por enquanto, o job termina na aprovação, na tela.')


def validar_esteira(fases):
    ids = [f.id for f in fases]
    if len(ids) != len(set(ids)):
        raise ValueError('ids de fase repetidos: %s' % ids)
    vistos = set()
    for f in fases:
        for d in f.depende_de:
            if d not in vistos:
                raise ValueError('a fase %s depende de %s, que não vem antes dela' % (f.id, d))
        vistos.add(f.id)
    return fases
