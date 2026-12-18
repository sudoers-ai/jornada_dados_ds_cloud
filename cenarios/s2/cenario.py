# -*- coding: utf-8 -*-
"""s2: rateio do custo da nuvem por projeto; recurso sem dono entra em 'compartilhado'; a soma tem que fechar."""
import pandas as pd

from liga import nuvem
from liga.cenarios import Recusa

ENTRADA = "custos/eventos.csv"
SAIDA = "rateio/por_projeto.json"
PRECO = {"computacao": 3.00, "armazenamento": 0.10}

# consumo fixo do mes (o rateio da igual em qualquer maquina). "" = sem dono
_EVENTOS = [
    ("antifraude", "computacao", 40),
    ("antifraude", "armazenamento", 120),
    ("recomendacao", "computacao", 15),
    ("recomendacao", "armazenamento", 50),
    ("relatorios", "armazenamento", 200),
    ("", "computacao", 10),
    ("", "armazenamento", 30),
]


def _tabela():
    return pd.DataFrame(_EVENTOS, columns=["projeto", "tipo", "quantidade"])


def abrir():
    nuvem.criar_buckets()
    nuvem.escrever_csv(_tabela(), nuvem.CHAMADOS, ENTRADA)


def desfazer():
    nuvem.apagar_tudo(nuvem.CHAMADOS)


def _referencia():
    por = {}
    total = 0.0
    for projeto, tipo, qtd in _EVENTOS:
        nome = projeto or "compartilhado"
        custo = PRECO[tipo] * float(qtd)
        por[nome] = round(por.get(nome, 0.0) + custo, 2)
        total += custo
    return por, round(total, 2)


def _perto(a, b):
    try:
        return abs(float(a) - float(b)) <= 0.01
    except (TypeError, ValueError):
        return False


def conferir(aberto_em):
    r = []
    if not nuvem.existe(nuvem.CHAMADOS, ENTRADA):
        raise Recusa("o consumo sumiu do balde chamados: abra o chamado de novo (make cenario c=s2)")
    if not nuvem.existe(nuvem.CHAMADOS, SAIDA):
        r.append((False, "ainda não existe rateio/por_projeto.json no balde chamados: "
                         "rode o script (make rodar f=chamados/s2.py)"))
        return r
    try:
        rateio = nuvem.ler_json(nuvem.CHAMADOS, SAIDA)
    except Exception:                                # noqa: BLE001
        r.append((False, "rateio/por_projeto.json não é um JSON válido"))
        return r
    esperado, total_ok = _referencia()
    for projeto, custo_ok in sorted(esperado.items()):
        if projeto not in rateio:
            r.append((False, "falta o rateio do projeto '%s' "
                             "(os recursos sem dono entram em 'compartilhado')" % projeto))
        elif not _perto(rateio[projeto], custo_ok):
            r.append((False, "o custo de '%s' (%s) não bate: o certo é R$ %.2f"
                             % (projeto, rateio.get(projeto), custo_ok)))
        else:
            r.append((True, "'%s' confere: R$ %.2f" % (projeto, custo_ok)))
    if not _perto(rateio.get("_total"), total_ok):
        r.append((False, "o _total (%s) não bate com a fatura (R$ %.2f)" % (rateio.get("_total"), total_ok)))
    else:
        r.append((True, "o _total bate com a fatura: R$ %.2f" % total_ok))
    soma_projetos = round(sum(float(v) for k, v in rateio.items() if k != "_total"), 2)
    if not _perto(soma_projetos, rateio.get("_total")):
        r.append((False, "a soma dos projetos (R$ %.2f) não fecha com o _total (%s): "
                         "algum gasto sumiu ou foi contado em dobro" % (soma_projetos, rateio.get("_total"))))
    else:
        r.append((True, "a soma dos projetos fecha com o _total (nenhum gasto sumiu)"))
    return r
