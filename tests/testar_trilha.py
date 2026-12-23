# -*- coding: utf-8 -*-
"""
Executa os notebooks da trilha, em ordem, do jeito que o aluno faria.
Ferramenta de quem MANTEM o repositorio:

    make testar-trilha                  (roda tudo e confere)
    make testar-trilha args=--salvar    (grava os executados em saida/)

Os notebooks originais NAO sao alterados. Antes, esvazia os baldes do object
storage (o trabalho do aluno). Falha se uma celula der erro ou se uma
conferencia passar ANTES de o notebook da etapa rodar.

Sem a solucao, os notebooks rodam como o aluno os recebe e todas as etapas tem de
REPROVAR (cada «Sua vez» vem em branco). Com a solucao copiada por cima do clone
(make testar-com-solucao), a «Sua vez» e preenchida antes de rodar e todas as
etapas tem de passar.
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


def solucao():
    """Quem preenche a «Sua vez»; so existe com a solucao copiada no clone."""
    try:
        from liga.gabarito import preencher
    except ImportError:
        return None
    return preencher


def rodar(n, preencher=None, salvar=False):
    """Executa o notebook da etapa n; devolve False se uma celula der erro."""
    nb = nbformat.read(os.path.join(RAIZ, notebook(n)), as_version=4)
    if preencher:
        preencher(nb, n)
    try:
        ExecutePreprocessor(timeout=1800, kernel_name="python3").preprocess(
            nb, {"metadata": {"path": os.path.join(RAIZ, "notebooks")}})
    except Exception as e:                       # noqa: BLE001
        print("%s❌ %s: %s%s" % (R, notebook(n), str(e)[-1500:], F))
        return False
    finally:
        if salvar and not preencher:
            os.makedirs(os.path.join(RAIZ, "saida"), exist_ok=True)
            nbformat.write(nb, os.path.join(RAIZ, "saida", os.path.basename(notebook(n))))
    return True


def main():
    preencher = solucao()
    salvar = "--salvar" in sys.argv
    # o make testar-com-solucao passa --com-solucao: sem a solucao, a prova nao vale
    if "--com-solucao" in sys.argv and not preencher:
        print("%s❌ a solucao nao esta no clone (falta liga/gabarito.py): nada foi conferido.%s" % (R, F))
        return 1
    reset()
    for n, nome, _ in ETAPAS:
        if conferiu(n):
            print("%s❌ a prova da etapa %d passa antes de o notebook rodar%s" % (R, n, F))
            return 1
        inicio = time.time()
        if not rodar(n, preencher, salvar):
            return 1
        if preencher and not conferiu(n):
            print("%s❌ a etapa %d não fechou depois de rodar o notebook%s" % (R, n, F))
            return 1
        if not preencher and conferiu(n):
            print("%s❌ a etapa %d passou sem o aluno preencher%s" % (R, n, F))
            return 1
        print("%s✅ %s%s %s(%.0fs)%s" % (V, notebook(n), F, C, time.time() - inicio, F), flush=True)
    if not preencher:
        print("%s✅ Notebooks rodam como vêm e nenhuma etapa aprova sem preencher.%s" % (V, F))
        return 0
    print("%s✅ Trilha inteira verde (%d etapas).%s" % (V, len(ETAPAS), F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
