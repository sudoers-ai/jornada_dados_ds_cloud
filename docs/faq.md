# ❓ FAQ — erros comuns

> ⬅️ [README](../README.md)

**`make: command not found`**
No Windows, você provavelmente está no PowerShell — abra o terminal do **Ubuntu**.
No Linux/Mac, instale o `make` (veja o [README](../README.md)).

**Porta ocupada (9181, 9182, 9191 ou 9192)**
Abra o `.env` e troque a porta por outra, como sugere o `make verificar`. Só o
`.env`, nunca o `docker-compose.yml`.

**O JupyterLab ou a API não abre no navegador**
Rode `make status`. Se um serviço estiver amarelo, espere alguns segundos. Se
estiver vermelho, `make subir`. O motivo de um serviço não subir: `make logs s=api`
(ou `s=minio`, `s=jupyter`).

**`make conferir e=4` diz que a API não bate com o notebook**
Publique o modelo de novo (com a célula «Sua vez» preenchida, rode o notebook 04
até o fim) e confira. A API lê o
modelo do balde `lab-modelos` quando você chama `/recarregar` — o notebook já faz
isso.

**Quero recomeçar do zero**
`make limpar` apaga o object storage deste projeto (e só dele). Depois,
`make subir` recomeça. Os notebooks continuam na pasta.

**O object storage não respondeu**
`make logs s=minio` mostra o motivo. `make consertar` recria os containers sem
apagar os dados.
