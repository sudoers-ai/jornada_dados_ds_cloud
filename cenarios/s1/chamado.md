# Tem CPF na pasta do time

**De:** Gabriela, encarregada de dados (DPO) da Liga

> Numa auditoria achamos **CPF de cliente dentro da pasta de trabalho do time**,
> no object storage (balde `chamados`, sob `time/`). E não é um arquivo só: o
> dado pessoal se espalhou por mais de um objeto e em formatos diferentes. Pela
> LGPD, dado pessoal não pode ficar no ambiente de análise. Preciso que você
> **ache todo lugar onde vazou, tire o dado pessoal e me prove que não sobrou
> nenhuma cópia** — sem perder o conteúdo de trabalho (os números e as colunas
> que não identificam ninguém têm que continuar). O como é com você.

**Está resolvido quando:** nenhum objeto sob `time/` (balde `chamados`) tem dado
pessoal (nome, CPF, e-mail ou telefone), o conteúdo não-pessoal continua igual
(mesmas linhas e valores) e uma varredura em `time/` não acha mais nenhum CPF.

> Escreva a sua solução em `chamados/s1.py` e rode com `make rodar f=chamados/s1.py`.
> O CPF aqui é **sintético** (gerado pela Liga), não é de pessoa de verdade.
