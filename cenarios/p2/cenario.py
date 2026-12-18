# -*- coding: utf-8 -*-
"""p2: a limpeza mantem os 7 retratos mais ANTIGOS; a regra e manter os 7 mais recentes."""
import pandas as pd

from liga import nuvem
from liga.cenarios import Recusa

PREFIXO = "historico/"
RELATORIO = "relatorio/retencao.json"
MANTER = 7

# 12 retratos diarios (datas fixas: a limpeza da igual em qualquer maquina)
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
    esperado = sorted(_DATAS)[-MANTER:]
    sobrando = [d for d in presentes if d not in esperado]
    faltando = [d for d in esperado if d not in presentes]
    if sobrando or faltando:
        exemplo = ("ainda há retrato antigo: %s deveria ter saído" % sobrando[0]) if sobrando             else ("sumiu um dos 7 recentes: %s" % faltando[0])
        r.append((False, "a política de reter só os 7 mais recentes não bateu (%s). "
                         "Ficaram %d retratos sob historico/" % (exemplo, len(presentes))))
    else:
        r.append((True, "sob historico/ ficaram só os 7 retratos mais recentes (%s a %s)"
                        % (esperado[0], esperado[-1])))
    if not nuvem.existe(nuvem.CHAMADOS, RELATORIO):
        r.append((False, "falta o relatório relatorio/retencao.json com mantidos e removidos"))
        return r
    try:
        rel = nuvem.ler_json(nuvem.CHAMADOS, RELATORIO)
    except Exception:                                # noqa: BLE001
        r.append((False, "relatorio/retencao.json não é um JSON válido"))
        return r
    mantidos = sorted(str(x) for x in (rel.get("mantidos") or []))
    if mantidos != esperado:
        r.append((False, "o relatório diz manter %s; o certo são as 7 datas mais recentes" % mantidos))
    elif int(rel.get("removidos", -1)) != len(_DATAS) - MANTER:
        r.append((False, "o relatório diz %s removidos; o certo são %d"
                         % (rel.get("removidos"), len(_DATAS) - MANTER)))
    else:
        r.append((True, "o relatório lista os 7 mantidos e os %d removidos" % (len(_DATAS) - MANTER)))
    return r
