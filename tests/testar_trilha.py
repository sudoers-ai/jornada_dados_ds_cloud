# -*- coding: utf-8 -*-
"""
Executa os notebooks da trilha, em ordem, do jeito que o aluno faria.
Ferramenta de quem MANTEM o repositorio:

    make testar-trilha                  (roda tudo e confere)
    make testar-trilha args=--salvar    (grava os executados em saida/)

Os notebooks originais NAO sao alterados. Antes, esvazia os baldes do object
storage (o trabalho do aluno). Falha se uma celula der erro, se uma
conferencia nao fechar, ou se ela passar ANTES de o notebook da etapa rodar.
"""
import os
import sys
import time

import nbformat
from nbconvert.preprocessors import ExecutePreprocessor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from liga import nuvem                              # noqa: E402
from liga.conferir import conferiu                  # noqa: E402
from liga.etapas import ETAPAS, notebook            # noqa: E402

V, R, C, F = nuvem.V, nuvem.R, nuvem.C, nuvem.F


def reset():
    nuvem.criar_buckets()
    for b in nuvem.BUCKETS:
        nuvem.apagar_tudo(b)


def main():
    salvar = "--salvar" in sys.argv
    reset()
    for n, nome, _ in ETAPAS:
        if conferiu(n):
            print("%s❌ a prova da etapa %d passa antes de o notebook rodar%s" % (R, n, F))
            return 1
        inicio = time.time()
        nb = nbformat.read(os.path.join(RAIZ, notebook(n)), as_version=4)
        try:
            ExecutePreprocessor(timeout=1800, kernel_name="python3").preprocess(
                nb, {"metadata": {"path": os.path.join(RAIZ, "notebooks")}})
        except Exception as e:                       # noqa: BLE001
            print("%s❌ %s: %s%s" % (R, notebook(n), str(e)[-1500:], F))
            return 1
        finally:
            if salvar:
                os.makedirs(os.path.join(RAIZ, "saida"), exist_ok=True)
                nbformat.write(nb, os.path.join(RAIZ, "saida", os.path.basename(notebook(n))))
        if not conferiu(n):
            print("%s❌ a etapa %d não fechou depois de rodar o notebook%s" % (R, n, F))
            return 1
        print("%s✅ %s%s %s(%.0fs)%s" % (V, notebook(n), F, C, time.time() - inicio, F), flush=True)
    print("%s✅ Trilha inteira verde (%d etapas).%s" % (V, len(ETAPAS), F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
