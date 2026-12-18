# -*- coding: utf-8 -*-
"""
Ferramentas da disciplina. Nos notebooks:

    from liga import nuvem, modelo
    from liga import conferir, progresso

    nuvem.escrever_parquet(df, "lab-trabalho", "pedidos.parquet")
    modelo.treinar(df)             -> um modelo de antifraude, pronto para servir
    conferir(3)                    -> confere a etapa 3, item por item
    progresso()                    -> o seu placar na trilha
"""
from liga import modelo, nuvem          # noqa: F401
from liga.progresso import progresso    # noqa: F401


def conferir(n):
    """Confere uma etapa (1 a 5), item por item, como o make conferir e=N."""
    from liga.conferir import conferir_etapa
    from liga.nuvem import V, R, F
    linhas = conferir_etapa(int(n))
    for ok, texto in linhas:
        print("  %s %s" % (V + "OK" + F if ok else R + "--" + F, texto))
    return all(ok for ok, _ in linhas)
