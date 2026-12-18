# -*- coding: utf-8 -*-
"""j3: o objeto termina em .parquet, mas o conteudo subiu em outro formato (nao abre como parquet)."""
import os

import pandas as pd

from liga import nuvem
from liga.cenarios import Recusa

ENTRADA = "entrada/pedidos.parquet"
EXPORT = "export/pedidos.parquet"


def _semear():
    local = os.path.join(nuvem.RAIZ, "dados", "pedidos.parquet")
    if not os.path.isfile(local):
        raise Recusa("os dados da Liga não foram gerados: rode no terminal: make carregar")
    nuvem.criar_buckets()
    nuvem.escrever_parquet(pd.read_parquet(local), nuvem.CHAMADOS, ENTRADA)


def abrir():
    _semear()


def desfazer():
    nuvem.apagar_tudo(nuvem.CHAMADOS)


def conferir(aberto_em):
    r = []
    if not nuvem.existe(nuvem.CHAMADOS, ENTRADA):
        raise Recusa("os dados sumiram do balde chamados: abra o chamado de novo (make cenario c=j3)")
    if nuvem.tamanho(nuvem.CHAMADOS, EXPORT) is None:
        r.append((False, "ainda não existe export/pedidos.parquet no balde chamados: "
                         "rode o script (make rodar f=chamados/j3.py)"))
        return r
    try:
        exportado = nuvem.ler_parquet(nuvem.CHAMADOS, EXPORT)
    except Exception:                                # noqa: BLE001
        r.append((False, "export/pedidos.parquet não abre como parquet: o conteúdo não está em parquet"))
        return r
    entrada = nuvem.ler_parquet(nuvem.CHAMADOS, ENTRADA)
    if len(exportado) != len(entrada) or list(exportado.columns) != list(entrada.columns):
        r.append((False, "o arquivo exportado tem %d linhas e %d colunas; o esperado são %d linhas e %d colunas"
                         % (len(exportado), len(exportado.columns), len(entrada), len(entrada.columns))))
    else:
        r.append((True, "export/pedidos.parquet abre como parquet com as %d linhas e %d colunas dos dados de entrada"
                        % (len(exportado), len(exportado.columns))))
    return r
