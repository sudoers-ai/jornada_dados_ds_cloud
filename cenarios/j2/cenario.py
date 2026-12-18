# -*- coding: utf-8 -*-
"""j2: o script sobe o relatorio numa chave com a data de hoje; o painel le uma chave fixa."""
import os

import pandas as pd

from liga import nuvem
from liga.cenarios import Recusa

ENTRADA = "entrada/pedidos.parquet"
CHAVE_PAINEL = "relatorios/vendas.csv"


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


def _referencia():
    df = nuvem.ler_parquet(nuvem.CHAMADOS, ENTRADA)
    return (df.groupby("categoria_principal")["valor_total"].sum().round(2).reset_index())


def conferir(aberto_em):
    r = []
    if not nuvem.existe(nuvem.CHAMADOS, ENTRADA):
        raise Recusa("os dados sumiram do balde chamados: abra o chamado de novo (make cenario c=j2)")
    if not nuvem.existe(nuvem.CHAMADOS, CHAVE_PAINEL):
        r.append((False, "o painel lê %s e não encontra esse objeto: suba o relatório nessa chave exata"
                         % CHAVE_PAINEL))
        return r
    esperado = _referencia()
    obtido = nuvem.ler_csv(nuvem.CHAMADOS, CHAVE_PAINEL)
    if set(obtido.columns) != {"categoria_principal", "valor_total"}:
        r.append((False, "o relatório precisa das colunas categoria_principal e valor_total"))
        return r
    e = dict(zip(esperado["categoria_principal"], esperado["valor_total"]))
    o = dict(zip(obtido["categoria_principal"], obtido["valor_total"].round(2)))
    if e != o:
        r.append((False, "as vendas por categoria não batem com os dados de entrada"))
    else:
        r.append((True, "o relatório está em %s com as vendas por categoria certas" % CHAVE_PAINEL))
    return r
