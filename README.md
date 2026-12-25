<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/marca/vapt-branco.svg">
  <img src="docs/marca/vapt.svg" alt="Vapt" height="64">
</picture>

# Vapt

Plugin do Claude Code que desdobra peças de mídia estática (OOH, DOOH e banner digital em JPG ou PNG) a partir do PSD do KV. O motor em Python faz toda a leitura e todo o cálculo, e roda também sem o Claude, pela linha de comando. O diretor de arte confirma cada decisão.

Repositório privado da Trezion. A raiz é o marketplace, e o plugin fica em `plugins/vapt`.

## Instalação

No Claude Code 2.1.275 ou mais novo, numa sessão Local, com a credencial do GitHub já guardada no git:

```
/plugin marketplace add https://github.com/egrandelle/vapt.git
/plugin install vapt@vapt
```

O passo a passo completo, com o que conferir depois, está em `docs/instalacao-teste.md`.

## Linha de comando do motor

```
vapt job criar <pasta> --kv <arquivo.psd> [--fontes <arquivos ou pasta>] [--specs <arquivos ou pasta>]
vapt job proxima <pasta>
vapt ler <arquivo.psd> --saida <pasta>
vapt fontes conferir --job <pasta>
vapt fontes laudo --job <pasta>
vapt spec importar --job <pasta>
vapt spec confirmar --job <pasta>          (só num terminal interativo, pelo DA)
vapt validar <arquivo> --formato <chave> --job <pasta>
vapt linkado confirmar --job <pasta>        (só num terminal interativo, pelo DA)
vapt briefing importar <arquivo.json> --teste --job <pasta>   (briefing de teste; o entregar recusa)
vapt briefing rascunho --job <pasta>
vapt derivar --job <pasta> [--formato <id>]
vapt render --job <pasta> [--formato <id>]  (só num terminal interativo, pelo DA, com confirmação)
vapt parametros-entrega --job <pasta> --formato <id> [--rotacao-sentido ...] [--condicao ...] [--cor-de-achatamento #rrggbb] [--borda-1px sim|nao] [--limpar <campo>]
                                            (só num terminal interativo, pelo DA, com confirmação;
                                            <campo> com hífen: rotacao-sentido, condicao, cor-de-achatamento ou borda-1px)
vapt aprovar --job <pasta> --formato <id> [--formato <id> ...]   (só num terminal interativo, pelo DA, com confirmação)
vapt entregar --job <pasta>                 (só num terminal interativo, pelo DA, com confirmação)
vapt conferir-entrega --job <pasta>         (só lê; o Claude pode rodar)
vapt regressao --corpus <pasta> --linha-de-base <pasta> --saida <pasta>
vapt doctor
```

O render, as confirmações e a entrega (`render`, `linkado confirmar`, `spec confirmar`, `parametros-entrega`, `aprovar` e `entregar`) recusam rodar sem console interativo ou em processo aberto pelo Claude, e as skills instruem o Claude a não dispará-los (decisão 226, 0.21.0). O `conferir-entrega` só lê: confere `entrega/` contra o `relatorio-entrega.json` e o `manifesto-licenca.json` da raiz do job, sem gravar nada, e roda em qualquer processo.

Com `--envelope` antes do subcomando, o motor imprime só uma linha JSON (contrato `envelope/1`), filtrada pelo detector de segredos. O conteúdo das camadas só sai com job; o `ler` sem job sai só com contagens, estados, ids e números. É assim que as skills chamam o motor.

## Pastas

| Pasta | Conteúdo |
|---|---|
| `.claude-plugin/marketplace.json` | O marketplace, com o plugin `vapt` |
| `plugins/vapt/motor` | O motor Python (pacote `vapt`), os esquemas dos contratos, o registro de limites e os locks |
| `plugins/vapt/skills`, `scripts`, `tela` | Skills, preparo do ambiente Python (que o doctor roda) e tela de briefing local |
| `plugins/vapt/biblioteca-specs` | Perfis públicos de veículo, versionados (Eletromidia PME e Globo Ads), com a citação da folha e sem a folha |
| `plugins/vapt/testes` | Testes, só com material sintético gerado na hora |
| `dev/` | Ferramentas só de desenvolvimento |
| `docs/` | Documentação técnica, com o contrato do motor em `docs/contrato.md`, o histórico técnico de cada versão em `docs/historico-tecnico.md` e o resumo das decisões em `docs/decisoes.md` |

## Desenvolvimento

```
python -m venv .venv
.venv/Scripts/python.exe -m pip install --require-hashes --no-deps --only-binary=:all: -r plugins/vapt/motor/requirements-dev.lock
.venv/Scripts/python.exe -m pip install --no-deps --no-build-isolation -e plugins/vapt/motor
.venv/Scripts/python.exe -m pytest plugins/vapt/testes
```

Regras do repositório: nada de material de cliente (PSD, imagem, nome de camada, texto de peça, nome de marca), nada de arquivo de fonte e nada de segredo. Os testes geram os PSDs e as fontes sintéticas na hora. As fontes de um job entram só por `--fontes`, ficam em `entrada/fontes/` da pasta do job e nunca vão para o repositório.

Três testes dependem de material que fica fora do repositório e só rodam quando a variável de ambiente aponta para ele:
- `VAPT_PALAVRAS_PROIBIDAS`: arquivo com as palavras que nunca podem aparecer no repositório (nomes de cliente, marca e fonte do material de teste), uma por linha; a linha que começa com `sigla:` conta só em maiúsculas e como palavra inteira. A lista nunca entra no repositório, nem codificada;
- `VAPT_LINHA_DE_BASE`: pasta com a linha de base da regressão;
- `VAPT_FOLHAS_SPECS`: pasta com as folhas públicas da Eletromidia PME (`eletromidia-pme/`) e as páginas salvas da Globo Ads (`globo-ads/`), que conferem a biblioteca de specs contra a folha real. As folhas nunca entram no repositório; `dev/gerar_biblioteca_specs.py` refaz os perfis a partir delas.
