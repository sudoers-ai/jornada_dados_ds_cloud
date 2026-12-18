# O parceiro não consegue abrir o arquivo que mandamos

**De:** Carla, engenheira de dados da Liga

> Exportei os pedidos para o parceiro e subi para o object storage
> (`chamados/j3.py`), em `export/pedidos.parquet` (balde `chamados`). O script
> roda sem erro e diz que subiu, mas o parceiro reclama: baixou o arquivo e ele
> **não abre** — o `read_parquet` dele dá erro, como se o arquivo estivesse
> corrompido. Dá uma olhada?

**Está resolvido quando:** o objeto `export/pedidos.parquet` (balde `chamados`)
abre como um parquet de verdade, com todas as linhas e colunas dos dados de entrada.

## Como resolver

1. Rode: `make rodar f=chamados/j3.py`
2. Tente abrir o que subiu: `nuvem.ler_parquet(nuvem.CHAMADOS, "export/pedidos.parquet")`.
3. Corrija o `chamados/j3.py` e rode de novo.
4. Confira: `make conferir c=j3`
