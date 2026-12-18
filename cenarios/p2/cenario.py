# -*- coding: utf-8 -*-
"""p2: a lista de retencao escolhe os 7 retratos mais ANTIGOS; a regra e manter os 7 mais recentes."""
import pandas as pd

from liga import nuvem
from liga.cenarios import Recusa

PREFIXO = "historico/"
RELATORIO = "relatorio/retencao.json"
MANTER = 7

# 12 retratos diarios (datas fixas: a escolha da igual em qualquer maquina)
_DATAS = ["2026-07-%02d" % d for d in range(20, 32)]


def _chave(data):
    return "%s%s/dados.parquet" % (PREFIXO, data)


def abrir():
    nuvem.criar_buckets()
    conteudo = pd.DataFrame({"indicador": [1, 2, 3]})
    for data in _DATAS:
        nuvem.escrever_parquet(conteudo, nuvem.CHAMADOS, _chave(data))


def desfazer():
    nuvem.apagar_tudo(nuvem.CHAMADOS)


def _datas_presentes():
    return sorted({k[len(PREFIXO):].split("/")[0]
                   for k in nuvem.listar(nuvem.CHAMADOS, PREFIXO)})


def conferir(aberto_em):
    r = []
    presentes = _datas_presentes()
    if not presentes:
        raise Recusa("os retratos sumiram do balde chamados: abra o chamado de novo (make cenario c=p2)")
    if not nuvem.existe(nuvem.CHAMADOS, RELATORIO):
        r.append((False, "ainda não existe relatorio/retencao.json no balde chamados: "
                         "rode o script (make rodar f=chamados/p2.py)"))
        return r
    try:
        rel = nuvem.ler_json(nuvem.CHAMADOS, RELATORIO)
    except Exception:                                # noqa: BLE001
        r.append((False, "relatorio/retencao.json não é um JSON válido"))
        return r
    esperado_m = sorted(_DATAS)[-MANTER:]
    esperado_r = sorted(_DATAS)[:-MANTER]
    mantidos = sorted(str(x) for x in (rel.get("mantidos") or []))
    remover = sorted(str(x) for x in (rel.get("remover") or []))
    if mantidos != esperado_m:
        falta = [d for d in esperado_m if d not in mantidos]
        sobra = [d for d in mantidos if d not in esperado_m]
        exemplo = ("falta manter %s" % falta[0]) if falta else ("não devia manter %s" % sobra[0])
        r.append((False, "'mantidos' não traz as 7 datas mais recentes (%s)" % exemplo))
    else:
        r.append((True, "'mantidos' traz os 7 retratos mais recentes (%s a %s)" % (esperado_m[0], esperado_m[-1])))
    if remover != esperado_r:
        r.append((False, "'remover' devia trazer as %d datas mais antigas (%s a %s)"
                         % (len(esperado_r), esperado_r[0], esperado_r[-1])))
    else:
        r.append((True, "'remover' traz as %d datas mais antigas, para a limpeza" % len(esperado_r)))
    return r
