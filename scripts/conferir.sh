#!/usr/bin/env bash
# make conferir e=N - "fiz certo?"  Confere UMA etapa da trilha, item por item,
# olhando o ESTADO do ambiente (os objetos no object storage, a API). Nao muda nada.
set -uo pipefail
cd "$(dirname "$0")/.." && . scripts/comum.sh

e="${1:-}"
case "$e" in
  [0-5]) ;;
  *)
    echo "uso: make conferir e=N   (N é a etapa, de 0 a 5)"
    echo "     0 ambiente | 1 dados no storage | 2 que serviço | 3 privacidade | 4 implantação | 5 a escolha"
    echo "     Para conferir um chamado: make conferir c=j1"
    exit 1 ;;
esac
exigir_no_ar || exit 1
estados=""
for s in $SERVICOS; do estados="$estados${estados:+,}$s=$(saude "$s")"; done
no_jupyter python -m liga.trilha conferir "$e" "$estados"
