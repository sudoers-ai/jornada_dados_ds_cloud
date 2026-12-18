# Estouramos o orçamento e o painel não avisou

**De:** Rafaela, da Controladoria

> Temos um teto de R$ 500 por mês na nuvem. Montei um monitor que, no meio do
> mês, projeta o gasto do mês inteiro a partir do que já gastamos e acende um
> alerta se for passar do teto (`chamados/p3.py`, grava em
> `relatorio/projecao.json`). O painel ficou o mês todo dizendo que estava
> tudo dentro do orçamento — e no fim estouramos. O consumo diário está no balde
> `chamados`, em `consumo/diario.csv`. Onde a projeção está errando?

**Está resolvido quando:** `relatorio/projecao.json` (balde `chamados`) traz o
gasto até agora, a projeção do mês de 30 dias feita a partir dos dias já
corridos, e o alerta `estoura_orcamento` certo para o teto de R$ 500.

## Como resolver

1. Rode: `make rodar f=chamados/p3.py` e veja a projeção que ele dá.
2. Confira a conta: gasto até agora ÷ dias já corridos × 30.
3. Corrija o `chamados/p3.py` e rode de novo.
4. Confira: `make conferir c=p3`
