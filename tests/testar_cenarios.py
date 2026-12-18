# -*- coding: utf-8 -*-
"""
Testa os chamados do dia a dia (cenarios/), do jeito que o aluno faria.
Ferramenta de quem MANTEM o repositorio:

    make testar-cenarios            abre, reprova (tambem com o script como veio), pede as dicas e desfaz cada chamado
    make testar-cenarios s=PASTA    e tambem roda PASTA/j1.py (...) como chamados/j1.py e confere que passa;
                                    antes, cada PASTA/j1.errada*.py, que a conferencia tem que recusar

As solucoes NAO ficam neste repositorio, que e publico. O ambiente dos
chamados e o balde 'chamados' do object storage. O estado do aluno
(.cenarios.json e a pasta chamados/) e guardado antes e devolvido no fim.
Falha se um chamado nao abre, se a conferencia passa sem resolver, se aceita
uma solucao errada, se a solucao nao passa, se algum balde fora do 'chamados'
mudar, ou se o desfazer deixa sobra no balde 'chamados'.
"""
import contextlib
import glob
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from liga import cenarios                           # noqa: E402
from liga import nuvem                               # noqa: E402

R, V, F, C = nuvem.R, nuvem.V, nuvem.F, nuvem.C
ANSI = re.compile(r"\x1b\[[0-9;]*m")
FORA = [b for b in nuvem.BUCKETS if b != nuvem.CHAMADOS]


def rodar(*args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        codigo = cenarios.main(list(args))
    linhas = [l.strip() for l in ANSI.sub("", buf.getvalue()).splitlines() if l.strip()]
    return codigo, (linhas[-1] if linhas else "")


def foto(buckets):
    """As chaves e os tamanhos de cada balde: para provar que nada de fora mudou."""
    return {b: {k: nuvem.tamanho(b, k) for k in nuvem.listar(b)} for b in buckets}


def aplicar(caminho, c):
    destino = os.path.join(cenarios.TRABALHO, c + ".py")
    os.makedirs(cenarios.TRABALHO, exist_ok=True)
    shutil.copyfile(caminho, destino)
    p = subprocess.run([sys.executable, "-W", "ignore", "-c",
                        "import runpy; runpy.run_path(%r, run_name='__main__')" % destino],
                       cwd=RAIZ, capture_output=True, text=True)
    return p.returncode, (p.stderr.strip().splitlines() or [""])[-1]


def main():
    solucoes = sys.argv[sys.argv.index("--solucoes") + 1] if "--solucoes" in sys.argv else None
    nuvem.criar_buckets()
    guarda = tempfile.mkdtemp()
    for nome in (".cenarios.json", "chamados"):
        origem = os.path.join(RAIZ, nome)
        if os.path.isdir(origem):
            shutil.copytree(origem, os.path.join(guarda, nome))
        elif os.path.isfile(origem):
            shutil.copy2(origem, guarda)

    erros = []

    def falhou(c, texto):
        erros.append("%s: %s" % (c, texto))
        print("  %s❌ %s: %s%s" % (R, c, texto, F))

    try:
        rodar("abrir", "0")
        fora_antes = foto(FORA)
        tem = cenarios.existentes()
        if not tem:
            falhou("-", "nenhum chamado em cenarios/")
        for c in tem:
            texto = cenarios.ler(c, "chamado.md")
            if not re.search(r"^\*\*De:\*\*", texto, re.M) or not texto.startswith("# "):
                falhou(c, "chamado.md sem '# Titulo' ou sem '**De:**'")
            for arq in ("dica1.md", "dica2.md", "dica3.md", "cenario.py"):
                if not os.path.isfile(os.path.join(cenarios.PASTA, c, arq)):
                    falhou(c, "falta cenarios/%s/%s" % (c, arq))
            cod, _ = rodar("conferir", c)
            if cod == 0:
                falhou(c, "a conferência passou com o chamado fechado")
            cod, ultima = rodar("abrir", c)
            if cod != 0:
                falhou(c, "não abriu: " + ultima)
                continue
            cod, ultima = rodar("conferir", c)
            if cod == 0 or not ultima.startswith("❌"):
                falhou(c, "a conferência passou sem resolver")
            else:
                print("  %s✅%s %s reprova o problema: %s%s%s" % (V, F, c, C, ultima, F))
            modelo = os.path.join(cenarios.PASTA, c, "modelo.py")
            if os.path.isfile(modelo):
                aplicar(modelo, c)                   # o script como veio (quebra ou nao fecha)
                cod, ultima = rodar("conferir", c)
                if cod == 0 or not ultima.startswith("❌"):
                    falhou(c, "a conferência aceitou o script do chamado como veio")
                else:
                    print("  %s✅%s %s reprova o script como veio: %s%s%s" % (V, F, c, C, ultima, F))
            for n in range(1, 4):
                if rodar("dica", c)[0] != 0:
                    falhou(c, "make dica falhou na dica %d" % n)
            if solucoes:
                sol = os.path.join(RAIZ, solucoes, c + ".py")
                if not os.path.isfile(sol):
                    falhou(c, "sem solução em %s" % sol)
                    continue
                for errada in sorted(glob.glob(os.path.join(RAIZ, solucoes, c + ".errada*.py"))):
                    nome = os.path.basename(errada)
                    cod, erro = aplicar(errada, c)
                    if cod != 0:
                        cod2, ultima = rodar("conferir", c)
                        if cod2 == 0:
                            falhou(c, "a conferência aceitou %s" % nome)
                        else:
                            print("  %s✅%s %s recusa %s (deu erro ao rodar)%s" % (V, F, c, nome, F))
                        continue
                    cod, ultima = rodar("conferir", c)
                    if cod == 0 or not ultima.startswith("❌"):
                        falhou(c, "a conferência aceitou %s" % nome)
                    else:
                        print("  %s✅%s %s recusa %s: %s%s%s" % (V, F, c, nome, C, ultima, F))
                cod, erro = aplicar(sol, c)
                if cod != 0:
                    falhou(c, "a solução deu erro: " + erro)
                    continue
                cod, ultima = rodar("conferir", c)
                if cod != 0:
                    falhou(c, "a solução não passou: " + ultima)
                else:
                    print("  %s✅%s %s aprova a solução" % (V, F, c))
        rodar("abrir", "0")
        sobra = nuvem.listar(nuvem.CHAMADOS)
        if sobra:
            falhou("c=0", "o desfazer deixou no balde chamados: " + ", ".join(sobra))
        if foto(FORA) != fora_antes:
            falhou("-", "algo fora do balde chamados mudou")
    finally:
        rodar("abrir", "0")
        for nome in (".cenarios.json", "chamados"):
            alvo = os.path.join(RAIZ, nome)
            if os.path.isdir(alvo):
                shutil.rmtree(alvo)
            elif os.path.isfile(alvo):
                os.remove(alvo)
            salvo = os.path.join(guarda, nome)
            if os.path.isdir(salvo):
                shutil.copytree(salvo, alvo)
            elif os.path.isfile(salvo):
                shutil.copy2(salvo, alvo)
        shutil.rmtree(guarda, ignore_errors=True)

    print()
    if erros:
        print("%s❌ %d problema(s) nos chamados.%s" % (R, len(erros), F))
        return 1
    print("%s✅ %d chamado(s) testados%s.%s" % (V, len(tem), " com as soluções" if solucoes else "", F))
    return 0


if __name__ == "__main__":
    sys.exit(main())
