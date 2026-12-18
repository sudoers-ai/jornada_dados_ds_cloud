# -*- coding: utf-8 -*-
"""p3: a projecao divide o gasto por 30 dias, mas so ha dados de parte do mes; o alerta nunca acende."""
import pandas as pd

from liga import nuvem
from liga.cenarios import Recusa

ENTRADA = "consumo/diario.csv"
SAIDA = "relatorio/projecao.json"
DIAS_NO_MES = 30
ORCAMENTO = 500.0

# gasto diario fixo dos dias ja corridos (soma = 250,00 em 10 dias)
_GASTOS = [20, 30, 25, 22, 28, 24, 26, 23, 27, 25]


def _tabela():
    return pd.DataFrame({"dia": list(range(1, len(_GASTOS) + 1)),
                         "gasto": [float(g) for g in _GASTOS]})


def abrir():
    nuvem.criar_buckets()
    nuvem.escrever_csv(_tabela(), nuvem.CHAMADOS, ENTRADA)


def desfazer():
    nuvem.apagar_tudo(nuvem.CHAMADOS)


def _referencia():
    df = _tabela()
    gasto = round(float(df["gasto"].sum()), 2)
    dias = int(len(df))
    projecao = round(gasto / dias * DIAS_NO_MES, 2)
    return gasto, projecao, projecao > ORCAMENTO


def _perto(a, b):
    try:
        return abs(float(a) - float(b)) <= 0.01
    except (TypeError, ValueError):
        return False


def conferir(aberto_em):
    r = []
    if not nuvem.existe(nuvem.CHAMADOS, ENTRADA):
        raise Recusa("o consumo diário sumiu do balde chamados: abra o chamado de novo (make cenario c=p3)")
    if not nuvem.existe(nuvem.CHAMADOS, SAIDA):
        r.append((False, "ainda não existe relatorio/projecao.json no balde chamados: "
                         "rode o script (make rodar f=chamados/p3.py)"))
        return r
    try:
        p = nuvem.ler_json(nuvem.CHAMADOS, SAIDA)
    except Exception:                                # noqa: BLE001
        r.append((False, "relatorio/projecao.json não é um JSON válido"))
        return r
    gasto_ok, projecao_ok, estoura_ok = _referencia()
    if not _perto(p.get("gasto_ate_agora"), gasto_ok):
        r.append((False, "o gasto até agora (%s) não bate com a soma do consumo (R$ %.2f)"
                         % (p.get("gasto_ate_agora"), gasto_ok)))
    else:
        r.append((True, "o gasto até agora bate: R$ %.2f" % gasto_ok))
    if not _perto(p.get("projecao_mensal"), projecao_ok):
        r.append((False, "a projeção (%s) não bate: dividindo pelos dias já corridos dá R$ %.2f "
                         "— confira por quantos dias você dividiu" % (p.get("projecao_mensal"), projecao_ok)))
    else:
        r.append((True, "a projeção do mês bate: R$ %.2f" % projecao_ok))
    if bool(p.get("estoura_orcamento")) != estoura_ok:
        r.append((False, "o alerta estoura_orcamento está errado: a projeção (R$ %.2f) %s o teto de R$ %.0f"
                         % (projecao_ok, "passa" if estoura_ok else "não passa", ORCAMENTO)))
    else:
        r.append((True, "o alerta estoura_orcamento está certo (%s)" % estoura_ok))
    return r
