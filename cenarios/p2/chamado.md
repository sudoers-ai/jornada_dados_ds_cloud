# A fatura do storage não para de subir

**De:** Elisa, engenheira de dados da Liga

> Todo dia o pipeline guarda um retrato da base no object storage, em
> `historico/AAAA-MM-DD/dados.parquet` (balde `chamados`). A conta do
> armazenamento só cresce, e a regra que combinamos é **manter só os 7 retratos
> mais recentes** e marcar os mais antigos para a limpeza remover. Fiz um script
> que monta essa lista de retenção em `relatorio/retencao.json`
> (`chamados/p2.py`), mas a limpeza continua guardando os retratos errados — e a
> conta não cai. O que o script está escolhendo de errado?

**Está resolvido quando:** `relatorio/retencao.json` (balde `chamados`) traz
`mantidos` com as **7 datas mais recentes** e `remover` com as datas mais antigas
(todas as outras), para a limpeza seguir.

## Como resolver

1. Rode: `make rodar f=chamados/p2.py` e veja quais datas ele pôs em `mantidos`.
2. Compare com as datas que estão sob `historico/`.
3. Corrija o `chamados/p2.py` e rode de novo.
4. Confira: `make conferir c=p2`
