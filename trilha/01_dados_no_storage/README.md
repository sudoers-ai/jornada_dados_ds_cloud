# Etapa 1 — O notebook fora da máquina

> ⬅️ [README](../../README.md) · Notebook: `notebooks/01_dados_no_storage.ipynb`

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [04 - Falando sobre Cloud - Sudoers](https://www.youtube.com/watch?v=KUecjxoa4AQ)
- [Aula 07 - Metodologia CRISP-DM](https://www.youtube.com/watch?v=lYmb30gK3DU)
- [02 - DataLake - Sudoers](https://www.youtube.com/watch?v=QnKoXtrKfgs)
- [Zonas Data Lake](https://www.youtube.com/watch?v=LepiBOeFaIk)
- [Cloud  A Revolução Tecnológica para Negócios](https://www.youtube.com/shorts/-9fWGyLAz_I) — corte rápido
<!-- videos:fim -->

## A história

O modelo do cientista da Liga só roda no notebook dele. Quando um colega tenta
rodar, falta o arquivo de dados — ele existe **só na máquina de quem fez**. O
primeiro passo da nuvem é tirar o dado de dentro da máquina.

## O que você vai fazer

Subir os pedidos da Liga para o **object storage** (armazenamento de objetos
compatível com S3). A partir daí, qualquer máquina com acesso ao balde lê o
mesmo dado, e o notebook roda igual em qualquer lugar.

1. Abra o `notebooks/01_dados_no_storage.ipynb` no JupyterLab.
2. Leia o arquivo local `dados/pedidos.parquet` (o dado preso na máquina).
3. **Sua vez:** escreva a linha que o sobe para o balde `liga-bruto` com
   `nuvem.escrever_parquet` (a célula vem só com o comentário).
4. Leia de volta **do balde** e confira que é o mesmo dado.

> O armazenamento aqui é o MinIO, mas o código é o mesmo do Amazon S3: a
> biblioteca `boto3`, um endereço, uma chave e um segredo. É isso que significa
> "compatível com S3".

## ✅ Como saber que deu certo

```bash
make conferir e=1
```

Fecha com **Etapa 1 conferida**: os pedidos da Liga estão no balde `liga-bruto`,
com as colunas do dado cru (ainda com dado pessoal — isso sai na etapa 3).

➡️ Depois, siga para [a etapa 2](../02_que_servico/README.md).
