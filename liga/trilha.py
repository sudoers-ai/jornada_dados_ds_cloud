# -*- coding: utf-8 -*-
"""
Onde eu parei? Fiz certo?

    python -m liga.trilha status          -> make status
    python -m liga.trilha conferir N est  -> make conferir e=N

Os dois olham o ESTADO do ambiente (os objetos no object storage, a API), e
não o que você digitou. Nenhum deles muda nada.
"""
import glob
import json
import os
import sys
import urllib.request

import requests

from liga.conferir import conferir_etapa
from liga.etapas import CURTO, ETAPAS, notebook, pasta
from liga.nuvem import A, C, F, N, R, RAIZ, V, BUCKETS, criar_buckets, cliente

SERVICOS = ("minio", "jupyter", "api")
DESAFIOS = "desafios/desafios.md"
PORTA_JUPYTER = os.getenv("PORTA_JUPYTER") or "9181"
PORTA_API = os.getenv("PORTA_API") or "9182"
JUPYTER = "http://localhost:%s" % PORTA_JUPYTER
API_URL = os.getenv("API_URL", "http://api:8000")
ULTIMA = len(ETAPAS)
TITULO = {0: "Ambiente"}
TITULO.update({n: nome for n, nome, _ in ETAPAS})

falhas = avisos = 0


def passou(t):
    print("  %s✅%s %s" % (V, F, t))


def falhou(t):
    global falhas
    falhas += 1
    print("  %s❌%s %s" % (R, F, t))


def nota(*linhas):
    for l in linhas:
        print("  %s%s%s" % (C, l, F))


def roteiro(n):
    return "README.md" if n == 0 else "%s/README.md" % pasta(n)


def notebook_existe(n):
    return os.path.isfile(os.path.join(RAIZ, notebook(n)))


def api_saude():
    try:
        return requests.get("%s/health" % API_URL, timeout=10).json()
    except Exception:                                # noqa: BLE001
        return None


def jupyter_responde():
    try:
        with urllib.request.urlopen("http://localhost:8888/api", timeout=5) as resp:
            return resp.status == 200
    except Exception:                                # noqa: BLE001
        return False


def dados_gerados():
    return os.path.isfile(os.path.join(RAIZ, "dados", "pedidos.parquet"))


def baldes_ok():
    try:
        existentes = {b["Name"] for b in cliente().list_buckets().get("Buckets", [])}
        return [b for b in BUCKETS if b not in existentes]
    except Exception:                                # noqa: BLE001
        return None


# --------------------------------------------------------------- etapa 0
def etapa0(estados):
    if estados:
        if all(estados.get(s) == "healthy" for s in SERVICOS):
            passou("os %d serviços estão prontos (healthy): %s" % (len(SERVICOS), ", ".join(SERVICOS)))
        for s in SERVICOS:
            e = estados.get(s, "ausente")
            if e == "healthy":
                continue
            if e == "starting":
                falhou("serviço %s ainda está iniciando: espere alguns segundos e confira de novo" % s)
            elif e == "ausente":
                falhou("serviço %s não foi criado (passo 4 do README: make subir)" % s)
            else:
                falhou("serviço %s está parado (%s). Rode make subir; o motivo: make logs s=%s" % (s, e, s))

    faltam = baldes_ok()
    if faltam is None:
        falhou("o object storage (MinIO) não respondeu (make logs s=minio; se precisar, make consertar)")
    elif faltam:
        falhou("faltam baldes no object storage: %s (make carregar)" % ", ".join(faltam))
    else:
        passou("o object storage respondeu e os %d baldes existem: %s" % (len(BUCKETS), ", ".join(BUCKETS)))

    if dados_gerados():
        passou("os dados da Liga foram gerados na sua máquina: dados/pedidos.parquet (eles vão para a nuvem na etapa 1)")
    else:
        falhou("os dados da Liga não foram gerados: dados/pedidos.parquet (make carregar)")

    saude = api_saude()
    if saude is not None:
        passou("a API respondeu: %s/docs" % ("http://localhost:%s" % PORTA_API))
    elif not estados or estados.get("api") == "healthy":
        falhou("a API não respondeu (make logs s=api; se precisar, make consertar)")

    if jupyter_responde():
        passou("o JupyterLab responde: %s" % JUPYTER)
    elif not estados or estados.get("jupyter") == "healthy":
        falhou("o JupyterLab não respondeu (make logs s=jupyter)")

    achados = [n for n, _, _ in ETAPAS if notebook_existe(n)]
    if len(achados) == ULTIMA:
        passou("os %d notebooks da trilha estão na pasta notebooks/" % ULTIMA)
    else:
        faltam = [notebook(n) for n, _, _ in ETAPAS if not notebook_existe(n)]
        falhou("falta(m) %s (recupere só o que falta, sem mexer no resto: git checkout -- %s)"
               % (", ".join(faltam), " ".join(faltam)))


