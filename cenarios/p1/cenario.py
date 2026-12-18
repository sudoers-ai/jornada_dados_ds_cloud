# -*- coding: utf-8 -*-
"""p1: a conta das horas ignora as sessoes que viram o dia; a que ficou ligada o fim de semana some."""
import pandas as pd

from liga import nuvem
from liga.cenarios import Recusa

SESSOES = "uso/sessoes.csv"
SAIDA = "relatorio/custo_maquina.json"
TARIFA = 3.00

# registro fixo de sessoes (a conta tem que dar igual em qualquer maquina).
# a de 07/08 18h ate 10/08 09h e a maquina que ficou ligada o fim de semana.
_SESSOES = [
    ("2026-08-03 09:00:00", "2026-08-03 12:30:00"),
    ("2026-08-04 14:00:00", "2026-08-04 17:00:00"),
    ("2026-08-05 10:00:00", "2026-08-05 11:30:00"),
    ("2026-08-06 13:00:00", "2026-08-06 18:00:00"),
    ("2026-08-07 18:00:00", "2026-08-10 09:00:00"),
    ("2026-08-11 09:00:00", "2026-08-11 10:00:00"),
    ("2026-08-12 15:00:00", "2026-08-12 19:00:00"),
]


def _tabela():
    return pd.DataFrame(_SESSOES, columns=["inicio", "fim"])


def abrir():
    nuvem.criar_buckets()
    nuvem.escrever_csv(_tabela(), nuvem.CHAMADOS, SESSOES)


def desfazer():
    nuvem.apagar_tudo(nuvem.CHAMADOS)


def _referencia():
    df = _tabela()
    horas = float((pd.to_datetime(df["fim"]) - pd.to_datetime(df["inicio"]))
                  .dt.total_seconds().sum() / 3600.0)
    return round(horas, 2), round(horas * TARIFA, 2)


def _perto(a, b):
    try:
        return abs(float(a) - float(b)) <= 0.01
    except (TypeError, ValueError):
        return False


def conferir(aberto_em):
    r = []
    if not nuvem.existe(nuvem.CHAMADOS, SESSOES):
        raise Recusa("o registro de sessões sumiu do balde chamados: abra o chamado de novo (make cenario c=p1)")
    if not nuvem.existe(nuvem.CHAMADOS, SAIDA):
        r.append((False, "ainda não existe relatorio/custo_maquina.json no balde chamados: "
                         "rode o script (make rodar f=chamados/p1.py)"))
        return r
    try:
        c = nuvem.ler_json(nuvem.CHAMADOS, SAIDA)
    except Exception:                                # noqa: BLE001
        r.append((False, "relatorio/custo_maquina.json não é um JSON válido"))
        return r
    horas_ok, custo_ok = _referencia()
    horas, custo = c.get("total_horas"), c.get("custo_total")
    if not _perto(horas, horas_ok):
        r.append((False, "o total de horas (%s) não bate: recontando TODAS as sessões dá %.2f h "
                         "— alguma sessão longa está ficando de fora da conta" % (horas, horas_ok)))
    else:
        r.append((True, "o total de horas bate: %.2f h" % horas_ok))
    if not _perto(custo, custo_ok):
        r.append((False, "o custo (%s) não bate: a R$ %.2f/h, %.2f h são R$ %.2f no mês"
                         % (custo, TARIFA, horas_ok, custo_ok)))
    else:
        r.append((True, "o custo do mês bate: R$ %.2f" % custo_ok))
    return r
