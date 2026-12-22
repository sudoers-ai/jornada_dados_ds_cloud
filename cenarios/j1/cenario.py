# -*- coding: utf-8 -*-
"""j1: o script da Bianca le os dados de um caminho local, que so existe na maquina dela."""
import os

import pandas as pd

from liga import nuvem
from liga.cenarios import Recusa

ENTRADA = "entrada/pedidos.parquet"
SAIDA = "saida/por_uf.json"


def _semear():
    local = os.path.join(nuvem.RAIZ, "dados", "pedidos.parquet")
    if not os.path.isfile(local):
        raise Recusa("os dados da Liga não foram gerados: rode no terminal: make carregar")
    nuvem.criar_buckets()
    df = pd.read_parquet(local)
    nuvem.escrever_parquet(df, nuvem.CHAMADOS, ENTRADA)
    return df


def abrir():
    _semear()


def desfazer():
    nuvem.apagar_tudo(nuvem.CHAMADOS)


def _referencia():
    df = nuvem.ler_parquet(nuvem.CHAMADOS, ENTRADA)
    return {uf: int(n) for uf, n in df.groupby("uf_compra")["id_pedido"].count().items()}


def conferir(aberto_em):
    r = []
    if not nuvem.existe(nuvem.CHAMADOS, ENTRADA):
        raise Recusa("os dados sumiram do balde chamados: abra o chamado de novo (make cenario c=j1)")
    if not nuvem.existe(nuvem.CHAMADOS, SAIDA):
        r.append((False, "ainda não existe saida/por_uf.json no balde chamados: "
                         "rode o script (make rodar f=chamados/j1.py)"))
        return r
    try:
        obtido = nuvem.ler_json(nuvem.CHAMADOS, SAIDA)
    except Exception:                                # noqa: BLE001
        r.append((False, "saida/por_uf.json não é um JSON válido de {estado: contagem}"))
        return r
    esperado = _referencia()
    obtido = {str(k): int(v) for k, v in obtido.items()}
    if obtido != esperado:
        r.append((False, "a contagem por estado ainda não bate com os pedidos de entrada: veio %s" % obtido))
    else:
        r.append((True, "a contagem de pedidos por estado bate: %s" % esperado))
    return r
