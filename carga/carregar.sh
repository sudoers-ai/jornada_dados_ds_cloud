#!/usr/bin/env bash
# ==========================================================================
# Prepara o ambiente da disciplina, de dentro do container do Jupyter:
#   - cria os baldes (buckets) do object storage;
#   - gera os dados da Liga na sua maquina (dados/pedidos.parquet).
#
# Os dados ainda NAO vao para a nuvem aqui: isso e a etapa 1 da trilha
# (o notebook so roda na sua maquina enquanto o dado e um arquivo local).
#
#   bash carga/carregar.sh            idempotente (nao refaz o que ja existe)
#   bash carga/carregar.sh --limpar   esvazia os baldes e gera os dados de novo
# ==========================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

python -c "from liga import nuvem; nuvem.criar_buckets(); print('  baldes prontos:', ', '.join(nuvem.BUCKETS))"

if [ "${1:-}" = "--limpar" ]; then
  rm -f dados/pedidos.parquet
  python -c "from liga import nuvem; [nuvem.apagar_tudo(b) for b in nuvem.BUCKETS]; print('  baldes esvaziados')"
fi

if [ -f dados/pedidos.parquet ]; then
  echo "  dados/pedidos.parquet já existe (os dados da Liga não mudam entre máquinas)."
else
  python -m gerador.gerar_dados
fi
echo "✅ ambiente carregado."
