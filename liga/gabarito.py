# -*- coding: utf-8 -*-
"""
Roda o notebook de uma etapa do começo ao fim, sem abrir o JupyterLab:

    make gabarito e=4

O gabarito desta disciplina É o notebook: ele já traz o código completo. O
que este comando faz é executá-lo por você, deixando o object storage (e a
API) no estado que a etapa seguinte espera. O arquivo do notebook NÃO muda.
"""
import os
import sys
import time

import nbformat
from nbconvert.preprocessors import CellExecutionError, ExecutePreprocessor

from liga.conferir import conferir_etapa
from liga.etapas import ETAPAS, notebook
from liga.nuvem import C, F, R, RAIZ, V


def aplicar(etapa):
    try:
        etapa = int(etapa)
        assert 1 <= etapa <= len(ETAPAS)
    except (ValueError, AssertionError):
        print("uso: make gabarito e=<número da etapa, de 1 a %d>" % len(ETAPAS))
        return False
    caminho = os.path.join(RAIZ, notebook(etapa))
    print("%sexecutando %s ...%s" % (C, notebook(etapa), F), flush=True)
    inicio = time.time()
    nb = nbformat.read(caminho, as_version=4)
    try:
        ExecutePreprocessor(timeout=1800, kernel_name="python3").preprocess(
            nb, {"metadata": {"path": os.path.join(RAIZ, "notebooks")}})
    except CellExecutionError as e:
        print("%s❌ o notebook parou com erro:%s" % (R, F))
        print("\n".join(str(e).splitlines()[-12:]))
        return False
    print("%s✅ %s executado%s %s(%.0fs)%s" % (V, notebook(etapa), F, C, time.time() - inicio, F))
    linhas = conferir_etapa(etapa)
    for ok, texto in linhas:
        print("  %s %s" % (V + "✅" + F if ok else R + "❌" + F, texto))
    return all(ok for ok, _ in linhas)


if __name__ == "__main__":
    raise SystemExit(0 if aplicar(sys.argv[1] if len(sys.argv) > 1 else "") else 1)
