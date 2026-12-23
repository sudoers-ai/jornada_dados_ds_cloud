# -*- coding: utf-8 -*-
"""
Prova publica (roda nos servidores gratuitos do GitHub): confere que, SEM
nenhum trabalho feito (os baldes do object storage vazios), todas as 5 etapas
da trilha REPROVAM, inclusive depois de rodar os notebooks como o aluno os
recebe (cada «Sua vez» em branco). E a garantia de que o repositorio publico
nao traz gabarito vazado.

    make testar-sem-solucao   (etapas reprovam + chamados reprovam + testar-docs)

Os notebooks em branco nao gravam nada nos baldes. Espera os baldes
VAZIOS: e pensada para o ambiente recem-subido da prova, nao para a maquina
de quem esta no meio do curso. Nao imprime numero nem resposta: so o nome da
etapa e reprovado/ok.
"""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from liga.conferir import conferiu                   # noqa: E402
from liga.etapas import CURTO                          # noqa: E402
from liga.nuvem import R, V, F                          # noqa: E402
from testar_trilha import rodar                        # noqa: E402

ETAPAS = range(1, 6)


def main():
    vazaram = []
    quebrados = [n for n in ETAPAS if not rodar(n)]
    for n in ETAPAS:
        if conferiu(n):
            vazaram.append(n)
            print("  %s❌%s etapa %d (%s) passou SEM trabalho feito" % (R, F, n, CURTO[n]))
        else:
            print("  %s✅%s etapa %d reprova sem trabalho feito" % (V, F, n))

    print()
    if vazaram:
        print("%s❌ %d etapa(s) passaram sem trabalho (gabarito vazado?).%s" % (R, len(vazaram), F))
    if quebrados:
        print("%s❌ notebook(s) com erro sem preencher: %s%s" % (R, quebrados, F))
    if vazaram or quebrados:
        return 1
    print("%s✅ as 5 etapas reprovam sem trabalho.%s" % (V, F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