# --------------------------------------------------------------- conferir e=N
def cmd_conferir(n, estados):
    global falhas
    print()
    print("%sConferindo a etapa %d - %s%s (%s)" % (N, n, TITULO[n], F, roteiro(n)))
    print()
    if n == 0:
        etapa0(estados)
    else:
        try:
            linhas = conferir_etapa(n)
        except Exception as e:                       # noqa: BLE001
            linhas = [(False, "não consegui conferir: %s" % e)]
        for ok, texto in linhas:
            (passou if ok else falhou)(texto)

    seguinte = roteiro(n + 1) if n < ULTIMA else DESAFIOS
    print()
    if falhas:
        print("%s%d %s a corrigir.%s O texto de cada ❌ diz como resolver. Roteiro desta etapa: %s"
              % (R, falhas, "item" if falhas == 1 else "itens", F, roteiro(n)))
        print()
        return 1
    print("%s✅ Etapa %d conferida.%s Roteiro seguinte: %s" % (V, n, F, seguinte))
    print()
    return 0


# --------------------------------------------------------------- make status
def marca(feito):
    return "%s✅%s" % (V, F) if feito else "%s⬜%s" % (C, F)


def cmd_status():
    faltam = baldes_ok()
    if faltam is None:
        print("  %sO object storage precisa responder para mostrar as etapas (make conferir e=0 diz o motivo).%s"
              % (A, F))
        print()
        return 0
    if faltam or not dados_gerados():
        print("  %s%d %-18s%s  %s" % (N, 0, CURTO[0], F, marca(False) + " ambiente carregado"))
        print()
        print("  %s➡️  O ambiente ainda não está carregado.%s Rode make carregar e, depois, make status." % (N, F))
        print()
        return 0

    feita = {}
    for n, nome, _ in ETAPAS:
        feita[n] = all(ok for ok, _ in conferir_etapa(n))

    print("  %s%d %-18s%s  %s" % (N, 0, CURTO[0], F, marca(True) + " ambiente carregado (object storage + API no ar)"))
    for n, nome, _ in ETAPAS:
        print("  %s%d %-18s%s  %s %s" % (N, n, CURTO[n], F, marca(feita[n]), nome))
    print()
    proxima = next((n for n, _, _ in ETAPAS if not feita[n]), None)
    if proxima is None:
        print("  %s🏁 Trilha concluída.%s Agora são os desafios: %s" % (V, F, DESAFIOS))
    else:
        print("  %s➡️  Continue na etapa %d - %s%s" % (N, proxima, TITULO[proxima], F))
        print("     roteiro:  %s" % roteiro(proxima))
        print("     notebook: %s   (no JupyterLab: %s)" % (os.path.basename(notebook(proxima)), JUPYTER))
    print("  %sO detalhe de uma etapa, item por item: make conferir e=%d   (de 0 a %d)%s"
          % (C, proxima if proxima is not None else ULTIMA, ULTIMA, F))
    print()
    return 0


def main():
    args = sys.argv[1:]
    if args[:1] == ["status"]:
        return cmd_status()
    if args[:1] == ["conferir"] and len(args) >= 2 and args[1].isdigit() and int(args[1]) <= ULTIMA:
        estados = dict(p.split("=", 1) for p in args[2].split(",")) if len(args) > 2 and args[2] else {}
        return cmd_conferir(int(args[1]), estados)
    print("uso: python -m liga.trilha status | conferir N [servico=estado,...]   (N de 0 a %d)" % ULTIMA)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
